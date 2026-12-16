"""Market Pulse — 글로벌·국내 증시 & 매크로 대시보드 백엔드.

수집 항목
  · 글로벌 지표 27개: 국내 지수 2 + 해외 지수 8 + 미국 섹터 ETF 3 + 환율 3 + 원자재 7 + 코인 4
  · 국내 상승/하락 상위 종목 (코스피·코스닥)
  · 특이점(이상 움직임) 자동 추출 — 임계값 대비 배수로 정렬
  · 6개국(미국·일본·유럽·중국·인도·한국) 경제·증시 뉴스 (Google News RSS, 한국어)
"""

import json
import os
import re
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import quote

import requests
from flask import Flask, jsonify

app = Flask(__name__)

DATA_DIR = os.environ.get("DATA_DIR") or os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(DATA_DIR, "snapshot.json")
CACHE_TTL = 40  # 초. 이 안에 load가 다시 불리면 저장된 스냅샷을 그대로 준다.
NEWS_CACHE_PATH = os.path.join(DATA_DIR, "news_cache.json")
NEWS_TTL = 300  # 뉴스는 5분 캐시 (새로고침해도 5분 안이면 그대로)
INSIGHT_PATH = os.path.join(DATA_DIR, "ai_insight.json")

HEADERS = {
    "User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
    "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "ko-KR,ko;q=0.9",
}

_lock = threading.Lock()
_news_lock = threading.Lock()

NAVER = "https://api.stock.naver.com"
MSTOCK = "https://m.stock.naver.com"
UPBIT = "https://api.upbit.com/v1/ticker"

# ---------------------------------------------------------------- 임계값

TH = {
    "index": 2.0,      # 주요 지수 ±2.0%
    "etf": 3.0,        # 섹터 ETF ±3.0%
    "fx": 0.7,         # 환율 ±0.7%
    "dxy": 0.8,        # 달러인덱스 ±0.8%
    "cmdty": 2.5,      # 원자재 ±2.5%
    "crypto": 5.0,     # 코인 ±5.0%
    "vix_pct": 15.0,   # VIX ±15%
    "vix_level": 25.0, # 또는 VIX 25 이상
    "stock_pct": 10.0,       # 국내 종목 ±10%
    "stock_value": 100e8,    # 이면서 거래대금 100억 원 이상
}
TH_LABEL = "지수 ±2% · ETF ±3% · 환율 ±0.7% · 원자재 ±2.5% · 코인 ±5% · VIX ±15%"

CAT_ORDER = ["index", "vix", "fx", "etf", "cmdty", "crypto", "stock"]
CAT_LABEL = {
    "index": "주요 지수",
    "vix": "변동성",
    "fx": "환율",
    "etf": "섹터 ETF",
    "cmdty": "원자재",
    "crypto": "코인",
    "stock": "국내 종목",
}

# ---------------------------------------------------------------- helpers


def fetch_json(url, timeout=3.0):
    r = requests.get(url, headers=HEADERS, timeout=(timeout, timeout))
    r.raise_for_status()
    return r.json()


