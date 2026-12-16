(() => {
const passages=[
 {unit:'Unit 3 · The Power of Nature',title:'The Titanic: Lost and Found',desc:'지문 속 동사와 문장 형식을 따라가며 Titanic 이야기를 읽어요.',sentences:[
  ['It is April 14, 1912.','It / is / April 14, 1912','2형식 · be동사 + 보어','is 뒤에 날짜가 보어로 와서 주어 It의 상태를 설명해요.','보어로 쓰인 부분은?',['It','is','April 14, 1912'],2],
  ['The Titanic is in icy waters off the coast of Canada.','The Titanic / is / in icy waters','2형식 · be동사 + 장소 보어','is 뒤의 in icy waters는 주어가 어디에 있는지 설명하는 장소 보어예요.','전치사구는?',['The Titanic','is','in icy waters'],2],
  ['It is almost midnight.','It / is / almost midnight','2형식 · be동사 + 시간 보어','It is ~는 시간이나 날씨를 말할 때 쓰는 표현이에요.','시간을 나타내는 말은?',['It','is','almost midnight'],2],
  ['Some of them are still up playing cards.','Some of them / are / playing cards','2형식 + 현재분사','are 뒤에서 playing cards가 주어의 동작 상태를 설명해요.','동작을 나타내는 말은?',['Some','are','playing'],2],
  ['Most are asleep in their rooms.','Most / are / asleep / in their rooms','2형식 · 주어 + be동사 + 보어','asleep은 Most의 상태를 설명하는 형용사 보어이고 in their rooms는 장소를 나타내요.','보어는?',['Most','are','asleep'],2],
  ['The lookout must watch for danger.','The lookout / must watch / for danger','3형식 · 조동사 + 동사원형','must 뒤에는 watch처럼 동사원형이 와요. watch for는 ~을 주의해서 지켜보다라는 뜻이에요.','must 뒤의 동사 형태는?',['watch','watches','to watch'],0],
  ['He is high above the ship in the crow’s-nest.','He / is / high / above the ship','2형식 · be동사 + 형용사 보어','high는 He의 위치 상태를 설명하는 형용사 보어이고 above는 전치사예요.','전치사는?',['He','is','above'],2],
  ['Suddenly the lookout sees a dark shape.','The lookout / sees / a dark shape','3형식 · 주어 + 동사 + 목적어','sees의 대상이 a dark shape이므로 3형식 문장이에요.','목적어는?',['Suddenly','the lookout','a dark shape'],2],
  ['It is a mountain of ice!','It / is / a mountain of ice','2형식 · 감탄문','It is ~로 대상을 설명하고, 느낌표를 사용해 강한 감정을 나타내요.','문장의 종류는?',['명령문','감탄문','의문문'],1],
  ['He tries to turn the ship away.','He / tries / to turn the ship away','3형식 · to부정사 목적어','tries의 목적어로 to turn이 왔어요. to부정사가 동사의 목적어 역할을 하는 명사적 용법이에요.','to turn의 용법은?',['명사적','형용사적','부사적'],0],
  ['But it is too late.','But / it / is / too late','2형식 · 접속사 + 보어','But은 앞 내용과 반대되는 내용을 연결하고, too late는 It의 상태를 설명해요.','접속사는?',['But','it','late'],0],
  ['Water is pouring in.','Water / is pouring / in','1형식 · 현재진행형','pouring은 is와 함께 현재진행형을 만들고, in은 안으로라는 부사 역할을 해요.','현재진행형은?',['Water','is pouring','in'],1],
  ['Nothing can be done now.','Nothing / can be done / now','조동사 can + 수동태','can 뒤에 be done이 와서 ~될 수 있다는 뜻을 나타내요. 조동사 뒤에는 동사원형 be가 와요.','can 뒤의 형태는?',['be done','is done','to be done'],0],
  ['The Titanic is going to sink!','The Titanic / is going to sink','be going to + 동사원형','is going to sink는 곧 가라앉을 것이라는 가까운 미래를 나타내요.','동사원형은?',['is','going','sink'],2]
 ]},
 {unit:'Unit 4 · Unexpected Gifts',title:'These Shoes of Mine',desc:'Manuel의 대화와 행동을 통해 형용사·부사·조동사·의문사를 살펴봐요.',sentences:[
  ['Look at them!','(You) / look / at them','명령문 · 동사원형','주어 You가 생략된 명령문이에요. at them은 look의 대상을 나타내요.','문장의 종류는?',['명령문','감탄문','제안문'],0],
  ["They're too big!","They / are / too big","2형식 · 형용사 보어","big은 They의 상태를 설명하는 형용사 보어예요. too는 정도를 나타내는 부사예요.",'형용사 보어는?',['They','are','big'],2],
  ["Everyone will hear me.","Everyone / will hear / me","3형식 · 조동사 will","will 뒤에는 hear 동사원형이 오고 me는 hear의 목적어예요.",'will 뒤의 동사 형태는?',['hear','hears','to hear'],0],
  ["They'll laugh and say, 'Here comes Manuel in his big ugly shoes.'","They / will laugh and say","접속사 and · 조동사 will","and가 laugh와 say를 연결해요. will은 두 동작 모두에 걸쳐 미래를 나타내요.",'동작을 연결하는 접속사는?',['Here','and','in'],1],
  ['Rain will get in.','Rain / will get / in','1형식 · 조동사 will','get in은 안으로 들어오다라는 뜻의 동사구이고 목적어가 필요하지 않아요.','조동사 뒤에 오는 동사원형은?',['Rain','will','get'],2],
  ['These shoes are new for you.','These shoes / are / new / for you','2형식 · 형용사 보어 + 전치사','new는 These shoes의 상태를 설명하고 for you는 누구를 위한 것인지 나타내요.','전치사는?',['These','new','for'],2],
  ['I should have bought a bicycle.','I / should have bought / a bicycle','조동사 should + 완료형','should have bought는 과거에 자전거를 샀어야 했다는 아쉬움을 나타내요.','should 뒤의 완료형은?',['have bought','has bought','to have bought'],0],
  ["Then I could ride by real fast.","I / could ride / fast","조동사 could + 동사원형","could 뒤에 ride 동사원형이 오고, fast는 ride를 꾸미는 부사예요.",'could 뒤의 형태는?',['ride','rides','riding'],0],
  ["Don't worry.","(You) / do not worry","부정 명령문","명령문 앞에 Don't를 붙여 ~하지 마라는 뜻을 만들어요.",'부정 명령문은?',["Don't worry.",'You not worry.','Not worry you.'],0],
  ['What are you wearing?','What / are you wearing','의문사 what · 현재진행형','what은 사물이나 내용을 묻고, are wearing은 현재진행형이에요.','what이 묻는 것은?',['사람','사물·내용','장소'],1],
  ["They're penny loafers.","They / are / penny loafers","2형식 · 보어","penny loafers는 They가 무엇인지 설명하는 주격보어예요.",'보어는?',['They','are','penny loafers'],2],
  ["Give 'em up!","(You) / give / 'em up","명령문 · 구동사","Give up은 포기하다라는 뜻이고, 명령문이라 주어 You가 생략됐어요.",'생략된 주어는?',['I','You','They'],1],
  ['I could use a soda.','I / could use / a soda','3형식 · 조동사 could','could 뒤에 use 동사원형, a soda는 use의 목적어예요.','목적어는?',['I','could use','a soda'],2],
  ['Yeah, a root beer would make me feel real happy.','a root beer / would make / me / feel happy','5형식 · make + 목적어 + 보어','make me feel happy에서 me는 목적어, feel happy는 목적격보어 역할을 해요.','5형식의 목적어는?',['a root beer','me','happy'],1],
  ['Months pass.','Months / pass','1형식','pass는 목적어 없이 주어 Months의 동작만 나타내는 자동사예요.','문장의 형식은?',['1형식','3형식','5형식'],0],
  ['I can feel my shoulders rise like mountains.','I / can feel / my shoulders rise','5형식 · 지각동사','feel의 목적어 my shoulders 뒤에 rise가 와서 목적어의 동작을 설명해요.','can 뒤의 동사원형은?',['feel','feels','feeling'],0],
  ["I can't wear these shoes.","I / cannot wear / these shoes","3형식 · 조동사 can 부정","cannot 뒤에 wear 동사원형, these shoes는 목적어예요.",'목적어는?',['I','cannot wear','these shoes'],2],
  ['Maybe if I walk backward, my toes won’t feel so jammed.','if I walk backward / my toes will not feel jammed','조건을 나타내는 if · 2형식','if는 조건을 나타내고, feel 뒤의 jammed는 toes의 상태를 설명하는 보어예요.','조건 접속사는?',['Maybe','if','so'],1],
  ['Wow, the world looks different.','the world / looks / different','2형식 · 감각동사 look','looks 뒤에 different가 와서 the world의 상태를 설명해요.','보어는?',['the world','looks','different'],2],
  ["I'm inventing a dance.","I / am inventing / a dance","3형식 · 현재진행형","am inventing은 지금 하고 있는 동작이고 a dance는 목적어예요.",'목적어는?',['I','am inventing','a dance'],2],
  ['Why are you walking backward?','Why / are you walking','의문사 why · 현재진행형','why는 이유를 묻는 의문사이고 are walking은 현재진행형이에요.','why가 묻는 것은?',['이유','장소','사람'],0],
  ['I am lucky.','I / am / lucky','2형식 · 형용사 보어','lucky는 I의 상태를 설명하는 형용사 보어예요.','문장의 형식은?',['1형식','2형식','4형식'],1],
  ['How will you get there?','How / will you get','의문사 how · 조동사 will','how는 방법이나 상태를 묻고 will 뒤에는 get 동사원형이 와요.','how가 묻는 것은?',['방법','이유','시간'],0],
  ['These shoes will take me a long way.','These shoes / will take / me / a long way','4형식 · 간접목적어 + 직접목적어','take me a long way에서 me는 간접목적어, a long way는 직접목적어예요.','간접목적어는?',['These shoes','me','a long way'],1]
 ]},
 {unit:'Unit 5 · Family Snapshots',title:'Three Hundred Pesos',desc:'가족 대화 속에서 의문사, 조동사, to부정사와 문장 형식을 확인해요.',sentences:[
  ['Just to keep one peso Anastacio would let his own brother starve!','Anastacio / would let / his own brother starve','5형식 · let + 목적어 + 동사원형','would let 뒤에 목적어 his own brother와 동사원형 starve가 이어져요.','5형식의 목적격보어는?',['Just','his own brother','starve'],2],
  ['How do you know this, brother?','How / do you know / this','의문사 how · 3형식','how는 방법이나 근거를 묻고 this는 know의 목적어예요.','의문사 how가 묻는 것은?',['방법','장소','시간'],0],
  ['When we were children it was not so.','When we were children / it was not so','접속사 when · 2형식','when은 시간의 부사절을 이끌고, it was not so는 2형식 구조예요.','시간 접속사는?',['When','we','so'],0],
  ['But what is this about your brother?','But / what is this about your brother','의문사 what · 전치사 about','But은 반대 내용을 연결하고 what은 내용을 물어요. about은 ~에 관하여라는 전치사예요.','전치사는?',['But','what','about'],2],
  ['I went to Anastacio only yesterday because my little Pedro is sick.','I / went / to Anastacio / because Pedro is sick','접속사 because · 1형식','because는 이유를 나타내는 절을 연결해요. to Anastacio는 이동 방향을 나타내는 전치사구예요.','이유 접속사는?',['only','because','little'],1],
  ['For three days now he will not even taste the milk from the goats.','he / will not taste / the milk','조동사 will not · 3형식','will not은 앞으로도 ~하지 않을 것이라는 뜻이고 taste의 목적어는 the milk예요.','will not 뒤의 형태는?',['taste','tastes','to taste'],0],
  ['I asked our brother Anastacio for a peso to buy medicine to make my Pedro well again.','I / asked / our brother / for a peso','4형식에 가까운 ask A for B · to부정사 목적','to buy medicine은 peso의 용도, to make my Pedro well은 목적을 나타내요.','목적을 나타내는 to부정사는?',['to buy','our brother','for a peso'],0],
  ['He will not give it to you?','He / will not give / it / to you','3형식 · give + 목적어 + 전치사구','it은 give의 목적어이고 to you는 누구에게 주는지 나타내는 전치사구예요.','give의 목적어는?',['He','it','to you'],1],
  ['I have no niños to worry me.','I / have / no niños / to worry me','3형식 · 명사적 수식 to부정사','to worry me가 niños를 꾸며서 나를 걱정시키는 아이들이라는 뜻을 만들어요.','명사를 꾸미는 to부정사는?',['I','no niños','to worry me'],2],
  ['I will give you a peso to get medicine for Pedro.','I / will give / you / a peso','4형식 · give + 간접목적어 + 직접목적어','you는 간접목적어, a peso는 직접목적어이고 to get medicine은 목적을 나타내요.','간접목적어는?',['I','you','a peso'],1],
  ['Soon he would have those three hundred pesos!','he / would have / those three hundred pesos','조동사 would · 3형식','would 뒤에는 have 동사원형이 오고 those three hundred pesos가 목적어예요.','would 뒤의 동사 형태는?',['have','has','having'],0]
 ]}
];
let active=0;
const tabs=document.querySelector('#passage-tabs'),content=document.querySelector('#passage-content');
function renderTabs(){tabs.innerHTML=passages.map((p,i)=>`<button class="passage-tab ${i===active?'active':''}" data-passage="${i}"><small>${p.unit}</small><b>${p.title}</b></button>`).join('');document.querySelectorAll('.passage-tab').forEach(b=>b.addEventListener('click',()=>{active=Number(b.dataset.passage);renderTabs();renderPassage();}));}
function renderPassage(){const p=passages[active];content.innerHTML=`<article class="passage-card"><div class="passage-header"><div><h2>${p.title}</h2><p>${p.desc}</p></div><span class="score-pill">${p.sentences.length}문장 분석</span></div><div class="sentence-list">${p.sentences.map((s,i)=>`<article class="sentence-card" data-sentence="${i}"><div class="sentence-head"><span class="sentence-number">${String(i+1).padStart(2,'0')}</span><p class="sentence-text">${s[0]}</p><button class="sentence-toggle">분석 보기 +</button></div><div class="sentence-detail"><div class="analysis-grid"><div class="analysis-item"><span>문장 구조</span><b>${s[1]}</b></div><div class="analysis-item"><span>문법 포인트</span><b>${s[2]}</b></div></div><p class="analysis-note">${s[3]}</p><div class="mini-quiz"><p class="mini-quiz-question">퀴즈 · ${s[4]}</p><div class="mini-choices">${s[5].map((choice,j)=>`<button class="mini-choice" data-answer="${j}" data-correct="${s[6]}">${choice}</button>`).join('')}</div></div></div></article>`).join('')}</div></article>`;document.querySelectorAll('.sentence-toggle').forEach(b=>b.addEventListener('click',()=>{const card=b.closest('.sentence-card');card.classList.toggle('open');b.textContent=card.classList.contains('open')?'분석 닫기 -':'분석 보기 +';}));document.querySelectorAll('.mini-choice').forEach(b=>b.addEventListener('click',()=>{const correct=Number(b.dataset.correct);b.parentElement.querySelectorAll('.mini-choice').forEach(x=>x.classList.remove('correct','incorrect'));b.classList.add(Number(b.dataset.answer)===correct?'correct':'incorrect');}));}
renderTabs();renderPassage();

})();
