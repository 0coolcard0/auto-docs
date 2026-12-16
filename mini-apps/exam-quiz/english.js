(() => {
const q=(category,question,choices,answer,title,body,tip)=>({category,question,choices,answer,title,body,tip});
const concept=[];
const add=(...args)=>concept.push(q(...args));
const distract=(correct,other)=>[correct,...other];

// 1. 조동사: can, may, must, should (20)
const modals=[
  ['can','~할 수 있다','I can swim.','I cannot swim.','Can you swim?','능력이나 가능'],
  ['may','~해도 된다 / ~일지도 모른다','May I come in?','You may not come in.','May I use your pen?','허가나 가능성'],
  ['must','반드시 ~해야 한다','You must wear a seat belt.','You must not run.','Must I finish it today?','강한 의무'],
  ['should','~하는 것이 좋다','You should get some rest.','You should not stay up late.','Should I call her?','충고나 당위']
];
modals.forEach(([m,meaning,positive,negative,question,use])=>{
  add('조동사',`조동사 ${m}의 대표적인 의미로 알맞은 것은?`,distract(meaning,['과거의 습관','완료된 사실','비교의 정도']),0,`${m}의 기본 의미`,`조동사 ${m}은 문장에서 ${use}의 의미를 나타냅니다.`,`조동사 뒤에는 동사원형을 사용해요.`);
  add('조동사',`다음 중 ${m}을 바르게 사용한 문장은?`,distract(positive,['I '+m+'s swim.','I '+m+' to swim.','I '+m+' swimming.']),0,`${m} 뒤에는 동사원형`,`조동사 뒤에는 주어와 관계없이 동사원형이 옵니다.`,`can swims, may to go처럼 만들지 않아요.`);
  add('조동사',`${m}의 부정문으로 바른 것은?`,distract(negative,['You do not '+m+' run.','You '+m+' not to run.','You '+m+'s not run.']),0,`${m}의 부정`,`조동사 뒤에 not을 붙여 부정문을 만듭니다.`,`must not은 ‘~해서는 안 된다’라는 금지의 뜻이에요.`);
  add('조동사',`${m}을 사용한 의문문으로 바른 것은?`,distract(question,['Do '+m+' I use your pen?',''+m+' I to use your pen?',''+m+' I using your pen?']),0,`${m} 의문문`,`조동사를 문장 맨 앞에 두고 주어 뒤에 동사원형을 씁니다.`,`Can you...? / May I...? 형태를 기억하세요.`);
  add('조동사',`“${use}”의 의미를 나타내기에 가장 알맞은 조동사는?`,distract(m,modals.filter(item=>item[0]!==m).map(item=>item[0])),0,`상황에 맞는 조동사`,`문맥에서 능력·허가·의무·충고를 구분해 조동사를 선택합니다.`,`must와 should의 강도를 비교해 보세요.`);
});

// 2. 형용사·부사 (10)
[['형용사','The soup smells delicious.','delicious','deliciously','감각동사 뒤에서 주어의 상태를 설명'],['부사','She sings beautifully.','beautifully','beautiful','동작을 어떻게 하는지 설명']].forEach(([kind,sentence,correct,wrong,rule])=>{
  add(`형용사·부사 · ${kind}`,`다음 문장의 빈칸에 알맞은 말은? The soup smells ___.`,kind==='형용사'?['delicious','deliciously','deliciousness','more deliciously']:['beautifully','beautiful','beauty','beautify'],0,`${kind}의 역할`,`정답은 ${correct}입니다. ${rule}하는 말이므로 이 문장에서는 ${correct}가 알맞습니다.`,`be, look, feel, smell, taste 뒤에는 주로 형용사가 와요.`);
  add(`형용사·부사 · ${kind}`,`다음 중 ${kind}의 쓰임이 바른 문장은?`,distract(sentence,['The soup smells deliciously.','She sings beautiful.','She beautiful sings.']),0,`${kind} 문장 적용`,`형용사는 명사나 주어의 상태를, 부사는 동작을 꾸밉니다.`,`무엇을 꾸미는지 먼저 확인하세요.`);
  add(`형용사·부사 · ${kind}`,`${kind}를 고르는 기준으로 가장 알맞은 것은?`,kind==='형용사'?['명사나 주어의 상태를 설명하는가','동작의 방법을 설명하는가','두 대상을 비교하는가','문장을 연결하는가']:['동작이나 형용사를 꾸미는가','명사의 수를 나타내는가','주어를 대신하는가','전치사 역할을 하는가'],0,`${kind} 판별`,`문장에서 꾸밈을 받는 말을 찾으면 형용사와 부사를 구분할 수 있습니다.`,`형용사=상태, 부사=동작·정도라고 기억해요.`);
  add(`형용사·부사 · ${kind}`,`빈칸에 알맞은 형태는? He is a ___ runner.`,kind==='형용사'?['fast','fastly','fastness','fasterly']:['quickly','quick','quickness','quicker'],0,`명사 앞의 꾸밈말`,`명사 runner 앞에서 상태나 특징을 설명하므로 형용사가 필요합니다.`,`명사 앞에는 보통 형용사를 사용해요.`);
  add(`형용사·부사 · ${kind}`,`다음 중 부사가 동작을 꾸미는 문장은?`,['Tom speaks clearly.','Tom is clear.','Tom has a clear voice.','Tom looks clear.'],0,'부사는 동작을 꾸며요','speaks라는 동작을 어떻게 하는지 clearly가 설명합니다.','-ly 형태가 많지만 fast, hard처럼 예외도 있어요.');
});

// 3. 비교급·최상급 (10)
const comparisons=[['tall','taller','the tallest','짧은 형용사는 -er/-est'],['beautiful','more beautiful','the most beautiful','긴 형용사는 more/most'],['good','better','the best','불규칙 변화'],['bad','worse','the worst','불규칙 변화']];
comparisons.forEach(([base,comp,sup,rule])=>{
  add('비교급·최상급',`${base}의 비교급은?`,distract(comp,['more '+base,base+'er',base+'est']),0,`${base} 비교급`,`두 대상을 비교할 때 ${comp}을 사용합니다.`,rule);
  add('비교급·최상급',`${base}의 최상급은?`,distract(sup,['the '+base+'er','most '+base,base+'est']),0,`${base} 최상급`,`셋 이상 중 가장 높은 정도를 나타낼 때 ${sup}을 사용합니다.`,rule);
  add('비교급·최상급',`다음 중 비교급 문장으로 바른 것은?`,distract(`Tom is ${comp} than Ben.`,[`Tom is ${sup} than Ben.`,`Tom is more ${comp} than Ben.`,`Tom is ${base} than Ben.`]),0,'than과 비교급','두 대상을 비교할 때 비교급 뒤에 than을 씁니다.','A is 비교급 than B 형태예요.');
});
// 비교급·최상급 균형 문제를 10개로 조정
while(concept.filter(item=>item.category==='비교급·최상급').length>10) concept.splice(concept.findIndex(item=>item.category==='비교급·최상급'),1);

// 4. 문장의 5형식 (20)
const forms=[
 ['1형식','S+V','Birds fly.','주어+동사','완전한 자동사'],
 ['2형식','S+V+C','She is kind.','주어+동사+보어','주어를 설명하는 보어'],
 ['3형식','S+V+O','I like music.','주어+동사+목적어','동작의 대상인 목적어'],
 ['4형식','S+V+IO+DO','He gave me a gift.','주어+동사+간접목적어+직접목적어','누구에게 무엇을'],
 ['5형식','S+V+O+C','They made me happy.','주어+동사+목적어+목적격보어','목적어를 설명하는 보어']
];
forms.forEach(([name,pattern,example,parts,rule])=>{
  add(`문장의 형식 · ${name}`,`${name}의 기본 구조는?`,distract(pattern,forms.filter(item=>item[0]!==name).slice(0,3).map(item=>item[1])),0,`${name} 구조`,`정답은 ${pattern}입니다. ${rule}가 핵심입니다.`,`문장의 뼈대는 동사 뒤에 무엇이 오는지 확인해요.`);
  add(`문장의 형식 · ${name}`,`다음 중 ${name}의 예문은?`,distract(example,forms.filter(item=>item[0]!==name).map(item=>item[2]).slice(0,3)),0,`${name} 예문`,`이 문장은 ${parts}로 이루어져 ${name}에 해당합니다.`,rule);
  add(`문장의 형식 · ${name}`,`${name}에서 핵심적으로 확인할 것은?`,distract(parts,forms.filter(item=>item[0]!==name).map(item=>item[3]).slice(0,3)),0,`${name} 성분`,`문장의 성분을 순서대로 찾으면 형식을 판단할 수 있습니다.`,rule);
  add(`문장의 형식 · ${name}`,`다음 문장을 ${name}으로 분류한 것은?`,distract(`${example} → ${name}`,forms.filter(item=>item[0]!==name).map(item=>`${item[2]} → ${item[0]}`)),0,`${name} 판별`,`동사 뒤에 보어·목적어가 필요한지 살펴보세요.`,rule);
});

// 5. 의문사 (10)
const wh=[['who','사람','Who is that boy?'],['what','사물·내용','What do you want?'],['when','때','When did you arrive?'],['where','장소','Where do you live?'],['why','이유','Why are you sad?']];
wh.forEach(([word,meaning,example])=>{add('의문사',`의문사 ${word}가 묻는 것은?`,distract(meaning,['장소','시간','이유'].filter(x=>x!==meaning)),0,`${word}의 의미`,`의문사 ${word}는 ${meaning}을 물을 때 사용합니다.`,example);add('의문사',`${word}를 사용한 문장으로 바른 것은?`,distract(example,wh.filter(item=>item[0]!==word).map(item=>item[2]).slice(0,3)),0,`${word} 의문문`,`질문하려는 정보에 맞는 의문사를 문장 앞에 둡니다.`,meaning);});

// 6. 문장의 종류 (8)
const sentenceTypes=[['명령문','Open the window.','상대방에게 명령·요청','동사원형으로 시작'],["Let's 제안문","Let's take a break.",'함께 하자고 제안',"Let's + 동사원형"],['감탄문','What a beautiful day!','강한 감정','What/How로 시작'],['부가의문문',"You are tired, aren't you?",'앞 문장을 확인','앞 문장과 반대의 짧은 질문']];
sentenceTypes.forEach(([name,example,meaning,rule])=>{add(`문장의 종류 · ${name}`,`${name}의 기능은?`,distract(meaning,sentenceTypes.filter(item=>item[0]!==name).map(item=>item[2]).slice(0,3)),0,`${name}의 기능`,`이 문장 유형은 ${meaning}을 나타냅니다.`,rule);add(`문장의 종류 · ${name}`,`${name}의 예문은?`,distract(example,sentenceTypes.filter(item=>item[0]!==name).map(item=>item[1]).slice(0,3)),0,`${name} 형태`,`문장의 목적과 형태를 함께 기억하세요.`,rule);});

// 7. to부정사와 동명사 (14)
const gerund=[['명사적 용법','To read books is fun.','주어 역할'],['형용사적 용법','I need a pen to write with.','명사 수식'],['부사적 용법','I went to the library to study.','목적 설명'],['동명사','Swimming is good exercise.','동사+ing가 명사 역할'],['동명사 목적어','She enjoys reading.','enjoy 뒤 동명사'],['to부정사 목적어','I want to travel.','want 뒤 to부정사'],['목적격보어','My dream is to be a singer.','보어 역할']];
gerund.forEach(([name,example,meaning])=>{add(`to부정사·동명사 · ${name}`,`${name}의 쓰임으로 알맞은 것은?`,distract(meaning,['시간 표현','비교 대상','문장 연결']),0,`${name}`,`${example}에서 해당 표현은 ${meaning}을 합니다.`,`문장에서 to부정사나 -ing가 어떤 역할을 하는지 확인하세요.`);});

// 8. 접속사와 전치사 (8)
const connect=[['and','그리고','I like tea and coffee.'],['but','그러나','He is young but wise.'],['because','왜냐하면','I stayed home because it rained.'],['so','그래서','It rained, so I stayed home.'],['in','~안에 / ~에','The book is in the bag.'],['on','~위에 / 특정 날에','The book is on the desk.'],['at','시각·지점에','Meet me at seven.'],['for','~을 위해 / ~동안','This gift is for you.']];
connect.forEach(([word,meaning,example])=>{add(`접속사·전치사 · ${word}`,`${word}의 의미로 알맞은 것은?`,distract(meaning,['반대 방향','장소만','시간만']),0,`${word}의 의미`,`문장 속 ${word}는 ${meaning}의 뜻으로 쓰였습니다.`,example);});

// 범위 균형을 위한 추가 종합 문제 (7)
add('종합 문법','다음 중 조동사 뒤의 동사 형태가 바른 문장은?',['She can speak English.','She can speaks English.','She can to speak English.','She can speaking English.'],0,'조동사+동사원형','can 뒤에는 speak처럼 동사원형을 사용합니다.','조동사 뒤에는 to나 -s를 붙이지 않아요.');
add('종합 문법','다음 중 형용사와 부사의 쓰임이 모두 바른 것은?',['He runs quickly. / He is quick.','He runs quick. / He is quickly.','He runs quickness. / He is quick.','He runs quickly. / He is quickly.'],0,'형용사와 부사 구분','동작 runs는 quickly가, 주어 He의 상태는 quick이 설명합니다.','동작을 꾸미면 부사, 상태를 설명하면 형용사예요.');
add('종합 문법','다음 중 5형식 문장은?',['They made me happy.','They gave me a book.','They like music.','They smiled.'],0,'5형식 종합','made 뒤에 목적어 me와 목적격보어 happy가 함께 옵니다.','목적어와 목적어를 설명하는 말이 함께 있는지 확인해요.');
add('종합 문법','“그는 왜 늦었니?”에 알맞은 영어 문장은?',['Why was he late?','When was he late?','Where was he late?','Who was he late?'],0,'의문사 why','이유를 묻는 말은 why입니다.','why=이유, when=시간, where=장소를 구분하세요.');
add('종합 문법','다음 중 제안문으로 바른 것은?',["Let's watch a movie.",'Let watch a movie.','Lets to watch a movie.',"Let's watching a movie."],0,"Let's 제안문", "Let's 뒤에는 동사원형이 옵니다.","Let's + 동사원형 = 함께 ~하자");
add('종합 문법','다음 중 to부정사의 부사적 용법은?',['I went there to meet her.','To meet her is my goal.','I need a book to read.','Reading is fun.'],0,'to부정사 부사적 용법','to meet her가 went의 목적을 설명하므로 부사적 용법입니다.','목적을 나타내면 “~하기 위해”로 해석해요.');
add('종합 문법','빈칸에 알맞은 전치사는? The class starts ___ nine.',['at','in','on','for'],0,'시간 전치사 at','정확한 시각 앞에는 at을 사용합니다.','at nine, on Monday, in July처럼 구분해요.');
// 정답이 한 보기(A)에 몰리지 않도록 문제별로 보기 순서를 분산합니다.
function distributeAnswers(list){return list.map((item,i)=>{const shift=(i*7+3)%item.choices.length;const choices=item.choices.map((_,j)=>item.choices[(j+shift)%item.choices.length]);return {...item,choices,answer:(item.answer-shift+item.choices.length)%item.choices.length};});}
// 첫 번째 세트는 정확히 100문제로 구성합니다.
const conceptQuestions=distributeAnswers(concept.slice(0,100));
const contexts=['바다에서 돌아온 학생의 일기에서','교과서 이야기 속 인물이 친구에게 말한 상황에서','박물관 안내문에서','여행 중 길을 묻는 대화에서','학교 활동을 소개하는 글에서','친구가 잃어버린 물건을 찾는 장면에서','안전 수칙을 설명하는 글에서','주말 계획을 이야기하는 대화에서'];
const textbookQuestions=conceptQuestions.map((item,i)=>({...item,category:`교과서 응용 · ${item.category.split(' · ').pop()}`,question:`${contexts[i%contexts.length]} 다음 문법 문제를 풀어 보세요. ${item.question}`,title:`교과서 상황 적용 · ${item.title}`,body:`교과서 지문처럼 문맥 속에서 판단하는 문제입니다. ${item.body}`,tip:`문장 전체의 상황을 먼저 읽고, ${item.tip}`}));
const allBanks={concept:conceptQuestions,textbook:textbookQuestions};

let mode='concept',questions=[],index=0,score=0,selected=null,answered=false,answers={},results={};
const root=document.getElementById('english-panel'); const $=s=>root.querySelector(s);function show(id){root.querySelectorAll('.view').forEach(v=>v.classList.add('hidden'));$(id).classList.remove('hidden');window.scrollTo({top:0,behavior:'smooth'});}
function updateScore(){score=Object.keys(results).reduce((n,k)=>n+(answers[k]===questions[k].answer?1:0),0);$('#eng-score').textContent=score;$('#eng-score-explain').textContent=score;}
function startQuiz(nextMode){mode=nextMode;questions=allBanks[mode];index=0;score=0;selected=null;answered=false;answers={};results={};$('#eng-quiz-mode-name').textContent=mode==='concept'?'개념 퀴즈':'교과서 응용';$('#eng-question-total').textContent=questions.length;$('#eng-final-total').textContent=questions.length;renderQuestion();show('#eng-quiz-view');}
function renderNavigator(){const groups={};questions.forEach((item,i)=>{const g=item.category.split(' · ').pop();(groups[g]||(groups[g]=[])).push(i);});$('#eng-question-navigator').innerHTML=Object.entries(groups).map(([g,items])=>`<div class="nav-group"><button class="nav-group-title" type="button">${g}<span>${items.length}</span></button><div class="nav-numbers">${items.map(i=>`<button class="nav-number ${i===index?'current ':''}${results[i]===true?'correct ':''}${results[i]===false?'wrong ':''}" data-index="${i}">${String(i+1).padStart(2,'0')}</button>`).join('')}</div></div>`).join('');root.querySelectorAll('.nav-number').forEach(b=>b.addEventListener('click',()=>goTo(Number(b.dataset.index))));}
function renderQuestion(){const item=questions[index];selected=answers[index]??null;answered=results[index]!==undefined;updateScore();$('#eng-question-number').textContent=String(index+1).padStart(2,'0');$('#eng-progress-bar').style.width=`${index/questions.length*100}%`;$('#eng-category-label').textContent=item.category;$('#eng-question-text').textContent=item.question;$('#eng-submit-answer').disabled=selected===null;$('#eng-submit-answer').innerHTML=answered?'해설 다시 보기 <span>→</span>':'정답 확인하기 <span>→</span>';$('#eng-choices').innerHTML=item.choices.map((c,i)=>`<button class="choice ${selected===i?'selected':''}" data-choice="${i}" ${answered?'disabled':''}><span class="choice-letter">${String.fromCharCode(65+i)}</span>${c}</button>`).join('');root.querySelectorAll('.choice').forEach(b=>b.addEventListener('click',()=>{if(answered)return;selected=Number(b.dataset.choice);answers[index]=selected;root.querySelectorAll('.choice').forEach(x=>x.classList.remove('selected'));b.classList.add('selected');$('#eng-submit-answer').disabled=false;}));renderNavigator();}
function explain(){const item=questions[index],correct=answers[index]===item.answer;$('#eng-result-icon').textContent=correct?'✓':'!';$('#eng-result-icon').classList.toggle('wrong',!correct);$('#eng-result-label').textContent=correct?'정답이에요':'오답이에요';$('#eng-result-title').textContent=correct?'잘했어요!':'괜찮아요, 다시 알아봐요';$('#eng-result-subtitle').textContent=correct?'핵심 개념을 한 번 더 확인해요.':'정답과 해설을 확인하고 넘어가요.';$('#eng-explain-category').textContent=item.category;$('#eng-explain-title').textContent=item.title;$('#eng-explain-body').textContent=item.body;$('#eng-explain-tip').textContent=item.tip;$('#eng-explain-prev').disabled=index===0;$('#eng-next-question').innerHTML=index===questions.length-1?'결과 보기 <span>→</span>':'다음 문제 <span>→</span>';updateScore();show('#eng-explain-view');}
function submit(){if(selected===null)return;if(!answered)results[index]=selected===questions[index].answer;explain();}
function goTo(i){if(i<0||i>=questions.length)return;index=i;renderQuestion();show('#eng-quiz-view');}
function finish(){const wrong=Object.keys(results).filter(k=>results[k]===false).map(Number);$('#eng-final-score').textContent=score;$('#eng-wrong-count').textContent=wrong.length;$('#eng-result-message').textContent=wrong.length?`틀린 문제 ${wrong.length}개를 다시 복습해 보세요.`:'모든 문제를 맞혔어요. 완벽합니다!';$('#eng-wrong-list').innerHTML=wrong.length?wrong.map(i=>`<button class="wrong-item" data-index="${i}"><span>${String(i+1).padStart(2,'0')}</span><b>${questions[i].category}</b><em>${questions[i].question}</em></button>`).join(''):'<p class="no-wrong">틀린 문제가 없어요. 완벽합니다!</p>';$('#eng-wrong-review-button').classList.toggle('hidden',!wrong.length);root.querySelectorAll('.wrong-item').forEach(b=>b.addEventListener('click',()=>goTo(Number(b.dataset.index))));show('#eng-result-view');}
function reviewWrong(){const i=Object.keys(results).find(k=>results[k]===false);if(i!==undefined)goTo(Number(i));}
root.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>{if(b.dataset.mode==='textbook'){window.switchSubject('textbook');return;}startQuiz(b.dataset.mode);}));$('#eng-submit-answer').addEventListener('click',submit);$('#eng-next-question').addEventListener('click',()=>index<questions.length-1?goTo(index+1):finish());$('#eng-prev-question').addEventListener('click',()=>goTo(index-1));$('#eng-skip-next').addEventListener('click',()=>goTo(index+1));$('#eng-explain-prev').addEventListener('click',()=>goTo(index-1));$('#eng-quit-quiz').addEventListener('click',()=>show('#eng-home-view'));$('#eng-quit-explain').addEventListener('click',()=>show('#eng-home-view'));$('#eng-home-button').addEventListener('click',()=>show('#eng-home-view'));$('#eng-retry-button').addEventListener('click',()=>startQuiz(mode));$('#eng-wrong-review-button').addEventListener('click',reviewWrong);

})();