def num(v):
    """'4,919.91' / '-1.80' / None -> float"""
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).replace(",", "").replace("%", "").strip()
    if not s or s.upper() in ("N/A", "NONE"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def fmt_num(v, digits=2):
    if v is None:
        return "-"
    return f"{v:,.{digits}f}"


def fmt_eok(won):
    """거래대금(원) -> '3.5조' / '2,640억'"""
    if not won:
        return None
    if won >= 1e12:
        return f"{won / 1e12:.1f}조"
    if won >= 1e8:
        return f"{won / 1e8:,.0f}억"
    return f"{won:,.0f}원"


def hhmm(iso):
    """'2026-12-16T10:07:21+09:00' -> '10:07'"""
    if not iso or "T" not in str(iso):
        return None
    try:
        return str(iso).split("T")[1][:5]
    except Exception:
        return None


def coin_hm(raw):
    """'100634' -> '10:06'"""
    s = str(raw or "")
    return f"{s[:2]}:{s[2:4]}" if len(s) >= 4 else None


def currency_item(key, name, sub, data, weight, unit="", digits=2):
    """환율(marketindex/exchange) 응답 -> item"""
    info = data.get("exchangeInfo") or data
    close = num(info.get("closePrice"))
    ratio = num(info.get("fluctuationsRatio"))
    diff = num(info.get("fluctuations"))
    return {
        "k": key,
        "n": name,
        "s": sub,
        "g": "fx",
        "v": close,
        "d": fmt_num(close, digits),
        "c": diff,
        "r": ratio,
        "w": weight,
        "u": unit,
        "meta": "",
        "t": hhmm(info.get("localTradedAt")),
        "st": info.get("marketStatus") or "",
        "src": "네이버 금융",
    }


# ---------------------------------------------------------------- sources


def src_kr_index():
    d = fetch_json(
        "https://polling.finance.naver.com/api/realtime/domestic/index/KOSPI,KOSDAQ",
        timeout=3.0,
    )
    out = []
    for row in d.get("datas", []):
        code = row.get("itemCode")
        if code not in ("KOSPI", "KOSDAQ"):
            continue
        tv = num(row.get("accumulatedTradingValueRaw"))
        if tv is None:
            # "3,518,938백만" 형태
            raw = str(row.get("accumulatedTradingValue") or "").replace(",", "")
            if raw.endswith("백만"):
                tv = num(raw[:-2]) * 1e6 if num(raw[:-2]) is not None else None
        meta = f"거래대금 {fmt_eok(tv)}" if tv else ""
        out.append(
            {
                "k": code,
                "n": "코스피" if code == "KOSPI" else "코스닥",
                "s": code,
                "g": "kr",
                "v": num(row.get("closePriceRaw")),
                "d": fmt_num(num(row.get("closePriceRaw")), 2),
                "c": num(row.get("compareToPreviousClosePriceRaw")),
                "r": num(row.get("fluctuationsRatioRaw")),
                "w": 4 if code == "KOSPI" else 3,
                "u": "",
                "meta": meta,
                "t": hhmm(row.get("localTradedAt")),
                "st": row.get("marketStatus") or "",
                "src": "네이버 금융",
            }
        )
    return out


WORLD_INDEX = [
    (".INX", "S&P 500", "S&P", 4, "^GSPC"),
    (".IXIC", "나스닥", "NASDAQ", 4, "^IXIC"),
    (".DJI", "다우존스", "DOW", 2, "^DJI"),
    (".SOX", "필라델피아 반도체", "SOX", 2, "^SOX"),
    (".N225", "닛케이 225", "NIKKEI", 2, "^N225"),
    (".HSI", "항셍", "HSI", 1, "^HSI"),
    (".SSEC", "상해종합", "SSE", 1, "000001.SS"),
    (".VIX", "VIX 변동성", "VIX", 1, "^VIX"),
]

WORLD_GROUP = {
    ".INX": "us",
    ".IXIC": "us",
    ".DJI": "us",
    ".SOX": "us",
    ".VIX": "us",
    ".N225": "asia",
    ".HSI": "asia",
    ".SSEC": "asia",
}

YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/{}?range=5d&interval=1d"


def yahoo_quote(symbol):
    d = fetch_json(YAHOO.format(quote(symbol)), timeout=3.0)
    meta = d["chart"]["result"][0]["meta"]
    price = meta.get("regularMarketPrice")
    prev = meta.get("chartPreviousClose") or meta.get("previousClose")
    ratio = ((price - prev) / prev * 100.0) if price and prev else None
    return {
        "v": price,
        "c": (price - prev) if price and prev else None,
        "r": ratio,
        "t": None,
        "st": "",
    }


def src_world_index(symbol):
    d = fetch_json(f"{NAVER}/index/{symbol}/basic", timeout=3.0)
    return {
        "v": num(d.get("closePriceRaw") or d.get("closePrice")),
        "c": num(d.get("compareToPreviousClosePrice")),
        "r": num(d.get("fluctuationsRatioRaw") or d.get("fluctuationsRatio")),
        "t": hhmm(d.get("localTradedAt")),
        "st": d.get("marketStatus") or "",
        "delay": d.get("delayTimeName") or "",
        "name": d.get("indexName"),
    }


def build_world_item(symbol, name, sub, weight, ysym):
    try:
        q = src_world_index(symbol)
        src = "네이버 금융"
    except Exception:
        q = yahoo_quote(ysym)
        src = "Yahoo Finance"
    if q.get("v") is None:
        raise RuntimeError("no price")
    return {
        "k": symbol.lstrip("."),
        "n": name,
        "s": sub,
        "g": WORLD_GROUP[symbol],
        "v": q["v"],
        "d": fmt_num(q["v"], 2),
        "c": q.get("c"),
        "r": q.get("r"),
        "w": weight,
        "u": "포인트",
        "meta": q.get("delay") or "",
        "t": q.get("t"),
        "st": q.get("st") or "",
        "src": src,
    }


def src_etf(symbol, name, sub, weight, ysym):
    try:
        d = fetch_json(f"{NAVER}/stock/{symbol}/basic", timeout=3.0)
        price = num(d.get("closePriceRaw") or d.get("closePrice"))
        ratio = num(d.get("fluctuationsRatioRaw") or d.get("fluctuationsRatio"))
        diff = num(d.get("compareToPreviousClosePrice"))
        t = hhmm(d.get("localTradedAt"))
        st = d.get("marketStatus") or ""
        src = "네이버 금융"
    except Exception:
        q = yahoo_quote(ysym)
        price, ratio, diff, t, st = q["v"], q["r"], q["c"], None, ""
        src = "Yahoo Finance"
    if price is None:
        raise RuntimeError("no price")
    return {
        "k": symbol.split(".")[0],
        "n": name,
        "s": sub,
        "g": "etf",
        "v": price,
        "d": fmt_num(price, 2),
        "c": diff,
        "r": ratio,
        "w": weight,
        "u": "USD",
        "meta": "",
        "t": t,
        "st": st,
        "src": src,
    }


def src_marketindex_list(cat):
    return fetch_json(f"{NAVER}/marketindex/{cat}/", timeout=3.0)


MATERIAL_LABELS = {
    "GCcv1": ("국제 금", "GOLD", 3),
    "M04020000": ("국내 금", "KRX", 1),
    "HGcv1": ("구리(선물)", "COPPER", 1),
    "SIcv1": ("은", "SILVER", 1),
    "CLcv1": ("WTI 원유", "WTI", 3),
    "LCOcv1": ("브렌트유", "BRENT", 1),
    "NGcv1": ("천연가스", "NGAS", 1),
}


def src_commodities():
    items = []
    for cat in ("metals", "energy"):
        rows = src_marketindex_list(cat)
        if isinstance(rows, dict):
            rows = rows.get("list") or rows.get("normalList") or []
        for row in rows:
            code = row.get("reutersCode")
            if code not in MATERIAL_LABELS:
                continue
            name, sub, w = MATERIAL_LABELS[code]
            v = num(row.get("closePrice"))
            unit = row.get("unit") or ""
            digits = 0 if (unit or "").find("원/") == 0 else 2
            items.append(
                {
                    "k": code,
                    "n": name,
                    "s": sub,
                    "g": "cmdty",
                    "v": v,
                    "d": fmt_num(v, digits),
                    "c": num(row.get("fluctuations")),
                    "r": num(row.get("fluctuationsRatio")),
                    "w": w,
                    "u": unit,
                    "meta": "",
                    "t": hhmm(row.get("localTradedAt")),
                    "st": row.get("marketStatus") or "",
                    "src": "네이버 금융",
                }
            )
    return items


COIN_LABELS = {
    "KRW-BTC": ("비트코인", "BTC", 3),
    "KRW-ETH": ("이더리움", "ETH", 2),
    "KRW-XRP": ("리플", "XRP", 1),
    "KRW-SOL": ("솔라나", "SOL", 1),
}


def src_crypto():
    rows = fetch_json(UPBIT + "?markets=KRW-BTC,KRW-ETH,KRW-XRP,KRW-SOL", timeout=3.0)
    out = []
    for row in rows:
        mk = row.get("market")
        if mk not in COIN_LABELS:
            continue
        name, sub, w = COIN_LABELS[mk]
        price = num(row.get("trade_price"))
        out.append(
            {
                "k": sub,
                "n": name,
                "s": sub,
                "g": "crypto",
                "v": price,
                "d": fmt_num(price, 0),
                "c": num(row.get("signed_change_price")),
                "r": round(num(row.get("signed_change_rate")) * 100, 2)
                if num(row.get("signed_change_rate")) is not None
                else None,
                "w": w,
                "u": "원",
                "meta": "24h " + fmt_eok(num(row.get("acc_trade_price_24h")) or 0),
                "t": coin_hm(row.get("trade_time_kst")),
                "st": "24H",
                "src": "업비트",
            }
        )
    out.sort(key=lambda x: ["BTC", "ETH", "XRP", "SOL"].index(x["k"]))
    return out


PREF_SUFFIX = re.compile(r"(\d*우B?|\d*우C?)$")


def is_preferred(name):
    """우선주·품절주 계열 이름 판별 (예: 깨끗한나라우, 삼성전자우B, CJ4우)"""
    n = (name or "").strip()
    if not n:
        return False
    if PREF_SUFFIX.search(n):
        return True
    return False


def src_rank(kind, market, size=40):
    d = fetch_json(
        f"{MSTOCK}/api/stocks/{kind}/{market}?page=1&pageSize={size}", timeout=3.0
    )
    rows = []
    for s in d.get("stocks", []):
        ratio = num(s.get("fluctuationsRatio"))
        price = num(s.get("closePrice"))
        tv = num(s.get("accumulatedTradingValueRaw"))  # 원 단위
        if tv is None:
            tv = num(s.get("accumulatedTradingValue"))
        rows.append(
            {
                "n": s.get("stockName"),
                "code": s.get("itemCode"),
                "v": price,
                "d": fmt_num(price, 0),
                "r": ratio,
                "c": num(s.get("compareToPreviousClosePrice")),
                "tv": s.get("accumulatedTradingValueKrwHangeul")
                or (fmt_eok(tv) if tv else ""),
                "tv_raw": tv,
                "mkt": market,
                "st": s.get("marketStatus") or "",
                "t": hhmm(s.get("localTradedAt")),
            }
        )
    rows = [r for r in rows if r["r"] is not None]
    rows.sort(key=lambda x: x["r"], reverse=(kind == "up"))
    return rows


# ---------------------------------------------------------------- 특이점 분석


def _cat_of(it):
    g, k = it.get("g"), it.get("k")
    if k == "VIX":
        return "vix"
    if g in ("kr", "us", "asia"):
        return "index"
    if g == "etf":
        return "etf"
    if g == "fx":
        return "fx"
    if g == "cmdty":
        return "cmdty"
    if g == "crypto":
        return "crypto"
    return None


def _threshold(it):
    cat, k = _cat_of(it), it.get("k")
    if cat == "vix":
        return None
    if cat == "fx":
        return TH["dxy"] if k == "DXY" else TH["fx"]
    if cat == "index":
        return TH["index"]
    if cat == "etf":
        return TH["etf"]
    if cat == "cmdty":
        return TH["cmdty"]
    if cat == "crypto":
        return TH["crypto"]
    return None


def _sev_of(it):
    """임계값 대비 배수 (1.0 = 임계값에 딱 걸침)"""
    r = it.get("r")
    if r is None:
        return 0.0
    thr = _threshold(it)
    if _cat_of(it) == "vix":
        pct_sev = abs(r) / TH["vix_pct"]
        lvl_sev = (it.get("v") or 0) / TH["vix_level"]
        return max(pct_sev, lvl_sev)
    if not thr:
        return 0.0
    return abs(r) / thr


def analyze(items, ranks):
    """지표 + 국내 종목에서 특이점을 추려낸다."""
    spikes = []
    checked = 0
    for it in items:
        cat = _cat_of(it)
        if not cat or it.get("r") is None:
            continue
        checked += 1
        sev = _sev_of(it)
        reasons = []
        if cat == "vix":
            if abs(it["r"]) >= TH["vix_pct"]:
                reasons.append(f"±{TH['vix_pct']:.0f}% 초과")
            if (it.get("v") or 0) >= TH["vix_level"]:
                reasons.append(f"{TH['vix_level']:.0f}선 상회")
        elif sev >= 1.0:
            reasons.append(f"±{_threshold(it):g}% 초과")
        if not reasons:
            continue
        spikes.append(
            {
                "cat": cat,
                "k": it.get("k"),
                "n": it.get("n"),
                "s": it.get("s"),
                "r": it.get("r"),
                "d": it.get("d"),
                "u": it.get("u"),
                "v": it.get("v"),
                "c": it.get("c"),
                "thr": _threshold(it),
                "sev": round(sev, 2),
                "why": " · ".join(reasons),
                "t": it.get("t"),
                "st": it.get("st"),
                "meta": it.get("meta") or "",
                "src": it.get("src") or "",
            }
        )

    # ---- 국내 종목: 거래대금 100억 이상 + ±10% 이상 / 그 미만·우선주는 노이즈로 분리
    stocks, noise = [], []
    seen = set()
    for market, rows in ranks.items():
        for s in rows:
            r = s.get("r")
            if r is None or abs(r) < TH["stock_pct"]:
                continue
            key = (s.get("code"), s.get("mkt"))
            if key in seen:
                continue
            seen.add(key)
            tv = s.get("tv_raw") or 0
            rec = {
                "cat": "stock",
                "k": s.get("code"),
                "n": s.get("n"),
                "s": s.get("mkt"),
                "r": r,
                "d": s.get("d"),
                "tv": s.get("tv"),
                "tv_raw": tv,
                "sev": round(abs(r) / TH["stock_pct"], 2),
                "why": f"±{TH['stock_pct']:.0f}% 초과",
                "t": s.get("t"),
                "st": s.get("st"),
            }
            if is_preferred(s.get("n")):
                rec["noise"] = "우선주"
                noise.append(rec)
            elif tv < TH["stock_value"]:
                rec["noise"] = "거래대금 100억 미만"
                noise.append(rec)
            else:
                stocks.append(rec)

    stocks.sort(key=lambda x: (-x["sev"], -(x["tv_raw"] or 0)))
    noise.sort(key=lambda x: -abs(x["r"]))

    for s in stocks:
        s["note"] = f"거래대금 {s.get('tv') or '-'}"

    by_cat = {}
    for sp in spikes:
        by_cat.setdefault(sp["cat"], []).append(sp)
    for sp in by_cat.values():
        sp.sort(key=lambda x: -x["sev"])
    if stocks:
        by_cat["stock"] = stocks

    total = sum(len(v) for v in by_cat.values())
    return {
        "count": total,
        "checked": checked,
        "by_cat": by_cat,
        "order": [c for c in CAT_ORDER if by_cat.get(c)],
        "stocks": stocks,
        "noise": {
            "count": len(noise),
            "preferred": sum(1 for n in noise if n.get("noise") == "우선주"),
            "thin": sum(1 for n in noise if n.get("noise") == "거래대금 100억 미만"),
            "names": [n["n"] for n in noise[:3]],
        },
        "thresholds": {
            "index": TH["index"],
            "etf": TH["etf"],
            "fx": TH["fx"],
            "dxy": TH["dxy"],
            "cmdty": TH["cmdty"],
            "crypto": TH["crypto"],
            "vix_pct": TH["vix_pct"],
            "vix_level": TH["vix_level"],
            "stock_pct": TH["stock_pct"],
            "stock_value_eok": TH["stock_value"] / 1e8,
            "label": TH_LABEL,
        },
    }


# ---------------------------------------------------------------- 6개국 뉴스

GOOGLE_NEWS_SEARCH = "https://news.google.com/rss/search?q={q}&hl=ko&gl=KR&ceid=KR:ko"
GOOGLE_NEWS_KR_BIZ = (
    "https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=ko&gl=KR&ceid=KR:ko"
)

REGIONS = [
    {
        "code": "US",
        "label": "미국",
        "flag": "🇺🇸",
        "queries": ["미국 증시 when:2d", "뉴욕 증시 when:2d"],
        "kw": ["미국", "뉴욕", "나스닥", "S&P", "연준", "Fed", "다우"],
    },
    {
        "code": "JP",
        "label": "일본",
        "flag": "🇯🇵",
        "queries": ["일본 증시 when:2d", "닛케이 when:3d"],
        "kw": ["일본", "닛케이", "엔화", "BOJ", "도쿄", "日"],
    },
    {
        "code": "EU",
        "label": "유럽",
        "flag": "🇪🇺",
        "queries": ["유럽 증시 when:2d", "ECB when:3d"],
        "kw": ["유럽", "ECB", "독일", "프랑스", "영국", "유로"],
    },
    {
        "code": "CN",
        "label": "중국",
        "flag": "🇨🇳",
        "queries": ["중국 증시 when:2d", "상하이 증시 when:3d"],
        "kw": ["중국", "상하이", "항셍", "위안", "홍콩"],
    },
    {
        "code": "IN",
        "label": "인도",
        "flag": "🇮🇳",
        "queries": ["인도 증시 when:3d", "센섹스 when:3d"],
        "kw": ["인도", "센섹스", "니프티", "루피"],
    },
    {
        "code": "KR",
        "label": "한국",
        "flag": "🇰🇷",
        "queries": ["코스피 when:1d", "국내 증시 when:1d"],
        "biz_topic": True,
        "kw": ["코스피", "코스닥", "국내", "한국", "원화", "주가"],
    },
]

PREMIUM = {
    "연합뉴스", "연합인포맥스", "뉴스핌", "한국경제", "매일경제", "이데일리", "머니투데이",
    "서울경제", "파이낸셜뉴스", "조선비즈", "헤럴드경제", "아시아경제", "이투데이",
    "뉴시스", "Investing.com 한국어", "글로벌이코노믹", "더구루", "한국일보", "서울신문",
    "블룸버그", "로이터", "Reuters", "Bloomberg", "CNBC", "연합뉴스TV", "SBS Biz",
    "한국경제TV", "이코노미스트", "데일리한국", "오피니언뉴스", "더스쿠프",
}

BAD_WORDS = ("부고", "인사", "포토", "화보", "포럼", "모집", "특강", "안내")


def _parse_rss(xml_bytes):
    out = []
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return out
    for it in root.findall("./channel/item"):
        title = (it.findtext("title") or "").strip()
        if not title:
            continue
        src_el = it.find("source")
        src = (src_el.text or "").strip() if src_el is not None else ""
        if src and title.endswith(" - " + src):
            title = title[: -(len(src) + 3)].strip()
        link = (it.findtext("link") or "").strip()
        ts = None
        raw_pub = it.findtext("pubDate") or ""
        if raw_pub:
            try:
                dt = parsedate_to_datetime(raw_pub)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                ts = dt.astimezone(timezone.utc).isoformat()
            except Exception:
                ts = None
        out.append({"t": title, "src": src, "u": link, "ts": ts})
    return out


def _fetch_feed(query):
    url = GOOGLE_NEWS_SEARCH.format(q=quote(query))
    r = requests.get(url, headers=HEADERS, timeout=(2.0, 2.5))
    r.raise_for_status()
    return _parse_rss(r.content)


def _fetch_kr_biz():
    r = requests.get(GOOGLE_NEWS_KR_BIZ, headers=HEADERS, timeout=(2.0, 2.5))
    r.raise_for_status()
    return _parse_rss(r.content)


def _norm_title(t):
    s = re.sub(r"[^0-9A-Za-z가-힣]", "", t or "")
    return s[:46]


def _age_hours(ts):
    if not ts:
        return 999.0
    try:
        dt = datetime.fromisoformat(ts)
        return max(0.0, (datetime.now(timezone.utc) - dt).total_seconds() / 3600)
    except Exception:
        return 999.0


def _score(rec, region):
    age = _age_hours(rec.get("ts"))
    s = 0.0
    if rec.get("src") in PREMIUM:
        s += 2.2
    title = rec.get("t") or ""
    if any(k.lower() in title.lower() for k in region["kw"]):
        s += 1.3
    if any(b in title for b in BAD_WORDS):
        s -= 3.0
    if age <= 3:
        s += 3.0
    elif age <= 8:
        s += 2.2
    elif age <= 16:
        s += 1.4
    elif age <= 30:
        s += 0.6
    else:
        s -= 0.6
    if len(title) < 12:
        s -= 1.0
    return s


def _pick(records, region, used, limit=3):
    """지역 키워드가 제목에 있는 기사를 먼저, 모자라면 나머지로 채운다."""
    scored = sorted(records, key=lambda x: (-_score(x, region), x.get("ts") or ""))
    kws = [k.lower() for k in region["kw"]]
    primary = [r for r in scored if any(k in (r.get("t") or "").lower() for k in kws)]
    rest = [r for r in scored if r not in primary]
    picked = []
    for rec in primary + rest:
        key = _norm_title(rec.get("t"))
        if not key or key in used:
            continue
        if rec.get("t") in [p["t"] for p in picked]:
            continue
        used.add(key)
        rec = dict(rec)
        picked.append(rec)
        if len(picked) >= limit:
            break
    return picked


def _resolve_url(url, timeout=(2.0, 2.5)):
    """Google News 기사 링크 -> 언론사 원문 링크. 실패하면 받은 링크 그대로."""
    try:
        aid = url.split("/articles/")[1].split("?")[0]
    except Exception:
        return None
    if not aid:
        return None
    try:
        page = requests.get(
            f"https://news.google.com/rss/articles/{aid}", headers=HEADERS, timeout=timeout
        )
        html = page.text
        sg = re.search(r'data-n-a-sg="([^"]+)"', html)
        ts = re.search(r'data-n-a-ts="([^"]+)"', html)
        if not (sg and ts):
            return None
        inner = [
            "garturlreq",
            [["X", "X", ["X", "X"], None, None, 1, 1, "KR:ko", None, 1,
              None, None, None, None, None, 0, 1],
             "X", "X", 1, [1, 1, 1], 1, 1, None, 0, 0, None, 0],
            aid,
            int(ts.group(1)),
            sg.group(1),
        ]
        freq = [[["Fbv4je", json.dumps(inner, separators=(",", ":"))]]]
        rr = requests.post(
            "https://news.google.com/_/DotsSplashUi/data/batchexecute",
            headers={**HEADERS, "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"},
            data={"f.req": json.dumps(freq, separators=(",", ":"))},
            timeout=timeout,
        )
        m = re.search(r'https?://(?!news\.google)[^\\"\s]{12,300}', rr.text)
        if m:
            out = m.group(0)
            if out.startswith("http") and "google" not in out.split("/")[2]:
                return out
    except Exception:
        return None
    return None


def _resolve_many(items):
    if not items:
        return
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(_resolve_url, it["u"]): it for it in items if it.get("u")}
        done, _ = wait(list(futs.keys()), timeout=3.0)
        for fut in done:
            it = futs[fut]
            try:
                real = fut.result()
            except Exception:
                real = None
            if real:
                it["gu"] = it["u"]
                it["u"] = real


def build_news():
    """6개국 뉴스. 5분 캐시. 일부 피드가 실패하면 그 지역은 직전 캐시로 채운다."""
    cached = read_json(NEWS_CACHE_PATH) or {}
    cached_regions = (cached.get("data") or {}).get("regions") or {}
    cached_map = {r["code"]: r for r in cached_regions if isinstance(r, dict)}
    if time.time() - cached.get("_ts", 0) < NEWS_TTL and cached_map:
        return cached["data"]

    with _news_lock:
        cached = read_json(NEWS_CACHE_PATH) or {}
        cached_regions = (cached.get("data") or {}).get("regions") or {}
        cached_map = {r["code"]: r for r in cached_regions if isinstance(r, dict)}
        if time.time() - cached.get("_ts", 0) < NEWS_TTL and cached_map:
            return cached["data"]

        jobs = {}
        with ThreadPoolExecutor(max_workers=12) as ex:
            for reg in REGIONS:
                for q in reg["queries"]:
                    jobs[ex.submit(_fetch_feed, q)] = reg["code"]
                if reg.get("biz_topic"):
                    jobs[ex.submit(_fetch_kr_biz)] = reg["code"]

            done, _ = wait(list(jobs.keys()), timeout=5.0)
            raw = {}
            for fut in done:
                code = jobs[fut]
                try:
                    raw.setdefault(code, []).extend(fut.result() or [])
                except Exception as exc:
                    app.logger.warning("news feed failed (%s): %s", code, exc)

        used = set()
        regions_out = []
        failed = []
        for reg in REGIONS:
            recs = raw.get(reg["code"]) or []
            picked = _pick(recs, reg, used, 3) if recs else []
            if picked:
                regions_out.append(
                    {
                        "code": reg["code"],
                        "label": reg["label"],
                        "flag": reg["flag"],
                        "items": picked,
                        "stale": False,
                    }
                )
                continue
            prev = cached_map.get(reg["code"])
            failed.append(reg["label"])
            if prev and prev.get("items"):
                prev = dict(prev)
                prev["stale"] = True
                regions_out.append(prev)
            else:
                regions_out.append(
                    {
                        "code": reg["code"],
                        "label": reg["label"],
                        "flag": reg["flag"],
                        "items": [],
                        "stale": True,
                    }
                )

        data = {"regions": regions_out, "failed": failed, "src": "Google News"}
        if any(r.get("items") for r in regions_out):
            picked = [it for r in regions_out for it in (r.get("items") or [])]
            _resolve_many(picked)
            write_json(NEWS_CACHE_PATH, data)
        return data


def read_insight():
    """정기 점검에서 남긴 ai_insight.json 이 있으면 함께 보여준다."""
    for path in (INSIGHT_PATH, os.path.join(DATA_DIR, "ai_insight.json")):
        try:
            with open(path, encoding="utf-8") as fh:
                d = json.load(fh)
        except Exception:
            continue
        if isinstance(d, str):
            return {"text": d.strip(), "items": [], "at": None, "title": None}
        if not isinstance(d, dict):
            continue
        text = d.get("text") or d.get("comment") or d.get("summary") or d.get("note") or ""
        items = d.get("items") or d.get("bullets") or []
        if isinstance(items, str):
            items = [items]
        items = [str(x).strip() for x in items if str(x).strip()][:6]
        if not text and not items:
            continue
        return {
            "text": str(text).strip(),
            "items": items,
            "at": d.get("at") or d.get("updated_at") or d.get("date"),
            "title": d.get("title") or "정기 점검 코멘트",
        }
    return None


# ---------------------------------------------------------------- assembly


def gainers_payload(rows, kind):
    if kind == "up":
        picked = [r for r in rows if r["r"] >= 5.0][:12]
        if not picked:  # 장 초반 등 5% 이상이 없으면 상위 8개로 대체
            picked = rows[:8]
    else:
        picked = rows[:8]
    return [
        {k: v for k, v in r.items() if k != "tv_raw"}
        for r in picked
    ]


def fetch_all():
    items = []
    errs = []
    ranks = {}

    def safe(label, fn):
        try:
            return label, fn()
        except Exception as exc:  # 소스 하나가 죽어도 나머지는 살린다
            errs.append(label)
            app.logger.warning("source failed: %s (%s)", label, exc)
            return label, None

    news_box = {}

    def news_job():
        news_box["data"] = build_news()
        return news_box["data"]

    jobs = []
    with ThreadPoolExecutor(max_workers=18) as ex:
        futs = [ex.submit(safe, "국내 지수", src_kr_index)]
        futs.append(ex.submit(safe, "뉴스", news_job))
        for sym, name, sub, w, ysym in WORLD_INDEX:
            futs.append(
                ex.submit(safe, name, lambda s=sym, n=name, sb=sub, ww=w, y=ysym: build_world_item(s, n, sb, ww, y))
            )
        for sym, name, sub, w, ysym in (
            ("SOXX.O", "반도체", "SOXX", 2, "SOXX"),
            ("CIBR.O", "사이버보안", "CIBR", 1, "CIBR"),
            ("XLE", "에너지", "XLE", 1, "XLE"),
        ):
            futs.append(
                ex.submit(safe, name + " ETF", lambda s=sym, n=name, sb=sub, ww=w, y=ysym: src_etf(s, n, sb, ww, y))
            )
        futs.append(ex.submit(safe, "환율 USD/KRW", lambda: currency_item(
            "USDKRW", "원/달러", "USD/KRW",
            fetch_json(f"{NAVER}/marketindex/exchange/FX_USDKRW", timeout=3.0), 3)))
        futs.append(ex.submit(safe, "환율 JPY/KRW", lambda: currency_item(
            "JPYKRW", "엔/원", "JPY/KRW(100엔)",
            fetch_json(f"{NAVER}/marketindex/exchange/FX_JPYKRW", timeout=3.0), 1)))
        futs.append(ex.submit(safe, "달러인덱스", lambda: currency_item(
            "DXY", "달러인덱스", "DXY",
            fetch_json(f"{NAVER}/marketindex/exchange/.DXY", timeout=3.0), 2)))
        futs.append(ex.submit(safe, "원자재", src_commodities))
        futs.append(ex.submit(safe, "코인", src_crypto))
        for kind, market in (("up", "KOSPI"), ("up", "KOSDAQ"),
                             ("down", "KOSPI"), ("down", "KOSDAQ")):
            futs.append(ex.submit(safe, f"{market} {'상승' if kind == 'up' else '하락'}",
                                  lambda k=kind, m=market: src_rank(k, m)))

        for fut in futs:
            label, value = fut.result(timeout=9)
            if value is None:
                continue
            if label == "뉴스":
                continue
            if isinstance(value, list) and label in ("국내 지수", "원자재", "코인"):
                items.extend(value)
            elif isinstance(value, list):
                ranks[label] = value
            elif isinstance(value, dict):
                items.append(value)

    # 국내 종목 분석용 원본 (상승·하락 모두 합쳐 ±10% 종목을 다시 추린다)
    all_ranks = {}
    for label, rows in ranks.items():
        market = label.split()[0]
        all_ranks.setdefault(market, [])
        all_ranks[market].extend(rows)

    order = {"kr": 0, "us": 1, "asia": 2, "fx": 3, "cmdty": 4, "crypto": 5, "etf": 6}
    items.sort(key=lambda x: (order.get(x.get("g"), 9), -x.get("w", 1), x.get("k", "")))

    spikes = analyze(items, all_ranks)
    news = news_box.get("data") or {"regions": [], "failed": ["뉴스"], "src": "Google News"}
    if not news.get("regions"):
        errs.append("뉴스")

    data = {
        "items": items,
        "gainers": {
            "KOSPI": gainers_payload(ranks.get("KOSPI 상승") or [], "up"),
            "KOSDAQ": gainers_payload(ranks.get("KOSDAQ 상승") or [], "up"),
        },
        "losers": {
            "KOSPI": gainers_payload(ranks.get("KOSPI 하락") or [], "down"),
            "KOSDAQ": gainers_payload(ranks.get("KOSDAQ 하락") or [], "down"),
        },
        "spikes": spikes,
        "news": news,
        "insight": read_insight(),
        "errs": errs,
    }
    return data


def read_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return None


def write_json(path, payload, ts=None):
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        tmp = path + ".tmp"
        body = {"_ts": ts if ts is not None else time.time(), "data": payload}
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(body, fh, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception as exc:
        app.logger.warning("cache write failed (%s): %s", path, exc)


def read_cache():
    c = read_json(CACHE_PATH)
    return c


def write_cache(payload, ts):
    write_json(CACHE_PATH, payload, ts)


def build(force=False):
    cached = read_cache()
    if not force and cached and time.time() - cached.get("_ts", 0) < CACHE_TTL:
        return cached.get("data") or {}

    with _lock:
        cached = read_cache()
        if not force and cached and time.time() - cached.get("_ts", 0) < CACHE_TTL:
            return cached.get("data") or {}
        try:
            data = fetch_all()
        except Exception as exc:
            app.logger.exception("fetch_all failed: %s", exc)
            if cached:
                stale = dict(cached.get("data") or {})
                stale["stale"] = True
                return stale
            return {"items": [], "gainers": {"KOSPI": [], "KOSDAQ": []},
                    "losers": {"KOSPI": [], "KOSDAQ": []}, "errs": ["전체 수집 실패"]}

        if not data.get("items") and cached:
            stale = dict(cached.get("data") or {})
            stale["stale"] = True
            return stale

        write_cache(data, time.time())
        return data


@app.get("/")
def index():
    """로컬 미리보기용. 앱에서는 페이지 자체를 연다."""
    from flask import send_from_directory

    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "index.html")


@app.get("/api/load")
def load():
    """페이지를 열 때 앱이 먼저 부르는 경로. 최근 스냅샷(40초)을 그대로 준다."""
    return jsonify(build(force=False))


@app.get("/api/refresh")
def refresh():
    """새로고침 버튼 / 화면 복귀 시. 시세는 무조건 새로, 뉴스는 5분 캐시."""
    return jsonify(build(force=True))


if __name__ == "__main__":
    app.run(port=5055, debug=False)
