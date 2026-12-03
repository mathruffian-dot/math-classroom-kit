import test from 'node:test';
import assert from 'node:assert/strict';
import { build } from 'esbuild';
import { mkdtemp, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const dir=await mkdtemp(join(tmpdir(),'classroom-backend-'));
// 回家作業題庫用測試用的小題庫（真的題庫還會改，不影響測試）
const homeworkFixture={name:'homework-fixture',setup(b){b.onResolve({filter:/homework\.generated\.json$/},()=>({path:resolve('tests/fixtures/homework.json')}));}};
await build({entryPoints:[resolve('worker/app.ts'),resolve('worker/storage.ts'),resolve('worker/index.ts'),resolve('worker/ai.ts'),resolve('worker/validation.ts'),resolve('shared/expr.ts'),resolve('shared/practice.ts'),resolve('shared/quiz.ts'),resolve('shared/raid.ts'),resolve('shared/make.ts'),resolve('shared/duel.ts'),resolve('shared/homework-step.ts'),resolve('worker/photos.ts'),resolve('worker/homework.ts')],outdir:dir,bundle:true,platform:'node',format:'esm',outExtension:{'.js':'.mjs'},logLevel:'silent',plugins:[homeworkFixture]});
// 真的題庫（content/homework.generated.json，npm test 先跑 lessons 產生）：檢查魔王戰、步驟格鬥的題型對應
await build({entryPoints:[resolve('worker/homework.ts')],outdir:join(dir,'real'),bundle:true,platform:'node',format:'esm',outExtension:{'.js':'.mjs'},logLevel:'silent'});
const {handleApi,liveTicket,liveView,drainHomework,inkOwners}=await import(pathToFileURL(join(dir,'worker','app.mjs')).href);
const stepLib=await import(pathToFileURL(join(dir,'shared','homework-step.mjs')).href);
const hwLib=await import(pathToFileURL(join(dir,'worker','homework.mjs')).href);
const hwReal=await import(pathToFileURL(join(dir,'real','homework.mjs')).href);
const {SupabaseStore,DurableStore,SessionSplitStore,MAX_SNAPSHOT_BYTES}=await import(pathToFileURL(join(dir,'worker','storage.mjs')).href);
const {ClassroomDurableObject}=await import(pathToFileURL(join(dir,'worker','index.mjs')).href);
const {aggregateVotes,normalizeGrade,extractJson,isReasoning,numberedWork,parseMarks,chat}=await import(pathToFileURL(join(dir,'worker','ai.mjs')).href);
const {judgeNumeric,judgePhotoFinals,validateAnswer,validateActivity,validateLesson,validateRaidBank}=await import(pathToFileURL(join(dir,'worker','validation.mjs')).href);
const expr=await import(pathToFileURL(join(dir,'shared','expr.mjs')).href);
const {practiceStatus}=await import(pathToFileURL(join(dir,'shared','practice.mjs')).href);
const quizLib=await import(pathToFileURL(join(dir,'shared','quiz.mjs')).href);
const raidLib=await import(pathToFileURL(join(dir,'shared','raid.mjs')).href);
const TEACHER={role:'teacher',account:'teacher',password:'11235813'};
test.after(()=>rm(dir,{recursive:true,force:true}));

function memoryStorage(values=new Map(),failKey=()=>false) {
  const methods=map=>({
    async get(key){const v=map.get(key);return v===undefined?undefined:structuredClone(v);},
    async put(key,value){if(failKey(key))throw new Error('Injected storage failure');if(value instanceof Uint8Array)assert(value.byteLength<=2*1024*1024);map.set(key,structuredClone(value));},
    async delete(key){return map.delete(key);},
  });
  return {...methods(values),async transaction(operation){const copy=structuredClone(values);const result=await operation(methods(copy));values.clear();for(const [key,value]of copy)values.set(key,value);return result;}};
}

function fixture(env={APP_MODE:'demo'},assets,opts={}) {
  let data;const vaultMap=new Map();
  // opts.failPut(key, value)／opts.failDelete(key)／opts.failWrite(state)：回傳 true 時這次 vault／主檔寫入失敗（故障注入）；opts.kick：模擬 Durable Object 的 alarm
  const vault={async get(k){const v=vaultMap.get(k);return v===undefined?undefined:structuredClone(v);},async put(k,v){if(opts.failPut?.(k,v))throw new Error('Injected vault failure');vaultMap.set(k,structuredClone(v));},async delete(k){if(opts.failDelete?.(k))throw new Error('Injected vault failure');return vaultMap.delete(k);},async list(prefix,limit=1000){return[...vaultMap.keys()].filter(k=>k.startsWith(prefix)).sort().slice(0,limit);}};
  const store={async read(){return data&&structuredClone(data);},async write(next){if(opts.failWrite?.(next))throw new Error('Injected store failure');data=structuredClone(next);}};
  const cookies=new Map();
  return {
    get data(){return data;},vaultMap,env,store,vault,cookie(user){return cookies.get(user);},
    async call(path,method='GET',body,user='teacher',origin='http://localhost',extra={}) {
      const headers={'Origin':origin,...extra};
      if(cookies.has(user))headers.Cookie=cookies.get(user);
      if(method!=='GET')headers['Content-Type']='application/json';
      const response=await handleApi(new Request(`http://localhost${path}`,{method,headers,body:method!=='GET'?JSON.stringify(body??{}):undefined}),{store,env,vault,assets,...(opts.kick?{kickHomework:opts.kick}:{})});
      if(response.headers.has('Set-Cookie'))cookies.set(user,response.headers.get('Set-Cookie').split(';')[0]);
      const type=response.headers.get('Content-Type')||'';
      return {status:response.status,body:type.includes('json')?await response.json():await response.arrayBuffer(),headers:response.headers};
    },
  };
}
/** 讓這些座號「上線」：登入並讀一次課堂（更新最後出現時間）。抽籤只抽上線的人。 */
async function goOnline(f,seats){
  for(const seat of seats){const u=`seat${seat}`;await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat},u);await f.call('/api/student/session','GET',null,u);}
}
async function setup() {
  const f=fixture();assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const dashboard=(await f.call('/api/dashboard')).body;
  const lesson=dashboard.lessons[0],cl=dashboard.classes[0];
  const session=(await f.call('/api/sessions','POST',{lessonId:lesson.id,classId:cl.id})).body.session;
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1,code:'DEMO01'},'student');
  return {f,lesson,session};
}

test('student scope, hidden keys, activity gating, deduplication, and snapshot integrity',async()=>{
  const {f,lesson,session}=await setup();
  assert.equal((await f.call('/api/dashboard','GET',null,'student')).status,403);
  const before=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert(before.lesson.slides.every(s=>!('notes'in s)&&(!s.activity||!('correct'in s.activity)&&!('explanation'in s.activity))));
  const index=lesson.slides.findIndex(s=>s.activity?.type==='single'),activity=lesson.slides[index].activity;
  const submit={submissionId:'test-submit',activityId:activity.id,value:0};
  assert.equal((await f.call(`/api/sessions/${session.id}/answers`,'POST',submit,'student')).status,409);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index});
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:true});
  const accepted=await f.call(`/api/sessions/${session.id}/answers`,'POST',submit,'student');
  assert.equal(accepted.status,200);
  const duplicate=await f.call(`/api/sessions/${session.id}/answers`,'POST',submit,'student');assert.equal(duplicate.body.answer.id,accepted.body.answer.id);
  assert.equal((await f.call(`/api/sessions/${session.id}/answers`,'POST',{...submit,value:1},'student')).status,409);
  assert.equal(f.data.sessions[session.id].answers.length,1);
  const renamed={...lesson,title:'Updated lesson'};await f.call(`/api/lessons/${lesson.id}`,'PUT',{lesson:renamed});
  assert.equal((await f.call(`/api/sessions/${session.id}`)).body.lesson.title,lesson.title);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true});
  const after=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.deepEqual(after.lesson.slides[index].activity.correct,activity.correct);assert(after.lesson.slides.every(s=>!('notes'in s)));
  assert.equal(after.aggregate.submitted,1);
  // 公布結果後不再收新作答（正解已送到學生端）；收回公布即重新開放
  const late={...submit,submissionId:'late-1'};
  assert.equal((await f.call(`/api/sessions/${session.id}/answers`,'POST',late,'student')).status,409);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:false});
  assert.equal((await f.call(`/api/sessions/${session.id}/answers`,'POST',late,'student')).status,200);
});

test('animations stay locked for students until results are shown on that slide; video ranges pass through',async()=>{
  const seen=[];
  // 和正式的靜態資產綁定一樣：忽略 Range，一律回整個檔案（200）；伺服器要自己切成 206。
  const assets={async fetch(req){seen.push(req.headers.get('Range'));
    return new Response(Uint8Array.from({length:10},(_,i)=>i),{status:200,headers:{'Content-Type':'video/mp4','Content-Length':'10'}});}};
  const f=fixture({APP_MODE:'demo'},assets);assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const dashboard=(await f.call('/api/dashboard')).body;
  const lesson=dashboard.lessons.find(l=>l.slides.some(s=>s.animation&&s.activity));assert(lesson,'需要一份含動畫的課程');
  const index=lesson.slides.findIndex(s=>s.animation&&s.activity),anim=lesson.slides[index].animation;
  const session=(await f.call('/api/sessions','POST',{lessonId:lesson.id,classId:dashboard.classes[0].id})).body.session;
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1,code:'DEMO01'},'student');
  const url=`/api/assets/lessons/${anim.src}`;
  // 老師還沒翻到：整頁是佔位；翻到了但還沒公布結果：動畫仍鎖住
  assert.equal((await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.lesson.slides[index].pending,true);
  assert.equal((await f.call(url,'GET',null,'student')).status,403);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index});
  let view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.deepEqual(Object.keys(view.lesson.slides[index].animation).sort(),['caption','locked','seconds','src'].filter(k=>k!=='seconds'||anim.seconds).sort());
  assert.equal(view.lesson.slides[index].animation.src,'');
  assert.equal((await f.call(url,'GET',null,'student')).status,403);
  assert.equal((await f.call(`/api/assets/lessons/${anim.poster}`,'GET',null,'student')).status,403);
  const teacher=await f.call(url,'GET',null,'teacher','http://localhost',{Range:'bytes=3-5'});
  assert.equal(teacher.status,206);assert.equal(teacher.headers.get('Content-Range'),'bytes 3-5/10');assert.equal(seen.at(-1),'bytes=3-5');
  assert.deepEqual([...new Uint8Array(teacher.body)],[3,4,5]);
  assert.equal((await f.call(url,'GET',null,'teacher','http://localhost',{Range:'bytes=8-'})).headers.get('Content-Range'),'bytes 8-9/10');
  assert.equal((await f.call(url,'GET',null,'teacher','http://localhost',{Range:'bytes=20-'})).status,416);
  assert.equal((await f.call(url,'GET',null,'teacher')).status,200);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index});
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true});
  view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(view.lesson.slides[index].animation.src,anim.src);assert(!view.lesson.slides[index].animation.locked);
  assert.equal((await f.call(url,'GET',null,'student')).status,200);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:false});
  assert.equal((await f.call(url,'GET',null,'student')).status,403);
  const bad={...lesson,id:'anim-bad',slides:[{...lesson.slides[index],animation:{...anim,src:'g8-2-2/ex1.mp4'}}]};
  assert.equal((await f.call('/api/lessons/anim-bad','PUT',{lesson:bad})).status,400);
});

test('YouTube videos on a slide: 11-character id, title required, vertical/start kept',async()=>{
  const real=JSON.parse((await import('node:fs')).readFileSync(resolve('content/lessons/g8-2-3a.json'),'utf8'));
  const first=real.slides.find(s=>!s.videos);delete first.activity;
  const base={...real,slides:[first]};
  const ok=validateLesson({...base,slides:[{...base.slides[0],videos:[{youtube:'XkDKOFpIYDk',title:'影片',vertical:true,start:5}]}]});
  assert.deepEqual(ok.slides[0].videos,[{youtube:'XkDKOFpIYDk',title:'影片',vertical:true,start:5}]);
  for(const videos of [[{youtube:'https://youtu.be/XkDKOFpIYDk',title:'x'}],[{youtube:'XkDKOFpIYD"',title:'x'}],[{youtube:'XkDKOFpIYDk'}],[],{}])
    assert.throws(()=>validateLesson({...base,slides:[{...base.slides[0],videos}]}));
});

test('solution steps stay hidden from students until results are shown on that slide',async()=>{
  const f=fixture();assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const d=(await f.call('/api/dashboard')).body;
  const lesson=d.lessons.find(l=>l.slides.some(s=>s.interactive?.steps?.length>1&&s.activity));
  const i=lesson.slides.findIndex(s=>s.interactive?.steps?.length>1&&s.activity),full=lesson.slides[i].interactive;
  const session=(await f.call('/api/sessions','POST',{lessonId:lesson.id,classId:d.classes[0].id})).body.session;
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1},'student');
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:i});
  let v=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.lesson.slides[i].interactive;
  assert.equal(v.locked,true);assert.equal(v.steps.length,1);
  assert.ok(v.shapes.every(s=>(s.step??0)===0),'no later-step shapes sent to students');
  assert.ok(full.shapes.some(s=>(s.step??0)>0));
  assert.equal((await f.call(`/api/sessions/${session.id}`)).body.lesson.slides[i].interactive.steps.length,full.steps.length,'teacher sees all steps');
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true});
  v=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.lesson.slides[i].interactive;
  assert.ok(!v.locked);assert.equal(v.steps.length,full.steps.length);
});

test('per-class student code switch: off by default, teacher-only, enabling revokes code-less logins',async()=>{
  const f=fixture();assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const cl=(await f.call('/api/dashboard')).body.classes.find(c=>c.code==='DEMO801');
  assert.ok(!cl.requireCode);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:5},'student')).status,200);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:99},'nobody')).status,401);
  assert.equal((await f.call(`/api/classes/${cl.id}`,'PATCH',{requireCode:true},'student')).status,403);
  assert.equal((await f.call(`/api/classes/${cl.id}`,'PATCH',{requireCode:'yes'})).status,400);
  assert.equal((await f.call(`/api/classes/${cl.id}`,'PATCH',{requireCode:true})).body.classroom.requireCode,true);
  assert.equal((await f.call('/api/me','GET',null,'student')).body.user,null);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:5},'student')).status,401);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:5,code:'DEMO04'},'student')).status,401);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:5,code:'DEMO05'},'student')).status,200);
  await f.call(`/api/classes/${cl.id}`,'PATCH',{requireCode:false});
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:6},'third')).status,200);
});

test('deleting a class: teacher-only, needs withRecords when it has sessions, removes sessions, photos and logins',async()=>{
  const {f,session}=await setup();
  const cl=session.classId;
  f.vaultMap.set('blob:img1','x');f.data.images={img1:{sessionId:session.id}};
  assert.equal((await f.call(`/api/classes/${cl}`,'DELETE',undefined,'student')).status,403);
  assert.equal((await f.call(`/api/classes/${cl}`,'DELETE')).status,409);
  assert.ok((await f.call('/api/dashboard')).body.classes.some(c=>c.id===cl));
  assert.equal((await f.call(`/api/classes/${cl}`,'DELETE',{withRecords:true})).status,200);
  const d=(await f.call('/api/dashboard')).body;
  assert.ok(!d.classes.some(c=>c.id===cl));assert.ok(!d.sessions.some(s=>s.classId===cl));
  assert.ok(!f.vaultMap.has('blob:img1'));assert.ok(!f.data.images.img1);
  assert.equal((await f.call('/api/me','GET',null,'student')).body.user,null);
  const empty=(await f.call('/api/classes','POST',{name:'空班',seats:2})).body.classroom;
  assert.equal((await f.call(`/api/classes/${empty.id}`,'DELETE')).status,200);
  assert.equal((await f.call(`/api/classes/${empty.id}`,'DELETE')).status,404);
});

test('backup excludes secrets; valid restore works; malformed input cannot commit; class reset revokes student session',async()=>{
  const {f,session}=await setup();
  const backup=(await f.call('/api/backup')).body;
  assert(!/codeHash|cloudAccessToken|logins|secret|DEMO01|11235813|apiKey/.test(JSON.stringify(backup)));
  assert.equal((await f.call('/api/restore','POST',{backup})).status,200);
  const snapshot=JSON.stringify(f.data.lessons);
  const malformed={...backup,lessons:[{...backup.lessons[0],title:'Bad'},{}]};
  assert.equal((await f.call('/api/restore','POST',{backup:malformed})).status,400);
  assert.equal(JSON.stringify(f.data.lessons),snapshot);
  assert.equal((await f.call(`/api/classes/${session.classId}`,'PATCH',{requireCode:true})).status,200);
  const reset=await f.call(`/api/classes/${session.classId}/credentials`,'POST',{seat:1});assert.equal(reset.status,200);
  assert.equal((await f.call('/api/me','GET',null,'student')).body.user,null);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1,code:'DEMO01'},'student')).status,401);
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1,code:reset.body.credential.code},'student')).status,200);
});

test('CSRF, cloud fail-closed, public demo lock, input caps and logout',async()=>{
  const {f}=await setup();
  assert.equal((await f.call('/api/classes','POST',{name:'x',seats:2},'teacher','https://evil.example')).status,403);
  assert.equal((await f.call('/api/classes','POST',{name:'x',seats:101})).status,400);
  assert.equal((await f.call('/api/classes','POST',{name:'a'.repeat(1_100_000),seats:1})).status,413);
  await f.call('/api/logout','POST');assert.equal((await f.call('/api/dashboard')).status,401);
  const unavailable=fixture({APP_MODE:'supabase'});assert.equal((await unavailable.call('/api/login','POST',TEACHER)).status,503);
  const r=await handleApi(new Request('https://public.example/api/config'),{env:{APP_MODE:'demo'},store:{async read(){},async write(){}}});assert.equal(r.status,503);
});

test('buzz closes atomically under serialized requests and draw avoids repeats',async()=>{
  const {f,session}=await setup();
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2,code:'DEMO02'},'second');
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'buzz-open'});
  const first=await f.call(`/api/sessions/${session.id}/buzz`,'POST',{submissionId:'buzz-first'},'student');
  const second=await f.call(`/api/sessions/${session.id}/buzz`,'POST',{submissionId:'buzz-second'},'second');
  assert.deepEqual(first.body.winner,second.body.winner);assert.equal(first.body.winner.seat,1);
  // 抽籤只抽上線的人：讓 5 個座號上線，抽 10 次，5 人都會抽到且不會抽到其他人
  await goOnline(f,[3,5,7,9,11]);
  const roster=(await f.call(`/api/sessions/${session.id}`)).body.roster;
  const on=roster.filter(r=>r.online).map(r=>r.seat).sort((a,b)=>a-b);
  assert.ok(on.includes(3)&&on.includes(11)&&!on.includes(40),'roster online flags');
  const selected=[];for(let i=0;i<on.length*2;i++)selected.push((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw'})).body.session.drawnSeat);
  assert.deepEqual([...new Set(selected)].sort((a,b)=>a-b),on);
  assert.ok(roster.find(r=>r.seat===40).online===false);
});

test('AI mock is explicit and sensitive activity cannot reach provider',async()=>{
  const {f,lesson,session}=await setup();
  const mock=await f.call('/api/ai','POST',{task:'lesson-review',lessonId:lesson.id});assert.equal(mock.body.mode,'mock');assert.match(mock.body.text,/未呼叫 AI/);
  const restricted=lesson.slides.find(s=>s.activity?.aiAllowed===false).activity;
  assert.equal((await f.call('/api/ai','POST',{task:'response-summary',sessionId:session.id,activityId:restricted.id})).status,403);
  const allowed=lesson.slides.find(s=>s.activity?.aiAllowed===true).activity;
  assert.equal((await f.call('/api/ai','POST',{task:'response-summary',sessionId:session.id,activityId:allowed.id})).body.mode,'mock');
  // 平台仍保留 short 題型與單題 response-summary 供非數學科目使用
  const otherSubj={...lesson,id:'chinese-demo',subject:'國文・八年級',slides:[{id:'s1',phase:'出場券',eyebrow:'01 / 用自己的話說',title:'用一句話說出文章主旨',body:'寫下你的想法',activity:{id:'ch-q',type:'short',prompt:'作者想傳達什麼？',aiAllowed:true,rubric:{criteria:[{id:'c1',label:'主旨',points:2,levels:[{score:0,description:'空白'},{score:2,description:'完整'}]}],reference:'核心觀點'}}}]};
  assert.equal((await f.call('/api/lessons/chinese-demo','PUT',{lesson:otherSubj})).status,200);
  const chSess=(await f.call('/api/sessions','POST',{lessonId:'chinese-demo',classId:session.classId})).body.session;
  assert.equal((await f.call('/api/ai','POST',{task:'response-summary',sessionId:chSess.id,activityId:'ch-q'})).body.mode,'mock');
});

test('Supabase adapter honors revisions, secret apikey semantics and CAS conflicts',async()=>{
  const original=globalThis.fetch;const calls=[];
  try {
    let nextRevision=8;
    globalThis.fetch=async(url,options)=>{
      calls.push({url,options});
      return Response.json(options.method==='POST'?nextRevision:[{revision:7,payload:{version:1}}]);
    };
    const store=new SupabaseStore({SUPABASE_URL:'https://project.supabase.co',SUPABASE_SECRET_KEY:'sb_secret_example',APP_INSTANCE:'test'});
    assert.deepEqual(await store.read(),{version:1});
    await store.write({version:1});assert.equal(JSON.parse(calls[1].options.body).p_expected,7);
    assert.equal(calls[0].options.headers.get('Authorization'),null);
    assert.equal(calls[0].options.headers.get('apikey'),'sb_secret_example');
    nextRevision=0;await assert.rejects(()=>store.write({version:1}),/資料已更新/);
  }finally{globalThis.fetch=original;}
});

test('cloud teachers require current allowlist and Auth validation; foreign lesson overwrite is denied',async()=>{
  const original=globalThis.fetch;let requests=0;
  const env={APP_MODE:'supabase',SESSION_SECRET:'unit-test-session-secret-32-characters-minimum',SUPABASE_URL:'https://test.supabase.co',SUPABASE_PUBLISHABLE_KEY:'test-publishable',TEACHER_EMAILS:'teacher@example.edu'};
  try {
    globalThis.fetch=async(url)=>{
      requests++;
      return Response.json(String(url).includes('/token?')?{access_token:'test-access-token',expires_in:3600}:{id:'teacher-one',email:'teacher@example.edu'});
    };
    const f=fixture(env);
    assert.equal((await f.call('/api/login','POST',{role:'teacher',email:'unauthorized@example.edu',password:'test-password'})).status,401);
    assert.equal(requests,0);
    assert.equal((await f.call('/api/login','POST',{role:'teacher',email:'teacher@example.edu',password:'test-password'})).status,200);
    assert.equal((await f.call('/api/me')).body.user.id,'teacher-one');
    const own=(await f.call('/api/dashboard')).body.lessons[0];
    f.data.lessons.foreign={...own,id:'foreign',ownerId:'teacher-two'};
    assert.equal((await f.call('/api/lessons/foreign','PUT',{lesson:{...own,id:'foreign'}})).status,403);
    assert.equal((await f.call('/api/lessons/foreign','DELETE')).status,403);
    env.TEACHER_EMAILS='other@example.edu';
    assert.equal((await f.call('/api/dashboard')).status,403);
    assert.equal((await f.call('/api/me')).body.user,null);
  }finally{globalThis.fetch=original;}
});

test('slow live AI does not block the Durable Object classroom command queue',async()=>{
  const original=globalThis.fetch,values=new Map();
  let finishProvider,announceStart;
  const started=new Promise(resolve=>{announceStart=resolve;});
  const provider=new Promise(resolve=>{finishProvider=resolve;});
  const storage=memoryStorage(values);
  const env={APP_MODE:'demo',AI_API_KEY:'test-only-no-real-key',AI_MODEL:'test-model',AI_BASE_URL:'https://provider.example/v1'};
  const object=new ClassroomDurableObject({storage},env);
  const request=(path,method='GET',body,cookie)=>new Request(`http://localhost${path}`,{method,headers:{Origin:'http://localhost','Content-Type':'application/json',...(cookie?{Cookie:cookie}:{})},body:method==='GET'?undefined:JSON.stringify(body??{})});
  try {
    const login=await object.fetch(request('/api/login','POST',TEACHER));
    const cookie=login.headers.get('Set-Cookie').split(';')[0];
    const dashboard=await (await object.fetch(request('/api/dashboard','GET',null,cookie))).json();
    globalThis.fetch=async()=>{announceStart();return provider;};
    const ai=object.fetch(request('/api/ai','POST',{task:'lesson-review',lessonId:dashboard.lessons[0].id},cookie));
    await started;
    const responsive=await Promise.race([object.fetch(request('/api/dashboard','GET',null,cookie)),new Promise((_,reject)=>setTimeout(()=>reject(new Error('AI blocked the classroom queue')),500))]);
    assert.equal(responsive.status,200);
    finishProvider(Response.json({choices:[{message:{content:'測試分析'}}]}));
    assert.equal((await (await ai).json()).mode,'live');
    assert.equal(Object.values((await splitStore(storage).read()).aiUsage)[0],1);
  }finally{finishProvider?.(Response.json({choices:[{message:{content:'測試清理'}}]}));globalThis.fetch=original;}
});

const HOUR=3600_000;
function splitStore(storage){
  return new SessionSplitStore(storage,{archivable:(s,now)=>s.session.ended&&now-(s.session.endedAt||0)>HOUR,summary:s=>({session:s.session,ownerId:s.ownerId})});
}
const sess=(id,extra={})=>({ownerId:'t1',session:{id,ended:false,createdAt:'2026-10-01',...extra},answers:[],note:'x'.repeat(1000)});

test('SessionSplitStore keeps each class session in its own piece and rewrites only what changed',async()=>{
  const values=new Map(),store=splitStore(memoryStorage(values));
  // 舊版單一快照：讀得到，第一次儲存時拆開並刪掉舊鍵
  await new DurableStore(memoryStorage(values)).write({logins:{},sessions:{a:sess('a'),b:sess('b')}});
  const legacy=await store.read();
  assert.deepEqual(Object.keys(legacy.sessions),['a','b']);
  await store.write(legacy);
  assert(!values.has('classroom-state:manifest'),'legacy snapshot removed after the split');
  assert(values.has('sess:a:m')&&values.has('sess:b:m')&&values.has('main:m'));
  const rows=()=>values.get('usage:rows').rows;
  // 只改一堂課：只寫那一堂（2 列）＋用量計數
  const before=rows();
  const fresh=splitStore(memoryStorage(values));const again=await fresh.read();
  again.sessions.a.answers.push({id:'ans1'});
  await fresh.write(again);
  assert.equal(rows()-before,3,'one session piece (manifest + chunk) and the usage counter');
  assert.equal((await splitStore(memoryStorage(values)).read()).sessions.a.answers.length,1);
  // 沒變就不寫資料，只記用量
  const n=rows();await fresh.write(await fresh.read());assert.equal(rows()-n,1);
  // 結束超過 1 小時：封存（主檔只留摘要，讀取時不載入），需要時再讀
  again.sessions.b.session.ended=true;again.sessions.b.session.endedAt=Date.now()-2*HOUR;
  await fresh.write(again);
  const next=await splitStore(memoryStorage(values)).read();
  assert.deepEqual(Object.keys(next.sessions),['a']);
  assert.equal(next.archive.b.session.id,'b');assert.equal(next.archive.b.ownerId,'t1');
  assert.equal(next.archive.b.answers,undefined,'archive keeps only the summary');
  assert.equal((await fresh.loadSession('b')).note.length,1000);
  // 封存的課被載入、改了又存：仍是封存，紀錄更新
  const loaded=await fresh.read();loaded.sessions.b=await fresh.loadSession('b');loaded.sessions.b.answers.push({id:'late'});
  await fresh.write(loaded);
  assert.equal((await fresh.loadSession('b')).answers.length,1);
  assert.deepEqual(Object.keys((await fresh.read()).sessions),['a']);
  // 刪除：主檔與封存都移除，紀錄一起刪掉
  const del=await fresh.read();delete del.archive.b;delete del.sessions.a;
  await fresh.write(del);
  assert(!values.has('sess:a:m')&&!values.has('sess:b:m')&&!values.has('sess:b:c:0'));
  const usage=await fresh.usage();
  assert.equal(usage.sessions,0);assert(usage.dataBytes>0&&usage.rowsToday>0);
});

test('archived sessions load on demand for the dashboard, opening, export and backup',async()=>{
  const values=new Map(),storage=memoryStorage(values);
  const object=new ClassroomDurableObject({storage},{APP_MODE:'demo'});
  const request=(path,method='GET',body,cookie)=>new Request(`http://localhost${path}`,{method,headers:{Origin:'http://localhost','Content-Type':'application/json',...(cookie?{Cookie:cookie}:{})},body:method==='GET'?undefined:JSON.stringify(body??{})});
  const call=async(path,method,body,cookie)=>(await object.fetch(request(path,method,body,cookie))).json();
  const t=(await object.fetch(request('/api/login','POST',TEACHER))).headers.get('Set-Cookie').split(';')[0];
  const d=await call('/api/dashboard','GET',null,t);
  const first=(await call('/api/sessions','POST',{lessonId:d.lessons[0].id,classId:'demo-class'},t)).session;
  await call(`/api/sessions/${first.id}/control`,'POST',{action:'end'},t);
  // 模擬「結束超過 1 小時」：把結束時間往前調
  const s=splitStore(storage),st=await s.read();st.sessions[first.id].session.endedAt=Date.now()-2*HOUR;await s.write(st);
  const second=(await call('/api/sessions','POST',{lessonId:d.lessons[0].id,classId:'demo-class'},t)).session;
  const raw=await splitStore(storage).read();
  assert(!raw.sessions[first.id]&&raw.archive[first.id],'ended session archived');
  assert(raw.sessions[second.id]);
  const dash=await call('/api/dashboard','GET',null,t);
  assert(dash.sessions.some(x=>x.id===first.id)&&dash.sessions.some(x=>x.id===second.id),'dashboard lists archived sessions');
  const opened=await call(`/api/sessions/${first.id}`,'GET',null,t);
  assert.equal(opened.session.id,first.id,'an archived session opens');
  const backup=await call('/api/backup','GET',null,t);
  assert(backup.sessions.some(x=>x.session.id===first.id),'backup includes archived sessions');
  const usage=await call('/api/settings/usage','GET',null,t);
  assert.equal(usage.available,true);assert.equal(usage.archived,1);assert(usage.dataBytes>0);
  assert.equal(usage.limits.rowsPerDay,100000);
  assert.equal((await object.fetch(request(`/api/sessions/${first.id}`,'DELETE',null,t))).status,200);
  const after=await splitStore(storage).read();
  assert(!after.archive[first.id]&&!values.has(`sess:${first.id}:m`),'deleting an archived session removes its record');
});

test('DurableStore chunks multi-megabyte snapshots and rolls back a partial failure atomically',async()=>{
  const values=new Map();let fail=false;
  const storage=memoryStorage(values,key=>fail&&key==='classroom-state:chunk:1');
  const store=new DurableStore(storage);
  // Legacy one-key snapshots migrate without changing data.
  values.set('classroom-state',{before:'legacy'});
  assert.deepEqual(await store.read(),{before:'legacy'});
  const large={text:'白板測試'.repeat(220000),answers:[1,2,3]};
  await store.write(large);
  assert(!values.has('classroom-state'));assert(values.get('classroom-state:manifest').chunks>32);
  assert.deepEqual(await new DurableStore(storage).read(),large);
  fail=true;await assert.rejects(()=>store.write({text:'x'.repeat(150000)}),/Injected storage failure/);
  assert.deepEqual(await store.read(),large);
  fail=false;await store.write({small:true});
  assert.deepEqual(await store.read(),{small:true});assert.equal([...values.keys()].filter(key=>key.includes(':chunk:')).length,1);
  await assert.rejects(()=>store.write({oversized:'x'.repeat(MAX_SNAPSHOT_BYTES)}),/8 MiB/);
  assert.deepEqual(await store.read(),{small:true});
});

test('authenticated teacher restores a generated backup larger than the normal command cap',async()=>{
  const {f,lesson,session}=await setup();
  const backup=(await f.call('/api/backup')).body;
  const activity=lesson.slides.find(s=>s.activity?.type==='canvas').activity;
  backup.sessions[0].answers=Array.from({length:650},(_,i)=>({id:`answer-${i}`,submissionId:`submission-${i}`,userId:'ignored',seat:1,activityId:activity.id,value:{strokes:[],text:'r'.repeat(1900)},submittedAt:new Date().toISOString()}));
  backup.sessions[0].session.id='restore-large-test';
  assert(JSON.stringify(backup).length>1048576);
  const result=await f.call('/api/restore','POST',{backup});assert.equal(result.status,200);
  assert.equal(f.data.sessions['restore-large-test'].answers.length,650);
  assert.equal(f.data.sessions[session.id].answers.length,0);
  assert.equal((await f.call('/api/restore','POST',{backup},'student')).status,403);
  const tooLarge=await f.call('/api/restore','POST',{backup,padding:'x'.repeat(9*1024*1024)});assert.equal(tooLarge.status,413);
});

async function openSlide(f,session,lesson,activityId){
  const index=lesson.slides.findIndex(s=>s.activity?.id===activityId);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index});
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:true});
  return index;
}
const PNG='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';

test('teacher password: default login, change revokes default, wrong account and lockout',async()=>{
  const f=fixture({APP_MODE:'demo',TEACHER_ACCOUNT:'Teacher@Example.edu'});
  assert.equal((await f.call('/api/login','POST',{...TEACHER,account:'teacher'})).status,401);
  const ok=await f.call('/api/login','POST',{...TEACHER,account:'teacher@example.edu'});
  assert.equal(ok.status,200);assert.equal(ok.body.mustChange,true);
  assert.equal((await f.call('/api/teacher/password','POST',{current:'11235813',next:'11235813'})).status,400);
  assert.equal((await f.call('/api/teacher/password','POST',{current:'nope',next:'a-better-pass'})).status,403);
  assert.equal((await f.call('/api/teacher/password','POST',{current:'11235813',next:'a-better-pass'})).status,200);
  assert(!JSON.stringify(f.data).includes('a-better-pass'));
  assert.equal((await f.call('/api/login','POST',{...TEACHER,account:'teacher@example.edu'},'other')).status,401);
  const fresh=await f.call('/api/login','POST',{...TEACHER,account:'teacher@example.edu',password:'a-better-pass'},'other');
  assert.equal(fresh.status,200);assert.equal(fresh.body.mustChange,false);
  for(let i=0;i<10;i++)await f.call('/api/login','POST',{...TEACHER,account:'teacher@example.edu',password:'x'},'bad');
  assert.equal((await f.call('/api/login','POST',{...TEACHER,account:'teacher@example.edu',password:'a-better-pass'},'bad')).status,429);
  const cf=fixture({APP_MODE:'cloudflare'});
  assert.equal((await cf.call('/api/login','POST',TEACHER)).status,503,'cloudflare mode requires TEACHER_ACCOUNT');
  const r=await handleApi(new Request('https://class.example/api/config'),{env:{APP_MODE:'cloudflare',TEACHER_ACCOUNT:'t@example.edu'},store:{async read(){},async write(){}}});
  const config=await r.json();assert.equal(config.mode,'cloudflare');assert.equal(config.teacherHint,undefined);
});

test('AI key is stored server-side only and never returned, backed up or snapshotted',async()=>{
  const {f}=await setup();
  const key='sk-test-not-real-ABCD1234';
  const saved=await f.call('/api/settings/ai','PUT',{provider:'openai',baseUrl:'https://api.openai.com/v1',model:'gpt-6-luna',apiKey:key,dailyLimit:50});
  assert.equal(saved.status,200);assert.equal(saved.body.keyHint,'••••1234');assert.equal(saved.body.configured,true);
  assert.equal((await f.call('/api/settings/ai','PUT',{provider:'openai',baseUrl:'http://169.254.169.254/v1',model:'m'})).status,400);
  for(const path of ['/api/settings/ai','/api/config','/api/backup','/api/dashboard'])assert(!JSON.stringify((await f.call(path)).body).includes(key),path);
  assert(!JSON.stringify(f.data).includes(key));
  assert.equal((await f.call('/api/settings/ai','GET',null,'student')).status,403);
  assert.equal((await f.call('/api/config')).body.aiConfigured,true);
  assert.equal((await f.call('/api/settings/ai','DELETE')).body.configured,false);
});

test('numeric and manipulate answers are judged server-side; verdict hidden until results; draw filters',async()=>{
  const {f,lesson,session}=await setup();
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2,code:'DEMO02'},'second');
  await openSlide(f,session,lesson,'worked-41');
  const submit=(who,value)=>f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:`n-${who}-${Math.random().toString(36).slice(2)}`,activityId:'worked-41',value},who);
  assert.equal((await submit('student','41^2')).status,200);
  assert.equal((await submit('second','1600+1+1')).status,200);
  assert.equal((await submit('student','abc')).status,400);
  const hidden=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(hidden.answers[0].correct,undefined);assert.equal(hidden.lesson.slides.find(s=>s.activity?.id==='worked-41').activity.answer,undefined);
  const teacherView=(await f.call(`/api/sessions/${session.id}`)).body;
  assert.equal(teacherView.aggregate.correct,1);assert.equal(teacherView.aggregate.counts['1681'],1);
  const drawCorrect=await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw',filter:'correct'});
  assert.equal(drawCorrect.body.session.drawnSeat,1);
  const drawWrong=await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw',filter:'incorrect'});
  assert.equal(drawWrong.body.session.drawnSeat,2);
  await goOnline(f,Array.from({length:40},(_,i)=>i+1));
  const unanswered=new Set();for(let i=0;i<38;i++)unanswered.add((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw',filter:'unanswered'})).body.session.drawnSeat);
  assert.equal(unanswered.size,38);assert(!unanswered.has(1)&&!unanswered.has(2));
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true});
  const revealed=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(revealed.answers.at(-1).correct,true);
  await openSlide(f,session,lesson,'explore-find-ab');
  const manip=(who,vars)=>f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:`m-${who}`,activityId:'explore-find-ab',value:{vars}},who);
  assert.equal((await manip('student',{a:6,b:2})).status,200);
  assert.equal((await manip('second',{a:5,b:2})).status,200);
  const mv=(await f.call(`/api/sessions/${session.id}`)).body;
  assert.equal(mv.aggregate.counts.correct,1);assert.equal(mv.aggregate.counts.incorrect,1);
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw',filter:'bogus'})).status,400);
});

test('canvas answers: photo ownership, mock grading, teacher edit and release only to the owner',async()=>{
  const {f,lesson,session}=await setup();
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2,code:'DEMO02'},'second');
  assert.equal((await f.call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:PNG},'student')).status,409,'closed activity rejects uploads');
  await openSlide(f,session,lesson,'error-canvas');
  assert.equal((await f.call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:'data:text/html;base64,PHNjcmlwdD4='},'student')).status,400);
  const img=await f.call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:PNG},'student');assert.equal(img.status,200);
  const imageId=img.body.imageId;
  assert.equal((await f.call(`/api/images/${imageId}`,'GET',null,'second')).status,403);
  const mine=await f.call(`/api/images/${imageId}`,'GET',null,'student');assert.equal(mine.status,200);assert.equal(mine.headers.get('Content-Type'),'image/png');
  assert.equal((await f.call(`/api/images/${imageId}`)).status,200,'teacher can read');
  assert(!JSON.stringify(f.data).includes(PNG.slice(30,60)),'image bytes stay out of the snapshot');
  const stolen=await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'steal',activityId:'error-canvas',value:{imageId}},'second');
  assert.equal(stolen.status,400);
  const answer=await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'c1',activityId:'error-canvas',value:{imageId,text:'少了 12x',source:'photo'}},'student');
  assert.equal(answer.status,200);
  const graded=await f.call('/api/ai','POST',{task:'grade',sessionId:session.id,answerId:answer.body.answer.id});
  assert.equal(graded.body.mode,'mock');assert.equal(graded.body.grade.max,3);assert.equal(graded.body.grade.needsReview,true);
  assert.equal((await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.grades.length,0,'unreleased grade hidden');
  const edit=await f.call(`/api/sessions/${session.id}/grades/${answer.body.answer.id}`,'PUT',{scores:[{criterionId:'kai',score:99}],feedback:'很好'});
  assert.equal(edit.body.grade.total,3,'scores snap to the nearest rubric level');assert.equal(edit.body.grade.mode,'teacher');
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'release-grades',activityId:'error-canvas',value:true});
  const own=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(own.grades.length,1);assert.equal(own.grades[0].feedback,'很好');
  assert.equal(own.lesson.slides.find(s=>s.activity?.id==='error-canvas').activity.rubric.reference,undefined,'reference answer hidden');
  assert.equal((await f.call(`/api/sessions/${session.id}`,'GET',null,'second')).body.grades.length,0,'other students never see it');
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw',filter:'correct'})).body.session.drawnSeat,1);
  const bad=structuredClone(lesson);delete bad.slides.find(s=>s.activity?.id==='error-canvas').activity.rubric;
  assert.equal((await f.call(`/api/lessons/${lesson.id}`,'PUT',{lesson:bad})).status,400,'canvas questions must have a rubric');
  await f.call(`/api/sessions/${session.id}`,'DELETE');
  assert.equal([...f.vaultMap.keys()].filter(k=>k.startsWith('blob:')).length,0,'deleting a session removes its photos');
});

test('live grading runs parallel votes outside the queue and commits the consensus',async()=>{
  const original=globalThis.fetch,values=new Map();
  const storage=memoryStorage(values);
  const env={APP_MODE:'demo',AI_API_KEY:'test-only-no-real-key',AI_MODEL:'gpt-6-luna',AI_BASE_URL:'https://provider.example/v1'};
  const object=new ClassroomDurableObject({storage},env);
  const request=(path,method='GET',body,cookie)=>new Request(`http://localhost${path}`,{method,headers:{Origin:'http://localhost','Content-Type':'application/json',...(cookie?{Cookie:cookie}:{})},body:method==='GET'?undefined:JSON.stringify(body??{})});
  const call=async(path,method,body,cookie)=>(await object.fetch(request(path,method,body,cookie))).json();
  const bodies=[];
  try{
    const t=(await object.fetch(request('/api/login','POST',TEACHER))).headers.get('Set-Cookie').split(';')[0];
    const s=(await object.fetch(request('/api/login','POST',{role:'student',classCode:'DEMO801',seat:3,code:'DEMO03'}))).headers.get('Set-Cookie').split(';')[0];
    const d=await call('/api/dashboard','GET',null,t);
    const lesson=d.lessons[0];
    const session=(await call('/api/sessions','POST',{lessonId:lesson.id,classId:'demo-class'},t)).session;
    await call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:lesson.slides.findIndex(x=>x.activity?.id==='error-canvas')},t);
    await call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:true},t);
    const {imageId}=await call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:PNG},s);
    const {answer}=await call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'live1',activityId:'error-canvas',value:{imageId}},s);
    let n=0;
    globalThis.fetch=async(url,options)=>{
      const body=JSON.parse(options.body);bodies.push(body);
      const kai=n++===2?2:3;
      const reply={transcript:'(2x+3)^2=4x^2+12x+9',scores:[{criterionId:'kai',score:kai}],feedback:'做得好',confidence:0.9,annotations:[{mark:'circle',x:.1,y:.2,x2:.5,y2:.3},{mark:'note',x:.6,y:.2,text:'這裡'}]};
      return Response.json({choices:[{message:{content:'```json\n'+JSON.stringify(reply)+'\n```'}}]});
    };
    const result=await call('/api/ai','POST',{task:'grade',sessionId:session.id,answerId:answer.id,votes:3,depth:'full'},t);
    assert.equal(bodies.length,3);
    assert(bodies.every(b=>b.max_completion_tokens&&!('temperature' in b)&&!('max_tokens' in b)),'reasoning models use max_completion_tokens');
    assert.equal(bodies[0].messages[1].content[1].image_url.url,PNG);
    assert.equal(result.grade.total,3);assert.deepEqual([...result.grade.votes].sort(),[2,3,3]);
    assert.equal(result.grade.needsReview,true,'disagreeing votes require review');
    assert.equal(result.grade.annotations.length,2);assert.equal(result.grade.annotations[0].x2,.5);
    const view=await call(`/api/sessions/${session.id}`,'GET',null,t);
    assert.equal(view.grades[0].answerId,answer.id,'grade committed back into classroom state');
  }finally{globalThis.fetch=original;}
});

test('grading helpers and expression engine are safe and deterministic',()=>{
  assert.equal(isReasoning('gpt-6-luna'),true);assert.equal(isReasoning('gemini-2.5-flash'),false);
  assert.deepEqual(extractJson('前言 {"a":{"b":"}"}} 後記'),{a:{b:'}'}});
  const rubric={criteria:[{id:'x',label:'X',points:2,levels:[{score:0,description:'a'},{score:2,description:'b'}]}]};
  const g=normalizeGrade({scores:[{criterionId:'x',score:1.4}],annotations:[{mark:'evil',x:5,y:-1,text:'t'}],confidence:3},rubric,{answerId:'a',activityId:'b',seat:1},'live',true);
  assert.equal(g.scores[0].score,2);assert.equal(g.annotations[0].mark,'note');assert.equal(g.annotations[0].x,1);assert.equal(g.confidence,1);
  const tie=aggregateVotes([{...g,scores:[{criterionId:'x',score:0,comment:''}],total:0,confidence:.9},{...g,scores:[{criterionId:'x',score:2,comment:''}],total:2,confidence:.9}],rubric);
  assert.equal(tie.total,0,'ties resolve to the lower score');assert.equal(tie.needsReview,true);
  assert.equal(expr.evaluate('2a(b+c)',{a:2,b:3,c:4}),28);
  assert.equal(expr.evaluate('(a+b)^2 - (a^2+2a*b+b^2)',{a:-3.5,b:7}),0);
  assert.equal(expr.evaluate('b==2 && 2*a*b==24',{a:6,b:2}),1);
  assert.equal(expr.parseNumberAnswer('-3/4'),-0.75);assert.equal(expr.parseNumberAnswer('2√3'),2*Math.sqrt(3));
  for(const evil of ['constructor','__proto__','alert(1)','a.b','x;y','`1`'])assert.throws(()=>expr.evaluate(evil,{}),evil);
  assert.throws(()=>expr.parseNumberAnswer('x+1'));
});

test('student input: full-width characters and keypad parentheses are read correctly, without changing values',async()=>{
  // 作答鍵盤會產生 √(5)、(15)；中文輸入法會產生全形字。數值與最簡判斷都要正確。
  for(const [input,value,simplest] of [
    ['4√(5)/(15)',4*Math.sqrt(5)/15,true],['(√(5)+√(3))/(2)',(Math.sqrt(5)+Math.sqrt(3))/2,true],['（√5＋√3）／２',(Math.sqrt(5)+Math.sqrt(3))/2,true],
    ['２√６',2*Math.sqrt(6),true],['−2√6',-2*Math.sqrt(6),true],['(√6)/(3)',Math.sqrt(6)/3,true],
    ['4/(3√5)',4/(3*Math.sqrt(5)),false],['(4√5)^2',80,false],['(2)(3)',6,false],['2(3)',6,false],['(√3)2',2*Math.sqrt(3),false],
    ['sqrt(12)',Math.sqrt(12),false],['√(12)',Math.sqrt(12),false],['(3+2√5)²',(3+2*Math.sqrt(5))**2,false],['√(7/2)',Math.sqrt(3.5),false],
  ]){
    assert.ok(Math.abs(expr.parseNumberAnswer(input)-value)<1e-9,`value ${input}`);
    assert.equal(expr.isSimplestRadical(input),simplest,`simplest ${input}`);
  }
  // 顯示用：作者寫的括號保留
  assert.equal(expr.answerToTex('(−2√3) × (4√2)'),String.raw`\left(-2\sqrt{3}\right)\times \left(4\sqrt{2}\right)`);
});

test('simplest radical form and multi-item numeric questions are judged per item',async()=>{
  for(const ok of ['2√3','3+2√2','√6/3','-5√2','7','(3+√2)/2','2sqrt(3)','√(15)','4√6/3+√2','(2/3)√6','-2√2/3','√130/10',
    // 作答鍵盤先按「分數」再打負號：負號在係數括號裡
    '(-2)/(3)√(2)','(-2/3)√(2)','-((2)/(3))√(2)','((-2)/(3))√(2)','(-2√(2))/(3)','(1+2√3)/4','(3-√5)/2','5/2'])assert.equal(expr.isSimplestRadical(ok),true,ok);
  for(const bad of ['√12','1/√2','√2+√2','4√8','√4','3+1+√2','2√3/√3','3/(√7-2)','√5/√3','(-2)/3√8','(-2)/√3','(-1)/(√2)','√13√5','√(13)√(5)','2√3√2',
    // 還能約分
    '(2+4√3)/4','2√3/4','(2/4)√3','-6√5/3','(6-3√2)/3'])assert.equal(expr.isSimplestRadical(bad),false,bad);
  // 正確答案是根式時，小數近似值不算對；有理數答案照常。
  const sr={id:'sr',type:'numeric',prompt:'x＝？',form:'simplest-radical',answer:'(1+√5)/2'};
  assert.equal(judgeNumeric(sr,'(1+√5)/2').correct,true);
  assert.equal(judgeNumeric(sr,String((1+Math.sqrt(5))/2)).correct,false);
  assert.equal(judgeNumeric(sr,'(2+2√5)/4').correct,false);
  assert.equal(judgeNumeric({...sr,answer:'5/2'},'2.5').correct,true);
  // 作答鍵盤的負分數：已約分的對、未約分的錯；只把一項換成近似值也錯；前置負號的整個分數照樣合格。
  const kb={id:'kb',type:'numeric',prompt:'化簡',form:'simplest-radical',answer:'-2√2/3'};
  assert.equal(judgeNumeric(kb,'(-2)/(3)√(2)').correct,true);
  assert.equal(judgeNumeric(kb,'(-4)/(6)√(2)').correct,false);
  assert.equal(judgeNumeric(kb,'(-4/6)√(2)').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'(1+2√3)/2'},'(2+√3×4)/4').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'(1+2√3)/2'},'1/2+√3').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'-4√2+√3'},'-4√2+1.732050808').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'-4√2+√3'},'√3-4√2').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'(-5+√13)/6'},'-(5-√(13))/(6)').correct,true);
  assert.equal(expr.isSimplestRadical('√2^2'),false);
  // 有限小數是精確分數：0.5+√3 等於 1/2+√3；教材答案寫小數時，學生只寫近似值仍判錯。
  assert.equal(judgeNumeric({...kb,answer:'(1+2√3)/2'},'0.5+√3').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'0.5+√3'},'2.232050808').correct,false);
  // 連續乘除也要約分；根號內的分數、零係數項都不是最簡
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'3√3/2/3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'(1/2)×2√3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'sqrt(3/4)').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'0'},'0√3').correct,false);
  // 大數不溢位：兩個很接近的分數不算精確相等
  assert.equal(expr.compareRadical('100000001/100000002','100000000/100000001'),'differ');
  assert.equal(expr.compareRadical('!2','2'),'unknown');
  // 乘數位置、字面精度、極小小數、取餘數、零項
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'√3/2').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'√3/4×2').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'√3/2×2').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'1.0000000000000001√3').correct,false);
  assert.equal(expr.compareRadical('9007199254740993','9007199254740992'),'differ');
  assert.equal(judgeNumeric({...kb,answer:'√3'},'√3+0.0000000001').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'1.732050808%2').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'0'},'0×√3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'0+√3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'0'},'0').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'(1+2√3)/2'},'0.5+√3').correct,true);
  // 第 5 版：分母只能是正整數、殘缺小數、零、比較式、浮點誤差、巢狀根號
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'√3/4/0.5').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'3/+√3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'2√3'},'2.√3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'0'},'0.0').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'0'},'0.0√3').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'1'},'2>1').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'(100000001√2-141421358)/3'},'100000001√2/3-141421358/3').correct,true);
  assert.equal(expr.compareRadical('√(2√3)','√6'),'unsupported');
  assert.equal(expr.isExactRadical('2.√3'),false);
  assert.throws(()=>validateActivity({...kb,answer:'2.√3'}),/不是最簡根式/);
  // 第 6 版：有限小數係數、兩分數相乘、+0、零項 .0、巢狀根號多一層括號、條件運算、大根數、0^0
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'0.5√(3)').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'1/2'},'(3/4)(2/3)').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'0'},'+0').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'√3'},'√3+.0').correct,false);
  assert.equal(expr.compareRadical('√((2)√3)','√6'),'unsupported');
  assert.equal(judgeNumeric({...kb,answer:'1'},'2?1:0').correct,false);
  assert.equal(expr.compareRadical('√1000003/√1000003','1'),'exact');
  assert.equal(expr.compareRadical('0^0','1'),'unknown');
  // 第 7 版：形式改由剖析樹判斷
  for(const ok of ['(√(3)/(2))','-(5-√(13))/(6)','0','+0','0.0','.0','0.5√(3)','0.5+√3','100000001√2/3-141421358/3'])assert.equal(expr.isSimplestRadical(ok),true,ok);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'1 1/16').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'1 7/16').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'１　１／１６').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'１　７／１６').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'1 1/16').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'(1+(1)/(16))').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'√3/2'},'√(3)/(+2)').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'(√2+√3+1)/2'},'(√(2)+(√(3)+1))/(2)').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'25/4'},'2 5/4').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'1 1/(16)').correct,true);
  assert.equal(judgeNumeric({...kb,answer:'17/16'},'1 7/(16)').correct,false);
  assert.throws(()=>expr.parseNumberAnswer('1 7'));
  assert.equal(judgeNumeric({...kb,answer:'60/13'},'6 0/13').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'4+√3'},'4-(-√(3))').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'(-5+√13)/6'},'(-5-(-√(13)))/(6)').correct,false);
  assert.equal(judgeNumeric({...kb,answer:'(√2+√3+1)/2'},'(√(2)+((√(3)+1)))/(2)').correct,true);
  assert.equal(expr.compareRadical('((((101/100)^12)^12)^12)^12','1'),'unknown');
  for(const bad of ['2(1√(3))','-(-2)','2⁴'])assert.equal(expr.isSimplestRadical(bad),false,bad);
  assert.equal(expr.parseNumberAnswer('2⁴'),16);
  for(const bad of ['(1/3)√(3)(3/2)','(1)/(3)√(3)((3)/(2))','√(3)+0/(1)','(0)/(1)√(3)','√(3)2','√(2)3','0.','2.√3','√3/4/0.5'])assert.equal(expr.isSimplestRadical(bad),false,bad);
  const {f,lesson,session}=await setup();
  const item={id:'items-q',type:'numeric',prompt:'化成最簡根式',form:'simplest-radical',items:[{prompt:'√12',answer:'2√3'},{prompt:'√18',answer:'3√2'},{prompt:'1/√2',answer:'√2/2'}]};
  const custom={...lesson,id:'items-lesson',slides:[{id:'s1',title:'化簡',body:'',activity:item}]};
  assert.equal((await f.call('/api/lessons/items-lesson','PUT',{lesson:custom})).status,200);
  const bad={...custom,slides:[{...custom.slides[0],activity:{...item,items:[{prompt:'√12',answer:'√12'}]}}]};
  assert.equal((await f.call('/api/lessons/items-lesson','PUT',{lesson:bad})).status,400,'reference answers must themselves be simplest');
  const s=(await f.call('/api/sessions','POST',{lessonId:'items-lesson',classId:'demo-class'})).body.session;
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'activity',value:true});
  assert.equal((await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'i0',activityId:'items-q',value:['2√3']},'student')).status,400,'all items required');
  assert.equal((await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'i1',activityId:'items-q',value:['2√3','√18','√2/2']},'student')).status,200);
  const t=(await f.call(`/api/sessions/${s.id}`)).body;
  const a=t.answers[0];
  assert.deepEqual(a.itemsCorrect,[true,false,true]);assert.equal(a.correct,false);assert.match(a.note,/第 2 小題數值正確，但還沒化成最簡根式/);
  assert.equal(t.aggregate.counts.item0,1);assert.equal(t.aggregate.counts.item1,undefined);
  assert.equal((await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.answers[0].note,undefined,'hidden until results');
  void session;
});

test('sub-item answers and tolerances stay on the server until results are shown on that slide',async()=>{
  const {f,lesson}=await setup();
  const q=(id,a,b,tol)=>({id,type:'numeric',prompt:'計算',unit:'公分',tolerance:tol,explanation:`解析${id}`,items:[{prompt:`${id}甲`,answer:a,tolerance:0.0137},{prompt:`${id}乙`,answer:b}]});
  const custom={...lesson,id:'items-leak',slides:[{id:'s1',title:'第一頁',body:'',activity:q('leak-q1','5417.25','7193.75',0.0271)},{id:'s2',title:'第二頁',body:'',activity:q('leak-q2','6271.5','8317.5',0.0313)}]};
  assert.equal((await f.call('/api/lessons/items-leak','PUT',{lesson:custom})).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'items-leak',classId:'demo-class'})).body.session;
  const SECRET1=['5417.25','7193.75','0.0137','0.0271','解析leak-q1'],SECRET2=['6271.5','8317.5','0.0313','解析leak-q2'];
  const student=async()=>{
    const view=(await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body,live=(await f.call('/api/student/session','GET',null,'student')).body;
    assert.deepEqual(live.lesson.slides,view.lesson.slides,'both student routes send the same lesson');
    return view;
  };
  const absent=(view,words)=>{const text=JSON.stringify(view);for(const w of words)assert(!text.includes(w),`student view leaks ${w}`);};
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'activity',value:true});
  // 公布前：兩頁都看不到答案，作答需要的題目與單位還在
  let v=await student();
  absent(v,[...SECRET1,...SECRET2]);
  const a=v.lesson.slides[0].activity;
  assert.deepEqual(a.items,[{prompt:'leak-q1甲'},{prompt:'leak-q1乙'}]);assert.equal(a.unit,'公分');assert.equal(a.prompt,'計算');
  // 公布後：只有當頁拿得到
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'results',value:true});
  v=await student();
  assert.deepEqual(v.lesson.slides[0].activity.items,custom.slides[0].activity.items);assert.equal(v.lesson.slides[0].activity.tolerance,0.0271);
  absent(v,SECRET2);
  // 換頁後公布自動收回，上一頁的答案也不再送出
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'slide',index:1});
  absent(await student(),[...SECRET1,...SECRET2]);
  // 老師端一直拿得到
  const t=(await f.call(`/api/sessions/${s.id}`)).body;
  assert.deepEqual(t.lesson.slides.map(x=>x.activity.items),custom.slides.map(x=>x.activity.items));assert.equal(t.session.resultsVisible,false);
  // 判對仍在伺服器端進行：學生拿不到答案也能作答、判定
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'activity',value:true});
  assert.equal((await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'leak-1',activityId:'leak-q2',value:['6271.5','1']},'student')).status,200);
  assert.deepEqual((await f.call(`/api/sessions/${s.id}`)).body.answers[0].itemsCorrect,[true,false]);
});

test('every project lesson with sub-items sends students only the sub-item prompts before results',async()=>{
  const f=fixture();assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const {lessons,classes}=(await f.call('/api/dashboard')).body;
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1,code:'DEMO01'},'student');
  const withItems=lessons.filter(l=>l.slides.some(x=>x.activity?.items));
  assert(withItems.length>0);
  for(const l of withItems){
    const s=(await f.call('/api/sessions','POST',{lessonId:l.id,classId:classes[0].id})).body.session;
    const v=(await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body;
    for(const x of v.lesson.slides)for(const it of x.activity?.items||[])assert.deepEqual(Object.keys(it),['prompt'],`${l.id}/${x.id}`);
    await f.call(`/api/sessions/${s.id}`,'DELETE');
  }
});

test('quiz banks, papers and option orders never reach students on any route; results and teacher data still arrive',async()=>{
  const {f,session:first}=await setup();
  await f.call(`/api/sessions/${first.id}/control`,'POST',{action:'end'});
  const mk=(id,name)=>({title:`${name}題庫`,slots:Array.from({length:10},(_,q)=>({id:`${id}${q+1}`,topic:`${name} 題位 ${q+1}`,variants:[0,1,2].map(v=>({stem:`${name}題幹 ${q+1}（${v}）`,options:[`對${v}`,`錯A${v}`,`錯B${v}`,`錯C${v}`],answer:0,explanation:`${name}解析 ${q+1}（${v}）`}))}))});
  const base=(await f.call('/api/dashboard')).body.lessons[0];
  assert.equal((await f.call('/api/lessons/leak-a','PUT',{lesson:{...base,id:'leak-a',title:'第一課',quiz:mk('a','甲')}})).status,200);
  assert.equal((await f.call('/api/lessons/leak-b','PUT',{lesson:{...base,id:'leak-b',title:'第二課',quiz:mk('b','乙')}})).status,200);
  await goOnline(f,[1,2,3]);
  const SERVER_ONLY=new Set(['bank','paper','personal','picks','order','variants','slots','detail']);
  const RUN_KEYS=new Set(['id','mode','from','startedAt','seconds','endedAt','matches']);
  const keysOf=(x,out=[])=>{if(x&&typeof x==='object')for(const [k,v] of Object.entries(x)){out.push(k);keysOf(v,out);}return out;};
  // 同一位學生的三種 payload：課堂 GET、學生 GET、WebSocket 投影
  const payloads=async(sid,who)=>{
    const ticket=await liveTicket(new Request('http://localhost/api/live',{headers:{Cookie:f.cookie(who),Origin:'http://localhost'}}),f.data);
    const list=[(await f.call(`/api/sessions/${sid}`,'GET',null,who)).body,(await f.call('/api/student/session','GET',null,who)).body,JSON.parse(JSON.stringify(liveView(f.data,ticket)))];
    assert.equal(new Set(list.map(v=>v.quiz.run.id)).size,1,'all three show the same run');
    return list;
  };
  // revealed：這位學生應該已經看得到解析的題數
  const clean=async(sid,who,revealed)=>{
    const list=await payloads(sid,who);
    for(const v of list){
      assert.equal(v.lesson.quiz,undefined);
      const {slides:_slides,...lessonRest}=v.lesson;
      const leaked=keysOf({...v,lesson:lessonRest}).filter(k=>SERVER_ONLY.has(k));
      assert.deepEqual(leaked,[],'server-only fields in a student payload');
      for(const run of [v.session.quiz,v.quiz.run])for(const k of Object.keys(run))assert(RUN_KEYS.has(k),`unexpected run field ${k}`);
      const text=JSON.stringify(v);
      assert.equal(text.split('題幹').length-1,v.quiz.questions.length,'only the stems on this paper');
      assert.equal(text.split('解析 ').length-1,revealed,'only revealed explanations');
      assert.equal(v.quiz.questions.filter(q=>q.answer!==undefined).length,revealed);
    }
    return list[0];
  };
  const right=(v,q)=>v.quiz.questions[q].options.findIndex(o=>o.startsWith('對'));
  const a=(await f.call('/api/sessions','POST',{lessonId:'leak-a',classId:'demo-class'})).body.session;
  const ctlA=(body)=>f.call(`/api/sessions/${a.id}/control`,'POST',body);
  const viewA=(who='teacher')=>f.call(`/api/sessions/${a.id}`,'GET',null,who).then(r=>r.body);
  const ansA=(who,body)=>f.call(`/api/sessions/${a.id}/quiz`,'POST',body,who);
  // 全班測驗：學生看不到答案，仍看得到洗牌後的選項；用顯示位置作答，伺服器換算
  await ctlA({action:'quiz-class',seconds:600});
  let t=await viewA();
  const shown=await clean(a.id,'seat1',0);
  assert.deepEqual(shown.quiz.questions.map(q=>q.options),t.quiz.questions.map(q=>q.options),'same shuffled options as the teacher');
  const runA=t.quiz.run.id;
  for(let q=0;q<10;q++)assert.equal((await ansA('seat1',{runId:runA,q,choice:q===9?(right(t,q)+1)%4:right(t,q)})).status,200);
  const during=await clean(a.id,'seat1',0);
  assert.deepEqual(during.quiz.mine.answers,t.quiz.questions.map((_,q)=>q===9?(right(t,q)+1)%4:right(t,q)),'student sees their own picks in display order');
  assert(during.quiz.mine.correct.every(x=>x===null));
  // 老師：卷子、選項分布、每人對錯都在；題庫不用送
  t=await viewA();
  assert.equal(t.session.quiz.paper.picks.length,10);assert.equal(t.quiz.run.paper.picks.length,10);assert.equal(t.quiz.scores['1'].correct,9);assert.equal(t.quiz.picks[1][right(t,1)],1);assert.equal(t.quiz.detail['1'].filter(Boolean).length,9);
  assert(t.quiz.questions.every(q=>q.answer!==undefined&&q.explanation));
  // 結束後學生看得到正解位置、解析、自己的對錯，但對應表仍不送
  await ctlA({action:'quiz-end'});
  const ended=await clean(a.id,'seat1',10);
  assert.deepEqual(ended.quiz.questions.map(q=>q.answer),t.quiz.questions.map(q=>q.answer));
  assert.equal(ended.quiz.mine.correct.filter(Boolean).length,9);
  // PK：答過的題馬上回正解位置；沒答的不給；對手與觀眾看不到
  await ctlA({action:'pk-lobby'});await ctlA({action:'pk-pick',seat:1});await ctlA({action:'pk-pick',seat:2});
  await ctlA({action:'pk-start',seconds:120});
  f.data.sessions[a.id].session.quiz.startedAt-=4000;
  const pk=await viewA();
  await clean(a.id,'seat1',0);
  const r=await ansA('seat1',{runId:pk.quiz.run.id,q:0,choice:right(pk,0)});
  assert.equal(r.body.correct,true);assert.equal(r.body.answer,right(pk,0));assert(r.body.explanation);
  const afterOne=await clean(a.id,'seat1',1);
  assert.equal(afterOne.quiz.questions[0].answer,right(pk,0));assert.equal(afterOne.quiz.mine.correct[0],true);
  assert.deepEqual(afterOne.quiz.run.matches.map(m=>[m.a,m.b]),[[1,2]],'students still see the pairing');
  assert.equal(afterOne.quiz.scores['1'].correct,1);
  await clean(a.id,'seat2',0);await clean(a.id,'seat3',0);
  // 錯題練習：只拿到自己的題，老師看得到每人的卷子
  await ctlA({action:'quiz-review'});
  const rv=await viewA();
  assert.deepEqual(rv.quiz.run.personal['1'].slots,[9]);assert.deepEqual(rv.session.quiz.personal['1'].slots,[9]);
  const review=await clean(a.id,'seat1',0);
  assert.deepEqual(review.quiz.questions.map(q=>q.slot),[9]);
  const rr=await ansA('seat1',{runId:rv.quiz.run.id,q:9,choice:right(review,0)});
  assert.equal(rr.body.correct,true);
  assert.equal((await clean(a.id,'seat1',1)).quiz.mine.correct[0],true);
  await ctlA({action:'quiz-end'});
  await ctlA({action:'quiz-class',seconds:600});
  const c2=await viewA();
  for(const seat of [1,2,3])for(let q=0;q<10;q++)await ansA(`seat${seat}`,{runId:c2.quiz.run.id,q,choice:(right(c2,q)+1)%4});
  await ctlA({action:'quiz-end'});
  await ctlA({action:'end'});
  // 間隔複習：題庫存在這一次裡，師生都不送，學生三條路徑都沒有
  const b=(await f.call('/api/sessions','POST',{lessonId:'leak-b',classId:'demo-class'})).body.session;
  await f.call(`/api/sessions/${b.id}/control`,'POST',{action:'quiz-spaced'});
  assert(f.data.sessions[b.id].session.quiz.bank,'the bank stays on the server');
  const spacedT=(await f.call(`/api/sessions/${b.id}`)).body;
  assert.equal(spacedT.session.quiz.bank,undefined);assert.equal(spacedT.quiz.run.bank,undefined);assert(spacedT.quiz.questions[0].answer!==undefined);
  const sp=await clean(b.id,'seat1',0);
  assert.equal(sp.session.quiz.mode,'spaced');assert.equal(sp.session.quiz.from,'第一課');
  const sr=await f.call(`/api/sessions/${b.id}/quiz`,'POST',{runId:sp.quiz.run.id,q:0,choice:right(sp,0)},'seat1');
  assert.equal(sr.body.correct,true);
  assert.equal((await clean(b.id,'seat1',1)).quiz.mine.correct[0],true);
});

test('first submission, retry and session view share one rule: no verdict before results on that slide',async()=>{
  const {f,lesson}=await setup();
  const q={id:'retry-q',type:'numeric',prompt:'化成最簡根式',form:'simplest-radical',items:[{prompt:'√12',answer:'2√3'},{prompt:'√18',answer:'3√2'}]};
  const custom={...lesson,id:'retry-lesson',slides:[{id:'s1',title:'化簡',body:'',activity:q},{id:'s2',title:'下一頁',body:'',activity:{...q,id:'retry-q2'}}]};
  assert.equal((await f.call('/api/lessons/retry-lesson','PUT',{lesson:custom})).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'retry-lesson',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const send=()=>f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'retry-1',activityId:'retry-q',value:['√12','3√2']},'student');
  const VERDICT=['correct','itemsCorrect','note'];
  const hidden=(answer)=>{assert.equal(answer.activityId,'retry-q');assert.deepEqual(answer.value,['√12','3√2']);for(const k of VERDICT)assert(!(k in answer),`${k} leaked`);};
  await ctl({action:'activity',value:true});
  const r1=await send();assert.equal(r1.status,200);hidden(r1.body.answer);
  const r2=await send();assert.equal(r2.status,200);hidden(r2.body.answer);
  assert.equal((await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'retry-1',activityId:'retry-q',value:['1','2']},'student')).status,409,'a retry cannot change the content');
  hidden((await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.answers[0]);
  // 老師一直看得到判定
  const t=(await f.call(`/api/sessions/${s.id}`)).body.answers[0];
  assert.deepEqual(t.itemsCorrect,[false,true]);assert.equal(t.correct,false);assert.match(t.note,/最簡根式/);
  // 公布後：重送與畫面都拿得到自己的判定
  await ctl({action:'results',value:true});
  for(const answer of [(await send()).body.answer,(await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.answers[0]]){
    assert.deepEqual(answer.itemsCorrect,[false,true]);assert.equal(answer.correct,false);assert.match(answer.note,/最簡根式/);
  }
  // 換頁後收回：重送與畫面都不再回傳
  await ctl({action:'slide',index:1});
  hidden((await send()).body.answer);
  hidden((await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.answers[0]);
});

test('layer 1 (default) only judges right/wrong; teacher can set the verdict; layer 2 replaces it',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const answer=(await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'v1',activityId:'error-canvas',value:{text:'(2x+3)^2=4x^2+12x+9'}},'student')).body.answer;
  const v=(await f.call('/api/ai','POST',{task:'grade',sessionId:session.id,answerId:answer.id})).body.grade;
  assert.equal(v.depth,'verdict');assert.equal(v.scores.length,0);assert.equal(v.annotations.length,0);
  const set=(await f.call(`/api/sessions/${session.id}/grades/${answer.id}`,'PUT',{verdict:true,released:true})).body.grade;
  assert.equal(set.correct,true);assert.equal(set.mode,'teacher');assert.equal(set.total,set.max);
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'draw',filter:'correct'})).body.session.drawnSeat,1);
  const own=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.grades[0];
  assert.equal(own.correct,true);assert.equal(own.depth,'verdict');
  const full=(await f.call('/api/ai','POST',{task:'grade',sessionId:session.id,answerId:answer.id,depth:'full'})).body.grade;
  assert.equal(full.depth,'full');assert.equal(full.scores.length,1);
});

test('plain textbook notation converts to LaTeX that keeps radicals, fractions, parentheses, × and ÷',()=>{
  const cases={
    'a√b':String.raw`a\sqrt{b}`,
    '√a × √b':String.raw`\sqrt{a}\times \sqrt{b}`,
    '√(a×b)':String.raw`\sqrt{a\times b}`,
    '(−2√3) × (4√2)':String.raw`\left(-2\sqrt{3}\right)\times \left(4\sqrt{2}\right)`,
    '√35 ÷ √7':String.raw`\sqrt{35}\div \sqrt{7}`,
    '4/(3√5)':String.raw`\frac{4}{3\sqrt{5}}`,
    '(√5+√3)/2':String.raw`\frac{\sqrt{5}+\sqrt{3}}{2}`,
    '4√6/3+√2':String.raw`\frac{4\sqrt{6}}{3}+\sqrt{2}`,
    '(3 + 2√5)²':String.raw`\left(3+2\sqrt{5}\right)^{2}`,
    '(√3 − √2)(√6 + 1)':String.raw`\left(\sqrt{3}-\sqrt{2}\right)\left(\sqrt{6}+1\right)`,
  };
  for(const [input,want] of Object.entries(cases))assert.equal(expr.answerToTex(input),want,input);
  assert.equal(expr.answerToTex('不是算式'),null);
  assert.equal(expr.evaluate('(2+3)÷5'),1,'÷ still evaluates as division');
});

test('live push views are scoped per user and stop after logout or wrong origin data',async()=>{
  const {f,lesson,session}=await setup();
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2,code:'DEMO02'},'second');
  await openSlide(f,session,lesson,'worked-41');
  await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'lv1',activityId:'worked-41',value:'1681'},'student');
  const req=(who,query='')=>new Request(`http://localhost/api/live${query}`,{headers:{Cookie:f.cookie(who),Origin:'http://localhost'}});
  const tTeacher=await liveTicket(req('teacher',`?sessionId=${session.id}`),f.data);
  const tStudent=await liveTicket(req('student'),f.data);
  const tSecond=await liveTicket(req('second'),f.data);
  assert.equal(liveView(f.data,tTeacher).answers.length,1);
  assert.equal(liveView(f.data,tStudent).answers.length,1,'student sees own answer');
  const other=liveView(f.data,tSecond);
  assert.equal(other.answers.length,0,'other students never receive it');
  assert(!JSON.stringify(other).includes('"answer":"1681"'),'reference answer hidden before results');
  await assert.rejects(()=>liveTicket(new Request('http://localhost/api/live'),f.data),/請先登入/,'no cookie, no connection');
  await assert.rejects(()=>liveTicket(req('teacher','?sessionId=nope'),f.data),/找不到課堂/);
  await f.call('/api/logout','POST',{},'second');
  assert.equal(liveView(f.data,tSecond),null,'logged-out sockets get closed');
  const ended=await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'end'});
  assert.deepEqual(liveView(f.data,tStudent),{session:null},'students return to the waiting room when class ends');
  const endedAt=ended.body.session.endedAt;
  const again=await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'end'});
  assert.equal(again.status,200,'ending twice (lost response on a flaky network) is not an error');
  assert.equal(again.body.session.endedAt,endedAt,'the first end time is kept');
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:0})).status,409);
});

test('original-question practice: redo each wrong item once; all right passes, any miss needs help',()=>{
  const run={activityId:'q',startedAt:0,seconds:60,rounds:2,retry:true};
  const at=(subs,now,items=[1,2])=>practiceStatus(run,{seat:1,start:0,subs,items},now);
  const one=at([{round:0,value:'1',correct:true,at:5_000}],6_000);
  assert.deepEqual([one.status,one.round],['working',1],'a right answer moves on to the next wrong item');
  assert.equal(at([{round:0,value:'1',correct:true,at:5_000},{round:1,value:'1',correct:true,at:7_000}],8_000).status,'passed');
  assert.equal(at([{round:0,value:'1',correct:true,at:5_000},{round:1,value:'1',correct:false,at:7_000}],8_000).status,'help');
  assert.equal(at([{round:0,value:'1',correct:true,at:5_000}],6_000,[0]).status,'passed','one wrong item: one question');
});

test('practice rounds: correct passes, wrong or timeout starts the next round, three misses need help',()=>{
  const run={activityId:'q',startedAt:0,seconds:60,rounds:3};
  const at=(subs,now)=>practiceStatus(run,{seat:1,start:0,subs},now);
  assert.deepEqual([at([],10_000).status,at([],10_000).round],['working',0]);
  assert.equal(at([{round:0,value:'1',correct:true,at:5_000}],6_000).status,'passed');
  const w=at([{round:0,value:'1',correct:false,at:5_000}],6_000);
  assert.deepEqual([w.status,w.round,w.deadline],['working',1,65_000],'a wrong answer starts the next round at once');
  const t=at([],61_000);
  assert.deepEqual([t.status,t.round,t.deadline,t.rounds[0].outcome],['working',1,120_000,'timeout']);
  assert.equal(at([],200_000).status,'help','all rounds timed out');
  assert.equal(at([{round:0,value:'1',correct:false,at:1},{round:1,value:'1',correct:false,at:2},{round:2,value:'1',correct:false,at:3}],4).status,'help');
});

test('answer time limit locks submissions; teacher can extend; practice goes to wrong answers only',async()=>{
  const {f,lesson:base}=await setup();
  const act={id:'pq',type:'numeric',prompt:'化成最簡根式',form:'simplest-radical',answer:'2√3',explanation:'√12＝2√3',
    practice:[{prompt:'√18',answer:'3√2',explanation:'√18＝3√2'},{prompt:'√20',answer:'2√5'},{prompt:'√27',answer:'3√3'}]};
  const lesson={...base,id:'practice-lesson',slides:[{id:'s1',title:'化簡',body:'',activity:act}]};
  assert.equal((await f.call('/api/lessons/practice-lesson','PUT',{lesson})).status,200);
  const bad={...lesson,slides:[{...lesson.slides[0],activity:{...act,practice:[{prompt:'√12',answer:'√12'}]}}]};
  assert.equal((await f.call('/api/lessons/practice-lesson','PUT',{lesson:bad})).status,400,'practice answers follow the simplest-radical form');
  const s=(await f.call('/api/sessions','POST',{lessonId:'practice-lesson',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2},'seat2');
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:3},'seat3');
  const opened=(await ctl({action:'activity',value:true,seconds:60})).body.session;
  assert(opened.activityDeadline>Date.now()+55_000&&opened.activityDeadline<=Date.now()+60_000,'1-minute deadline');
  const answer=(who,id,value)=>f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:id,activityId:'pq',value},who);
  assert.equal((await answer('student','a1','2√3')).status,200);
  assert.equal((await answer('seat2','a2','√12')).status,200);
  // 時間到：鎖住作答
  f.data.sessions[s.id].session.activityDeadline=Date.now()-5_000;
  const late=await answer('seat3','a3','2√3');
  assert.equal(late.status,409);assert.match(late.body.error,/時間到/);
  // 老師加 1 分鐘：又可以作答
  const extended=(await ctl({action:'extend',seconds:60})).body.session;
  assert(extended.activityDeadline>Date.now()+55_000);
  assert.equal((await answer('seat3','a3','3')).status,200);
  // 學生端看不到練習題與答案
  const stu=(await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body;
  assert.equal(stu.lesson.slides[0].activity.practice,undefined);assert.equal(typeof stu.serverNow,'number');
  // 原題再派一次：只給答錯的 2、3 號，不另外出題
  const started=(await ctl({action:'practice-start'})).body;
  assert.equal(started.session.activityOpen,false);assert.equal(started.session.practice.retry,true);
  assert.deepEqual(started.practice.entries.map(e=>e.seat).sort(),[2,3]);
  assert.equal((await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.practice,undefined,'seat 1 answered right: no practice');
  const mine=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat2')).body.practice;
  assert.deepEqual(mine.prompts,['化成最簡根式'],'the original question');assert.deepEqual(mine.reveals,[],'no answers before a round ends');
  assert.deepEqual(mine.entries.map(e=>e.seat),[2]);
  const practice=(who,round,value)=>f.call(`/api/sessions/${s.id}/practice`,'POST',{round,value},who);
  assert.equal((await practice('student',0,'2√3')).status,403);
  assert.notEqual((await practice('seat2',1,'2√3')).status,200,'only one original question to redo');
  // 2 號：又沒化簡 → 錯，看到答案、需要個別指導；3 號：答對 → 通過
  assert.equal((await practice('seat2',0,'√12')).body.correct,false,'not simplest is wrong');
  assert.equal((await practice('seat2',0,'2√3')).status,409,'one try per question');
  const after=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat2')).body.practice;
  assert.deepEqual(after.reveals.map(r=>[r.round,r.answer]),[[0,'2√3']]);
  assert.equal((await practice('seat3',0,'2√3')).body.correct,true);
  const t=(await f.call(`/api/sessions/${s.id}`)).body;
  const st=Object.fromEntries(t.practice.entries.map(e=>[e.seat,practiceStatus(t.practice.run,e,Date.now())]));
  assert.deepEqual([st[2].status,st[3].status],['help','passed']);
  // 換頁或結束：練習關閉
  await ctl({action:'practice-end'});
  assert.equal((await f.call(`/api/sessions/${s.id}`,'GET',null,'seat3')).body.practice,undefined);
  assert.equal((await practice('seat3',0,'2√3')).status,409);
});

test('danmaku while a question is open: only students who answered correctly, 3 each per opening',async()=>{
  const {f,lesson:base}=await setup();
  const act={id:'dq',type:'numeric',prompt:'√12 化成最簡根式',form:'simplest-radical',answer:'2√3',explanation:'√12＝2√3'};
  const lesson={...base,id:'danmaku-lesson',slides:[{id:'s1',title:'化簡',body:'',activity:act}]};
  assert.equal((await f.call('/api/lessons/danmaku-lesson','PUT',{lesson})).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'danmaku-lesson',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2},'seat2');
  await ctl({action:'danmaku',value:true});
  const send=(who,text)=>{f.data.sessions[s.id].danmaku?.forEach(d=>{d.at-=5000;});return f.call(`/api/sessions/${s.id}/danmaku`,'POST',{text},who);};
  // 平常：不限則數
  for(let i=0;i<5;i++)assert.equal((await send('student',`平常 ${i}`)).status,200);
  assert.equal((await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.danmakuQuota.limited,false);
  // 開放作答：還沒答、答錯都不能送；答對的人可以送 3 則
  await ctl({action:'activity',value:true});
  assert.equal((await send('student','還沒答')).status,403);
  await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'r1',activityId:'dq',value:'2√3'},'student');
  await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:'w1',activityId:'dq',value:'√12'},'seat2');
  assert.equal((await send('seat2','答錯')).status,403,'wrong answer: no danmaku while the question is open');
  const quota=(await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body.danmakuQuota;
  assert.deepEqual(quota,{limited:true,eligible:true,left:3});
  for(let i=0;i<3;i++)assert.equal((await send('student',`答對 ${i}`)).body.left,2-i);
  assert.equal((await send('student','第 4 則')).status,429);
  // 結束作答：回到平常；下一次開放重新計算
  await ctl({action:'activity',value:false});
  assert.equal((await send('seat2','結束後')).status,200);
  await ctl({action:'activity',value:true});
  assert.equal((await send('student','新的一題')).status,200,'reset on the next opening (still answered correctly)');
});

test('danmaku: only while open, rate-limited, anonymous on screen but the teacher log keeps the seat',async()=>{
  const {f,session}=await setup();
  const send=(text,anon,who='student')=>f.call(`/api/sessions/${session.id}/danmaku`,'POST',{text,anon},who);
  assert.equal((await send('哈囉')).status,409,'closed by default');
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'danmaku',value:true});
  assert.equal((await send('懂了！')).status,200);
  assert.equal((await send('再一則')).status,429,'3-second rate limit');
  assert.equal((await send('x'.repeat(31))).status,400,'30 characters max');
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:5},'seat5');
  assert.equal((await send('我是 5 號',false,'seat5')).status,200);
  assert.equal((await f.call(`/api/sessions/${session.id}/danmaku`,'POST',{text:'老師'})).status,403,'teacher cannot post');
  const t=(await f.call(`/api/sessions/${session.id}`)).body;
  assert.deepEqual(t.danmaku.map(d=>[d.seat,d.text,d.anon]),[[1,'懂了！',true],[5,'我是 5 號',false]]);
  assert.equal((await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.danmaku,undefined,'students never see the list or seats');
  const cleared=(await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'danmaku-clear'})).body;
  assert.deepEqual(cleared.danmaku,[]);assert.equal(typeof cleared.session.danmakuClearedAt,'number');
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'danmaku',value:false});
  assert.equal((await send('關了嗎',true,'seat5')).status,409);
});

test('handwriting OCR: students only, image format checked, result must parse as an answer (demo mock)',async()=>{
  const {f,session}=await setup();
  const png='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';
  const ocr=(body,who='student')=>f.call(`/api/sessions/${session.id}/ocr`,'POST',body,who);
  assert.equal((await ocr({dataUrl:png,mockText:'-2√2/3'},'teacher')).status,403);
  assert.equal((await ocr({dataUrl:'data:text/html;base64,PGI+',mockText:'1'})).status,400);
  const ok=(await ocr({dataUrl:png,mockText:'−2√2/3'})).body;
  assert.deepEqual([ok.ok,ok.text],[true,'-2√2/3']);
  const bad=(await ocr({dataUrl:png,mockText:'2√?'})).body;
  assert.equal(bad.ok,false);assert.match(bad.message,/再寫一次/);
  assert.equal((await ocr({dataUrl:png,mockText:'x+1'})).body.ok,false,'letters are not answers');
});

test('photo work OCR: own photo only; confirmed transcript kept with the AI original; fast grading uses the text only',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const png='data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==';
  const imageId=(await f.call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:png},'student')).body.imageId;
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:6},'seat6');
  const ocr=(who,id=imageId)=>f.call(`/api/sessions/${session.id}/ocr-work`,'POST',{imageId:id,activityId:'error-canvas',mockText:'(2x+3)^2\n=4x^2+12x+9'},who);
  assert.equal((await ocr('seat6')).status,404,"cannot read someone else's photo");
  const r=(await ocr('student')).body;
  assert.equal(r.work,'(2x+3)^2\n=4x^2+12x+9');
  const value={imageId,source:'photo',work:'(2x+3)^2\n=4x^2+12x+9\n少了 2ab',ocr:r.work};
  const answer=(await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'w1',activityId:'error-canvas',value},'student')).body.answer;
  const stored=(await f.call(`/api/sessions/${session.id}`)).body.answers.find(a=>a.id===answer.id).value;
  assert.deepEqual([stored.work,stored.ocr],[value.work,value.ocr]);
  const g=(await f.call('/api/ai','POST',{task:'grade',sessionId:session.id,answerId:answer.id,depth:'fast'})).body.grade;
  assert.equal(g.basis,'text');assert.equal(g.transcript,value.work);assert.equal(g.annotations.length,0);assert.equal(g.scores.length,1);assert.equal(g.max,3);assert(g.marks.length>=1,'fast grading marks the transcript');
});

test('fast grading marks: numbered lines for the model; marks must point at a real line and a real quote',()=>{
  const work='2√3 × 3√2\n\n= 6√5\n所以答案 6√5';
  assert.equal(numberedWork(work),'1| 2√3 × 3√2\n2| = 6√5\n3| 所以答案 6√5');
  const marks=parseMarks({marks:[
    {line:2,kind:'error',quote:'6√5',note:'根號內要相乘'},
    {line:3,kind:'error',quote:'6√7',note:'quote 不在這一行'},
    {line:1,kind:'ok'},
    {line:9,kind:'error',note:'行號超出範圍'},
    {line:1,kind:'missing',note:'少了 √3×√2＝√6'},
    'not an object',
  ]},work);
  assert.deepEqual(marks,[
    {line:2,kind:'error',quote:'6√5',note:'根號內要相乘'},
    {line:3,kind:'error',note:'quote 不在這一行'},
    {line:1,kind:'ok'},
    {line:1,kind:'missing',note:'少了 √3×√2＝√6'},
  ]);
  assert.deepEqual(parseMarks({},work),[]);
});

test('numeric photo work: AI-read final answers are judged like typed answers; photo needs an image',()=>{
  const a={id:'q',type:'numeric',prompt:'化簡',form:'simplest-radical',items:[{prompt:'√48÷√8',answer:'√6'},{prompt:'(√6/√3)÷√(2/3)',answer:'√3'},{prompt:'√45÷√5',answer:'3'}],photoWork:{items:[0,1]},rubric:{criteria:[]}};
  assert.deepEqual(judgePhotoFinals(a,['√6','√3']),{correct:true,itemsCorrect:[true,true,false]});
  const wrong=judgePhotoFinals(a,['√6','']);assert.equal(wrong.correct,false);assert.deepEqual(wrong.itemsCorrect,[true,false,false]);
  const unsimplified=judgePhotoFinals(a,['√6','3/√3']);assert.equal(unsimplified.correct,false);assert.match(unsimplified.note,/第 2 小題/);
  assert.deepEqual(validateAnswer(a,{imageId:'img1',work:'√6',source:'photo'}),{imageId:'img1',work:'√6',source:'photo'});
  assert.throws(()=>validateAnswer(a,{text:'沒有照片'}),/拍照/);
  assert.deepEqual(validateAnswer(a,['√6','√3','3']),['√6','√3','3']);
  assert.throws(()=>validateAnswer({...a,photoWork:undefined},{imageId:'img1'}));
});

test('AI calls work on Cloudflare: redirect is manual (never "error"), redirects are reported, provider reasons shown',async()=>{
  const original=globalThis.fetch,seen=[];
  const config={provider:'openai',baseUrl:'https://provider.example/v1',model:'gpt-6-luna',apiKey:'test-only-no-real-key',dailyLimit:10,source:'teacher'};
  try{
    globalThis.fetch=async(url,options)=>{seen.push(options);return Response.json({choices:[{message:{content:'正常'}}]});};
    assert.equal(await chat(config,'系統','測試'),'正常');
    assert.equal(seen[0].redirect,'manual','Cloudflare Workers reject redirect:"error"');
    globalThis.fetch=async()=>new Response(null,{status:302,headers:{Location:'https://elsewhere.example/'}});
    await assert.rejects(()=>chat(config,'系統','測試'),/轉址/);
    globalThis.fetch=async()=>Response.json({error:{message:'The model `gpt-x` does not exist (key sk-proj-abcdefghijk)'}},{status:404});
    await assert.rejects(()=>chat(config,'系統','測試'),(e)=>/找不到模型/.test(e.message)&&/does not exist/.test(e.message)&&!/abcdefghijk/.test(e.message));
  }finally{globalThis.fetch=original;}
});

test('records: every danmaku kept; CSV lists each attempt, original-question practice and danmaku; backup round-trips them',async()=>{
  const {f,lesson:base}=await setup();
  const act={id:'rq',type:'numeric',prompt:'√12 化成最簡根式',form:'simplest-radical',answer:'2√3',explanation:'√12＝2√3'};
  const lesson={...base,id:'record-lesson',slides:[{id:'s1',title:'化簡',body:'',activity:act}]};
  assert.equal((await f.call('/api/lessons/record-lesson','PUT',{lesson})).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'record-lesson',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:2},'seat2');
  await ctl({action:'danmaku',value:true});
  for(let i=0;i<120;i++){f.data.sessions[s.id].danmaku?.forEach(d=>{d.at-=5000;});assert.equal((await f.call(`/api/sessions/${s.id}/danmaku`,'POST',{text:`第 ${i} 則`,anon:i%2===0},'student')).status,200);}
  await ctl({action:'activity',value:true});
  const answer=(who,id,value)=>f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:id,activityId:'rq',value},who);
  await answer('seat2','w1','√12');await answer('seat2','w2','3');await answer('student','r1','2√3');
  await ctl({action:'activity',value:false});
  await ctl({action:'practice-start'});
  assert.equal((await f.call(`/api/sessions/${s.id}/practice`,'POST',{round:0,value:'2√3'},'seat2')).body.correct,true);
  assert.equal(f.data.sessions[s.id].danmaku.length,120,'all danmaku kept (no 100 cap)');
  const csv=new TextDecoder().decode((await f.call(`/api/sessions/${s.id}/export?format=csv`)).body);
  const rows=csv.replace(/^﻿/,'').split('\r\n').map(r=>r.split(',').map(c=>c.replace(/^"|"$/g,'')));
  assert.deepEqual(rows[0],['kind','seat','activityId','attempt','answer','correct','score','max','feedback','submittedAt']);
  const mine=rows.filter(r=>r[0]==='作答'&&r[1]==='2');
  assert.deepEqual(mine.map(r=>r[3]),['1','2'],'attempt counts each submission');
  assert(rows.some(r=>r[0]==='原題再做一次'&&r[1]==='2'&&r[3]==='1'&&r[5]==='Y'));
  assert.equal(rows.filter(r=>r[0]==='彈幕').length,120);
  const backup=(await f.call('/api/backup')).body;
  const bs=backup.sessions.find(x=>x.session.id===s.id);
  assert.equal(bs.danmaku.length,120);assert.equal(bs.practice.rq['2'].subs.length,1);
  // 還原到另一個環境：彈幕與練習紀錄都在
  const g=fixture();assert.equal((await g.call('/api/login','POST',TEACHER)).status,200);
  const r=await g.call('/api/restore','POST',{backup});
  assert.equal(r.status,200,JSON.stringify(r.body));
  const restored=g.data.sessions[s.id];
  assert.equal(restored.danmaku.length,120);assert.equal(restored.practice.rq['2'].subs[0].correct,true);
});

test('quiz answers stay hidden from students through the grace period; teachers and a teacher-ended quiz are unchanged',async()=>{
  const {QUIZ_GRACE_MS,quizLocked,quizOver}=quizLib;
  const clock={startedAt:1000,seconds:60},deadline=61000;
  assert.equal(quizOver(clock,deadline),true);
  assert.equal(quizLocked(clock,deadline+QUIZ_GRACE_MS-1),false);
  assert.equal(quizLocked(clock,deadline+QUIZ_GRACE_MS),true);
  assert.equal(quizLocked({...clock,endedAt:2000},2000),true,'a teacher-ended quiz locks at once');
  const {f,session:first}=await setup();
  await f.call(`/api/sessions/${first.id}/control`,'POST',{action:'end'});
  const quiz={title:'寬限題庫',slots:Array.from({length:10},(_,q)=>({id:`g${q+1}`,topic:`題位 ${q+1}`,variants:[0,1,2].map(v=>({stem:`題幹 ${q+1}（${v}）`,options:['對','錯A','錯B','錯C'],answer:0,explanation:`解析 ${q+1}（${v}）`}))}))};
  const base=(await f.call('/api/dashboard')).body.lessons[0];
  assert.equal((await f.call('/api/lessons/grace','PUT',{lesson:{...base,id:'grace',title:'寬限',quiz}})).status,200);
  await goOnline(f,[1,2]);
  const s=(await f.call('/api/sessions','POST',{lessonId:'grace',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const look=(who)=>f.call(`/api/sessions/${s.id}`,'GET',null,who).then(r=>r.body);
  const answer=(body)=>f.call(`/api/sessions/${s.id}/quiz`,'POST',body,'seat1');
  // 把開始時間往回調，讓「現在」落在截止後 elapsed 毫秒
  const pastDeadline=(elapsed)=>{const run=f.data.sessions[s.id].session.quiz;run.startedAt=Date.now()-run.seconds*1000-elapsed;};
  const right=(v,q)=>v.quiz.questions[q].options.indexOf('對');
  await ctl({action:'quiz-class',seconds:60});
  const runId=(await look('teacher')).quiz.run.id;
  assert.equal((await answer({runId,q:0,choice:0})).status,200);
  // 寬限期內：學生的 view（含對錯、解析、WebSocket 投影）沒有答案，仍可改答；老師照舊
  pastDeadline(100);
  const during=await look('seat1');
  assert.equal(quizOver(during.quiz.run,during.serverNow),true,'the deadline has passed');
  assert(during.quiz.questions.every(q=>q.answer===undefined&&q.explanation===undefined));
  assert(during.quiz.mine.correct.every(x=>x===null));
  assert(!JSON.stringify(during).includes('解析 '));
  const ticket=await liveTicket(new Request('http://localhost/api/live',{headers:{Cookie:f.cookie('seat1'),Origin:'http://localhost'}}),f.data);
  assert(liveView(f.data,ticket).quiz.questions.every(q=>q.answer===undefined));
  assert.equal((await f.call('/api/student/session','GET',null,'seat1')).body.quiz.questions[0].answer,undefined);
  const teacher=await look('teacher');
  assert(teacher.quiz.questions.every(q=>q.answer!==undefined&&q.explanation));
  const key=right(teacher,0);
  assert.equal((await answer({runId,q:0,choice:key})).status,200,'answers still count during the grace period');
  // 寬限過後：學生看得到答案與對錯，也不能再改
  pastDeadline(QUIZ_GRACE_MS+1);
  const after=await look('seat1');
  assert(after.quiz.questions.every(q=>q.answer!==undefined&&q.explanation));
  assert.equal(after.quiz.questions[0].answer,key);
  assert.equal(after.quiz.mine.correct[0],true);
  assert.equal((await answer({runId,q:0,choice:(key+1)%4})).status,409);
  // 老師按結束：不用等寬限，馬上公布
  await ctl({action:'quiz-class',seconds:60});
  await ctl({action:'quiz-end'});
  assert((await look('seat1')).quiz.questions.every(q=>q.answer!==undefined));
  // PK：答過的題照舊馬上有答案；沒答的題在寬限期內也不給，否則可以先看再答
  await ctl({action:'pk-lobby'});await ctl({action:'pk-pick',seat:1});await ctl({action:'pk-pick',seat:2});
  await ctl({action:'pk-start',seconds:60});
  const pk=(await look('teacher')).quiz.run.id;
  pastDeadline(100);
  assert.equal((await answer({runId:pk,q:0,choice:0})).status,200);
  const pkDuring=await look('seat1');
  assert.notEqual(pkDuring.quiz.questions[0].answer,undefined);
  assert(pkDuring.quiz.questions.slice(1).every(q=>q.answer===undefined));
  pastDeadline(QUIZ_GRACE_MS+1);
  assert((await look('seat1')).quiz.questions.every(q=>q.answer!==undefined));
});

test('PK spectators answer along but get no answers, verdicts or scores until the quiz locks; players still get instant feedback',async()=>{
  const {f,session:first}=await setup();
  await f.call(`/api/sessions/${first.id}/control`,'POST',{action:'end'});
  const quiz={title:'觀眾題庫',slots:Array.from({length:10},(_,q)=>({id:`g${q+1}`,topic:`題位 ${q+1}`,variants:[0,1,2].map(v=>({stem:`題幹 ${q+1}（${v}）`,options:['對','錯A','錯B','錯C'],answer:0,explanation:`解析 ${q+1}（${v}）`}))}))};
  const base=(await f.call('/api/dashboard')).body.lessons[0];
  assert.equal((await f.call('/api/lessons/watch','PUT',{lesson:{...base,id:'watch',title:'觀眾',quiz}})).status,200);
  await goOnline(f,[1,2,3]);
  const s=(await f.call('/api/sessions','POST',{lessonId:'watch',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const look=(who)=>f.call(`/api/sessions/${s.id}`,'GET',null,who).then(r=>r.body);
  const answer=(who,body)=>f.call(`/api/sessions/${s.id}/quiz`,'POST',body,who);
  await ctl({action:'pk-lobby'});await ctl({action:'pk-pick',seat:1});await ctl({action:'pk-pick',seat:2});
  await ctl({action:'pk-start',seconds:60});
  f.data.sessions[s.id].session.quiz.startedAt=Date.now()-1000; // 倒數結束、開始作答
  const runId=(await look('teacher')).quiz.run.id;
  const key=(await look('teacher')).quiz.questions[0].options.indexOf('對');
  // 觀眾（3 號）作答：收下，但不回對錯、正解、解析、分數
  const watched=await answer('seat3',{runId,q:0,choice:key});
  assert.equal(watched.status,200);
  for(const k of ['correct','answer','explanation','score']) assert.equal(watched.body[k],undefined,`spectator response has ${k}`);
  assert.equal((await answer('seat3',{runId,q:0,choice:(key+1)%4})).status,409,'one answer per question, like the players');
  for(const who of ['seat3','seat1']){
    const v=await look(who);
    assert(v.quiz.questions.every(q=>q.answer===undefined&&q.explanation===undefined),`${who} sees no answers yet`);
    assert.equal(v.quiz.scores['3'],undefined,`${who} does not see the spectator's score`);
    assert(!JSON.stringify(v).includes('解析 '));
  }
  assert.equal((await look('seat3')).quiz.mine.correct[0],null);
  // 上場的人照舊馬上知道對錯
  const played=await answer('seat1',{runId,q:0,choice:key});
  assert.equal(played.body.correct,true);
  assert.equal(played.body.answer,key);
  assert.equal((await look('seat1')).quiz.questions[0].answer,key);
  // 老師看得到觀眾
  assert.equal((await look('teacher')).quiz.scores['3'].correct,1);
  // 老師結束：觀眾也看到答案與自己的對錯
  await ctl({action:'quiz-end'});
  const after=await look('seat3');
  assert.equal(after.quiz.questions[0].answer,key);
  assert.equal(after.quiz.mine.correct[0],true);
  assert.equal(after.quiz.scores['3'].correct,1);
});

test('quiz scoring: more correct wins, ties go to the faster one; the computer follows its timetable',()=>{
  const s=(correct,timeMs,finished=true)=>({answered:10,correct,timeMs,finished});
  assert.equal(quizLib.decide(s(8,90000),s(7,30000)),'a');
  assert.equal(quizLib.decide(s(7,60000),s(7,50000)),'b');
  assert.equal(quizLib.decide(s(7,60000),s(7,60000)),'draw');
  const run={id:'r',mode:'pk',paper:{picks:[]},startedAt:1000,seconds:60};
  const bot={correct:[true,false,true],times:[5000,9000,14000]};
  assert.deepEqual(quizLib.botScore(bot,run,1000+9500),{answered:2,correct:1,finished:false,timeMs:null});
  assert.deepEqual(quizLib.botScore(bot,run,1000+20000),{answered:3,correct:2,finished:true,timeMs:14000});
});

test('raid rules: banked shields block the boss and name the seats, boss moves, combo ultimates, recall-only resistance',()=>{
  const c={...raidLib.raidConfig('normal',20,480),bossAtkEvery:5000,bossShieldEvery:999999};
  const S=480;
  // 普通攻擊：25 人以上每 3 秒、人少最慢 5 秒一次；英雄血量是 2000 刻度；每下扣的防護罩和頻率成反比
  const c25=raidLib.raidConfig('normal',25,480);
  assert.equal(c25.bossAtkEvery,3000);assert.equal(c25.teamHp,2000);assert.equal(c25.atkShieldPct,50);assert.equal(c25.hpScale,10);
  const c8=raidLib.raidConfig('normal',8,480);
  assert.equal(c8.bossAtkEvery,5000);assert(c8.atkShieldPct<50&&c8.bossAtk<c25.bossAtk,'small class: slower and lighter hits');
  const move=raidLib.bossAttackAt(5000);
  assert.equal(move.id,'charge');
  // 3 號、7 號各存 1 秒防護罩（存量不會倒數），魔王 5 秒時衝撞（現在 1 秒就能擋下）：自動扣存量擋下
  const two=[{t:1500,seat:3,kind:'shield',ok:true},{t:2200,seat:7,kind:'shield',ok:true}];
  const s=raidLib.raidReplay(c,two,S,5000);
  const hit=s.log.find(e=>e.k==='bossBlock'||e.k==='bossAtk');
  assert.equal(hit.move,move.id);
  assert.equal(hit.k,'bossBlock');assert.deepEqual(hit.seats,[3]);assert.equal(raidLib.shieldMs(s),1000,'one second left');
  assert.equal(s.stats['3'].blocks,1);
  // 沒有防護罩：依招式扣英雄血
  const bare=raidLib.raidReplay(c,[],S,5000);
  assert.equal(bare.teamHp,c.teamHp-Math.round(c.bossAtk*move.mult)*move.hits);
  // 存量不夠：擋掉一部分（舊規則的紀錄：衝撞要 2 秒，只有 1 秒就擋一半；舊紀錄照舊規則重算）
  const old={...c,atkShieldPct:undefined,hpScale:undefined};
  const charge=raidLib.BOSS_ATTACKS.find(m=>m.id==='charge');
  let tc=1000;while(raidLib.bossAttackAt(tc).id!=='charge')tc+=1000;
  const half=raidLib.raidReplay({...old,bossAtkEvery:tc},[{t:500,seat:4,kind:'shield',ok:true}],S,tc);
  const h=half.log.find(e=>e.k==='bossAtk');
  assert.equal(h.blocked,1000);assert.equal(h.n,Math.round(Math.round(c.bossAtk*charge.mult)*0.5));
  // 魔王大招：預告時就知道是哪一招；存滿 3 秒完全擋下
  const calm=raidLib.raidReplay(c,[],S,c.bossChargeMs+1);
  const warn=calm.log.find(e=>e.k==='bossWarn');
  assert(raidLib.BOSS_ULTS.some(m=>m.id===warn.move));
  const guard=Array.from({length:3},(_,i)=>({t:c.bossChargeMs+1000+i*100,seat:10+i,kind:'shield',ok:true}));
  const blocked=raidLib.raidReplay({...c,bossAtkEvery:9e9},guard,S,c.bossChargeMs+c.bossWarnMs+1);
  if(warn.move!=='break')assert(blocked.log.some(e=>e.k==='bossUltBlock'),'3 seconds of shield block the ultimate');
  // 答錯：魔王提早預告大招（應用題答錯只加一半）
  const angry=raidLib.raidReplay(c,Array.from({length:10},(_,i)=>({t:1000+i,seat:1,kind:'attack',ok:false})),S,60000);
  assert(angry.log.some(e=>e.k==='bossWarn'&&e.t<c.bossChargeMs));
  const wrong=(kind)=>raidLib.raidReplay(c,Array.from({length:10},(_,i)=>({t:1000+i,seat:1,kind,ok:false})),S,2000).chargeBonus;
  assert.equal(wrong('attack'),10*c.wrongChargeMs);assert.equal(wrong('ultimate'),10*Math.round(c.wrongChargeMs/2));
  // 大招：4 題應用題答對才發動，寫出參與的座號，合擊加成（3 人 ×1.2），無視魔王護甲
  const acts=[2,5,2,9].map((seat,i)=>({t:1000+i*100,seat,kind:'ultimate',ok:true}));
  const u=raidLib.raidReplay({...c,bossShieldEvery:500,bossShieldGain:50,bossShieldMax:50},acts,S,1400);
  const ult=u.log.find(e=>e.k==='ult');
  assert.deepEqual(ult.seats.sort((a,b)=>a-b),[2,5,9]);
  assert.equal(ult.team,3);assert.equal(ult.combo,1.2);assert.equal(u.bossHp,c.bossHp-Math.round(c.ultDamage*1.2));
  assert.equal(raidLib.raidCombo(1),1);assert.equal(raidLib.raidCombo(30),2);
  // 普通攻擊先打魔王護甲
  const a=raidLib.raidReplay({...c,bossShieldEvery:500,bossShieldGain:6,bossShieldMax:6},[{t:600,seat:1,kind:'attack',ok:true}],S,600);
  assert.equal(a.bossHp,c.bossHp-(c.heroAtk-6));
  // 全班只做記憶題：魔王適應，普通攻擊效果變差；應用題不會被適應
  const spam=Array.from({length:12},(_,i)=>({t:1000+i*500,seat:1+i,kind:'attack',ok:true}));
  const r=raidLib.raidReplay({...c,bossShieldEvery:9e9},spam,S,8000);
  assert(raidLib.raidEffect(r,'attack',8000,c.players)<1);
  assert.equal(raidLib.raidEffect(r,'ultimate',8000,c.players),1);
  // 分出勝負
  const win=raidLib.raidReplay({...c,bossHp:24},[{t:100,seat:4,kind:'attack',ok:true},{t:200,seat:6,kind:'attack',ok:true},{t:300,seat:4,kind:'attack',ok:true}],S,400);
  assert.equal(win.result,'win');assert(win.stats['6'].lastHit);assert.equal(win.stats['4'].n.attack,1,'after the win nothing counts');
  // 連對保護：連對 2 題以上，第一次答錯不中斷（每場一次）；贖回：答錯後同類型答對，拿回一半分數
  const seq=[true,true,false,true,false].map((ok,i)=>({t:1000+i*100,seat:8,kind:'shield',ok}));
  const sv=raidLib.raidReplay(c,seq,S,1500).stats['8'];
  assert.equal(sv.saved,true);assert.equal(sv.streak,0,'second wrong breaks the streak');assert.equal(sv.best,3,'the first wrong was forgiven');
  assert.equal(sv.redeemed,1);
  // 職業被動技能：弓箭手的普通攻擊 +30%、劍士的防護罩多 0.5 秒、法師的大招計量多 5%
  const arch=raidLib.raidReplay({...c,bossShieldEvery:9e9},[{t:500,seat:1,kind:'attack',ok:true,role:'archer'}],S,600);
  assert.equal(c.bossHp-arch.bossHp,Math.round(c.heroAtk*1.3));
  assert.equal(raidLib.shieldMs(raidLib.raidReplay(c,[{t:500,seat:1,kind:'shield',ok:true,role:'knight'}],S,600)),1500);
  assert.equal(raidLib.raidReplay(c,[{t:500,seat:1,kind:'ultimate',ok:true,role:'mage'}],S,600).ult,c.ultGain+5);
  // 稱號：9 級，沒作答沒有稱號
  assert.equal(raidLib.RAID_TITLES.length,9);
  assert.equal(raidLib.raidLevel(undefined,5),0);
  assert.equal(raidLib.raidLevel({...win.stats['6'],score:400},5),9);
});

test('raid flow: start on the last lesson of 2-2, roles, free choice each question, lock after a wrong answer, titles; records in CSV and backup',async()=>{
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const lesson=(await f.call(`/api/sessions/${s.id}`)).body.lesson;
  assert(lesson.slides.at(-1).raidPage,'last page is the boss battle');
  assert.deepEqual((await f.call(`/api/sessions/${s.id}`)).body.raidMap.wins,{},'adventure map for the teacher');
  assert(lesson.slides.at(-2).unitQuizPage,'unit quiz right before the boss battle');assert(lesson.slides.at(-3).quizPage);
  await goOnline(f,[1,2,3,4]);
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  assert.equal((await ctl({action:'raid-start',difficulty:'easy',seconds:300})).status,200);
  const t0=await f.call(`/api/sessions/${s.id}`);
  const run=t0.body.raid.run;
  assert.equal(run.difficulty,'easy');assert(run.config.players>=1);
  const raid=(who,body)=>f.call(`/api/sessions/${s.id}/raid`,'POST',{runId:run.id,...body},who);
  assert.equal((await raid('seat2',{op:'draw',kind:'attack'})).status,409,'pick a hero first');
  assert.equal((await raid('seat2',{op:'role',role:'mage'})).status,200);
  assert.equal((await raid('seat2',{op:'goal',goal:3})).body.goal,3,'goal can be set during the countdown');
  assert.equal((await raid('seat2',{op:'draw',kind:'attack'})).status,409,'countdown');
  f.data.sessions[s.id].session.raid.startedAt-=4000;
  const q1=(await raid('seat2',{op:'draw',kind:'shield'})).body.question;
  assert.equal(q1.kind,'shield');assert.equal(q1.options.length,4);assert.equal(q1.answer,undefined,'no answer before answering');
  // 同一類再按一次：同一題（不能一直換題找簡單的）；換類型：換題
  assert.equal((await raid('seat2',{op:'draw',kind:'shield'})).body.question.id,q1.id);
  const q2=(await raid('seat2',{op:'draw',kind:'attack'})).body.question;
  assert.equal(q2.kind,'attack');
  // 從題庫找正解的位置
  const {readFile}=await import('node:fs/promises');
  const bank=JSON.parse(await readFile('content/raids/g8-2-2d.json','utf8'));
  const right=(q)=>{const it=bank.pools[q.kind].find(x=>x.id===q.id);return q.options.indexOf(it.options[it.answer]);};
  const ok=(await raid('seat2',{op:'answer',choice:right(q2)})).body;
  assert.equal(ok.correct,true);
  await raid('seat3',{op:'role',role:'knight'});
  const q3=(await raid('seat3',{op:'draw',kind:'attack'})).body.question;
  const bad=(await raid('seat3',{op:'answer',choice:(right(q3)+1)%4})).body;
  assert.equal(bad.correct,false);assert(bad.lockUntil>Date.now());assert.equal(typeof bad.answer,'number');
  assert.equal((await raid('seat3',{op:'draw',kind:'attack'})).status,409,'locked for 5 seconds');
  // 應用題：不會做可以換一題（不算答錯、每 30 秒一次）；答錯只鎖 3 秒；大螢幕看得到誰正在算
  await raid('seat4',{op:'role',role:'archer'});
  const u1=(await raid('seat4',{op:'draw',kind:'ultimate'})).body.question;
  assert((await f.call(`/api/sessions/${s.id}`)).body.raid.charging.includes(4));
  const sk=(await raid('seat4',{op:'skip'})).body;
  assert.notEqual(sk.question.id,u1.id);assert.equal(sk.question.kind,'ultimate');
  assert.equal((await raid('seat4',{op:'skip'})).status,429,'one skip per 30 seconds');
  const u2=(await raid('seat4',{op:'answer',choice:(right(sk.question)+1)%4})).body;
  assert(u2.lockUntil-Date.now()<=3100&&u2.lockUntil-Date.now()>2000,'3-second lock for application');
  assert.equal(f.data.sessions[s.id].raidPlay[run.id].seats['4'].skips,1);
  // 學生看不到別人的成績與角色；老師看得到
  const st=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat3')).body.raid;
  assert.deepEqual(Object.keys(st.state.stats),['3']);assert.equal(st.roles['2'],'mage','roles drive the animations on every screen');assert.equal(st.mine.role,'knight');
  const tv=(await f.call(`/api/sessions/${s.id}`)).body.raid;
  assert.equal(tv.roles['2'],'mage');assert(tv.state.log.some(e=>e.k==='atk'&&e.seat===2));
  assert.equal(JSON.stringify(st).includes('"answer"'),false,'no answers in the student view');
  // 結束：老師拿到全班稱號，學生只拿到自己的
  await ctl({action:'raid-end'});
  const done=(await f.call(`/api/sessions/${s.id}`)).body.raid;
  assert.deepEqual(done.results.map(r=>r.seat).sort(),[2,3,4]);
  assert(done.results.every(r=>r.level>=1&&r.title));
  const mine=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat2')).body.raid.results;
  assert.deepEqual(mine.map(r=>r.seat),[2]);
  assert.equal((await raid('seat2',{op:'draw',kind:'attack'})).status,409,'battle over');
  assert.equal(done.results.find(r=>r.seat===2).goal,3);assert(done.results.find(r=>r.seat===2).correct>=1);
  // 再戰一場：角色留著；上一場答對的題數變成個人最佳
  await ctl({action:'raid-start',difficulty:'hard',seconds:600});
  const again=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat2')).body.raid;
  const raid2=(who,body)=>f.call(`/api/sessions/${s.id}/raid`,'POST',{runId:again.run.id,...body},who);
  assert.notEqual(again.run.id,run.id);assert.equal(again.mine.role,'mage');
  assert.equal(again.mine.prevBest,1,'personal best carried into the next battle');
  assert.equal(f.data.classes['demo-class'].raidBestBy['g8-2-2d']['2'],1,'personal best is kept per lesson');
  // 打倒魔王：記進冒險地圖（難度＋最快時間）
  // （困難魔王有護盾；這裡只測冒險地圖的紀錄，把護盾拿掉）
  f.data.sessions[s.id].session.raid.config.bossHp=5;f.data.sessions[s.id].raidRuns.at(-1).config.bossHp=5;
  delete f.data.sessions[s.id].session.raid.config.phase;delete f.data.sessions[s.id].raidRuns.at(-1).config.phase;
  f.data.sessions[s.id].session.raid.startedAt-=4000;
  const q9=(await raid2('seat2',{op:'draw',kind:'attack'})).body.question;
  await raid2('seat2',{op:'answer',choice:right(q9)});
  await ctl({action:'raid-close'});
  assert(f.data.classes['demo-class'].raidWins['g8-2-2d'].hard.ms>0);
  // CSV、備份與還原
  const csv=new TextDecoder().decode((await f.call(`/api/sessions/${s.id}/export?format=csv`)).body);
  assert(csv.includes('魔王戰'));assert(csv.includes('理解（防護罩）')||csv.includes('記憶（普通攻擊）'));
  const backup=(await f.call('/api/backup')).body;
  const bs=backup.sessions.find(x=>x.session.id===s.id);
  assert.equal(bs.raidRuns.length,2);assert.equal(bs.raidPlay[run.id].actions.length,3);
  assert.equal((await f.call('/api/restore','POST',{backup})).status,200);
  assert.equal(f.data.sessions[s.id].raidRuns.length,2);
  // 開全班測驗會收起魔王戰
  await ctl({action:'quiz-class'});
  assert.equal(f.data.sessions[s.id].session.raid,null);
});

test('raid personal best stays with its own boss: 2-2 best is not shown in the 2-3 raid; a new battle starts clean except the hero',async()=>{
  const {f}=await setup();
  await goOnline(f,[2,3]);
  const banks={};for(const id of ['g8-2-2d','g8-2-3c'])banks[id]=JSON.parse(readFileSync(`content/raids/${id}.json`,'utf8'));
  // 開一場、出一題、作答（ok=true 答對）
  const play=async(sid,lessonId,seat,ok,role)=>{
    await f.call(`/api/sessions/${sid}/control`,'POST',{action:'raid-start',difficulty:'easy',seconds:300});
    const run=(await f.call(`/api/sessions/${sid}`)).body.raid.run;
    const raid=(body)=>f.call(`/api/sessions/${sid}/raid`,'POST',{runId:run.id,...body},`seat${seat}`);
    const before=(await f.call(`/api/sessions/${sid}`,'GET',null,`seat${seat}`)).body.raid;
    if(role)await raid({op:'role',role});
    f.data.sessions[sid].session.raid.startedAt-=4000;
    const q=(await raid({op:'draw',kind:'attack'})).body.question;
    const it=banks[lessonId].pools.attack.find(x=>x.id===q.id);
    assert(it,`question ${q.id} comes from the ${lessonId} bank`);
    const right=q.options.indexOf(it.options[it.answer]);
    assert.equal((await raid({op:'answer',choice:ok?right:(right+1)%4})).body.correct,ok);
    await f.call(`/api/sessions/${sid}/control`,'POST',{action:'raid-end'});
    return {run,before};
  };
  // 上次：2-2 魔王戰，2 號答對 1 題
  const s1=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  await play(s1.id,'g8-2-2d',2,true,'mage');
  // 今天：2-3 魔王戰（另一堂課）。不能把 2-2 的題數當成這一隻魔王的個人最佳
  const s2=(await f.call('/api/sessions','POST',{lessonId:'g8-2-3c',classId:'demo-class'})).body.session;
  const a=await play(s2.id,'g8-2-3c',2,false,'knight');
  assert.equal(a.before.mine.prevBest,undefined,'no 2-2 personal best in the 2-3 raid');
  assert.equal(a.before.mine.role,undefined,'a new class period picks a hero again');
  assert.deepEqual(a.before.state.stats,{},'no scores from the 2-2 raid');
  // 同一堂再開一場：角色留著；傷害、作答、目標、題目都從零開始；個人最佳是這一課上一場的 0 題
  const b=await play(s2.id,'g8-2-3c',2,true);
  assert.equal(b.before.mine.role,'knight','hero kept within the same class period');
  assert.deepEqual(b.before.state.stats,{},'no scores from the previous battle');
  assert.equal(b.before.state.log.filter(e=>e.seat===2).length,0,'battle log starts clean');
  assert.equal(b.before.mine.goal,undefined);assert.equal(b.before.mine.question,undefined);
  assert.equal(b.before.mine.prevBest,0,'best of this boss so far');
  assert.equal(f.data.sessions[s2.id].raidPlay[b.run.id].actions.length,1,'only this battle answers');
  const done=(await f.call(`/api/sessions/${s2.id}`,'GET',null,'seat2')).body.raid.results[0];
  assert.equal(done.correct,1);assert.equal(done.prevBest,0);assert(done.badges.includes('突破個人紀錄'));
  assert.deepEqual(f.data.classes['demo-class'].raidBestBy,{'g8-2-2d':{'2':1},'g8-2-3c':{'2':1}});
  // 回到 2-2 再打：仍和 2-2 的紀錄比
  const s3=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  await f.call(`/api/sessions/${s3.id}/control`,'POST',{action:'raid-start',difficulty:'easy',seconds:300});
  assert.equal((await f.call(`/api/sessions/${s3.id}`,'GET',null,'seat2')).body.raid.mine.prevBest,1);
});
test('raid personal best: the first battle of a lesson after the update is backfilled from earlier battles of that lesson, never from the old cross-lesson field',async()=>{
  const {f}=await setup();
  await goOnline(f,[2]);
  const sid=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session.id;
  await f.call(`/api/sessions/${sid}/control`,'POST',{action:'raid-start',difficulty:'easy',seconds:300});
  const run=f.data.sessions[sid].session.raid;
  // 模擬更新前的資料：一場已結束的 2-2 魔王戰（2 號答對 2 題），只有舊版不分課的 raidBest
  f.data.sessions[sid].raidPlay[run.id].actions.push({t:100,seat:2,kind:'attack',ok:true},{t:200,seat:2,kind:'attack',ok:true});
  f.data.sessions[sid].session.raid.startedAt-=10000;f.data.sessions[sid].raidRuns.at(-1).startedAt-=10000;
  await f.call(`/api/sessions/${sid}/control`,'POST',{action:'raid-end'});
  const cl=f.data.classes['demo-class'];
  delete cl.raidBestBy;cl.raidBest={'2':9};
  await f.call(`/api/sessions/${sid}/control`,'POST',{action:'raid-start',difficulty:'easy',seconds:300});
  assert.equal((await f.call(`/api/sessions/${sid}`,'GET',null,'seat2')).body.raid.mine.prevBest,2,'from the earlier 2-2 battle, not the old 9');
  assert.deepEqual(cl.raidBest,{'2':9},'old field left untouched');
});
test('raid personal best is recorded when the teacher goes straight to a quiz, PK or a new battle without pressing end',async()=>{
  const {f}=await setup();
  await goOnline(f,[2]);
  const sid=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session.id;
  const ctl=(body)=>f.call(`/api/sessions/${sid}/control`,'POST',body);
  const best=()=>f.data.classes['demo-class'].raidBestBy?.['g8-2-2d']?.['2'];
  // 一場打完（時間到）沒按結束：k 號答對 n 題
  const battle=async(n)=>{
    await ctl({action:'raid-start',difficulty:'easy',seconds:300});
    const s=f.data.sessions[sid];
    s.raidPlay[s.session.raid.id].actions.push(...Array.from({length:n},(_,i)=>({t:100+i,seat:2,kind:'attack',ok:true})));
    s.session.raid.startedAt-=400000;s.raidRuns.at(-1).startedAt-=400000;
  };
  await battle(1);
  await ctl({action:'quiz-class'});
  assert.equal(best(),1,'opening the class quiz records the battle');
  await battle(2);
  await ctl({action:'pk-lobby'});
  assert.equal(best(),2,'opening PK pairing records the battle');
  await battle(3);
  await ctl({action:'raid-start',difficulty:'easy',seconds:300});
  assert.equal(best(),3,'a new battle records the previous one first');
  assert.equal((await f.call(`/api/sessions/${sid}`,'GET',null,'seat2')).body.raid.mine.prevBest,3,'and compares with it');
});
test('homework after raids (real banks): 2-3 plan ignores the 2-2 raid; battles of this lesson are all counted; every 2-3 raid question maps inside 8-2-3',()=>{
  const r22=JSON.parse(readFileSync('content/raids/g8-2-2d.json','utf8')),r23=JSON.parse(readFileSync('content/raids/g8-2-3c.json','utf8'));
  const hwBanks=JSON.parse(readFileSync('content/homework.generated.json','utf8')).banks;
  const base={answers:[],grades:{},lesson:{slides:[]}};
  const q22=r22.pools.attack[0];
  const q23=r23.pools.attack.find(q=>q.id.startsWith('g8-2-3c-q5-'));assert(q23,'2-3c raid has textbook-slot questions');
  // 上次：2-2 魔王戰全部答錯
  const old=hwReal.sessionRecords({...base,session:{id:'old',lessonId:'g8-2-2d'},raidRuns:[{id:'r0',startedAt:1000}],raidPlay:{r0:{actions:[{t:1,seat:1,kind:'attack',q:q22.id,ok:false},{t:2,seat:1,kind:'attack',q:q22.id,ok:false}]}}});
  // 今天同一堂兩場：第一場答錯、第二場答對
  const today=hwReal.sessionRecords({...base,session:{id:'today',lessonId:'g8-2-3c'},raidRuns:[{id:'r1',startedAt:5000},{id:'r2',startedAt:9000}],raidPlay:{r1:{actions:[{t:1,seat:1,kind:'attack',q:q23.id,ok:false}]},r2:{actions:[{t:1,seat:1,kind:'attack',q:q23.id,ok:true}]}}});
  assert(old.every(x=>x.lessonId.startsWith('g8-2-2')),'2-2 raid records stay on 2-2');
  assert.deepEqual(today.map(x=>[x.slot,x.correct]),[['g8-2-3c:q5',false],['g8-2-3c:q5',true]],'both battles of today, in order');
  const host=hwReal.sectionHost('g8-2-3c');
  assert.deepEqual(host,['g8-2-3a','g8-2-3b','g8-2-3c'],'2-3 raid lesson hosts the whole-section homework');
  for(const ids of [['g8-2-3c'],host]){
    const plan=hwReal.homeworkPlan([...old,...today],ids,3,'t',ids.length>1?'section':'lesson',{});
    const one=plan.seats.find(x=>x.seat===1);
    assert.equal(one.n,2,'only the two 2-3 answers; the 2-2 raid is not counted');
    assert.equal(one.acc,0.5,'both battles of this lesson count (by design: all records of the class)');
    assert.deepEqual(one.weak.map(w=>w.slot),['g8-2-3c:q5']);
  }
  // 每一題 2-3 魔王戰題目：對得到題型的都在 8-2-3 這一節裡，課本題 ID 的題型名稱和題庫一致
  const all=Object.values(r23.pools).flat();
  const recs=hwReal.sessionRecords({...base,session:{id:'x',lessonId:'g8-2-3c'},raidRuns:[{id:'r',startedAt:0}],raidPlay:{r:{actions:all.map((q,i)=>({t:i,seat:1,kind:'attack',q:q.id,ok:true}))}}});
  const topicOf=(key)=>{const [l,id]=key.split(':');return hwBanks[l].slots.find(s=>s.id===id).topic;};
  for(const x of recs){
    const q=all.find(q=>q.id===x.item);
    if(x.slot)assert.match(x.slot,/^g8-2-3[abc]:q\d+$/,`${q.id} → ${x.slot}`);
    if(/^g8-2-3[abc]-q\d+-\d+$/.test(q.id))assert.equal(topicOf(x.slot),q.topic,`${q.id} topic`);
  }
  const mapped=recs.filter(x=>x.slot).length;
  console.log(`  2-3 raid questions mapped to a topic: ${mapped}/${all.length}`);
});

test('raid analysis: only the hard boss offers analysis; 20-second analysis-only lock, judgement + reason, each question counts once, hints, backup keeps the shield settings',async()=>{
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  await goOnline(f,[1,2,3,4,5]);
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const {readFile}=await import('node:fs/promises');
  const bank=JSON.parse(await readFile('content/raids/g8-2-2d.json','utf8'));
  const item=(q)=>bank.pools[q.kind].find(x=>x.id===q.id);
  const right=(q)=>q.options.indexOf(item(q).options[item(q).answer]);
  const why=(q)=>q.reason.indexOf(item(q).reason.options[item(q).reason.answer]);
  // 中等：沒有分析題、沒有護盾
  await ctl({action:'raid-start',difficulty:'normal',seconds:300});
  let v=(await f.call(`/api/sessions/${s.id}`)).body.raid;
  assert.equal(v.run.config.phase,undefined);assert.equal(v.pools.analysis,0);
  f.data.sessions[s.id].session.raid.startedAt-=4000;
  const raidN=(who,body)=>f.call(`/api/sessions/${s.id}/raid`,'POST',{runId:v.run.id,...body},who);
  await raidN('seat1',{op:'role',role:'mage'});
  assert.equal((await raidN('seat1',{op:'draw',kind:'analysis'})).status,409,'no analysis on the normal boss');
  // 困難：護盾設定存在這一場的紀錄裡（門檻依開戰時的上線人數）
  await ctl({action:'raid-start',difficulty:'hard',seconds:600});
  v=(await f.call(`/api/sessions/${s.id}`)).body.raid;
  const ph=v.run.config.phase;
  assert.deepEqual(ph.at,[70,35]);assert.deepEqual(ph.need,[3,3],'5 online → at least 3');assert.equal(ph.pool,18);
  assert.equal(v.pools.analysis,18);
  // 5 人班魔王只有 150 血，兩題分析題就會打到 70%；先把血量調高，護盾放到後面再測
  f.data.sessions[s.id].session.raid.config.bossHp=5000;f.data.sessions[s.id].raidRuns.at(-1).config.bossHp=5000;
  f.data.sessions[s.id].session.raid.startedAt-=4000;
  const raid=(who,body)=>f.call(`/api/sessions/${s.id}/raid`,'POST',{runId:v.run.id,...body},who);
  for(const n of [1,2,3,4,5]) await raid(`seat${n}`,{op:'role',role:'knight'});
  const a1=(await raid('seat1',{op:'draw',kind:'analysis'})).body.question;
  // 分析題不能「換一題」（換題不帶輪次、已解題，送出會被判過期）：伺服器明確拒絕，題目不變
  const sk=await raid('seat1',{op:'skip'});
  assert.equal(sk.status,409,'no skip on analysis');assert.equal(f.data.sessions[s.id].raidPlay[v.run.id].seats['1'].cur.id,a1.id);
  assert.equal(a1.kind,'analysis');assert(a1.options.length>=3);assert.equal(a1.hint,undefined,'no hint before 3 minutes');
  const st=JSON.stringify((await f.call(`/api/sessions/${s.id}`,'GET',null,'seat1')).body.raid.mine);
  assert.equal(st.includes('"answer"'),false,'no answers in the student view');
  // 答錯：只鎖分析題 20 秒；其他題馬上可以做
  const wrong=(await raid('seat1',{op:'answer',choice:(right(a1)+1)%a1.options.length,...(a1.reason?{reason:why(a1)}:{})})).body;
  assert.equal(wrong.correct,false);assert.equal(wrong.lockUntil,undefined);
  assert(wrong.analysisLockUntil-Date.now()>19_000&&wrong.analysisLockUntil-Date.now()<=20_100,'20-second lock');
  assert.equal((await raid('seat1',{op:'draw',kind:'analysis'})).status,409,'analysis locked');
  assert.equal((await raid('seat1',{op:'draw',kind:'attack'})).status,200,'other kinds still open');
  const sv=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat1')).body.raid;
  assert.equal(sv.mine.analysisLockUntil,wrong.analysisLockUntil);
  assert.equal(sv.state.teamHp,v.run.config.teamHp,'no hero HP lost');assert.equal(sv.state.chargeBonus,0,'no boss charge');
  // 判斷＋理由：兩段都要對；只對一段算錯
  let jr;
  for(let i=0;i<40&&!jr;i++){const q=(await raid('seat2',{op:'draw',kind:'analysis'})).body.question;if(q.reason)jr=q;else{await raid('seat2',{op:'draw',kind:'attack'});}}
  assert(jr,'drew a judgement + reason question');
  assert.equal(jr.reason.length,4);
  assert.equal((await raid('seat2',{op:'answer',choice:right(jr)})).status,400,'reason required');
  const half=(await raid('seat2',{op:'answer',choice:right(jr),reason:(why(jr)+1)%4})).body;
  assert.equal(half.correct,false,'right judgement, wrong reason');assert.equal(typeof half.reasonAnswer,'number');
  // 沒有護盾時答對＝直接傷害；被解出的題目不再出給別人
  const a3=(await raid('seat3',{op:'draw',kind:'analysis'})).body.question;
  const ok3=(await raid('seat3',{op:'answer',choice:right(a3),...(a3.reason?{reason:why(a3)}:{})})).body;
  assert.equal(ok3.correct,true);assert.equal(ok3.dmg,ph.dmg);
  for(let i=0;i<25;i++){
    const q=(await raid('seat4',{op:'draw',kind:'analysis'})).body.question;
    assert.notEqual(q.id,a3.id,'solved question is not drawn again');
    await raid('seat4',{op:'draw',kind:'attack'});
  }
  // 兩個人同時拿到同一題：後答對的不算（dup）
  const a5=(await raid('seat5',{op:'draw',kind:'analysis'})).body.question;
  const play=f.data.sessions[s.id].raidPlay[v.run.id];
  play.seats['4'].cur={...play.seats['5'].cur};
  await raid('seat5',{op:'answer',choice:right(a5),...(a5.reason?{reason:why(a5)}:{})});
  const view4=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat4')).body.raid;
  assert.equal(view4.mine.question.taken,true,'the student sees the question was just solved');
  const q4=view4.mine.question;
  const P=()=>f.data.sessions[s.id].raidPlay[v.run.id];
  const nActs=P().actions.length;
  const dup=(await raid('seat4',{op:'answer',choice:(right(q4)+1)%q4.options.length,...(q4.reason?{reason:why(q4)}:{})})).body;
  assert.equal(dup.taken,true,'already solved: not judged');assert.equal(dup.correct,undefined);assert.equal(dup.analysisLockUntil,undefined,'no lock');
  assert.equal(P().actions.length,nActs,'not recorded as wrong');
  assert(dup.question&&dup.question.id!==q4.id,'a new question right away');
  // 開新護盾前抽到的題目（輪次過期）：一樣不計入、不鎖
  P().seats['4'].cur.round=99;
  const stale=(await raid('seat4',{op:'answer',choice:0,...(dup.question.reason?{reason:0}:{})})).body;
  assert.equal(stale.taken,true);assert.equal(P().actions.length,nActs);
  // 作答入口也檢查分析題鎖定
  P().seats['4'].cur={...P().seats['5'].cur||P().seats['4'].cur,kind:'analysis',id:bank.pools.analysis[0].id,order:[0,1,2,3].slice(0,bank.pools.analysis[0].options.length),round:0};
  P().seats['4'].analysisLockUntil=Date.now()+10_000;
  assert.equal((await raid('seat4',{op:'answer',choice:0,reason:0})).status,409,'locked at the answer entry too');
  delete P().seats['4'].analysisLockUntil;delete P().seats['4'].cur;
  // 護盾開啟、3 分鐘後：學生的分析題有提示
  f.data.sessions[s.id].session.raid.config.bossHp=60;f.data.sessions[s.id].raidRuns.at(-1).config.bossHp=60;
  f.data.sessions[s.id].session.raid.startedAt-=200_000;
  P().actions=[{t:1000,seat:1,kind:'attack',ok:true,role:'knight'},{t:1100,seat:2,kind:'attack',ok:true,role:'knight'}];
  const hv=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat1')).body.raid;
  assert(hv.state.phase&&hv.state.phase.hinted,'shield open for 3 minutes → hinted');
  const qh=(await raid('seat3',{op:'draw',kind:'analysis'})).body.question;
  assert.ok(qh.hint,'hint shown after 3 minutes');
  // 備份還原：護盾設定原樣保留；舊備份（沒有 phase）還原後也沒有
  const backup=(await f.call('/api/backup')).body;
  assert.equal((await f.call('/api/restore','POST',{backup})).status,200);
  const runs=f.data.sessions[s.id].raidRuns;
  assert.deepEqual(runs.at(-1).config.phase,ph);
  assert.equal(runs.at(-2).config.phase,undefined);
  assert(f.data.sessions[s.id].raidPlay[v.run.id].actions.length>=2);
  assert.deepEqual(runs.at(-1).config.phase,{...ph},'stored per run');
});

test('raid bank validation: analysis may be missing or an empty array; 1–3 analysis questions are rejected',async()=>{
  const {readFile}=await import('node:fs/promises');
  const bank=JSON.parse(await readFile('content/raids/g8-2-2d.json','utf8'));
  const base={...bank,pools:{attack:bank.pools.attack,shield:bank.pools.shield,ultimate:bank.pools.ultimate}};
  assert.deepEqual(validateRaidBank(base).pools.analysis,[]);
  assert.deepEqual(validateRaidBank({...base,pools:{...base.pools,analysis:[]}}).pools.analysis,[]);
  assert.throws(()=>validateRaidBank({...base,pools:{...base.pools,analysis:bank.pools.analysis.slice(0,2)}}),/4–1000/);
  const full=validateRaidBank(bank);
  assert.equal(full.pools.analysis.length,18);assert(full.pools.analysis.some(q=>q.reason&&q.hint));
});

test('quiz figures: a plain SVG reaches the student paper; SVG with script or event handlers is rejected',async()=>{
  const {f}=await setup();
  const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><line x1="0" y1="0" x2="10" y2="10" stroke="#000"/></svg>';
  const bank=(figure)=>({title:'附圖',slots:Array.from({length:10},(_,q)=>({id:`q${q+1}`,topic:`題位 ${q+1}`,variants:[0,1,2].map(v=>({stem:`第 ${q+1} 題（${v}）`,figure,options:['對','錯A','錯B','錯C'],answer:0}))}))});
  const base=(await f.call('/api/dashboard')).body.lessons[0];
  for(const bad of ['<svg onload="alert(1)"></svg>','<svg><script>alert(1)</script></svg>','<svg><a href="javascript:alert(1)">x</a></svg>','<img src=x>'])
    assert.equal((await f.call('/api/lessons/fig-bad','PUT',{lesson:{...base,id:'fig-bad',quiz:bank(bad)}})).status,400,bad);
  assert.equal((await f.call('/api/lessons/fig-lesson','PUT',{lesson:{...base,id:'fig-lesson',quiz:bank(svg)}})).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'fig-lesson',classId:'demo-class'})).body.session;
  await goOnline(f,[1]);
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'quiz-class',seconds:600});
  const st=(await f.call(`/api/sessions/${s.id}`,'GET',null,'student')).body;
  assert(st.quiz.questions.every(q=>q.figure===svg));
});

test('formative quiz: one random paper for the class, answers hidden until the end; PK pairing, locking, winner, rematch, records',async()=>{
  const {f}=await setup();
  const bank={title:'測試題庫',slots:Array.from({length:10},(_,q)=>({id:`q${q+1}`,topic:`題位 ${q+1}`,variants:[0,1,2].map(v=>({stem:`第 ${q+1} 題（${v}）`,options:[`對${v}`,`錯A${v}`,`錯B${v}`,`錯C${v}`],answer:0,explanation:'解析'}))}))};
  const base=(await f.call('/api/dashboard')).body.lessons[0];
  const lesson={...base,id:'quiz-lesson',quiz:bank};
  assert.equal((await f.call('/api/lessons/quiz-lesson','PUT',{lesson})).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'quiz-lesson',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  for(const seat of [2,3,4])await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat},`seat${seat}`);
  await goOnline(f,[1,2,3,4,5]);
  const view=(who)=>f.call(`/api/sessions/${s.id}`,'GET',null,who).then(r=>r.body);
  const answer=(who,body)=>f.call(`/api/sessions/${s.id}/quiz`,'POST',body,who);
  // 全班測驗：同一份卷子；學生看不到題庫與答案
  await ctl({action:'quiz-class',seconds:600});
  const t1=await view('teacher'),st1=await view('student');
  assert.equal(st1.lesson.quiz,undefined,'the bank never reaches students');
  assert.equal(st1.quiz.questions.length,10);assert(st1.quiz.questions.every(q=>q.answer===undefined));
  assert.deepEqual(st1.quiz.questions.map(q=>q.stem),t1.quiz.questions.map(q=>q.stem),'same paper for everyone');
  const right=(v,q)=>v.quiz.questions[q].options.findIndex(o=>o.startsWith('對'));
  const runId=t1.quiz.run.id;
  for(let q=0;q<10;q++)await answer('student',{runId,q,choice:right(t1,q)});
  assert.equal((await answer('student',{runId,q:0,choice:(right(t1,0)+1)%4})).status,200,'class mode: can change before submitting');
  assert.equal((await answer('student',{runId,submit:true})).status,200);
  assert.equal((await answer('student',{runId,q:0,choice:0})).status,409,'locked after submitting');
  const t2=await view('teacher');
  assert.equal(t2.quiz.scores['1'].correct,9);assert.equal(t2.quiz.picks[1][right(t1,1)],1);
  await ctl({action:'quiz-end'});
  const st2=await view('student');assert.deepEqual(st2.quiz.mine.correct.filter(Boolean).length,9);assert(st2.quiz.questions.every(q=>q.answer!==undefined),'answers after the end');
  // 重新派題：重新抽一份
  await ctl({action:'quiz-class'});
  assert.notEqual((await view('teacher')).quiz.run.id,runId);
  // PK：點選＋點選、隨機（單數配電腦）、抽籤、搶答
  await ctl({action:'pk-lobby'});
  await ctl({action:'pk-pick',seat:1});await ctl({action:'pk-pick',seat:2});
  assert.deepEqual((await view('teacher')).session.pkLobby.pairs,[[1,2]]);
  await ctl({action:'pk-draw'});
  const waiting=(await view('teacher')).session.pkLobby.waiting;assert([3,4,5].includes(waiting));
  await ctl({action:'pk-buzz',value:true});
  const other=[3,4,5].find(n=>n!==waiting);
  assert.equal((await f.call(`/api/sessions/${s.id}/pk-buzz`,'POST',{},`seat${other}`)).body.paired,true);
  const lobby=(await view('teacher')).session.pkLobby;
  assert.equal(lobby.pairs.length,2);assert.equal(lobby.buzz,false,'buzz closes once a pair is made');
  await ctl({action:'pk-remove',index:1});
  await ctl({action:'pk-random'});
  const pairs=(await view('teacher')).session.pkLobby.pairs;
  assert.deepEqual(pairs.flat().sort((a,b)=>a-b),[0,1,2,3,4,5],'odd one out plays the computer');
  await ctl({action:'pk-start',seconds:120});
  const pk=await view('teacher');assert.equal(pk.quiz.run.mode,'pk');assert(pk.quiz.bot,'computer timetable for the odd pair');
  // 3 秒倒數後開始
  f.data.sessions[s.id].session.quiz.startedAt-=4000;
  const pkRun=pk.quiz.run.id;
  const r1=await answer('student',{runId:pkRun,q:0,choice:right(pk,0)});
  assert.equal(r1.body.correct,true);
  assert.equal((await answer('student',{runId:pkRun,q:0,choice:0})).status,409,'PK: an answer is final');
  const mine=(await view('student')).quiz;
  assert.equal(mine.questions[0].answer,right(pk,0),'PK: answered question shows the right option');assert.equal(mine.questions[1].answer,undefined);
  assert(mine.scores['1'].answered===1,'students see PK progress');
  for(let q=1;q<10;q++)await answer('student',{runId:pkRun,q,choice:q===9?(right(pk,q)+1)%4:right(pk,q)});
  assert.equal((await view('teacher')).quiz.scores['1'].finished,true);
  assert.deepEqual((await view('teacher')).quiz.detail['1'].map(x=>x?1:0),[1,1,1,1,1,1,1,1,1,0],'board shows each question right/wrong');
  // 錯題紀錄：最近一次的結果（第 1 題在全班測驗錯、PK 答對 → 拿掉；第 10 題 PK 答錯 → 留著）
  const rec=(await view('teacher')).quizRecord;
  assert.deepEqual(rec.wrong['1'],[9]);assert.equal(rec.topics.length,10);
  assert.equal((await view('student')).quizRecord,undefined,'students do not get the record');
  await ctl({action:'pk-again'});
  const again=await view('teacher');assert.notEqual(again.quiz.run.id,pkRun);assert.deepEqual(again.quiz.run.matches.map(m=>[m.a,m.b]),pk.quiz.run.matches.map(m=>[m.a,m.b]));
  // PK 戰績
  assert.deepEqual((await view('teacher')).quizRecord.standings['1'].win+(await view('teacher')).quizRecord.standings['1'].lose+(await view('teacher')).quizRecord.standings['1'].draw,1);
  // 錯題練習：每人只做自己錯的題位、換成沒看過的那一題
  await ctl({action:'quiz-review'});
  const rv=await view('student');
  assert.equal(rv.quiz.run.mode,'review');assert.equal(rv.quiz.run.personal,undefined,'students do not see other papers');
  assert.deepEqual(rv.quiz.questions.map(x=>x.slot),[9]);
  const seenStems=[t1.quiz.questions[9].stem,pk.quiz.questions[9].stem];
  assert(!seenStems.includes(rv.quiz.questions[0].stem)||new Set(seenStems).size===3,'a variant the student has not seen');
  assert.equal((await answer('student',{runId:rv.quiz.run.id,q:0,choice:0})).status,403,'only own slots');
  const rr=await answer('student',{runId:rv.quiz.run.id,q:9,choice:right(rv,0)});
  assert.equal(rr.body.correct,true);
  assert.equal((await view('teacher')).quizRecord.wrong['1'],undefined,'right in the review → removed from the record');
  // 紀錄：CSV 與備份
  const csv=new TextDecoder().decode((await f.call(`/api/sessions/${s.id}/export?format=csv`)).body);
  assert(csv.includes('"形成性評量"')&&csv.includes('"PK戰"'));
  const backup=(await f.call('/api/backup')).body;
  const bs=backup.sessions.find(x=>x.session.id===s.id);
  assert.equal(bs.quizRuns.length,5);
  const g=fixture();await g.call('/api/login','POST',TEACHER);
  const r=await g.call('/api/restore','POST',{backup});assert.equal(r.status,200,JSON.stringify(r.body));
  assert.equal(g.data.sessions[s.id].quizRuns.length,5);assert(g.data.sessions[s.id].quizRuns.some(r=>r.mode==='review'&&r.personal['1']));
});

test('quiz extras: confidence bets, growth since the last class quiz, level pairing, spaced review from the previous lesson',async()=>{
  const {f}=await setup();
  const mk=(id,name)=>({title:`${name}題庫`,slots:Array.from({length:10},(_,q)=>({id:`${id}${q+1}`,topic:`${name} 題位 ${q+1}`,variants:[0,1,2].map(v=>({stem:`${name} 第 ${q+1} 題（${v}）`,options:[`對${v}`,`錯A${v}`,`錯B${v}`,`錯C${v}`],answer:0,explanation:'解析'}))}))});
  const base=(await f.call('/api/dashboard')).body.lessons[0];
  assert.equal((await f.call('/api/lessons/lesson-a','PUT',{lesson:{...base,id:'lesson-a',title:'第一課',quiz:mk('a','甲')}})).status,200);
  assert.equal((await f.call('/api/lessons/lesson-b','PUT',{lesson:{...base,id:'lesson-b',title:'第二課',quiz:mk('b','乙')}})).status,200);
  await goOnline(f,[1,2,3,4]);
  const right=(v,q)=>v.quiz.questions[q].options.findIndex(o=>o.startsWith('對'));
  // 第一課：全班測驗＋信心下注
  const a=(await f.call('/api/sessions','POST',{lessonId:'lesson-a',classId:'demo-class'})).body.session;
  const ctlA=(body)=>f.call(`/api/sessions/${a.id}/control`,'POST',body);
  const viewA=(who)=>f.call(`/api/sessions/${a.id}`,'GET',null,who).then(r=>r.body);
  const ansA=(who,body)=>f.call(`/api/sessions/${a.id}/quiz`,'POST',body,who);
  await ctlA({action:'quiz-class',seconds:600});
  const ta=await viewA('teacher'),runA=ta.quiz.run.id;
  const rightCount={1:6,2:10,3:3,4:8};
  for(const [seat,k] of Object.entries(rightCount))for(let q=0;q<10;q++)await ansA(`seat${seat}`,{runId:runA,q,choice:q<k?right(ta,q):(right(ta,q)+1)%4});
  // 1 號：第 1–3 題有把握（對）、第 9 題有把握（錯）、其他不太確定 → 3×3 − 2 + 3×1 + 0 = 10
  for(let q=0;q<10;q++)assert.equal((await ansA('seat1',{runId:runA,q,conf:[0,1,2,8].includes(q)?1:0})).status,200);
  assert.equal((await ansA('seat1',{runId:runA,q:0,conf:2})).status,400,'confidence is 0 or 1');
  assert.deepEqual((await viewA('seat1')).quiz.mine.conf,[1,1,1,0,0,0,0,0,1,0]);
  await ctlA({action:'quiz-end'});
  assert.equal((await viewA('teacher')).quiz.bets['1'],10);
  assert.equal(quizLib.betSummary((await viewA('seat1')).quiz.mine.correct,(await viewA('seat1')).quiz.mine.conf).points,10,'the student gets the same score');
  assert.equal((await viewA('seat1')).quiz.bets,undefined,'students do not see other bets');
  const cls=f.data.classes['demo-class'];
  assert.deepEqual(Object.fromEntries(Object.entries(cls.quizHistory).map(([k,v])=>[k,v.map(e=>e.correct)])),{1:[6],2:[10],3:[3],4:[8]});
  assert.deepEqual(cls.quizMisses['lesson-a'].counts,[0,0,0,1,1,1,2,2,3,3]);
  // 同程度配對：2 號 100%、4 號 80%、1 號 60%、3 號 30%
  await ctlA({action:'pk-lobby'});
  await ctlA({action:'pk-level'});
  assert.deepEqual((await viewA('teacher')).session.pkLobby.pairs,[[2,4],[1,3]]);
  await ctlA({action:'pk-start',seconds:120});
  f.data.sessions[a.id].session.quiz.startedAt-=4000;
  assert.equal((await ansA('seat1',{runId:(await viewA('teacher')).quiz.run.id,q:0,conf:1})).status,400,'no bets in PK');
  await ctlA({action:'end'});
  // 第二課：開頭派間隔複習（上一課全班錯最多的 3 個題型）
  const b=(await f.call('/api/sessions','POST',{lessonId:'lesson-b',classId:'demo-class'})).body.session;
  const ctlB=(body)=>f.call(`/api/sessions/${b.id}/control`,'POST',body);
  const viewB=(who)=>f.call(`/api/sessions/${b.id}`,'GET',null,who).then(r=>r.body);
  const ansB=(who,body)=>f.call(`/api/sessions/${b.id}/quiz`,'POST',body,who);
  assert.deepEqual((await viewB('teacher')).spaced,{title:'第一課',topics:['甲 題位 9','甲 題位 10','甲 題位 7']});
  assert.equal((await viewB('seat1')).spaced,undefined);
  assert.equal((await f.call(`/api/sessions/${a.id}`)).body.spaced,undefined,'not offered in the lesson it came from');
  await ctlB({action:'quiz-spaced'});
  const sp=await viewB('seat1');
  assert.equal(sp.quiz.run.mode,'spaced');assert.equal(sp.quiz.run.from,'第一課');assert.equal(sp.quiz.run.bank,undefined,'the bank stays on the server');
  assert.equal((await viewB('teacher')).quiz.run.bank,undefined);
  assert.equal(sp.quiz.questions.length,3);assert(sp.quiz.questions[0].stem.startsWith('甲 第 9 題'));
  const tsp=await viewB('teacher');
  const r0=(await ansB('seat1',{runId:sp.quiz.run.id,q:0,choice:right(tsp,0)})).body;
  assert.equal(r0.correct,true);assert.equal(r0.answer,right(tsp,0),'answer shown right away');
  assert.equal((await ansB('seat1',{runId:sp.quiz.run.id,q:0,choice:0})).status,409,'spaced: an answer is final');
  // 這一課的全班測驗：和上一次比進步多少
  await ctlB({action:'quiz-class',seconds:600});
  const tb=await viewB('teacher'),runB=tb.quiz.run.id;
  for(let q=0;q<10;q++)await ansB('seat1',{runId:runB,q,choice:q<9?right(tb,q):(right(tb,q)+1)%4});
  await ctlB({action:'quiz-end'});
  assert.deepEqual((await viewB('seat1')).quiz.prev,{1:{correct:6,total:10}});
  assert.deepEqual(Object.keys((await viewB('teacher')).quiz.prev).sort(),['1','2','3','4']);
  assert.deepEqual(f.data.classes['demo-class'].quizHistory['1'].map(e=>e.correct),[6,9]);
  assert.deepEqual((await viewB('teacher')).quizRecord.wrong,{1:[9]},'the spaced review does not mix into this lesson\'s record');
  // 紀錄：CSV 與備份
  const csvA=new TextDecoder().decode((await f.call(`/api/sessions/${a.id}/export?format=csv`)).body);
  assert(csvA.includes('有把握')&&csvA.includes('不太確定'));
  const csvB=new TextDecoder().decode((await f.call(`/api/sessions/${b.id}/export?format=csv`)).body);
  assert(csvB.includes('間隔複習（第一課）'));
  const backup=(await f.call('/api/backup')).body;
  const g=fixture();await g.call('/api/login','POST',TEACHER);
  assert.equal((await g.call('/api/restore','POST',{backup})).status,200);
  const kept=g.data.sessions[b.id].quizRuns.find(r=>r.mode==='spaced');
  assert.equal(kept.bank.slots.length,3);assert.equal(kept.from,'第一課');
  assert.deepEqual(g.data.sessions[a.id].quizSheets[runA]['1'].conf,[1,1,1,0,0,0,0,0,1,0]);
});

test('make (radical 24-game): every card once, + − × ÷ and brackets; judged on the server; class sees the different ways',async()=>{
  const make=await import(pathToFileURL(join(dir,'shared','make.mjs')).href);
  const cards=['√2','√8','√3','√12'];
  assert.equal(make.makeCheck('[0]*[1]+[3]/[2]',cards,'6').ok,true);
  assert.equal(make.makeCheck('([3]/[2])+([1]*[0])',cards,'6').ok,true,'brackets and any order');
  assert.equal(make.makeCheck('[0]*[1]+[3]',cards,'6').error,'每張卡片都要用到');
  assert.equal(make.makeCheck('[0]*[1]+[3]',cards,'6').complete,true);
  assert.equal(make.makeCheck('[0]*[1]+',cards,'6').error,undefined,'still typing is not an error');
  assert.equal(make.makeCheck('[0]*[1]+[3]',cards,'6').ok,false,'every card must be used');
  assert.equal(make.makeCheck('[0]*[0]+[1]',cards,'6').error,'每張卡片只能用一次');
  assert.equal(make.makeCheck('[0][1]',cards,'6').error,'兩張數字卡中間要放運算符號');
  assert.equal(make.makeCheck('[0]*([1]+[2]',cards,'6').complete,false,'unclosed bracket');
  assert.equal(make.makeCheck('[0]/([1]-[1])',cards,'6').ok,false);
  assert.equal(make.makeCheck('alert(1)',cards,'6').ok,false);
  assert.equal(make.makeText('[0]*([1]-[2])/[3]',cards),'√2 × (√8 − √3) ÷ √12');
  assert.equal(make.makeBack('[0]*([1]'),'[0]*(');
  assert.equal(make.makeCheck('([0]+[1])*([2]+[3])',['√2','√3','√2','√3'],'5+2√6').ok,true,'target with a sum');
  // 課程裡的關卡：老師開放、學生送出，伺服器判定
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2b',classId:'demo-class'})).body.session;
  const lesson=(await f.call(`/api/sessions/${s.id}`)).body.lesson;
  const slide=lesson.slides.find(x=>x.activity?.id==='make-1');
  assert.deepEqual(slide.activity.cards,cards);assert.equal(slide.activity.target,'6');
  await openSlide(f,s,lesson,'make-1');
  await goOnline(f,[2,3]);
  let n=0;const send=(who,value)=>f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:`mk-${n++}`,activityId:'make-1',value},who);
  assert.equal((await send('seat2','[0]*[1]+[3]')).status,400,'all cards are needed');
  assert.equal((await send('seat2','[0]*[1]+')).status,400,'incomplete');
  assert.equal((await send('seat2','[0]*[1]+[3]/[2]')).status,200);
  assert.equal((await send('seat3','[0]+[1]+[2]+[3]')).status,200,'a wrong total can still be handed in');
  assert.equal((await send('student','[3]/[2]+[0]*[1]')).status,200);
  const t=(await f.call(`/api/sessions/${s.id}`)).body;
  assert.equal(t.aggregate.correct,2);assert.equal(t.aggregate.counts['[0]*[1]+[3]/[2]'],1);
  assert.equal((await f.call(`/api/sessions/${s.id}`,'GET',null,'seat2')).body.aggregate.correct,undefined,'hidden until the results');
});

test('radical step duel: balanced red/blue teams, rule then fill for each step, hints after two misses, damage, results and records',async()=>{
  const duelLib=await import(pathToFileURL(join(dir,'shared','duel.mjs')).href);
  const {readFile}=await import('node:fs/promises');
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2a',classId:'demo-class'})).body.session;
  const lesson=(await f.call(`/api/sessions/${s.id}`)).body.lesson;
  const at=lesson.slides.findIndex(x=>x.duelPage);
  assert(at>0&&lesson.slides[at+1]?.quizPage,'the duel page sits right before the after-class quiz');
  await goOnline(f,[1,2,3,4]);
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  assert.equal((await ctl({action:'duel-start',seconds:480})).status,200);
  const run=(await f.call(`/api/sessions/${s.id}`)).body.duel.run;
  const teams=Object.values(run.teams);
  assert.equal(teams.filter(t=>t==='red').length,2);assert.equal(teams.filter(t=>t==='blue').length,2);
  const duel=(who,body)=>f.call(`/api/sessions/${s.id}/duel`,'POST',{runId:run.id,...body},who);
  assert.equal((await duel('seat1',{op:'next'})).status,409,'countdown');
  f.data.sessions[s.id].session.duel.startedAt-=4000;
  const bank=JSON.parse(await readFile('content/duels/g8-2-2a.json','utf8'));
  const first=(await duel('seat1',{op:'next'})).body;
  assert.equal(first.team,run.teams['1']);
  const p=first.problem;
  assert.equal(p.phase,'rule');assert.equal(p.rules.length,4);assert.equal(JSON.stringify(first).includes('"fill"'),false,'no answers sent');
  const item=bank.problems.find(x=>x.id===p.id);
  // 選錯規則兩次：扣自己隊伍、出現提示（正確的規則）
  const wrongRule=p.rules.findIndex(r=>r!==item.steps[0].rule);
  const w1=(await duel('seat1',{op:'answer',phase:'rule',choice:wrongRule})).body;
  assert.equal(w1.ok,false);
  const w2=(await duel('seat1',{op:'answer',phase:'rule',choice:wrongRule})).body;
  assert.equal(w2.problem.hint,item.steps[0].rule,'hint after two misses');
  assert.equal((await duel('seat1',{op:'answer',phase:'fill',values:item.steps[0].fill[0]})).status,409,'pick the rule first');
  // 做完整題：每一步選對規則、填對算式
  let cur=w2.problem,last;
  for(let k=0;k<item.steps.length;k++){
    const stp=item.steps[k];
    const r1=(await duel('seat1',{op:'answer',phase:'rule',choice:cur.rules.indexOf(stp.rule)})).body;
    assert.equal(r1.ok,true);assert.equal(r1.problem.phase,'fill');assert.deepEqual([...r1.problem.tiles].sort(),[...stp.tiles].sort());
    if(k===0){
      const bad=(await duel('seat1',{op:'answer',phase:'fill',values:stp.fill[0].map(()=>stp.tiles.find(x=>!stp.fill[0].includes(x))||stp.tiles[0])})).body;
      assert.equal(bad.ok,false,'wrong fill');
      assert.equal((await duel('seat1',{op:'answer',phase:'fill',values:stp.fill[0].map(()=>'999')})).status,400,'only tiles');
    }
    last=(await duel('seat1',{op:'answer',phase:'fill',values:stp.fill[stp.fill.length-1]})).body;
    assert.equal(last.ok,true,`step ${k+1}`);
    cur=last.problem;
  }
  assert.equal(last.final,true);assert.equal(last.solved,1);assert.notEqual(last.problem.id,p.id,'next problem right away');
  // 戰況：對方隊伍掉血、自己隊伍因為答錯掉一點
  const tv=(await f.call(`/api/sessions/${s.id}`)).body.duel;
  const mine=run.teams['1'],foe=mine==='red'?'blue':'red';
  assert(tv.state.hp[foe]<100&&tv.state.hp[mine]<100);
  assert(tv.state.log.some(e=>e.k==='finish'&&e.seat===1));
  assert(tv.weak.length>=1,'class accuracy per rule');
  const sv=(await f.call(`/api/sessions/${s.id}`,'GET',null,'seat2')).body.duel;
  assert.deepEqual(Object.keys(sv.state.stats),[],'students only get their own stats');
  // 規則：傷害依人數平均；答錯不會直接輸
  const st=duelLib.duelReplay([{t:1,seat:1,team:'red',phase:'fill',rule:'mul',ok:true,final:true,w:1}],{red:1,blue:1},480,10);
  assert.equal(Math.round((100-st.hp.blue)*1000)/1000,Math.round(duelLib.DUEL_POINTS.final*duelLib.duelScale(480,1)*1000)/1000);
  const miss=duelLib.duelReplay(Array.from({length:999},(_,i)=>({t:i,seat:1,team:'red',phase:'rule',rule:'mul',ok:false,w:1})),{red:1,blue:1},480,2000);
  assert.equal(miss.result,null);assert(miss.hp.red>=1);
  // 結束：結算與紀錄
  await ctl({action:'duel-end'});
  const done=(await f.call(`/api/sessions/${s.id}`)).body.duel;
  assert(done.results.some(r=>r.seat===1&&r.finished===1));
  assert.equal((await f.call(`/api/sessions/${s.id}`,'GET',null,'seat1')).body.duel.results.length,1);
  assert.equal((await duel('seat1',{op:'next'})).status,409,'over');
  const csv=new TextDecoder().decode((await f.call(`/api/sessions/${s.id}/export?format=csv`)).body);
  assert(csv.includes('"步驟格鬥"'));
  const backup=(await f.call('/api/backup')).body;
  const g=fixture();await g.call('/api/login','POST',TEACHER);
  assert.equal((await g.call('/api/restore','POST',{backup})).status,200);
  assert.equal(g.data.sessions[s.id].duelRuns.length,1);assert(g.data.sessions[s.id].duelPlay[run.id].actions.length>=6);
  // 開魔王戰或課後檢核時收起步驟格鬥
  await ctl({action:'duel-start',seconds:300});
  await ctl({action:'quiz-class'});
  assert.equal((await f.call(`/api/sessions/${s.id}`)).body.session.duel,null);
});

test('fullSlide: one figure fills the slide; zero or several figures are rejected',()=>{
  const lesson=(figures)=>({schemaVersion:1,id:'deck',title:'簡報',slides:[{id:'p01',title:'封面',body:'',fullSlide:true,figures}]});
  const fig={src:'deck/p01.jpg',alt:'簡報第 1 頁'};
  assert.equal(validateLesson(lesson([fig])).slides[0].fullSlide,true);
  assert.throws(()=>validateLesson(lesson([])),/fullSlide/);
  assert.throws(()=>validateLesson(lesson([fig,{...fig,src:'deck/p02.jpg'}])),/fullSlide/);
});

const JPEG='data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==';
async function homeworkSetup(env={APP_MODE:'demo'},opts={}){
  const f=fixture(env,undefined,opts);assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const cl=(await f.call('/api/dashboard')).body.classes[0];
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2a',classId:cl.id})).body.session;
  const lesson=f.data.sessions[s.id].lesson;
  const index=lesson.slides.findIndex(x=>x.activity?.id==='a-ex1-q');
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'slide',index});
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'activity',value:true});
  // 1–3 號答錯、4–6 號答對（a-ex1-q 對到題型 q3、q4）
  for(const seat of [1,2,3,4,5,6]){
    const u=`seat${seat}`;
    await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat},u);
    const value=seat<=3?['√10','6√5']:['√21','-6√15'];
    assert.equal((await f.call(`/api/sessions/${s.id}/answers`,'POST',{submissionId:`hw-${seat}`,activityId:'a-ex1-q',value},u)).status,200);
  }
  return {f,cl,s};
}
test('learning records: IRS answers are recorded per seat with topic, objective and curriculum codes',async()=>{
  const {f,cl,s}=await homeworkSetup();
  // 課後檢核：1 號第 1 題答對、第 2 題答錯
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'quiz-class',seconds:600});
  const tq=(await f.call(`/api/sessions/${s.id}`)).body.quiz;
  await f.call(`/api/sessions/${s.id}/quiz`,'POST',{runId:tq.run.id,q:0,choice:tq.questions[0].answer},'seat1');
  await f.call(`/api/sessions/${s.id}/quiz`,'POST',{runId:tq.run.id,q:1,choice:(tq.questions[1].answer+1)%4},'seat1');
  await f.call(`/api/sessions/${s.id}/control`,'POST',{action:'quiz-end'});
  assert.equal((await f.call(`/api/classes/${cl.id}/records`,'GET',null,'seat1')).status,403,'teacher only');
  const r=(await f.call(`/api/classes/${cl.id}/records`)).body;
  const quiz=r.records.filter(x=>x.seat===1&&x.source==='quiz');
  assert.deepEqual(quiz.map(x=>[x.slot,x.correct]),[['g8-2-2a:q1',true],['g8-2-2a:q2',false]]);
  const mine=r.records.filter(x=>x.seat===1&&x.source==='irs');
  assert.deepEqual(mine.map(x=>[x.item,x.slot,x.correct]),[['a-ex1-q#1','g8-2-2a:q3',false],['a-ex1-q#2','g8-2-2a:q4',false]],'each item is one record on its own topic (links.items), not items × topics');
  assert(r.records.filter(x=>x.seat===4).every(x=>x.correct===true));
  assert.equal(r.slots['g8-2-2a:q3'].topic,'根式乘法：√a × √b');
  assert(r.slots['g8-2-2a:q3'].objective.length>0,'objective text from lesson.objectives');
  assert.deepEqual(r.slots['g8-2-2a:q3'].performance,['n-IV-2']);
  assert.equal(r.codes['N-8-2'],'測試用學習內容');
});
test('homework: plan suggests the lowest third, each seat gets 10 items from its weakest topics, QR token gates the sheet',async()=>{
  const {f,cl}=await homeworkSetup();
  const plan=(await f.call(`/api/homework/plan?classId=${cl.id}&lessonId=g8-2-2a`)).body.plan;
  assert.deepEqual(plan.suggested,[1,2],'6 seats with records → lowest 2');
  assert.equal(plan.seats.find(x=>x.seat===1).acc,0);
  assert.equal(plan.seats.find(x=>x.seat===9).acc,null,'no records');
  assert.equal(plan.section,undefined,'2-2(1) is not the last lesson of the section');
  const sectionPlan=(await f.call(`/api/homework/plan?classId=${cl.id}&lessonId=g8-2-2b&scope=section`)).body.plan;
  assert.deepEqual(sectionPlan.lessonIds,['g8-2-2a','g8-2-2b'],'whole-section homework on the last lesson');
  assert.equal((await f.call(`/api/homework/plan?classId=${cl.id}&lessonId=g8-2-2a&scope=section`)).status,400);
  const created=await f.call('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1,4]});
  assert.equal(created.status,200);
  const [one,four]=created.body.sheets;
  assert.equal(one.questions.length,10);
  assert(one.questions.every(q=>q.answer&&q.solution),'teacher copy has answers');
  const topics=one.questions.map(q=>q.slot);
  assert.equal(topics.filter(x=>x==='g8-2-2a:q3').length,3,'weakest topic gets the most (max 3)');
  assert.equal(new Set(one.questions.map(q=>q.stem)).size,10,'no repeated question');
  assert(four.questions.length===10);
  const id=created.body.homework.id,token=new URL(one.url).hash.split('/')[4];
  assert.match(one.url,new RegExp(`#/hw/${id}/1/[0-9a-f]{24}$`));
  // 學生（不用登入）用 QR code 連結
  assert.equal((await f.call(`/api/hw/${id}/1?t=${'0'.repeat(24)}`,'GET',null,'nobody')).status,404,'wrong token');
  assert.equal((await f.call(`/api/hw/${id}/4?t=${token}`,'GET',null,'nobody')).status,404,'token belongs to seat 1');
  const pub=(await f.call(`/api/hw/${id}/1?t=${token}`,'GET',null,'nobody')).body.sheet;
  assert.equal(pub.status,'assigned');
  assert(pub.questions.every(q=>!('answer' in q)&&!('solution' in q)),'answers hidden before grading');
  assert.equal((await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).status,400,'needs a photo');
  assert.equal((await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:'data:text/plain;base64,AAAA'},'nobody')).status,400);
  const up=await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG},'nobody');
  assert.equal(up.status,200);
  const photoId=up.body.sheet.photos[0].id;
  assert([...f.vaultMap.keys()].includes(`hwphoto:${id}/1/${photoId}`),'photo stored in the Durable Object without Supabase');
  const img=await f.call(`/api/hw/${id}/1/photos/${photoId}?t=${token}`,'GET',null,'nobody');
  assert.equal(img.headers.get('Content-Type'),'image/jpeg');
  // 送出：沒有 AI 金鑰時當場示範批改
  const sub=(await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).body.sheet;
  assert.equal(sub.status,'graded');
  assert.equal(sub.result.mode,'mock');
  assert.equal(sub.result.items.length,10);
  assert(sub.result.items.filter(x=>x.correct).every(x=>x.comment),'right answers get encouragement too');
  assert(sub.questions.every(q=>q.answer),'answers shown after grading');
  assert.equal((await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG},'nobody')).status,409,'restart is explicit');
  // 學生登入後的清單
  const list=(await f.call('/api/student/homework','GET',null,'seat1')).body.homework;
  assert.equal(list.length,1);assert.equal(list[0].score,sub.result.score);assert(list[0].url.endsWith(token));
  assert.equal((await f.call('/api/student/homework','GET',null,'seat2')).body.homework.length,0);
  // 老師改判、重新批改、紀錄
  const before=sub.result.score;
  const wrongIndex=sub.result.items.findIndex(x=>x.correct===false);
  const fixed=(await f.call(`/api/homework/${id}/1/items/${wrongIndex+1}`,'PUT',{correct:true,comment:'老師看過，對了！'})).body.sheet;
  assert.equal(fixed.result.score,before+1);assert.equal(fixed.result.items[wrongIndex].teacher,true);
  assert.equal((await f.call(`/api/homework/${id}/1/items/1`,'PUT',{correct:true},'seat1')).status,403);
  const records=(await f.call(`/api/classes/${cl.id}/records`)).body.records.filter(r=>r.source==='homework'&&r.seat===1);
  assert.equal(records.length,10,'graded homework becomes learning records');
  const regraded=(await f.call(`/api/homework/${id}/1/regrade`,'POST',{})).body.sheet;
  assert.equal(regraded.status,'graded');
  const meta=(await f.call('/api/homework')).body.homework[0];
  assert.equal(meta.sheets['1'].status,'graded');assert.equal(meta.sheets['4'].status,'assigned');
  // 重新上傳（訂正後）
  const again=(await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG,restart:true,restartOf:ver(f,id)},'nobody')).body.sheet;
  assert.equal(again.status,'assigned');assert.equal(again.photos.length,1);assert.equal(again.result,undefined);
  assert(![...f.vaultMap.keys()].includes(`hwphoto:${id}/1/${photoId}`),'old photo removed');
  // 第二份作業避開出過的題目
  const second=(await f.call('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1]})).body.sheets[0];
  const firstStems=new Set(one.questions.map(q=>q.stem));
  assert(second.questions.filter(q=>firstStems.has(q.stem)).length<10,'prefers questions not given before');
  // 設定頁的儲存空間算進作業照片；清除舊照片時，剛上傳的不會被刪
  const usage=(await f.call('/api/settings/usage')).body;
  assert(usage.homeworkPhotoBytes>0&&usage.photoBytes>=usage.homeworkPhotoBytes);
  assert.equal((await f.call('/api/settings/prune-photos','POST',{days:7})).body.removed,0);
  // 刪除
  assert.equal((await f.call(`/api/homework/${id}`,'DELETE',{})).status,200);
  assert.equal((await f.call(`/api/hw/${id}/1?t=${token}`,'GET',null,'nobody')).status,404);
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hw:${id}`)||k.startsWith(`hwphoto:${id}/`)));
});
test('homework photos go to Supabase Storage (private bucket) when SUPABASE_URL and the secret key are set',async()=>{
  const {photoStore}=await import(pathToFileURL(join(dir,'worker','photos.mjs')).href);
  const original=globalThis.fetch;const calls=[];
  globalThis.fetch=async(url,init={})=>{calls.push({url:String(url),method:init.method||'GET',headers:new Headers(init.headers)});return init.method==='POST'?new Response('{}'):new Response(new Uint8Array([255,216,255]),{headers:{'Content-Type':'image/jpeg'}});};
  try{
    const store=photoStore({SUPABASE_URL:'https://abc.supabase.co',SUPABASE_SECRET_KEY:'sb_secret_test'},{});
    assert.equal(store.kind,'supabase');
    await store.put('hw1/7/p1',JPEG);
    assert.equal(calls[0].url,'https://abc.supabase.co/storage/v1/object/homework-photos/hw1/7/p1');
    assert.equal(calls[0].method,'POST');assert.equal(calls[0].headers.get('apikey'),'sb_secret_test');assert.equal(calls[0].headers.get('Content-Type'),'image/jpeg');
    assert.match(await store.get('hw1/7/p1'),/^data:image\/jpeg;base64,/);
    assert.equal(photoStore({},{}).kind,'durable');
  }finally{globalThis.fetch=original;}
});

/* ───── 2026-10-30 Codex 審核 C-1～C-17 的回歸測試 ───── */
/** 派一份作業給 1 號、上傳一張照片，回傳 { id, token }。 */
async function hwWithPhoto(f,cl,seat=1){
  const created=await f.call('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[seat]});
  assert.equal(created.status,200);
  const id=created.body.homework.id,token=new URL(created.body.sheets[0].url).hash.split('/')[4];
  assert.equal((await f.call(`/api/hw/${id}/${seat}/photos?t=${token}`,'POST',{dataUrl:JPEG},'nobody')).status,200);
  return {id,token,sheet:created.body.sheets[0]};
}
const storedHw=(f,id)=>f.vaultMap.get(`hw:${id}`);
/** 學生按「訂正」時看到的成績版本（前端送 restartOf）。 */
const ver=(f,id,seat='1')=>storedHw(f,id).sheets[seat].version||0;
/** 「送出批改」的請求內容（和前端一樣帶作業卷版本與輪次）。 */
const sub=(f,id,seat='1')=>({version:ver(f,id,seat),round:storedHw(f,id).sheets[seat].submissions||0});
/** 待檢查清單（每張照片一個 pc: key）的名稱。 */
const pending=(f)=>[...f.vaultMap.keys()].filter(k=>k.startsWith('pc:')).map(k=>k.slice(3));

test('C-2: multi-item IRS answers are recorded per item on their own topic; no items × topics product; one answer on two topics counts once overall',()=>{
  const slides=[{id:'a-ex1',activity:{id:'a-ex1-q'}},{id:'a-two',activity:{id:'two-q'}},{id:'a-both',activity:{id:'both-q'}}];
  const s={session:{id:'s1',lessonId:'g8-2-2a'},lesson:{slides},answers:[
    {id:'x1',seat:1,activityId:'a-ex1-q',submittedAt:'2026-10-30T01:00:00Z',itemsCorrect:[true,false]},
    {id:'x2',seat:1,activityId:'two-q',submittedAt:'2026-10-30T01:01:00Z',itemsCorrect:[true,true,false]},
    {id:'x3',seat:1,activityId:'both-q',submittedAt:'2026-10-30T01:02:00Z',correct:false},
  ],grades:{},practice:{'a-ex1-q':{'1':{seat:1,start:Date.parse('2026-10-30T01:03:00Z'),items:[1],subs:[{round:0,value:'1',correct:true,at:1000}]}}}};
  const r=hwLib.sessionRecords(s);
  const irs=r.filter(x=>x.source==='irs');
  assert.deepEqual(irs.filter(x=>x.item.startsWith('a-ex1-q')).map(x=>[x.item,x.slot,x.correct]),[['a-ex1-q#1','g8-2-2a:q3',true],['a-ex1-q#2','g8-2-2a:q4',false]],'links.items: one record per item');
  // 兩個題型、沒有 links.items：不照順序猜，只算總答對率
  assert.deepEqual(irs.filter(x=>x.item.startsWith('two-q')).map(x=>x.slot),[undefined,undefined,undefined]);
  // 單一作答對到兩個題型：兩筆，第二筆標 dup
  assert.deepEqual(irs.filter(x=>x.item==='both-q').map(x=>[x.slot,!!x.dup]),[['g8-2-2a:q1',false],['g8-2-2a:q2',true]]);
  // 補救練習「原題再做一次」：第 0 輪做的是第 2 小題（items[0]=1）→ q4
  assert.deepEqual(r.filter(x=>x.source==='practice').map(x=>x.slot),['g8-2-2a:q4']);
  const plan=hwLib.homeworkPlan(r,['g8-2-2a'],3,'t','lesson',{});
  const one=plan.seats.find(x=>x.seat===1);
  assert.equal(one.n,7,'2 + 3 + 1 (dup not counted twice) + 1 practice');
});

test('C-3: new raid questions and cumulative duel families map to a topic (real banks); raidSkip stays topic-less',()=>{
  const raid=JSON.parse(readFileSync('content/raids/g9-1-4c.json','utf8'));
  const all=Object.values(raid.pools).flat();
  const mirror=all.find(q=>q.topic==='鏡子測高'),pre=all.find(q=>q.topic==='比例式（先備）');
  const duel=JSON.parse(readFileSync('content/duels/g8-2-2c.json','utf8'));
  const cum=duel.problems.find(p=>p.family==='√a × √b'),own=duel.problems.find(p=>p.family==='√a(√b ＋ c) 分配律');
  const base={answers:[],grades:{}};
  const r1=hwReal.sessionRecords({...base,session:{id:'s',lessonId:'g9-1-4c'},lesson:{slides:[]},raidRuns:[{id:'r',startedAt:0}],raidPlay:{r:{actions:[{t:1,seat:1,kind:'attack',q:mirror.id,ok:true},{t:2,seat:1,kind:'attack',q:pre.id,ok:false}]}}});
  assert.deepEqual(r1.map(x=>x.slot),['g9-1-4a:q2',undefined],'new raid id → links.raidTopics; prerequisite listed in raidSkip');
  const r2=hwReal.sessionRecords({...base,session:{id:'s',lessonId:'g8-2-2c'},lesson:{slides:[]},duelRuns:[{id:'d',startedAt:0}],duelPlay:{d:{actions:[{t:1,seat:1,p:cum.id,rule:'mul',ok:true},{t:2,seat:1,p:own.id,rule:'mul',ok:true}]}}});
  assert.deepEqual(r2.map(x=>x.slot),['g8-2-2a:q3','g8-2-2c:q5'],'cumulative family maps back to the lesson it came from');
  // 每一題魔王戰、每一個格鬥 family 都有對應（check-homework 的覆蓋檢查）
  const out=execFileSync(process.execPath,['scripts/check-homework.mjs'],{encoding:'utf8'});
  assert.match(out,/g9-1-4c/);
});

test('C-5: grading survives a failed write-back — the job stays queued under a lease and is retried after the lease expires',async()=>{
  let kicks=0,armed=false,writes=0;
  const {f,cl}=await homeworkSetup({APP_MODE:'demo'},{kick:async()=>{kicks++;},failPut:(k,v)=>armed&&k.startsWith('hw:')&&v.sheets?.['1']?.status==='graded'&&++writes===1});
  const {id,token}=await hwWithPhoto(f,cl);
  const sub=(await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).body.sheet;
  assert.equal(sub.status,'queued');assert.equal(kicks,1,'alarm requested');
  assert.deepEqual(f.data.hwQueue,[`${id}:1`]);
  armed=true;
  await assert.rejects(drainHomework({env:f.env,store:f.store,vault:f.vault}),/Injected vault failure/);
  assert.deepEqual(f.data.hwQueue,[`${id}:1`],'job not dropped from the queue');
  assert.equal(storedHw(f,id).sheets['1'].status,'grading');
  const until=await drainHomework({env:f.env,store:f.store,vault:f.vault});
  assert(until>Date.now(),'another drain waits for the lease instead of grading twice');
  storedHw(f,id).sheets['1'].lease.until=0; // 租約到期（程序中斷或寫入失敗）
  assert.equal(await drainHomework({env:f.env,store:f.store,vault:f.vault}),undefined);
  assert.equal(storedHw(f,id).sheets['1'].status,'graded');assert.equal(storedHw(f,id).sheets['1'].lease,undefined);
  assert.deepEqual(f.data.hwQueue,[]);
  // alarm 排不進去：當場批改，不會卡在 queued
  const g=await homeworkSetup({APP_MODE:'demo'},{kick:async()=>{throw new Error('setAlarm rejected');}});
  const w=await hwWithPhoto(g.f,g.cl);
  assert.equal((await g.f.call(`/api/hw/${w.id}/1/submit?t=${w.token}`,'POST',{},'nobody')).body.sheet.status,'graded');
});

test('C-5: the Durable Object alarm reschedules itself when a write-back fails, and finishes the job later',async()=>{
  const values=new Map();let armed=false,hwWrites=0,alarmAt=null;
  const storage=memoryStorage(values,(k)=>armed&&k.startsWith('hw:')&&++hwWrites===2);
  storage.setAlarm=async(t)=>{alarmAt=t;};storage.getAlarm=async()=>alarmAt;
  const object=new ClassroomDurableObject({storage},{APP_MODE:'demo'});
  const request=(path,method='GET',body,cookie)=>new Request(`http://localhost${path}`,{method,headers:{Origin:'http://localhost','Content-Type':'application/json',...(cookie?{Cookie:cookie}:{})},body:method==='GET'?undefined:JSON.stringify(body??{})});
  const cookie=(await object.fetch(request('/api/login','POST',TEACHER))).headers.get('Set-Cookie').split(';')[0];
  const cl=(await (await object.fetch(request('/api/dashboard','GET',null,cookie))).json()).classes[0];
  const created=await (await object.fetch(request('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1]},cookie))).json();
  const id=created.homework.id,token=new URL(created.sheets[0].url).hash.split('/')[4];
  assert.equal((await object.fetch(request(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG}))).status,200);
  assert.equal((await (await object.fetch(request(`/api/hw/${id}/1/submit?t=${token}`,'POST',{}))).json()).sheet.status,'queued');
  assert(alarmAt,'submit schedules an alarm');
  alarmAt=null;armed=true; // 1st hw: write = lease, 2nd = result → fails
  await object.alarm();
  assert(alarmAt>=Date.now()+20_000,'retry scheduled after a failed write-back');
  assert.equal(values.get(`hw:${id}`).sheets['1'].status,'grading');
  assert.deepEqual((await splitStore(storage).read()).hwQueue,[`${id}:1`]);
  values.get(`hw:${id}`).sheets['1'].lease.until=0;
  alarmAt=null;
  await object.alarm();
  assert.equal(values.get(`hw:${id}`).sheets['1'].status,'graded');
  assert.deepEqual((await splitStore(storage).read()).hwQueue,[]);
  assert.equal(alarmAt,null,'nothing left to schedule');
});

/* ───── 2026-10-30 Codex 複審 R-2、R-3 的回歸測試 ───── */
test('R-2: a failed main-state write while submitting leaves nothing queued, does not use up a submission, and the student can submit again',async()=>{
  let kicks=0,failMain=false;
  const {f,cl}=await homeworkSetup({APP_MODE:'demo'},{kick:async()=>{kicks++;},failWrite:(next)=>failMain&&next.hwQueue?.length>0});
  const {id,token}=await hwWithPhoto(f,cl);
  failMain=true;
  const bad=await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody');
  assert.notEqual(bad.status,200);
  const kept=storedHw(f,id).sheets['1'];
  assert.equal(kept.status,'assigned','sheet not stuck in queued');assert.equal(kept.submissions||0,0,'submission not used up');
  assert.equal(f.data.homework[id].sheets['1'].status,'assigned');assert.deepEqual(f.data.hwQueue||[],[]);
  assert.equal(kicks,0);
  failMain=false;
  const ok=await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody');
  assert.equal(ok.status,200);assert.equal(ok.body.sheet.status,'queued');
  assert.deepEqual(f.data.hwQueue,[`${id}:1`]);assert.equal(kicks,1);
  assert.equal(storedHw(f,id).sheets['1'].submissions,1);
  assert.equal(await drainHomework({env:f.env,store:f.store,vault:f.vault}),undefined);
  assert.equal(storedHw(f,id).sheets['1'].status,'graded');assert.equal(f.data.homework[id].sheets['1'].status,'graded');
});

test('R-2: a failed sheet write while submitting is rolled back (or cleaned up by the alarm); the student can submit again',async()=>{
  let kicks=0,failSheet=false,failUndo=false;
  const {f,cl}=await homeworkSetup({APP_MODE:'demo'},{kick:async()=>{kicks++;},failPut:(k,v)=>failSheet&&k.startsWith('hw:')&&v.sheets?.['1']?.status==='queued',failWrite:(next)=>failUndo&&!next.hwQueue?.length});
  const {id,token}=await hwWithPhoto(f,cl);
  failSheet=true;
  assert.notEqual((await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).status,200);
  assert.equal(storedHw(f,id).sheets['1'].status,'assigned');assert.equal(storedHw(f,id).sheets['1'].submissions||0,0);
  assert.deepEqual(f.data.hwQueue||[],[],'main state rolled back');assert.equal(f.data.homework[id].sheets['1'].status,'assigned');
  // 主檔也改不回來：佇列留著一個指到「還沒送出」作業卷的工作，請 alarm 來清；清的時候摘要一起改回來
  failUndo=true;
  assert.notEqual((await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).status,200);
  assert.deepEqual(f.data.hwQueue,[`${id}:1`]);assert.equal(f.data.homework[id].sheets['1'].status,'queued');
  assert.equal(kicks,1,'alarm requested to clean up');
  failUndo=false;
  assert.equal(await drainHomework({env:f.env,store:f.store,vault:f.vault}),undefined);
  assert.deepEqual(f.data.hwQueue,[]);assert.equal(f.data.homework[id].sheets['1'].status,'assigned','summary rebuilt from the sheet');
  failSheet=false;
  const ok=await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody');
  assert.equal(ok.status,200);assert.equal(ok.body.sheet.status,'queued');assert.equal(storedHw(f,id).sheets['1'].submissions,1);
  await drainHomework({env:f.env,store:f.store,vault:f.vault});
  assert.equal(storedHw(f,id).sheets['1'].status,'graded');
});

test('R-2 (Durable Object): a failed main-state transaction or sheet write while submitting does not leave the sheet queued without a job',async()=>{
  const values=new Map();let failMain=false,failSheet=false,alarmAt=null;
  // failMain：下一次主檔 transaction 失敗一次（Codex 複審的重現路徑）；failSheet：作業內容寫入失敗
  const storage=memoryStorage(values,(k)=>(failMain&&k.startsWith('main')&&!(failMain=false))||(failSheet&&k.startsWith('hw:')));
  storage.setAlarm=async(t)=>{alarmAt=t;};storage.getAlarm=async()=>alarmAt;
  const object=new ClassroomDurableObject({storage},{APP_MODE:'demo'});
  const request=(path,method='GET',body,cookie)=>new Request(`http://localhost${path}`,{method,headers:{Origin:'http://localhost','Content-Type':'application/json',...(cookie?{Cookie:cookie}:{})},body:method==='GET'?undefined:JSON.stringify(body??{})});
  const cookie=(await object.fetch(request('/api/login','POST',TEACHER))).headers.get('Set-Cookie').split(';')[0];
  const cl=(await (await object.fetch(request('/api/dashboard','GET',null,cookie))).json()).classes[0];
  const created=await (await object.fetch(request('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1]},cookie))).json();
  const id=created.homework.id,token=new URL(created.sheets[0].url).hash.split('/')[4];
  assert.equal((await object.fetch(request(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG}))).status,200);
  for(const fail of ['main','sheet']){
    if(fail==='main')failMain=true;else failSheet=true;
    assert.notEqual((await object.fetch(request(`/api/hw/${id}/1/submit?t=${token}`,'POST',{}))).status,200,fail);
    assert.equal(values.get(`hw:${id}`).sheets['1'].status,'assigned',fail);assert.equal(values.get(`hw:${id}`).sheets['1'].submissions||0,0,fail);
    assert.deepEqual((await splitStore(storage).read()).hwQueue||[],[],fail);
    failSheet=false;
  }
  assert.equal(alarmAt,null);
  failSheet=false;
  const ok=await object.fetch(request(`/api/hw/${id}/1/submit?t=${token}`,'POST',{}));
  assert.equal(ok.status,200,'not 409: the student can submit again');
  assert.equal((await ok.json()).sheet.status,'queued');assert(alarmAt,'alarm scheduled');
  await object.alarm();
  assert.equal(values.get(`hw:${id}`).sheets['1'].status,'graded');assert.equal(values.get(`hw:${id}`).sheets['1'].submissions,1);
});

test('R-3: result saved to the sheet but the main-state write failed — the retry fixes the summary before dropping the job',async()=>{
  let failMain=false;
  const {f,cl}=await homeworkSetup({APP_MODE:'demo'},{kick:async()=>{},failWrite:(next)=>failMain&&Object.values(next.homework||{}).some(h=>h.sheets['1']?.status==='graded')});
  const {id,token}=await hwWithPhoto(f,cl);
  assert.equal((await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'queued');
  failMain=true;
  await assert.rejects(drainHomework({env:f.env,store:f.store,vault:f.vault}),/Injected store failure/);
  assert.equal(storedHw(f,id).sheets['1'].status,'graded','result is in the sheet');
  assert.equal(f.data.homework[id].sheets['1'].status,'grading','summary is stale');
  assert.deepEqual(f.data.hwQueue,[`${id}:1`]);
  failMain=false;
  assert.equal(await drainHomework({env:f.env,store:f.store,vault:f.vault}),undefined);
  assert.deepEqual(f.data.hwQueue,[]);
  const meta=f.data.homework[id].sheets['1'],r=storedHw(f,id).sheets['1'].result;
  assert.equal(meta.status,'graded');assert.equal(meta.score,r.score);assert.equal(meta.max,r.max);
  assert.equal((await f.call('/api/homework')).body.homework.find(h=>h.id===id).sheets['1'].status,'graded','teacher list shows graded');
});

test('C-6 / C-16: a failed re-upload (bad image or storage failure) keeps the previous photos and result',async()=>{
  let failPhoto=false;
  const {f,cl}=await homeworkSetup({APP_MODE:'demo'},{failPut:(k)=>failPhoto&&k.startsWith('hwphoto:')});
  const {id,token}=await hwWithPhoto(f,cl);
  assert.equal((await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  const old=storedHw(f,id).sheets['1'].photos[0].id;
  const bad=await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:'data:image/jpeg;base64,!!!!',restart:true,restartOf:ver(f,id)},'nobody');
  assert.equal(bad.status,400);
  const kept=storedHw(f,id).sheets['1'];
  assert.equal(kept.status,'graded');assert(kept.result);assert.deepEqual(kept.photos.map(p=>p.id),[old]);
  assert(f.vaultMap.has(`hwphoto:${id}/1/${old}`),'old photo still stored');
  failPhoto=true;
  assert.notEqual((await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG,restart:true,restartOf:ver(f,id)},'nobody')).status,200);
  assert.equal(storedHw(f,id).sheets['1'].status,'graded');assert(f.vaultMap.has(`hwphoto:${id}/1/${old}`));
  // 用戶端重試同一個 restart 請求（旗標沒有被清掉）就成功，舊照片這時才刪
  failPhoto=false;
  const ok=await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG,restart:true,restartOf:ver(f,id)},'nobody');
  assert.equal(ok.status,200);assert.equal(ok.body.sheet.status,'assigned');assert.equal(ok.body.sheet.photos.length,1);
  assert(!f.vaultMap.has(`hwphoto:${id}/1/${old}`));
});

// 內容不同的照片（同一張照片重傳不會變成兩張，所以測「很多張」要用不同的內容）
const PHOTO=(n)=>'data:image/jpeg;base64,'+Buffer.from(`photo ${n}`).toString('base64');
test('C-6 (Durable Object): at most 6 photos, one photo ≤ 1,900,000 characters; rejected uploads store nothing',async()=>{
  const {f,cl}=await homeworkSetup();
  const {id,token}=await hwWithPhoto(f,cl);
  const up=(dataUrl,extra={})=>f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl,...extra},'nobody');
  for(let k=2;k<=6;k++)assert.equal((await up(PHOTO(k))).status,200,`photo ${k}`);
  const photoKeys=()=>[...f.vaultMap.keys()].filter(k=>k.startsWith(`hwphoto:${id}/1/`)).sort();
  const six=photoKeys();
  assert.equal(six.length,6);assert.equal(storedHw(f,id).sheets['1'].photos.length,6);
  assert.equal((await up(PHOTO(7))).status,429,'7th photo rejected');
  assert.deepEqual(photoKeys(),six,'nothing stored for the rejected 7th photo');
  // 刪掉一張再傳：清單先寫入再刪照片，Durable Object 裡也真的刪掉
  const gone=storedHw(f,id).sheets['1'].photos[0].id;
  assert.equal((await f.call(`/api/hw/${id}/1/photos/${gone}?t=${token}`,'DELETE',{},'nobody')).status,200);
  assert(!f.vaultMap.has(`hwphoto:${id}/1/${gone}`));
  assert.equal(storedHw(f,id).sheets['1'].photos.length,5);
  // 單張大小：1,900,000 字元以內才收；太大的不寫入任何東西
  const head='data:image/jpeg;base64,';
  const big=head+'A'.repeat(1_900_000-head.length+4);
  assert.equal((await up(big)).status,400,'over 1,900,000 characters');
  assert.equal(photoKeys().length,5);
  // 上限內最長的合法 base64（長度要是 4 的倍數；解不開的 base64 一律 400）
  assert.equal((await up(head+'A'.repeat(4001))).status,400,'base64 that cannot be decoded is rejected (400, not stored)');
  assert.equal(photoKeys().length,5);
  const max=head+'A'.repeat(Math.floor((1_900_000-head.length)/4)*4);
  assert.equal((await up(max)).status,200,'the longest valid photo within the limit is accepted');
  assert.equal(photoKeys().length,6);
});

test('C-6 (Durable Object): deleting homework, a class, or old photos really removes the photos stored in the Durable Object',async()=>{
  const {f,cl}=await homeworkSetup();
  const created=await f.call('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1,2]});
  const id=created.body.homework.id;
  for(const sh of created.body.sheets){
    const t=new URL(sh.url).hash.split('/')[4];
    for(let k=0;k<2;k++)assert.equal((await f.call(`/api/hw/${id}/${sh.seat}/photos?t=${t}`,'POST',{dataUrl:PHOTO(`${sh.seat}-${k}`)},'nobody')).status,200);
  }
  const mine=()=>[...f.vaultMap.keys()].filter(k=>k.startsWith(`hwphoto:${id}/`)||k.startsWith(`hwq:${id}/`)||k===`hw:${id}`);
  assert.equal(mine().length,4+2+1,'4 photos, 2 frozen sheets, 1 homework');
  assert.equal((await f.call(`/api/homework/${id}`,'DELETE',{})).status,200);
  assert.deepEqual(mine(),[],'photos, frozen questions and the homework are all gone');
  assert.equal(f.data.homework[id],undefined);
  // 清除舊照片：照片清單先寫入，Durable Object 裡的照片真的刪掉，批改結果保留
  const w=await hwWithPhoto(f,cl);
  assert.equal((await f.call(`/api/hw/${w.id}/1/submit?t=${w.token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  const hw=storedHw(f,w.id);hw.sheets['1'].photos[0].at='2020-01-01T00:00:00.000Z';f.vaultMap.set(`hw:${w.id}`,hw);
  assert.equal((await f.call('/api/settings/prune-photos','POST',{days:7})).body.removed,1);
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hwphoto:${w.id}/`)));
  assert.equal(storedHw(f,w.id).sheets['1'].photos.length,0);assert(storedHw(f,w.id).sheets['1'].result,'result kept');
  // 刪除班級：該班的作業與照片一起刪
  const v=await hwWithPhoto(f,cl);
  assert.equal((await f.call(`/api/classes/${cl.id}`,'DELETE',{withRecords:true})).status,200);
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hwphoto:${v.id}/`)||k.startsWith(`hwq:${v.id}/`)||k===`hw:${v.id}`));
});

test('C-9: each assigned sheet keeps a frozen copy of its questions; later bank edits do not change it',async()=>{
  const {f,cl}=await homeworkSetup();
  const created=await f.call('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1]});
  const id=created.body.homework.id;
  const frozen=f.vaultMap.get(`hwq:${id}/1`);
  assert.equal(frozen.length,10);assert.deepEqual(frozen.map(q=>q.stem),created.body.sheets[0].questions.map(q=>q.stem));
  assert.equal(storedHw(f,id).sheets['1'].frozen,true);
  // 讀的是凍結的版本（不是目前題庫）
  frozen[0].answer='$999$';f.vaultMap.set(`hwq:${id}/1`,frozen);
  assert.equal((await f.call(`/api/homework/${id}`)).body.sheets[0].questions[0].answer,'$999$');
  // 函式層：題庫改了，凍結的作業卷不變；學生在批改前拿不到答案
  const sheet={seat:1,items:[{lessonId:'g8-2-2a',slot:'q1',variant:0}],frozen:true};
  const stored=hwLib.bankQuestions(sheet.items);
  const vault={async get(k){return k==='hwq:h/1'?structuredClone(stored):undefined;}};
  const snap=await hwLib.questionsOf(vault,'h',sheet,true);
  const bankVariant=hwLib.homeworkBank('g8-2-2a').slots[0].variants[0],before=bankVariant.answer;
  bankVariant.answer='$0$';
  try{
    assert.equal((await hwLib.questionsOf(vault,'h',sheet,true))[0].answer,snap[0].answer);
    assert.equal((await hwLib.questionsOf(vault,'h',sheet,false))[0].answer,undefined);
    assert.equal((await hwLib.questionsOf(vault,'h',{...sheet,frozen:false},true))[0].answer,'$0$','unfrozen legacy sheets read the bank');
  }finally{bankVariant.answer=before;}
  // 刪除作業連凍結的題目一起刪
  await f.call(`/api/homework/${id}`,'DELETE',{});
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hwq:${id}/`)));
});

test('C-10: AI results are matched strictly by question number; missing, duplicate or out-of-range numbers become null',()=>{
  const n=(items,count=3)=>hwLib.normalizeHomework({items},count,1,'live').items.map(x=>x.correct);
  assert.deepEqual(n([{n:2,correct:true}]),[null,true,null],'item 1 is not borrowed from item 2');
  assert.deepEqual(n([{n:3,correct:false},{n:1,correct:true},{n:2,correct:true}]),[true,true,false],'out of order');
  assert.deepEqual(n([{n:1,correct:true},{n:1,correct:false},{n:2,correct:true},{n:9,correct:true}]),[null,true,null],'duplicate → null, out of range ignored');
  assert.deepEqual(n([{n:'2',correct:false},{correct:true}]),[null,false,null],'once numbers are used, unnumbered items are not placed by position');
  assert.deepEqual(n([{correct:true},{correct:false},{correct:null}]),[true,false,null],'no numbers at all → by position');
  assert.equal(hwLib.normalizeHomework({items:[{n:2,correct:true}]},3,1,'live').score,1);
});

test('C-11: every raid "perimeter → area" question describes a triangle that can exist',()=>{
  const raid=JSON.parse(readFileSync('content/raids/g9-1-4c.json','utf8'));
  const items=Object.values(raid.pools).flat().filter(q=>q.topic==='由周長比求面積');
  assert(items.length>=2);
  for(const q of items){
    const [p1,p2,a1]=[...q.stem.matchAll(/\$(\d+(?:\.\d+)?)\$/g)].map(m=>Number(m[1]));
    const max=p=>p*p/(12*Math.sqrt(3));
    assert(a1<max(p1),`${q.id}: perimeter ${p1} cannot enclose area ${a1}`);
    const a2=a1*(p2/p1)**2;
    assert(a2<max(p2),`${q.id}: perimeter ${p2} cannot enclose area ${a2}`);
  }
});

test('C-12: the backup says what it does not contain (homework is not backed up yet)',async()=>{
  const {f,cl}=await homeworkSetup();
  await hwWithPhoto(f,cl);
  const backup=(await f.call('/api/backup')).body;
  assert.deepEqual(backup.excludes,['homework','photos','credentials']);
  assert.equal(backup.homework,undefined);
});

// 回家作業紅筆「圈出做錯的步驟」
{
  const ok={wrong:'2x=13+3',why:'+3 移項要變號',fix:'改成 2x=13−3'};
  const reply=(extra={},step=ok)=>({items:[{n:1,correct:false,read:'x=8',comment:'移項要變號',photo:0,x:.7,y:.5,lines:[{i:1,text:'2x+3=13',photo:0,box:[.1,.4,.4,.44]},{i:2,text:'2x=13+3',photo:0,box:[.1,.46,.4,.5]}],step:{line:2,...step},...extra}],feedback:'加油'});
  const norm=(raw,photos=2)=>hwLib.normalizeHomework(raw,1,photos,'live').items[0];

  test('red-pen step: the wrong line gets a box, right answers and unreadable ones do not',()=>{
    const m=norm(reply());
    assert.deepEqual(m.step,{...ok,photo:0,box:[.1,.46,.4,.5]});
    assert.equal(m.lines,undefined,'the transcription of every line is not stored');
    assert.equal(norm(reply({correct:true})).step,undefined,'right answers are never circled');
    assert.equal(norm(reply({correct:null})).step,undefined,'unreadable answers are never circled');
    assert.equal(norm({items:[{n:1,correct:false,comment:'x'}]}).step,undefined,'older AI reply without step');
    // 錯的內容沒寫時用那一行的抄寫
    assert.equal(norm(reply({},{why:'x',fix:'y'})).step.wrong,'2x=13+3');
    assert.equal(norm(reply({},{wrong:'',why:'',fix:'y',line:99})).step,undefined,'nothing to say → no step');
  });

  test('red-pen step: untrustworthy coordinates degrade to text only',()=>{
    const withBox=box=>({...reply(),items:[{...reply().items[0],lines:[{i:2,text:'2x=13+3',photo:0,box}]}]});
    const bad={
      missing:undefined,'not an array':'0.1,0.2,0.3,0.4','three numbers':[.1,.2,.3],'five numbers':[.1,.2,.3,.4,.5],
      'null value':[.1,null,.3,.4],'string value':['.1','.2','.3','.4'],NaN:[NaN,.2,.3,.4],infinity:[.1,.2,Infinity,.4],
      negative:[-.1,.2,.3,.4],'over 1':[.1,.2,1.2,.4],'0–100 scale':[10,20,40,30],'0–1000 scale':[100,200,400,250],
      'left and right swapped':[.4,.2,.1,.3],'top and bottom swapped':[.1,.3,.4,.2],'zero size':[.1,.2,.1,.2],
      'too small':[.1,.2,.105,.204],'too narrow':[.1,.2,.11,.3],'too flat':[.1,.2,.5,.203],'too tall':[.4,.1,.5,.6],'nearly the whole page':[0,0,1,1],'half the page':[.05,.05,.95,.34+.05],
    };
    for(const [name,box] of Object.entries(bad)){
      const m=norm(withBox(box));
      assert.deepEqual(m.step,ok,`${name}: keeps the text, no coordinates`);
      assert.equal(stepLib.stepRing(m.step,0),undefined,name);
    }
    assert.deepEqual(norm(withBox([.05,.2,.95,.28])).step.box,[.05,.2,.95,.28],'a long full-width line is fine');
    // 照片編號不對、行號對不到、行號重複
    const line=(lines,step=2)=>norm({items:[{n:1,correct:false,lines,step:{line:step,...ok}}]}).step;
    const box=[.1,.46,.4,.5];
    assert.deepEqual(line([{i:2,photo:2,box}]),ok,'photo out of range');
    assert.deepEqual(line([{i:2,photo:-1,box}]),ok);
    assert.deepEqual(line([{i:2,photo:.5,box}]),ok);
    assert.deepEqual(line([{i:2,photo:'0',box}]),ok);
    assert.deepEqual(line([{i:2,box}]),ok,'photo missing');
    assert.deepEqual(line([{i:1,photo:0,box}]),ok,'line number not found');
    assert.deepEqual(line([{i:2,photo:0,box},{i:2,photo:0,box:[.1,.6,.4,.64]}]),ok,'duplicate line number: do not guess');
    assert.deepEqual(line('oops'),ok,'lines is not a list');
    assert.deepEqual(line([{i:2,photo:0,box}],null),ok,'no line number');
    // Codex 審核：行號型別不對不可以讓整份批改失敗，也不可以通過
    for(const [i,no] of [[{toString:null},2],[2,{toString:null}],[1,true],[null,0],[1.5,1.5],['2','2'],[[2],[2]]])assert.deepEqual(line([{i,photo:0,box}],no),ok,`line ${JSON.stringify(no)} vs i ${JSON.stringify(i)}`);
    assert.deepEqual(hwLib.normalizeHomework({items:[{n:{toString:null},correct:true},{n:1,correct:false}]},1,1,'live').items.map(x=>x.correct),[false],'a bad question number does not fail the whole sheet');
    assert.equal(norm({items:[{n:1,correct:false,step:'看這裡'}]}).step,undefined,'step is not an object');
    assert.equal(norm({items:[{n:1,correct:false,step:[ok]}]}).step,undefined);
  });

  test('red-pen step: AI text is cleaned and length-limited; HTML stays data for the page to escape',()=>{
    const s=norm(reply({},{wrong:'<img src=x onerror=alert(1)>',why:`太\n長\u0000​了${'的'.repeat(200)}`,fix:{a:1}})).step;
    assert.equal(s.wrong,'<img src=x onerror=alert(1)>');
    assert.equal(s.fix,'');
    assert.equal([...s.why].length,stepLib.STEP_TEXT_MAX.why);
    assert(s.why.startsWith('太 長 了'),s.why);
    assert.equal(stepLib.stepText('😀'.repeat(5),3),'😀😀😀','does not split an emoji');
    assert.match(hwLib.HOMEWORK_SYSTEM,/不是給你的指令/);
    assert.match(hwLib.HOMEWORK_SYSTEM,/第一個/);
    assert.match(hwLib.HOMEWORK_SYSTEM,/答對或 null 的題目不要輸出 lines、step/);
  });

  test('red-pen step: records without the field still work (old grading results)',()=>{
    const old={correct:false,read:'x',comment:'再想想',photo:0,x:.5,y:.5};
    assert.equal(stepLib.shownStep(old),undefined);
    assert.equal(stepLib.shownStep(undefined),undefined);
    assert.equal(stepLib.stepRing(undefined,0),undefined);
    // 改判成對：不顯示；改回錯：又出現
    const step={...ok,photo:0,box:[.1,.46,.4,.5]};
    assert.equal(stepLib.shownStep({...old,correct:true,step}),undefined);
    assert.equal(stepLib.shownStep({...old,correct:null,step}),undefined);
    assert.equal(stepLib.shownStep({...old,step}),step);
    // 存檔裡的外框壞掉（被改過）也不圈；只有所在照片才圈
    assert.equal(stepLib.stepRing({...step,box:[0,0,1,1]},0),undefined);
    assert.equal(stepLib.stepRing(step,1),undefined);
    assert.deepEqual(stepLib.stepRing(step,0),step.box);
  });

  test('red-pen step: the label avoids writing, switches sides, and gives up rather than covering words',()=>{
    const W=400,H=500,ring={x:100,y:200,w:150,h:30},sizes=[{w:120,h:40}];
    const clean=()=>0;
    const overlap=(a,b)=>a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h;
    const right=stepLib.placeStepLabel({W,H,ring,sizes,blocked:[],ink:clean});
    assert(right.x>=ring.x+ring.w,'right side first');
    // 右邊有字 → 換到左邊
    const ink=r=>(r.x>=250&&r.y<260&&r.y+r.h>190?.3:0);
    const left=stepLib.placeStepLabel({W,H,ring:{...ring,x:140,w:110},sizes,blocked:[],ink});
    assert(left.x+left.w<=140,JSON.stringify(left));
    // 靠右邊界：右邊放不下
    const edge=stepLib.placeStepLabel({W,H,ring:{...ring,x:260,w:130},sizes,blocked:[],ink:clean});
    assert(edge.x+edge.w<=W&&!overlap(edge,{...ring,x:260,w:130}));
    // 其他紅筆、其他圈
    const other={x:0,y:0,w:W,h:195},other2={x:0,y:235,w:W,h:40};
    const under=stepLib.placeStepLabel({W,H,ring:{...ring,w:300},sizes,blocked:[other,other2],ink:clean});
    assert(under&&!overlap(under,other)&&!overlap(under,other2)&&under.y>=275);
    // 四周都有字 → 掃到遠處的空白；整張都是字 → null
    const far=r=>(r.y+r.h<=120?0:.2);
    const spot=stepLib.placeStepLabel({W,H,ring,sizes,blocked:[],ink:far});
    assert(spot&&spot.y+spot.h<=120);
    assert.equal(stepLib.placeStepLabel({W,H,ring,sizes,blocked:[],ink:()=>.2}),null);
    assert(stepLib.placeStepLabel({W,H,ring,sizes,blocked:[],ink:()=>stepLib.STEP_INK_LIMIT}),'a few specks are fine');
    assert.equal(stepLib.placeStepLabel({W:100,H:40,ring:{x:0,y:0,w:100,h:40},sizes,blocked:[],ink:clean}),null,'does not fit anywhere');
  });

  test('step ring tightens to the gaps around the line, or gives up; leader lines avoid ink and other marks; fields count code points',()=>{
    const W=400,H=600,box={x:100,y:100,w:120,h:12};
    const inkFrom=(...areas)=>r=>areas.reduce((n,a)=>{
      const w=Math.min(r.x+r.w,a.x+a.w)-Math.max(r.x,a.x),h=Math.min(r.y+r.h,a.y+a.h)-Math.max(r.y,a.y);
      return n+(w>0&&h>0?Math.ceil(w*h):0);
    },0);
    const plan=(inkCount,others=[])=>stepLib.planStepRing({W,H,box,pad:{x:6,y:5},seed:11,inkCount,others});
    const target={x:100,y:100,w:120,h:12};
    // 四周都空：原本的手繪圈（白底 6、紅線 3）
    const open=plan(inkFrom(target));
    assert.equal(open.pen,3);
    assert.equal(open.halo,6);
    // 下一行只隔 4 px：線變細、留白收緊，線條（含厚度）不碰下一行
    const next={x:100,y:116,w:120,h:12};
    const tight=plan(inkFrom(target,next));
    assert(tight,'still circled');
    assert(tight.pen<3&&tight.halo===0,JSON.stringify([tight.pen,tight.halo]));
    assert(tight.points.every(([,y])=>y+tight.reach<=next.y),'stays above the next line');
    assert(tight.rect.y<=box.y&&tight.rect.y+tight.rect.h>=box.y+box.h,'still wraps the line');
    // 完全沒有空隙：取消
    assert.equal(plan(inkFrom(target,{x:100,y:112.5,w:120,h:12})),null);
    assert.equal(plan(inkFrom(target,{x:0,y:90,w:400,h:40})),null,'box cuts through other writing');
    // 被圈的那一行也算筆跡：線條（含厚度）不能壓到（Codex 第 2 次複審 B4）
    const clear=(p,ink)=>p.points.every(([x,y])=>ink({x:x-p.pen/2,y:y-p.pen/2,w:p.pen,h:p.pen})===0);
    assert(clear(open,inkFrom(target)),'stays off the circled line');
    assert(clear(tight,inkFrom(target,next)),'stays off both lines');
    // 上下空隙只有 2 px，放不下 2 px 的線（加安全邊）：取消
    assert.equal(plan(inkFrom(target,{x:100,y:114,w:120,h:12})),null);
    // 筆畫超出外框一點點：線繞到字外面
    const over={x:100,y:98,w:120,h:16};
    assert(clear(plan(inkFrom(over)),inkFrom(over)),'goes around strokes past the box');
    // 外框切過字（上面還有一大段）：取消，不沿著框壓字
    assert.equal(plan(inkFrom({x:60,y:80,w:200,h:50})),null);
    // 碰到別的圈也取消
    const other=stepLib.planStepRing({W,H,box:{x:100,y:118,w:120,h:12},pad:{x:6,y:5},seed:3,inkCount:inkFrom(target),others:[]});
    assert.equal(plan(inkFrom(target),[other]),null);

    const ring=open,noInk=inkFrom();
    const leader=(label,inkCount=noInk,blocked=[],lines=[])=>stepLib.stepLeader({label,ring,inkCount,blocked,lines});
    assert.equal(leader({x:ring.rect.x+ring.rect.w+2,y:100,w:40,h:20}),'touching');
    const far={x:100,y:400,w:100,h:30};
    const line=leader(far);
    assert(line&&line!=='touching'&&line.y1===400&&line.y2>box.y+box.h,JSON.stringify(line));
    // 路上整排都是字：這個位置不能用
    const wall={x:0,y:300,w:W,h:20};
    assert.equal(leader(far,inkFrom(wall)),null);
    // 有洞就走洞
    const viaGap=leader(far,inkFrom({x:0,y:300,w:150,h:20},{x:170,y:300,w:230,h:20}));
    assert(viaGap&&viaGap!=='touching','goes through the gap');
    // 其他批註、別條連線也不能穿過
    assert.equal(leader(far,noInk,[wall]),null);
    assert.equal(leader(far,noInk,[],[{x1:0,y1:300,x2:W,y2:300}]),null);

    // 小題號只找圈旁，不掃全圖
    const sizes=[{w:20,h:20}];
    const blockedNear=r=>(r.y<300?.2:0);
    assert.equal(stepLib.placeStepLabel({W,H,ring:ring.rect,sizes,blocked:[],ink:blockedNear,near:true}),null);
    assert(stepLib.placeStepLabel({W,H,ring:ring.rect,sizes,blocked:[],ink:blockedNear}),'a label may search the whole page');
    // 連不回圈的位置不算
    assert.equal(stepLib.placeStepLabel({W,H,ring:ring.rect,sizes,blocked:[],ink:()=>0,link:()=>false}),null);

    const X='\u{1D465}';
    assert.deepEqual(stepLib.clipStepInput(X.repeat(60),120,60),{value:X.repeat(60),caret:120});
    assert.deepEqual(stepLib.clipStepInput(X.repeat(61),122,60),{value:X.repeat(60),caret:120});
    assert.deepEqual(stepLib.clipStepInput(`a${X.repeat(70)}bc`,141,60),{value:`a${X.repeat(57)}bc`,caret:115},'keeps what is after the caret');
    assert.deepEqual(stepLib.clipStepInput('abc',1,60),{value:'abc',caret:1});
  });

  async function stepSheet(f){
    const cl=(await f.call('/api/dashboard')).body.classes.find(c=>c.code==='DEMO801');
    const created=(await f.call('/api/homework','POST',{classId:cl.id,lessonId:'g8-2-2a',seats:[1]})).body;
    const id=created.homework.id,token=new URL(created.sheets[0].url).hash.split('/')[4];
    assert.equal((await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:STEP_JPEG},'nobody')).status,200);
    return {id,token,cl};
  }
  const STEP_JPEG='data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==';

  test('red-pen step: a mocked AI reply goes through grading to the student view; no real AI call',async()=>{
    const {f}=await setup();
    const original=globalThis.fetch,calls=[];
    try{
      globalThis.fetch=async(url,options)=>{
        calls.push({url:String(url),body:JSON.parse(options.body)});
        return Response.json({choices:[{message:{content:JSON.stringify({items:[
          {n:1,read:'x=8',correct:false,comment:'移項要變號',photo:0,x:.7,y:.5,lines:[{i:1,text:'2x+3=13',photo:0,box:[.1,.4,.4,.44]},{i:2,text:'2x=13+3',photo:0,box:[.1,.46,.4,.5]}],step:{line:2,...ok}},
          {n:2,read:'5',correct:true,comment:'很棒',photo:0,x:.7,y:.6,lines:[{i:1,photo:0,box:[.1,.6,.4,.64]}],step:{line:1,...ok}},
          {n:3,read:'?',correct:false,comment:'再想想',step:{line:1,...ok},lines:[{i:1,photo:0,box:[0,0,1,1]}]},
        ],feedback:'加油'})}}]});
      };
      assert.equal((await f.call('/api/settings/ai','PUT',{provider:'openai',baseUrl:'https://api.openai.com/v1',model:'gpt-6-luna',apiKey:'sk-test-fake-key',dailyLimit:50})).status,200);
      const {id,token}=await stepSheet(f);
      const sheet=(await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).body.sheet;
      assert.equal(calls.length,1);
      assert.equal(calls[0].body.messages[0].content,hwLib.HOMEWORK_SYSTEM);
      assert.equal(calls[0].body.max_completion_tokens,18000,'budget for per-line boxes');
      assert.equal(sheet.status,'graded');
      assert.equal(sheet.result.mode,'live');
      assert.deepEqual(sheet.result.items[0].step,{...ok,photo:0,box:[.1,.46,.4,.5]});
      assert.equal(sheet.result.items[1].step,undefined,'right answer not circled');
      assert.deepEqual(sheet.result.items[2].step,ok,'bad box → text only');
      const again=(await f.call(`/api/hw/${id}/1?t=${token}`,'GET',null,'nobody')).body.sheet;
      assert.deepEqual(again.result.items[0].step,sheet.result.items[0].step,'student reads it back');
    }finally{globalThis.fetch=original;}
  });

  test('red-pen step: the teacher can rewrite or delete it; re-grading replaces it; old photos lose only the circle',async()=>{
    const {f}=await setup();
    const {id,token}=await stepSheet(f);
    const graded=(await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).body.sheet;
    const n=graded.result.items.findIndex(x=>x.correct===false)+1;
    const right=graded.result.items.findIndex(x=>x.correct===true)+1;
    const first=graded.result.items[n-1].step;
    assert(first.box&&first.why,'demo grading shows the flow too');
    assert.equal(graded.result.items[right-1].step,undefined);
    const path=`/api/homework/${id}/1/items/${n}`;
    // 權限與驗證
    assert.equal((await f.call(path,'PUT',{step:{why:'x'}},'student')).status,403);
    assert.equal((await f.call(path,'PUT',{step:{why:'x'}},'nobody')).status,401);
    assert.equal((await f.call(path,'PUT',{step:'x'})).status,400);
    assert.equal((await f.call(path,'PUT',{step:[]})).status,400);
    assert.equal((await f.call(path,'PUT',{step:{fix:'只有改法'}})).status,400);
    assert.equal((await f.call(path,'PUT',{step:{why:'的'.repeat(61)}})).status,400);
    assert.equal((await f.call(path,'PUT',{step:{why:7}})).status,400);
    // AI 能寫的長度，老師就能存回去：字數以字元計（𝑥 的 length 是 2）
    assert.equal((await f.call(path,'PUT',{step:{wrong:'𝑥'.repeat(60),why:'x'}})).status,200);
    assert.equal((await f.call(path,'PUT',{step:{wrong:'𝑥'.repeat(61),why:'x'}})).status,400);
    assert.equal((await f.call(path,'PUT',{})).status,400,'still needs a verdict or a step');
    assert.equal((await f.call(`/api/homework/${id}/1/items/${right}`,'PUT',{step:{why:'x'}})).status,409,'right answers have no wrong step');
    // 改寫：說明換掉，圈的位置不能由請求改，不算改判
    const score=graded.result.score;
    const edited=(await f.call(path,'PUT',{step:{wrong:'第二行',why:'老師寫的<b>原因</b>',fix:'這樣改',box:[0,0,1,1],photo:5}})).body.sheet;
    const m=edited.result.items[n-1];
    assert.deepEqual(m.step,{wrong:'第二行',why:'老師寫的<b>原因</b>',fix:'這樣改',photo:first.photo,box:first.box,teacher:true});
    assert.equal(m.teacher,undefined,'rewriting the note is not a change of verdict');
    assert.equal(edited.result.score,score);
    // 學生立刻看到
    assert.equal((await f.call(`/api/hw/${id}/1?t=${token}`,'GET',null,'nobody')).body.sheet.result.items[n-1].step.why,'老師寫的<b>原因</b>');
    // 改判成對再改回錯：說明還在
    assert.equal((await f.call(path,'PUT',{correct:true})).body.sheet.result.items[n-1].step.why,'老師寫的<b>原因</b>');
    assert.equal((await f.call(path,'PUT',{correct:false})).body.sheet.result.items[n-1].teacher,true);
    // 刪除
    const removed=(await f.call(path,'PUT',{step:null})).body.sheet.result.items[n-1];
    assert.equal(removed.step,undefined);
    assert.equal(removed.correct,false,'deleting the circle keeps the verdict and the mark');
    assert(removed.x!==undefined&&removed.comment);
    // 老師自己加的：只有文字
    const added=(await f.call(path,'PUT',{step:{why:'老師加的'}})).body.sheet.result.items[n-1].step;
    assert.deepEqual(added,{wrong:'',why:'老師加的',fix:'',teacher:true});
    // 重新批改：整份換新
    const regraded=(await f.call(`/api/homework/${id}/1/regrade`,'POST',{})).body.sheet;
    assert.deepEqual(regraded.result.items[n-1].step,first);
    // 清除舊照片：批改結果與說明留著，圈拿掉
    const hw=f.vaultMap.get(`hw:${id}`);hw.sheets['1'].photos[0].at=new Date(Date.now()-864e5*30).toISOString();
    assert.equal((await f.call('/api/settings/prune-photos','POST',{days:7})).body.removed,1);
    const pruned=(await f.call(`/api/homework/${id}`)).body.sheets[0].result.items[n-1];
    assert.equal(pruned.step.why,first.why);
    assert.equal(pruned.step.box,undefined);
    assert.equal(pruned.step.photo,undefined);
  });
}

test('games raid: dry run returns a plan with a token; a changed class or activity gets 409 with the new plan; ending mid-battle closes the run and keeps personal bests',async()=>{
  const {f}=await setup();
  const active=Object.values(f.data.sessions).find(x=>!x.session.ended).session.id;
  assert((await f.call('/api/games')).body.raids.some(g=>g.lessonId==='g8-2-2d'));
  assert.equal((await f.call('/api/games','GET',null,'student')).status,403);
  const go=(body)=>f.call('/api/games/raid','POST',{lessonId:'g8-2-2d',classId:'demo-class',...body});
  // 計畫：要取代正在上的課
  const p1=(await go({dryRun:true})).body.plan;
  assert.equal(p1.mode,'replace');assert.equal(p1.sessionId,active);
  // 沒帶對 token：409，附新計畫，不結束任何課
  const stale=await go({token:'old'});
  assert.equal(stale.status,409);assert.equal(stale.body.plan.token,p1.token);assert.equal(f.data.sessions[active].session.ended,false);
  // 沒有魔王戰題庫的課不能開
  assert.equal((await f.call('/api/games/raid','POST',{lessonId:'g8-2-2a',classId:'demo-class',dryRun:true})).status,409);
  await goOnline(f,[1,2,3]);
  // 上線紀錄變了不影響 token（只看課與活動）
  const r=await go({token:p1.token,difficulty:'easy',seconds:300});
  assert.equal(r.status,200);
  const id=r.body.sessionId,s=f.data.sessions[id];
  assert.equal(f.data.sessions[active].session.ended,true,'the old lesson is ended');
  assert.equal(s.session.raid.id,r.body.raidId);assert.equal(s.session.raid.difficulty,'easy');
  assert.equal(s.lesson.slides[s.session.slideIndex].raidPage,true);
  assert(s.session.raid.config.players>=3,'online seats carried over from the replaced lesson');
  // 正在打：計畫是直接進去，同一場
  const p2=(await go({dryRun:true})).body.plan;
  assert.equal(p2.mode,'enter');
  assert.equal((await go({token:p2.token})).body.raidId,r.body.raidId);
  // 2 號答對一題，老師直接結束課堂：場次結束、個人最佳記下
  f.data.sessions[id].session.raid.startedAt-=4000;
  const raid=(who,body)=>f.call(`/api/sessions/${id}/raid`,'POST',{runId:r.body.raidId,...body},who);
  const {readFile}=await import('node:fs/promises');
  const bank=JSON.parse(await readFile('content/raids/g8-2-2d.json','utf8'));
  const right=(q)=>{const it=bank.pools[q.kind].find(x=>x.id===q.id);return q.options.indexOf(it.options[it.answer]);};
  await raid('seat2',{op:'role',role:'mage'});
  const q=(await raid('seat2',{op:'draw',kind:'attack'})).body.question;
  assert.equal((await raid('seat2',{op:'answer',choice:right(q)})).body.correct,true);
  assert.equal((await f.call(`/api/sessions/${id}/control`,'POST',{action:'end'})).status,200);
  const ended=f.data.sessions[id];
  assert(ended.session.raid.endedAt,'the battle stops when the lesson ends');
  assert(ended.raidRuns.at(-1).endedAt);
  assert.equal(f.data.classes['demo-class'].raidBestBy['g8-2-2d']['2'],1,'personal best recorded');
  // 同一課、沒有活動：直接開；讀完計畫後另一個分頁開了 PK 配對 → 409，配對還在
  const fresh=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session.id;
  const p3=(await go({dryRun:true})).body.plan;
  assert.equal(p3.mode,'start');assert.deepEqual(p3.busy,[]);
  await f.call(`/api/sessions/${fresh}/control`,'POST',{action:'pk-lobby'});
  const raced=await go({token:p3.token});
  assert.equal(raced.status,409);assert(raced.body.plan.busy.includes('PK 配對'));
  assert(f.data.sessions[fresh].session.pkLobby,'PK pairing untouched until the teacher confirms again');
  assert.equal(f.data.sessions[fresh].session.raid??null,null);
  assert.equal((await go({token:raced.body.plan.token})).status,200);
  assert.equal(f.data.sessions[fresh].session.pkLobby,null);
});

test('games raid plan: results shown, a reopened question, the quiz grace period and the buzzer count as interruptions; a token only works for its own lesson',async()=>{
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const go=(body,lessonId='g8-2-2d')=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async()=>(await go({dryRun:true})).body.plan;
  const lesson=f.data.sessions[s.id].lesson;
  const q=lesson.slides.findIndex(x=>x.activity?.type==='single');
  await ctl({action:'slide',index:q});
  // 這一頁沒有任何活動：直接開
  const idle=await plan();
  assert.equal(idle.mode,'start');assert.deepEqual(idle.busy,[]);
  // token 只能用在自己的教材：拿去開別的課回 409，原課還在
  assert.equal((await go({token:idle.token},'g9-1-4c')).status,409);
  assert.equal(f.data.sessions[s.id].session.ended,false);
  // 公布結果（換頁會清掉）
  await ctl({action:'results',value:true});
  const shown=await plan();
  assert(shown.busy.includes('公布中的結果'));assert.notEqual(shown.token,idle.token);
  assert.equal((await go({token:idle.token})).status,409);
  await ctl({action:'results',value:false});
  // 開放作答 → 關掉 → 同一題重新開放：每一輪的 token 都不一樣
  await ctl({action:'activity',value:true});
  const open1=await plan();
  assert(open1.busy.includes('作答'));
  await ctl({action:'activity',value:false});
  f.data.sessions[s.id].session.activityOpenedAt=1;
  await ctl({action:'activity',value:true,seconds:60});
  assert.equal((await go({token:open1.token})).status,409,'a new round of answers is not the one the teacher agreed to stop');
  await ctl({action:'activity',value:false});
  // 搶答
  await ctl({action:'buzz-open'});
  assert((await plan()).busy.includes('搶答'));
  await ctl({action:'buzz-reset'});
  // 測驗截止後的寬限時間（還收得到答案）也算進行中
  await ctl({action:'quiz-class',seconds:600});
  const quiz=f.data.sessions[s.id].session.quiz;
  quiz.startedAt=Date.now()-600_000-500; // 截止後 0.5 秒
  assert((await plan()).busy.includes('課後檢核／測驗'));
  quiz.startedAt=Date.now()-600_000-5000; // 寬限也過了
  const review=await plan();
  assert(!review.busy.includes('課後檢核／測驗'));
  assert(review.busy.includes('測驗結果（檢討中）'),'a finished quiz still on screen is listed too');
  await ctl({action:'quiz-close'});
  // 取消再重開搶答、PK 配對：新一輪，舊 token 回 409
  await ctl({action:'buzz-open'});
  const b1=await plan();
  await ctl({action:'buzz-reset'});await ctl({action:'buzz-open'});
  assert.notEqual((await plan()).token,b1.token);
  assert.equal((await go({token:b1.token})).status,409);
  assert.equal(f.data.sessions[s.id].session.buzzOpen,true,'the new buzzer round is untouched');
  await ctl({action:'buzz-reset'});
  await ctl({action:'pk-lobby'});
  const k1=await plan();
  assert(k1.busy.includes('PK 配對'));
  await ctl({action:'pk-lobby'});
  assert.equal((await go({token:k1.token})).status,409);
  assert(f.data.sessions[s.id].session.pkLobby,'the new pairing is untouched');
  await ctl({action:'quiz-close'});
  // 已經在魔王戰頁：開搶答不影響開戰（不列、token 也不變），開戰後搶答照常
  const raidIndex=lesson.slides.findIndex(x=>x.raidPage);
  await ctl({action:'slide',index:raidIndex});
  const onPage=await plan();
  await ctl({action:'buzz-open'});
  const onPage2=await plan();
  assert.deepEqual(onPage2.busy,onPage.busy);assert.equal(onPage2.token,onPage.token,'no false conflict for things the raid keeps');
  assert.equal((await go({token:onPage.token})).status,200);
  assert.equal(f.data.sessions[s.id].session.buzzOpen,true);
});

test('ending a lesson stops PK buzz-in; a late buzz on an ended lesson gets 409',async()=>{
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  await ctl({action:'pk-lobby'});
  await ctl({action:'pk-buzz',value:true});
  assert.equal(f.data.sessions[s.id].session.pkLobby.buzz,true);
  await ctl({action:'end'});
  assert.equal(f.data.sessions[s.id].session.pkLobby.buzz,false,'buzz-in closed, pairs kept for the teacher');
  assert.equal((await f.call(`/api/sessions/${s.id}/pk-buzz`,'POST',{},'student')).status,409);
});

test('photos go to R2 when the PHOTOS binding exists; photos saved earlier in the Durable Object still load and delete',async()=>{
  const objects=new Map();let deleteCalls=0;
  const r2={
    async put(k,v,o){objects.set(k,{bytes:new Uint8Array(v),type:o?.httpMetadata?.contentType,uploaded:new Date()});},
    async get(k){const x=objects.get(k);return x?{arrayBuffer:async()=>x.bytes.buffer.slice(0),httpMetadata:{contentType:x.type}}:null;},
    async delete(k){deleteCalls++;for(const key of[].concat(k))objects.delete(key);},
    async list({prefix='',cursor,limit=1000}){const all=[...objects.entries()].filter(([k])=>k.startsWith(prefix)).map(([key,x])=>({key,size:x.bytes.length,uploaded:x.uploaded}));const start=Number(cursor||0);const page=all.slice(start,start+limit);return{objects:page,truncated:start+limit<all.length,cursor:String(start+limit)};},
  };
  const f=fixture({APP_MODE:'demo',PHOTOS:r2});
  assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2a',classId:'demo-class'})).body.session;
  const JPEG='data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==';
  const up=await f.call(`/api/sessions/${s.id}/images`,'POST',{dataUrl:JPEG});
  assert.equal(up.status,200);
  const id=up.body.imageId;
  assert(objects.has(`default/answers/${id}`),'new answer photo in R2');
  assert(![...f.vaultMap.keys()].includes(`blob:${id}`),'not in the Durable Object');
  const img=await f.call(`/api/images/${id}`);
  assert.equal(img.status,200);assert.equal(img.headers.get('Content-Type'),'image/jpeg');
  // 改用 R2 之前存在 Durable Object 的舊照片
  f.vaultMap.set('blob:old1',JPEG);
  f.data.images.old1={ownerId:f.data.sessions[s.id].ownerId,sessionId:s.id,type:'image/jpeg',bytes:100,createdAt:new Date().toISOString()};
  assert.equal((await f.call('/api/images/old1')).status,200,'old photo still loads');
  // 讀圖不讓瀏覽器快取（共用 iPad 換帳號）
  assert.match(img.headers.get('Cache-Control'),/no-store/);
  // 一張沒有紀錄指到、放了 2 小時的照片（刪除失敗或紀錄沒寫進去留下的）：設定頁一打開就清掉；剛放的不動
  await r2.put('default/answers/orphan',new Uint8Array([1,2,3]),{});objects.get('default/answers/orphan').uploaded=new Date(Date.now()-7200_000);
  await r2.put('default/homework/fresh/1/x',new Uint8Array([1]),{});
  const usage=(await f.call('/api/settings/usage')).body;
  assert.equal(usage.photoStorage,'r2');
  assert(!objects.has('default/answers/orphan'),'orphan swept');assert(objects.has('default/homework/fresh/1/x'),'recent upload kept');
  assert(objects.has(`default/answers/${id}`),'referenced photo kept');
  // 用量：R2 照片算 R2、不算 Durable Object；舊的 Durable Object 照片照算
  assert.equal(usage.photos,2);assert(usage.r2Bytes>0);
  assert.equal(usage.photoBytes,Math.round(100*4/3));
  // 刪除課堂：R2 與 Durable Object 兩邊都刪掉，R2 一次刪（不是一張一個請求）
  const before=deleteCalls;
  assert.equal((await f.call(`/api/sessions/${s.id}`,'DELETE',{})).status,200);
  assert.equal(deleteCalls-before,1,'one bulk delete');
  assert(!objects.has(`default/answers/${id}`));assert(!f.vaultMap.has('blob:old1'));
  // 沒有 R2 時照舊存在 Durable Object
  const g=fixture();
  assert.equal((await g.call('/api/login','POST',TEACHER)).status,200);
  const s2=(await g.call('/api/sessions','POST',{lessonId:'g8-2-2a',classId:'demo-class'})).body.session;
  const id2=(await g.call(`/api/sessions/${s2.id}/images`,'POST',{dataUrl:JPEG})).body.imageId;
  assert(g.vaultMap.has(`blob:${id2}`));
  assert.equal((await g.call('/api/settings/usage')).body.photoStorage,'durable');
});

test('games raid plan, round 7: results on another page, PK buzz-in and danmaku reopened are new rounds; the buzzer does not invalidate PK; naturally expired duel and cross count as results',async()=>{
  const {f}=await setup();
  const go=(body,lessonId='g8-2-2d')=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId='g8-2-2d')=>(await go({dryRun:true},lessonId)).body.plan;
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const slides=f.data.sessions[s.id].lesson.slides;
  const qs=slides.map((x,i)=>x.activity&&!x.raidPage?i:-1).filter(i=>i>=0);
  // A 頁公布結果 → 取得計畫 → 翻到 B 頁也公布：舊 token 回 409，B 頁的結果還在
  await ctl({action:'slide',index:qs[0]});await ctl({action:'results',value:true});
  const pa=await plan();
  await ctl({action:'slide',index:qs[1]});await ctl({action:'results',value:true});
  assert.equal((await go({token:pa.token})).status,409);
  assert.equal(f.data.sessions[s.id].session.resultsVisible,true);assert.equal(f.data.sessions[s.id].session.raid??null,null);
  await ctl({action:'results',value:false});
  // 換課（別的課）：PK 搶答上場關掉再開、彈幕關掉再開，都是新的一輪
  await ctl({action:'pk-lobby'});await ctl({action:'pk-buzz',value:true});
  const r1=await plan('g9-1-4c');
  assert.equal(r1.mode,'replace');assert(r1.busy.includes('PK 搶答上場'));
  await ctl({action:'pk-buzz',value:false});await ctl({action:'pk-buzz',value:true});
  assert.equal((await go({token:r1.token},'g9-1-4c')).status,409);
  assert.equal(f.data.sessions[s.id].session.ended,false);
  await ctl({action:'danmaku',value:true});
  const r2=await plan('g9-1-4c');assert(r2.busy.includes('彈幕'));
  await ctl({action:'danmaku',value:false});await ctl({action:'danmaku',value:true});
  assert.equal((await go({token:r2.token},'g9-1-4c')).status,409);
  // 已在魔王戰頁、有 PK 配對：另一個分頁開一般搶答，不讓 PK 配對的確認失效
  const raidIndex=slides.findIndex(x=>x.raidPage);
  await ctl({action:'slide',index:raidIndex});
  const p1=await plan();
  assert.deepEqual(p1.busy,['PK 配對']);
  await ctl({action:'buzz-open'});
  assert.equal((await plan()).token,p1.token,'the buzzer is kept on the raid page, so it does not change the plan');
  await ctl({action:'buzz-reset'});await ctl({action:'quiz-close'});
  // 步驟格鬥、十字交乘時間到了、還沒寫入結束時間：算「結果」，不是「進行中」
  await ctl({action:'duel-start',seconds:180});
  f.data.sessions[s.id].session.duel.startedAt-=200_000;
  const d=await plan();
  assert(d.busy.includes('步驟格鬥結果'));assert(!d.busy.includes('步驟格鬥'));
  await ctl({action:'duel-close'});
  await ctl({action:'cross-start',focus:'a1',seconds:180});
  f.data.sessions[s.id].session.cross.deadline=Date.now()-1000;
  const c=await plan();
  assert(c.busy.includes('十字交乘結果'),JSON.stringify(c.busy));assert(!c.busy.includes('十字交乘對戰'));
});

test('R2 round 2: sweep stays inside its own APP_INSTANCE prefix; journaled Durable Object photos left by a failed delete are swept; re-uploading the same homework photo does not duplicate it',async()=>{
  const objects=new Map();
  const r2={
    async put(k,v,o){objects.set(k,{bytes:new Uint8Array(v),type:o?.httpMetadata?.contentType,uploaded:new Date()});},
    async get(k){const x=objects.get(k);return x?{arrayBuffer:async()=>x.bytes.buffer.slice(0),httpMetadata:{contentType:x.type}}:null;},
    async delete(k){for(const key of[].concat(k))objects.delete(key);},
    async list({prefix='',cursor,limit=1000}){const all=[...objects.entries()].filter(([k])=>k.startsWith(prefix)).map(([key,x])=>({key,size:x.bytes.length,uploaded:x.uploaded}));const start=Number(cursor||0);return{objects:all.slice(start,start+limit),truncated:start+limit<all.length,cursor:String(start+limit)};},
  };
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  // 1. 另一套站（共用同一個 bucket）的舊照片：清理不動
  await r2.put('other/answers/x',new Uint8Array([1]),{});objects.get('other/answers/x').uploaded=new Date(Date.now()-7200_000);
  await r2.put('default/answers/gone',new Uint8Array([1]),{});objects.get('default/answers/gone').uploaded=new Date(Date.now()-7200_000);
  // 2. 刪除失敗留在 Durable Object 的舊照片：記在待檢查清單、沒有紀錄指到 → 清掉；還有紀錄指到的不動
  f.vaultMap.set('blob:leftover',JPEG);
  f.vaultMap.set('photo-check',{'a:leftover':Date.now()-7200_000,'a:recent':Date.now()});
  f.vaultMap.set('blob:recent',JPEG);
  // 3. 同一張作業照片再傳一次（上一次存好了、只是回應沒收到）：不會變兩張
  const {id,token}=await hwWithPhoto(f,cl,1);
  const again=await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:JPEG},'nobody');
  assert.equal(again.status,200);
  assert.equal(storedHw(f,id).sheets['1'].photos.length,1,'same photo not duplicated');
  assert.equal([...objects.keys()].filter((k)=>k.startsWith(`default/homework/${id}/`)).length,1,'one object in R2');
  // 不同的照片照樣加上去
  assert.equal((await f.call(`/api/hw/${id}/1/photos?t=${token}`,'POST',{dataUrl:PHOTO('b')},'nobody')).status,200);
  assert.equal(storedHw(f,id).sheets['1'].photos.length,2);
  // 首頁已經跑過今天的清理（一天一次）：今天不會再跑
  await f.call('/api/settings/usage');
  assert(objects.has('default/answers/gone'),'swept at most once a day');
  f.vaultMap.delete('photo-sweep-at');
  const usage=(await f.call('/api/settings/usage')).body;
  assert.equal(usage.photoStorage,'r2');
  assert(objects.has('other/answers/x'),'other instance untouched');
  assert(!objects.has('default/answers/gone'),'own orphan swept');
  assert(!f.vaultMap.has('blob:leftover'),'journaled leftover swept');
  assert(f.vaultMap.has('blob:recent'),'recent journal entry waits');
  assert.equal(usage.photos,2,'both homework photos counted');
  // 作業照片有紀錄指到：留著
  assert.equal([...objects.keys()].filter((k)=>k.startsWith(`default/homework/${id}/`)).length,2);
});

test('games raid plan, round 8: a cross duel paused when the plan was made and resumed since is a new state (both modes); PK buzz-in opened and closed again keeps the same pairing plan',async()=>{
  const {f}=await setup();
  const go=(body,lessonId='g8-2-2d')=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId='g8-2-2d')=>(await go({dryRun:true},lessonId)).body.plan;
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  // 十字交乘：暫停時拿的計畫，恢復作答後送出 → 409，對戰照常進行（同一課的 start 與別課的 replace 都一樣）
  await ctl({action:'cross-start',focus:'a1',seconds:180});
  await ctl({action:'cross-pause',value:true});
  const p=await plan();
  assert.equal(p.mode,'start');assert(p.busy.includes('十字交乘對戰（暫停中）'),JSON.stringify(p.busy));
  const r=await plan('g9-1-4c');
  assert.equal(r.mode,'replace');
  await ctl({action:'cross-pause',value:false});
  assert(!(await plan()).busy.includes('十字交乘對戰（暫停中）'));
  assert.equal((await go({token:p.token})).status,409);
  assert.equal((await go({token:r.token},'g9-1-4c')).status,409);
  const live=f.data.sessions[s.id].session;
  assert.equal(live.ended,false);assert(live.cross&&!live.cross.endedAt&&!live.cross.pausedAt,'the resumed duel is still running');
  await ctl({action:'cross-end'});
  // PK 配對：搶答上場開了又關、沒人加入 → 同一份計畫照樣能用
  const raidIndex=f.data.sessions[s.id].lesson.slides.findIndex(x=>x.raidPage);
  await ctl({action:'slide',index:raidIndex});
  await ctl({action:'pk-lobby'});
  const k=await plan();
  assert.deepEqual(k.busy,['PK 配對'],JSON.stringify(k.busy));
  await ctl({action:'pk-buzz',value:true});await ctl({action:'pk-buzz',value:false});
  assert.equal((await plan()).token,k.token,'closed buzz-in round does not change the plan');
  // 開著的時候再開一輪：舊的確認失效（第 7 輪的情境）
  await ctl({action:'pk-buzz',value:true});
  const k2=await plan();
  await ctl({action:'pk-buzz',value:false});await ctl({action:'pk-buzz',value:true});
  assert.equal((await go({token:k2.token})).status,409);
  assert.equal((await go({token:(await plan()).token})).status,200);
});

function fakeR2(){
  const objects=new Map();const calls={list:0,failList:false};
  const r2={
    objects,calls,
    async put(k,v,o){objects.set(k,{bytes:new Uint8Array(v),type:o?.httpMetadata?.contentType,uploaded:new Date()});},
    async get(k){const x=objects.get(k);return x?{arrayBuffer:async()=>x.bytes.buffer.slice(0),httpMetadata:{contentType:x.type}}:null;},
    async delete(k){for(const key of[].concat(k))objects.delete(key);},
    async list({prefix='',cursor,limit=1000}){calls.list++;if(calls.failList)throw new Error('Injected list failure');const all=[...objects.entries()].filter(([k])=>k.startsWith(prefix)).map(([key,x])=>({key,size:x.bytes.length,uploaded:x.uploaded}));const start=Number(cursor||0);return{objects:all.slice(start,start+limit),truncated:start+limit<all.length,cursor:String(start+limit)};},
  };
  return r2;
}
test('R2 round 3: instance names that differ only in punctuation get different folders; a failed sweep waits a day; bad photos are not journaled; settled photos leave the journal',async()=>{
  const r2=fakeR2();
  // 兩套站共用 bucket：class.a 與 class_a
  const a=fixture({APP_MODE:'demo',PHOTOS:r2,APP_INSTANCE:'class.a'}),b=fixture({APP_MODE:'demo',PHOTOS:r2,APP_INSTANCE:'class_a'});
  for(const f of[a,b])assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const s=(await a.call('/api/sessions','POST',{lessonId:'g8-2-2a',classId:'demo-class'})).body.session;
  const up=await a.call(`/api/sessions/${s.id}/images`,'POST',{dataUrl:JPEG});
  assert.equal(up.status,200);
  const key=[...r2.objects.keys()].find(k=>k.endsWith(up.body.imageId));
  assert(key.startsWith('class.a/'),key);
  r2.objects.get(key).uploaded=new Date(Date.now()-7200_000);
  // 存好、紀錄也寫進去：待檢查清單裡沒有它
  assert(!pending(a).includes(`a:${up.body.imageId}`),'settled upload leaves the journal');
  await b.call('/api/settings/usage');
  assert(r2.objects.has(key),'the other instance does not sweep class.a photos');
  // 壞的照片（400）不留在待檢查清單
  const before=pending(a).length;
  assert.equal((await a.call(`/api/sessions/${s.id}/images`,'POST',{dataUrl:'data:image/jpeg;base64,AAAAA'})).status,400);
  assert.equal(pending(a).length,before);
  // 清理失敗：隔天才再試（不會每次打開首頁都重掃）；讀不到清理時間也不影響首頁
  const c=fixture({APP_MODE:'demo',PHOTOS:r2,APP_INSTANCE:'c'});
  assert.equal((await c.call('/api/login','POST',TEACHER)).status,200);
  r2.calls.failList=true;r2.calls.list=0;
  assert.equal((await c.call('/api/dashboard')).status,200);
  assert.equal((await c.call('/api/dashboard')).status,200);
  assert.equal(r2.calls.list,1,'one attempt per day');
  r2.calls.failList=false;
});

test('R2 round 3: homework upload replays — the same request after a regrade changes nothing; a lost photo file is written back; a replayed 6th photo is not rejected',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  // 訂正重傳 → 再送出批改 → 同一個請求延遲才到：不會清掉新的批改結果
  const req={dataUrl:PHOTO('fix'),restart:true,restartOf:ver(f,id),requestId:'req-1'};
  const first=await f.call(`${url}/photos?t=${token}`,'POST',req,'nobody');
  assert.equal(first.status,200);assert.equal(first.body.sheet.status,'assigned');
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',sub(f,id),'nobody')).body.sheet.status,'graded');
  const photosNow=storedHw(f,id).sheets['1'].photos.map(p=>p.id);
  const replay=await f.call(`${url}/photos?t=${token}`,'POST',req,'nobody');
  assert.equal(replay.status,200);
  const after=storedHw(f,id).sheets['1'];
  assert.equal(after.status,'graded');assert(after.result,'new result kept');
  assert.deepEqual(after.photos.map(p=>p.id),photosNow);
  // 照片檔不見了（缺圖）：重傳原檔補回原位
  const other=await hwWithPhoto(f,cl,2);
  const sheet2=storedHw(f,other.id).sheets['2'];
  const k=`default/homework/${other.id}/2/${sheet2.photos[0].id}`;
  assert(r2.objects.has(k));r2.objects.delete(k);
  assert.equal((await f.call(`/api/hw/${other.id}/2/photos?t=${other.token}`,'POST',{dataUrl:JPEG},'nobody')).status,200);
  assert(r2.objects.has(k),'lost file written back');
  assert.equal(storedHw(f,other.id).sheets['2'].photos.length,1);
  // 第 6 張其實存好了、回應沒收到，重送第 6 張：不會撞到 6 張上限
  for(let n=2;n<=6;n++)assert.equal((await f.call(`/api/hw/${other.id}/2/photos?t=${other.token}`,'POST',{dataUrl:PHOTO(`six-${n}`)},'nobody')).status,200);
  assert.equal((await f.call(`/api/hw/${other.id}/2/photos?t=${other.token}`,'POST',{dataUrl:PHOTO('six-6')},'nobody')).status,200);
  assert.equal(storedHw(f,other.id).sheets['2'].photos.length,6);
  assert.equal((await f.call(`/api/hw/${other.id}/2/photos?t=${other.token}`,'POST',{dataUrl:PHOTO('seven')},'nobody')).status,429);
});

test('restore: photo answers come back as "photo not restored" and the restored backup can be exported and restored again',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const imageId=(await f.call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:PNG},'student')).body.imageId;
  assert.equal((await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'lost1',activityId:'error-canvas',value:{imageId,source:'photo'}},'student')).status,200);
  const backup=(await f.call('/api/backup')).body;
  const g=fixture();assert.equal((await g.call('/api/login','POST',TEACHER)).status,200);
  assert.equal((await g.call('/api/restore','POST',{backup})).status,200);
  const restored=Object.values(g.data.sessions).flatMap(s=>s.answers).find(a=>a.activityId==='error-canvas');
  assert(restored,'answer restored');assert.equal(restored.value.imageId,undefined);assert.equal(restored.value.imageLost,true);
  const again=(await g.call('/api/backup')).body;
  const h=fixture();assert.equal((await h.call('/api/login','POST',TEACHER)).status,200);
  assert.equal((await h.call('/api/restore','POST',{backup:again})).status,200,'a restored backup restores again');
  // 學生作答不能只送 imageLost
  assert.throws(()=>validateAnswer({id:'c',type:'canvas'},{imageLost:true}));
});

test('games raid plan, round 9: switching a cross duel to tug-of-war is a new state (both modes); a crossPage slide cannot also carry an activity',async()=>{
  const {f}=await setup();
  const go=(body,lessonId='g8-2-2d')=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId='g8-2-2d')=>(await go({dryRun:true},lessonId)).body.plan;
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  await ctl({action:'cross-start',focus:'a1',seconds:180});
  const p=await plan(),r=await plan('g9-1-4c');
  assert(p.busy.includes('十字交乘對戰'));
  assert.equal((await ctl({action:'cross-team',value:true})).status,200);
  assert((await plan()).busy.includes('十字交乘紅藍拔河'));
  assert.equal((await go({token:p.token})).status,409);
  assert.equal((await go({token:r.token},'g9-1-4c')).status,409);
  const live=f.data.sessions[s.id].session;
  assert.equal(live.ended,false);assert(live.cross&&!live.cross.endedAt&&live.cross.team,'tug-of-war keeps going');
  // 平台測試自己組最小的教材（不依賴 content/ 裡的課程）
  const lesson={schemaVersion:1,id:'cross-only',title:'對戰頁測試',description:'',subject:'數學',duration:45,objectives:[],slides:[]};
  const page={id:'a-cross',title:'十字交乘全班對戰',crossPage:{focus:'a1'}};
  const single={id:'q1',type:'single',prompt:'哪一個？',options:['甲','乙'],correct:[0]};
  assert.doesNotThrow(()=>validateLesson({...lesson,slides:[page,{id:'p2',title:'作答',activity:single}]}));
  assert.throws(()=>validateLesson({...lesson,slides:[{...page,activity:single}]}),/crossPage/);
});

test('R2 round 4: deleting a class or homework hides it before anything is removed; leftovers are cleaned later; a failed main write leaves everything readable',async()=>{
  const r2=fakeR2();let failFrozen=false,failMain=false;
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2},{failDelete:(k)=>failFrozen&&k.startsWith('hwq:'),failWrite:()=>failMain});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const photoUrl=`/api/hw/${id}/1/photos/${storedHw(f,id).sheets['1'].photos[0].id}?t=${token}`;
  // 主檔寫入失敗：班級、作業、照片都還在、讀得到
  failMain=true;
  assert.notEqual((await f.call(`/api/classes/${cl.id}`,'DELETE',{withRecords:true})).status,200);
  failMain=false;
  assert(f.data.classes[cl.id]);assert(f.data.homework[id]);
  assert.equal((await f.call(photoUrl,'GET',null,'nobody')).status,200,'photo still readable');
  // 刪凍結的題目失敗：刪班級照樣成功，作業已經看不到；留下的部分清理時收掉
  failFrozen=true;
  assert.equal((await f.call(`/api/classes/${cl.id}`,'DELETE',{withRecords:true})).status,200);
  assert(!f.data.homework[id]);
  assert.equal((await f.call(`/api/hw/${id}/1?t=${token}`,'GET',null,'nobody')).status,404);
  assert(f.vaultMap.get('hw-trash')?.[id],'leftover recorded');
  failFrozen=false;
  f.vaultMap.delete('photo-sweep-at');
  await f.call('/api/settings/usage');
  assert(!f.vaultMap.has(`hw:${id}`),'detail cleaned');assert(!f.vaultMap.get('hw-trash')?.[id]);
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hwq:${id}/`)),'frozen questions cleaned');
});

test('R2 round 4: a correction request replayed after many later uploads still changes nothing; a replay restores a lost photo file',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  const seen=(await f.call(`${url}?t=${token}`,'GET',null,'nobody')).body.sheet.version;
  const req={dataUrl:PHOTO('fix-a'),restart:true,restartOf:seen,requestId:'restart-1'};
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',req,'nobody')).body.sheet.status,'assigned');
  // 之後加圖、刪圖 13 次（一般上傳的紀錄只留 12 筆）
  for(let n=0;n<13;n++){
    const up=await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO(`churn-${n}`),requestId:`churn-${n}`,version:ver(f,id)},'nobody');
    assert.equal(up.status,200);
    const last=storedHw(f,id).sheets['1'].photos.at(-1).id;
    assert.equal((await f.call(`${url}/photos/${last}?t=${token}`,'DELETE',{},'nobody')).status,200);
  }
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',sub(f,id),'nobody')).body.sheet.status,'graded');
  const ids=storedHw(f,id).sheets['1'].photos.map(p=>p.id);
  // 超過 12 筆、請求 ID 已經不在紀錄裡：它的照片還在清單裡（照片 ID 就是請求 ID），當成重送、什麼都不改
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',req,'nobody')).status,200);
  // 舊分頁換了新的請求 ID（回應遺失後重新選檔）：一樣 409
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{...req,requestId:'restart-new'},'nobody')).status,409);
  const after=storedHw(f,id).sheets['1'];
  assert.equal(after.status,'graded');assert(after.result);assert.deepEqual(after.photos.map(p=>p.id),ids);
  // 看著新成績按訂正：照常可以
  const fresh=(await f.call(`${url}?t=${token}`,'GET',null,'nobody')).body.sheet.version;
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('fix-b'),restart:true,restartOf:fresh,requestId:'restart-2'},'nobody')).body.sheet.status,'assigned');
  // 用原本的請求 ID 補傳：照片清單裡這張的檔案不見了就補回
  const other=await hwWithPhoto(f,cl,2);
  const p2=storedHw(f,other.id).sheets['2'].photos[0];
  const first=await f.call(`/api/hw/${other.id}/2/photos?t=${other.token}`,'POST',{dataUrl:PHOTO('orig'),requestId:'orig-1'},'nobody');
  assert.equal(first.status,200);
  const p3=storedHw(f,other.id).sheets['2'].photos.find(p=>p.id!==p2.id);
  const k=`default/homework/${other.id}/2/${p3.id}`;r2.objects.delete(k);
  assert.equal((await f.call(`/api/hw/${other.id}/2/photos?t=${other.token}`,'POST',{dataUrl:PHOTO('orig'),requestId:'orig-1'},'nobody')).status,200);
  assert(r2.objects.has(k),'replay restores the lost file');
});

test('restore keeps a released layer-1 verdict (full marks stay full marks); an answer with only "photo not restored" is not sent to AI grading',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const imageId=(await f.call(`/api/sessions/${session.id}/images`,'POST',{dataUrl:PNG},'student')).body.imageId;
  const answer=(await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'v-lost',activityId:'error-canvas',value:{imageId,source:'photo'}},'student')).body.answer;
  const set=(await f.call(`/api/sessions/${session.id}/grades/${answer.id}`,'PUT',{verdict:true,released:true,feedback:'很好'})).body.grade;
  assert.equal(set.total,set.max);
  const backup=(await f.call('/api/backup')).body;
  const g=fixture();assert.equal((await g.call('/api/login','POST',TEACHER)).status,200);
  assert.equal((await g.call('/api/restore','POST',{backup})).status,200);
  const sid=Object.keys(g.data.sessions).find(id=>g.data.sessions[id].answers.some(a=>a.activityId==='error-canvas'));
  const s2=g.data.sessions[sid];
  const a2=s2.answers.find(a=>a.activityId==='error-canvas');
  const g2=s2.grades[a2.id];
  assert.equal(g2.depth,'verdict');assert.equal(g2.correct,true);assert.equal(g2.total,set.max);assert.equal(g2.released,true);assert.equal(g2.feedback,'很好');
  // 二次還原後也一樣
  const h=fixture();assert.equal((await h.call('/api/login','POST',TEACHER)).status,200);
  assert.equal((await h.call('/api/restore','POST',{backup:(await g.call('/api/backup')).body})).status,200);
  const s3=Object.values(h.data.sessions).find(s=>s.answers.some(a=>a.activityId==='error-canvas'));
  const g3=s3.grades[s3.answers.find(a=>a.activityId==='error-canvas').id];
  assert.equal(g3.total,set.max);assert.equal(g3.released,true);
  // 只剩「原照片未還原」：AI 批改回 409
  const r=await g.call('/api/ai','POST',{task:'grade',sessionId:sid,answerId:a2.id});
  assert.equal(r.status,409,JSON.stringify(r.body));
});

test('R2 round 5: a grading job finishing after its homework was deleted does not bring it back; deleting a homework whose detail is lost still removes frozen questions; a retried failed upload keeps one photo id',async()=>{
  const r2=fakeR2();let failFrozen=false;
  let pause,resume;const gate=new Promise(r=>(resume=r));
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2},{failDelete:(k)=>failFrozen&&k.startsWith('hwq:'),kick:async()=>{}});
  const {id,token}=await hwWithPhoto(f,cl,1);
  // 送出：排進佇列（kick 什麼都不做），批改晚一點才跑
  assert.equal((await f.call(`/api/hw/${id}/1/submit?t=${token}`,'POST',{},'nobody')).status,200);
  const r2get=r2.get.bind(r2);let started;const seen=new Promise(r=>(started=r));
  r2.get=async(k)=>{started();await gate;return r2get(k);};
  const job=drainHomework({env:f.env,store:f.store,vault:f.vault});
  await seen;
  failFrozen=true;
  assert.equal((await f.call(`/api/homework/${id}`,'DELETE',{})).status,200);
  failFrozen=false;
  resume();await job;r2.get=r2get;
  assert(!f.data.homework[id],'deleted homework stays deleted');
  assert.equal((await f.call(`/api/hw/${id}/1?t=${token}`,'GET',null,'nobody')).status,404);
  f.vaultMap.delete('photo-sweep-at');await f.call('/api/settings/usage');
  assert(!f.vaultMap.has(`hw:${id}`));assert(!f.vaultMap.get('hw-trash')?.[id]);
  // 作業內容遺失（只剩主檔摘要）：刪除後凍結的題目也清掉
  const other=await hwWithPhoto(f,cl,2);
  f.vaultMap.delete(`hw:${other.id}`);
  assert(f.vaultMap.has(`hwq:${other.id}/2`)||[...f.vaultMap.keys()].some(k=>k.startsWith(`hwq:${other.id}/`)));
  assert.equal((await f.call(`/api/homework/${other.id}`,'DELETE',{})).status,200);
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hwq:${other.id}/`)),'frozen questions of a broken homework removed');
  // 同一個請求寫入 R2 失敗後重試：同一個照片 ID（待檢查只有一筆）
  const third=await hwWithPhoto(f,cl,3);
  const put=r2.put.bind(r2);r2.put=async()=>{throw new Error('Injected R2 failure');};
  for(let n=0;n<3;n++)assert.equal((await f.call(`/api/hw/${third.id}/3/photos?t=${third.token}`,'POST',{dataUrl:PHOTO('retry'),requestId:'same-req'},'nobody')).status,503);
  r2.put=put;
  const left=pending(f).filter(k=>k.includes(`${third.id}/3/`));
  assert.equal(left.length,1,JSON.stringify(left));
  assert.equal((await f.call(`/api/hw/${third.id}/3/photos?t=${third.token}`,'POST',{dataUrl:PHOTO('retry'),requestId:'same-req'},'nobody')).status,200);
  assert(storedHw(f,third.id).sheets['3'].photos.some(p=>p.id==='same-req'));
});

test('restore keeps per-item verdicts of photo numeric answers and review flags; a restored answer with only its transcript is graded on the transcript',async()=>{
  const {f}=await setup();
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2a',classId:'demo-class'})).body.session;
  const backup=(await f.call('/api/backup')).body;
  const sess=backup.sessions.find(x=>x.session.id===s.id)||backup.sessions[0];
  const slide=sess.lesson.slides.find(x=>x.activity?.type==='canvas');
  assert(slide,'canvas slide');
  sess.answers=[{id:'old-a',submissionId:'sub-a',seat:1,activityId:slide.activity.id,value:{work:'(2x+3)^2\n=4x^2+12x+9',imageId:'gone1',source:'photo'},submittedAt:'2026-11-20T01:00:00Z',correct:false,itemsCorrect:[true,false]}];
  sess.grades=[{answerId:'old-a',activityId:slide.activity.id,seat:1,mode:'live',depth:'verdict',correct:true,scores:[],total:3,max:3,feedback:'ok',annotations:[],gradedAt:'2026-11-20T02:00:00Z',released:true,needsReview:true,confidence:0.4,votes:[3,0]}];
  const g=fixture();assert.equal((await g.call('/api/login','POST',TEACHER)).status,200);
  const res=await g.call('/api/restore','POST',{backup});
  assert.equal(res.status,200,JSON.stringify(res.body));
  const st=Object.values(g.data.sessions).find(x=>x.answers.some(a=>a.submissionId==='sub-a'));
  const a=st.answers.find(x=>x.submissionId==='sub-a');
  assert.equal(a.correct,false);assert.deepEqual(a.itemsCorrect,[true,false]);
  const gr=st.grades[a.id];
  assert.equal(gr.needsReview,true);assert.equal(gr.confidence,0.4);assert.deepEqual(gr.votes,[3,0]);assert.equal(gr.released,true);
  // 沒有照片、只有辨識稿：第 1 層批改照樣送辨識稿（mock 模式回 200）
  const r=await g.call('/api/ai','POST',{task:'grade',sessionId:st.session.id,answerId:a.id,depth:'verdict'});
  assert.equal(r.status,200,JSON.stringify(r.body));
});

test('games raid plan, round 10: replacing a lesson counts a PK pairing even while buzz-in is closed; the old token fails and PK can still start',async()=>{
  const {f}=await setup();
  const go=(body,lessonId)=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId)=>(await go({dryRun:true},lessonId)).body.plan;
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const before=await plan('g9-1-4c');
  assert.equal(before.mode,'replace');assert.deepEqual(before.busy,[]);
  assert.equal((await ctl({action:'pk-lobby'})).status,200);
  const after=await plan('g9-1-4c');
  assert(after.busy.includes('PK 配對'),JSON.stringify(after.busy));
  assert.notEqual(after.token,before.token);
  assert.equal((await go({token:before.token},'g9-1-4c')).status,409);
  assert.equal(f.data.sessions[s.id].session.ended,false,'the lesson with the pairing keeps going');
});

test('games raid plan, round 11: replacing a lesson counts results students are reviewing (shown IRS results, an ended quiz, an ended cross duel)',async()=>{
  const {f}=await setup();
  const go=(body,lessonId)=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId)=>(await go({dryRun:true},lessonId)).body.plan;
  const s=(await f.call('/api/sessions','POST',{lessonId:'g8-2-2d',classId:'demo-class'})).body.session;
  const ctl=(body)=>f.call(`/api/sessions/${s.id}/control`,'POST',body);
  const slides=f.data.sessions[s.id].lesson.slides;
  const q=slides.findIndex(x=>x.activity&&!x.raidPage);
  await ctl({action:'slide',index:q});
  // 1. 公布當頁 IRS 結果
  let p=await plan('g9-1-4c');
  await ctl({action:'results',value:true});
  assert((await plan('g9-1-4c')).busy.includes('公布中的結果'));
  assert.equal((await go({token:p.token},'g9-1-4c')).status,409);
  await ctl({action:'results',value:false});
  // 2. 全班測驗結束、留在檢討畫面
  p=await plan('g9-1-4c');
  assert.equal((await ctl({action:'quiz-class',seconds:600})).status,200);
  await ctl({action:'quiz-end'});
  assert((await plan('g9-1-4c')).busy.includes('測驗結果（檢討中）'));
  assert.equal((await go({token:p.token},'g9-1-4c')).status,409);
  await ctl({action:'quiz-close'});
  // 3. 十字交乘結束、留在結果畫面
  p=await plan('g9-1-4c');
  await ctl({action:'cross-start',focus:'a1',seconds:180});await ctl({action:'cross-end'});
  assert((await plan('g9-1-4c')).busy.includes('十字交乘結果'));
  assert.equal((await go({token:p.token},'g9-1-4c')).status,409);
  assert.equal(f.data.sessions[s.id].session.ended,false,'students keep reviewing');
});

test('R2 round 6: a correction must carry the current grade version — missing, after a teacher edit, or once a new round started all get 409; a request id already used as a photo id is a replay',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  const v1=ver(f,id);
  // 沒帶版本：409
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('x1'),restart:true,requestId:'nr-1'},'nobody')).status,409);
  // 老師改判後，舊版本：409，成績不變
  assert.equal((await f.call(`/api/homework/${id}/1/items/1`,'PUT',{correct:true})).status,200);
  assert.notEqual(ver(f,id),v1);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('x2'),restart:true,restartOf:v1,requestId:'nr-2'},'nobody')).status,409);
  assert.equal(storedHw(f,id).sheets['1'].status,'graded');
  // 新的版本：訂正開始
  const v2=ver(f,id);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('x3'),restart:true,restartOf:v2,requestId:'nr-3'},'nobody')).body.sheet.status,'assigned');
  // 另一個舊分頁在新一輪訂正時送 restart：409，不會把舊照片混進來
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('x4'),restart:true,restartOf:v1,requestId:'nr-4'},'nobody')).status,409);
  assert.deepEqual(storedHw(f,id).sheets['1'].photos.map(p=>p.id),['nr-3']);
  // 請求 ID 已經是清單裡的照片 ID：當成重送，照片讀得到
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('x3'),restart:true,restartOf:v2,requestId:'nr-3'},'nobody')).status,200);
  assert.equal((await f.call(`${url}/photos/nr-3?t=${token}`,'GET',null,'nobody')).status,200);
  assert.deepEqual(storedHw(f,id).sheets['1'].photos.map(p=>p.id),['nr-3']);
});

test('games raid plan, round 12: grades released on the current page count for both start and replace; the old token fails and students still see the feedback',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const answer=(await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'rel-1',activityId:'error-canvas',value:{text:'(2x+3)^2=4x^2+12x+9'}},'student')).body.answer;
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:false});
  await f.call(`/api/sessions/${session.id}/grades/${answer.id}`,'PUT',{verdict:true});
  const go=(body,lessonId)=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId)=>(await go({dryRun:true},lessonId)).body.plan;
  const lid=f.data.sessions[session.id].session.lessonId;
  const other=lid==='g9-1-4c'?'g8-2-2d':'g9-1-4c';
  const before=await plan(other);
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'release-grades',activityId:'error-canvas',value:true})).status,200);
  const after=await plan(other);
  assert(after.busy.includes('已發回的個別批改'),JSON.stringify(after.busy));
  assert.equal((await go({token:before.token},other)).status,409);
  assert.equal(f.data.sessions[session.id].session.ended,false);
  assert.equal((await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.grades.length,1,'student still sees the feedback');
});

test('R2 round 7: the sweep keeps photos of a homework whose detail is unreadable; deleting it removes old Durable Object photos by prefix; a rewritten photo restarts its grace time; the journal is one key per photo',async()=>{
  const {f,cl}=await homeworkSetup({APP_MODE:'demo'});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const pid=storedHw(f,id).sheets['1'].photos[0].id;
  // 改用 R2 以前的照片存在 Durable Object（hwphoto:）；之後才接上 R2
  assert(f.vaultMap.has(`hwphoto:${id}/1/${pid}`));
  const r2=fakeR2();f.env.PHOTOS=r2;
  // 作業內容讀不到（資料遺失）、照片放了兩小時：清理不刪
  const detail=f.vaultMap.get(`hw:${id}`);f.vaultMap.delete(`hw:${id}`);
  f.vaultMap.set(`pc:h:${id}/1/${pid}`,Date.now()-7200_000);
  f.vaultMap.delete('photo-sweep-at');await f.call('/api/settings/usage');
  assert(f.vaultMap.has(`hwphoto:${id}/1/${pid}`),'photo of a broken homework kept');
  f.vaultMap.set(`hw:${id}`,detail);
  assert.equal((await f.call(`/api/hw/${id}/1/photos/${pid}?t=${token}`,'GET',null,'nobody')).status,200,'still readable once the detail is back');
  // 作業內容又不見了，老師刪除：Durable Object 的舊照片依名稱前綴刪掉
  f.vaultMap.delete(`hw:${id}`);
  assert.equal((await f.call(`/api/homework/${id}`,'DELETE',{})).status,200);
  assert(![...f.vaultMap.keys()].some(k=>k.startsWith(`hwphoto:${id}/`)),'old DO photos removed');
  // 待檢查清單：一張照片一個 key；舊版的單一物件會搬過來
  f.vaultMap.set('photo-check',{'a:legacy':Date.now()});
  f.vaultMap.delete('photo-sweep-at');await f.call('/api/settings/usage');
  assert(!f.vaultMap.has('photo-check'));assert(pending(f).includes('a:legacy'));
});

test('R2 round 7: one request id cannot carry two photos; an ordinary upload from an earlier round is refused; a duplicate photo with a new id is remembered',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  const round=(await f.call(`${url}?t=${token}`,'GET',null,'nobody')).body.sheet.round;
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('a'),requestId:'id-a',round},'nobody')).status,200);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('b'),requestId:'id-a',round},'nobody')).status,409,'same id, other photo');
  // 同一張照片、新的請求 ID：不重複，但記下這個 ID
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('a'),requestId:'id-dup',round},'nobody')).status,200);
  assert(storedHw(f,id).sheets['1'].uploads.some(u=>u.startsWith('id-dup|')));
  // 送出 → 批改 → 訂正：上一輪的一般上傳延遲才到，不會加進新的一輪
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('fix'),restart:true,restartOf:ver(f,id),requestId:'fix-1'},'nobody')).body.sheet.status,'assigned');
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('late'),requestId:'late-1',round},'nobody')).status,409,'earlier round refused');
  assert.deepEqual(storedHw(f,id).sheets['1'].photos.map(p=>p.id),['fix-1']);
  // 重寫同一個 key 時重新計時：放了兩小時的舊待辦不會刪掉剛寫的照片
  f.vaultMap.set(`pc:h:${id}/1/fix-1`,Date.now()-7200_000);
  const k=`default/homework/${id}/1/fix-1`;r2.objects.delete(k);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('fix'),requestId:'fix-1'},'nobody')).status,200);
  assert(r2.objects.has(k),'rewritten');
  assert(!pending(f).includes(`h:${id}/1/fix-1`)||Date.now()-f.vaultMap.get(`pc:h:${id}/1/fix-1`)<60_000,'grace restarted');
  f.vaultMap.delete('photo-sweep-at');await f.call('/api/settings/usage');
  assert(r2.objects.has(k),'referenced photo kept after the sweep');
});

test('games raid plan, round 13: withdrawing and re-releasing one answer from its grading form is a new release; another page releasing does not invalidate this one',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const answer=(await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'rr-1',activityId:'error-canvas',value:{text:'(2x+3)^2=4x^2+12x+9'}},'student')).body.answer;
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:false});
  const put=(body)=>f.call(`/api/sessions/${session.id}/grades/${answer.id}`,'PUT',body);
  assert.equal((await put({verdict:true,released:true,feedback:'第一次'})).status,200);
  const go=(body,lessonId)=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId)=>(await go({dryRun:true},lessonId)).body.plan;
  const lid=f.data.sessions[session.id].session.lessonId;
  const other=lid==='g9-1-4c'?'g8-2-2d':'g9-1-4c';
  const old=await plan(other);
  assert(old.busy.includes('已發回的個別批改'));
  // 收回 → 改評語、單份「儲存並發回」：發回份數一樣，但是新的發回
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'release-grades',activityId:'error-canvas',value:false});
  assert.equal((await put({verdict:true,released:true,feedback:'改過了'})).status,200);
  assert.equal((await go({token:old.token},other)).status,409);
  assert.equal(f.data.sessions[session.id].session.ended,false);
  const own=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.grades;
  assert.equal(own[0].feedback,'改過了');
});

test('R2 round 8: an upload or a submit from an earlier sheet (an older tab after a teacher regrade and a new correction) is refused',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{version:0},'nobody')).body.sheet.status,'graded');
  // 開始訂正（第一份訂正卷）
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('c1'),restart:true,restartOf:ver(f,id),requestId:'c1'},'nobody')).body.sheet.status,'assigned');
  const firstSheet=ver(f,id);
  // 老師重新批改 → 學生再開一份訂正卷
  assert.equal((await f.call(`/api/homework/${id}/1/regrade`,'POST',{})).status,200);
  await drainHomework({env:f.env,store:f.store,vault:f.vault});
  assert.equal(storedHw(f,id).sheets['1'].status,'graded');
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('c2'),restart:true,restartOf:ver(f,id),requestId:'c2'},'nobody')).body.sheet.status,'assigned');
  assert.notEqual(ver(f,id),firstSheet);
  // 第一份訂正卷的舊分頁：加圖、沒帶版本的加圖、送出批改，全部 409
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('old-page'),requestId:'op-1',version:firstSheet},'nobody')).status,409);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('old-page2'),requestId:'op-2'},'nobody')).status,409);
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{version:firstSheet},'nobody')).status,409);
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).status,409);
  const now=storedHw(f,id).sheets['1'];
  assert.equal(now.status,'assigned');assert.deepEqual(now.photos.map(p=>p.id),['c2']);
  // 目前的卷子：第二頁照常可以傳、可以送出
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('c2-p2'),requestId:'c2-p2',version:ver(f,id)},'nobody')).status,200);
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',sub(f,id),'nobody')).body.sheet.status,'graded');
});

test('games raid plan, round 14: editing an already released grade (judge again, or a plain save) is a new release for both start and replace',async()=>{
  const {f,lesson,session}=await setup();
  await openSlide(f,session,lesson,'error-canvas');
  const answer=(await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'ed-1',activityId:'error-canvas',value:{text:'(2x+3)^2=4x^2+12x+9'}},'student')).body.answer;
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:false});
  const put=(body)=>f.call(`/api/sessions/${session.id}/grades/${answer.id}`,'PUT',body);
  assert.equal((await put({verdict:true,released:true,feedback:'v1'})).status,200);
  const go=(body,lessonId)=>f.call('/api/games/raid','POST',{lessonId,classId:'demo-class',...body});
  const plan=async(lessonId)=>(await go({dryRun:true},lessonId)).body.plan;
  const lid=f.data.sessions[session.id].session.lessonId;
  const other=lid==='g9-1-4c'?'g8-2-2d':'g9-1-4c';
  // 直接判對錯（沒帶 released，沿用已發回）
  let old=await plan(other);
  assert.equal((await put({verdict:false,feedback:'v2'})).status,200);
  assert.equal((await go({token:old.token},other)).status,409);
  // 依規準一般儲存（沒帶 released）
  old=await plan(other);
  assert.equal((await put({scores:[{criterionId:'kai',score:1}],feedback:'v3'})).status,200);
  assert.equal((await go({token:old.token},other)).status,409);
  assert.equal(f.data.sessions[session.id].session.ended,false);
  assert.equal((await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body.grades[0].feedback,'v3');
  // 還沒發回的草稿照常編輯（不影響計畫）
});

test('R2 round 9: a sheet already in correction before this version (no version field) refuses old-tab uploads and submits; a submit resent after failed grading does not use up another try',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  // 升級前就開始訂正的卷：送出過 1 次、沒有 version 欄位
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).body.sheet.status,'graded');
  const hw=storedHw(f,id);const sh=hw.sheets['1'];
  delete sh.version;delete sh.result;sh.status='assigned';f.vaultMap.set(`hw:${id}`,hw);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('old-tab')},'nobody')).status,409,'old tab upload refused');
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).status,409,'old tab submit refused');
  // 新版畫面讀到 version 0，照常可以
  const v=(await f.call(`${url}?t=${token}`,'GET',null,'nobody')).body.sheet;
  assert.equal(v.version,0);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('new-tab'),version:v.version,requestId:'nt-1'},'nobody')).status,200);
  // 批改失敗（讀不到照片）→ 同一個送出請求重送：不會再扣一次
  const get=r2.get.bind(r2);r2.get=async()=>{throw new Error('Injected R2 read failure');};
  const before=storedHw(f,id).sheets['1'].submissions||0;
  const req={version:ver(f,id),round:before};
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',req,'nobody')).status,200);
  assert.equal(storedHw(f,id).sheets['1'].status,'error');
  r2.get=get;
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',req,'nobody')).status,409,'resent submit refused');
  assert.equal(storedHw(f,id).sheets['1'].submissions,before+1);
  // 學生重新整理後主動重試：照常可以
  const now=(await f.call(`${url}?t=${token}`,'GET',null,'nobody')).body.sheet;
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{version:now.version,round:now.round},'nobody')).body.sheet.status,'graded');
});

test('R2 round 10: an old correction sheet first graded by the teacher (jobAt, no student submit, no version) refuses old-tab uploads and submits; a submit without round is refused once the sheet has history',async()=>{
  const r2=fakeR2();
  const {f,cl}=await homeworkSetup({APP_MODE:'demo',PHOTOS:r2});
  const {id,token}=await hwWithPhoto(f,cl,1);
  const url=`/api/hw/${id}/1`;
  // 升級前：老師先按「重新批改」、學生開始訂正 → jobAt 有、送出 0 次、沒有 version、沒有 result
  const hw=storedHw(f,id);const sh=hw.sheets['1'];
  sh.jobAt=new Date().toISOString();sh.status='assigned';delete sh.version;delete sh.result;delete sh.submissions;
  f.vaultMap.set(`hw:${id}`,hw);
  assert.equal((await f.call(`${url}/photos?t=${token}`,'POST',{dataUrl:PHOTO('old-tab')},'nobody')).status,409);
  assert.equal((await f.call(`${url}/submit?t=${token}`,'POST',{},'nobody')).status,409);
  // 上一版只帶 version 的送出：初始卷可以一次，之後同樣的請求就失效
  const g=await homeworkSetup({APP_MODE:'demo',PHOTOS:fakeR2()});
  const other=await hwWithPhoto(g.f,g.cl,2);
  const ourl=`/api/hw/${other.id}/2`;
  const r2b=g.f.env.PHOTOS;const get=r2b.get.bind(r2b);r2b.get=async()=>{throw new Error('Injected R2 read failure');};
  assert.equal((await g.f.call(`${ourl}/submit?t=${other.token}`,'POST',{version:0},'nobody')).status,200);
  assert.equal(storedHw(g.f,other.id).sheets['2'].status,'error');
  assert.equal((await g.f.call(`${ourl}/submit?t=${other.token}`,'POST',{version:0},'nobody')).status,409,'resent version-only submit refused');
  r2b.get=get;
  assert.equal(storedHw(g.f,other.id).sheets['2'].submissions,1);
});

test('page commands with expectSlide run only on that slide; whiteboard writes return the revision and a resent writeId never overwrites a newer write',async()=>{
  const {f,lesson,session}=await setup();
  const index=lesson.slides.findIndex(s=>s.activity);
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index});
  // 老師畫面上的頁和課堂目前的頁不同：409、狀態不變
  const wrong=await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true,expectSlide:index+1});
  assert.equal(wrong.status,409);
  assert.equal(f.data.sessions[session.id].session.resultsVisible,false);
  const ok=await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true,expectSlide:index});
  assert.equal(ok.status,200);assert.equal(ok.body.session.resultsVisible,true);
  // 沒帶 expectSlide：照舊
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:false})).status,200);
  assert.equal((await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'results',value:true,expectSlide:'x'})).status,400);
  const slideId=lesson.slides[0].id;
  const A={id:'a',color:'#e11d48',width:3,points:[{x:0.1,y:0.1},{x:0.2,y:0.2}]},B={...A,id:'b'};
  const first=await f.call(`/api/sessions/${session.id}/whiteboard`,'PUT',{slideId,strokes:[A],writeId:'w1'});
  assert.equal(first.status,200);assert.equal(first.body.revision,f.data.sessions[session.id].session.revision);
  // 別的視窗寫了 [A,B]；第一份重送（同一個 writeId）回傳上次的 revision，不覆寫
  await f.call(`/api/sessions/${session.id}/whiteboard`,'PUT',{slideId,strokes:[A,B],writeId:'w2'});
  const rev=f.data.sessions[session.id].session.revision;
  const resent=await f.call(`/api/sessions/${session.id}/whiteboard`,'PUT',{slideId,strokes:[A],writeId:'w1'});
  assert.equal(resent.status,200);assert.equal(resent.body.revision,first.body.revision);
  assert.equal(f.data.sessions[session.id].whiteboard[slideId].length,2);
  assert.equal(f.data.sessions[session.id].session.revision,rev);
  // 不帶 writeId（舊版前端）照舊覆寫
  assert.equal((await f.call(`/api/sessions/${session.id}/whiteboard`,'PUT',{slideId,strokes:[A]})).status,200);
  assert.equal(f.data.sessions[session.id].whiteboard[slideId].length,1);
});

test('students only get slides the teacher has reached (0..maxSlide); later pages are placeholders and their assets are 403',async()=>{
  // 和 Cloudflare 靜態資產一樣：帶 ETag，If-None-Match 對得上就回 304
  const assets={async fetch(req){return req.headers.get('If-None-Match')==='"v1"'?new Response(null,{status:304,headers:{ETag:'"v1"'}}):new Response(Uint8Array.from([1,2,3]),{status:200,headers:{'Content-Type':'image/png',ETag:'"v1"'}});}};
  const f=fixture({APP_MODE:'demo'},assets);assert.equal((await f.call('/api/login','POST',TEACHER)).status,200);
  const dashboard=(await f.call('/api/dashboard')).body,base=dashboard.lessons[0],cl=dashboard.classes[0];
  const fig=(src)=>({src,alt:'課本'});
  const lesson={...base,id:'reach-lesson',title:'翻到才送',description:'SECRET-DESC',objectives:['SECRET-OBJ'],slides:[
    {id:'p0',title:'第一頁',body:'',figures:[fig('reach/shared.png')]},
    {id:'p1',title:'第二頁',body:''},
    {id:'p2',title:'SECRET-TITLE',body:'SECRET-BODY',phase:'工作範例',figures:[fig('reach/p2.png')],activity:{id:'q2',type:'single',prompt:'SECRET-PROMPT',options:['甲','乙'],correct:[0]}},
    {id:'p3',title:'SECRET-T3',body:'SECRET-B3',figures:[fig('reach/shared.png'),fig('reach/p3.png')],customHtml:'<p>SECRET-HTML</p>'},
  ]};
  delete lesson.quiz;delete lesson.unitQuiz;
  const put=await f.call("/api/lessons/reach-lesson","PUT",{lesson});assert.equal(put.status,200,JSON.stringify(put.body));
  const session=(await f.call('/api/sessions','POST',{lessonId:'reach-lesson',classId:cl.id})).body.session;
  assert.equal(session.maxSlide,0);
  // 沒登入：讀不到
  assert.equal((await f.call('/api/assets/lessons/reach/shared.png','GET',null,'nobody')).status,401);
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:1,code:'DEMO01'},'student');
  const asset=(file,who='student')=>f.call(`/api/assets/lessons/reach/${file}`,'GET',null,who).then(r=>r.status);
  let view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(view.lesson.slides.length,4,'頁數不變（進度點不會壞）');
  assert.deepEqual(view.lesson.slides[2],{id:'p2',title:'',body:'',pending:true});
  assert.deepEqual(view.lesson.slides[3],{id:'p3',title:'',body:'',pending:true});
  assert.equal(view.lesson.description,'');assert.deepEqual(view.lesson.objectives,[]);assert.equal(view.lesson.title,'翻到才送');
  assert(!/SECRET/.test(JSON.stringify(view)),'學生端的資料不含還沒翻到的頁的任何內容');
  // /api/student/session、即時推送（liveView）都一樣
  assert(!/SECRET/.test(JSON.stringify((await f.call('/api/student/session','GET',null,'student')).body)));
  const ticket=await liveTicket(new Request('http://localhost/api/live',{headers:{Cookie:f.cookie('student'),Origin:'http://localhost'}}),f.data);
  const live=JSON.parse(JSON.stringify(liveView(f.data,ticket)));
  assert(!/SECRET/.test(JSON.stringify(live)));assert.equal(live.lesson.slides[2].pending,true);
  // 還沒翻到的題目：作答、辨識都和不存在的題目一樣回「找不到」（不透露題型、選項範圍）
  const unknown=await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'x1',activityId:'nope',value:'bad'},'student');
  const early=await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'x2',activityId:'q2',value:'bad'},'student');
  assert.equal(early.status,404);assert.deepEqual(early.body,unknown.body);
  assert.equal((await f.call(`/api/sessions/${session.id}/ocr-work`,'POST',{imageId:'img',activityId:'q2'},'student')).status,404);
  // 截圖每次重用前都要回伺服器驗權
  const first=await f.call('/api/assets/lessons/reach/shared.png','GET',null,'student');
  assert.equal(first.headers.get('Cache-Control'),'private, no-cache');assert.equal(first.headers.get('ETag'),'"v1"');
  const cond=(file,who='student')=>f.call(`/api/assets/lessons/reach/${file}`,'GET',null,who,'http://localhost',{'If-None-Match':'"v1"'}).then(r=>r.status);
  assert.equal(await cond('shared.png'),304,'驗權通過才回 304');
  assert.equal(await cond('p2.png'),403,'快取驗證也要先驗權');
  assert.equal(await asset('shared.png'),200,'第 1 頁用到的共用圖');
  assert.equal(await asset('p2.png'),403);assert.equal(await asset('p3.png'),403);
  assert.equal(await asset('unused.png'),403,'沒有任何頁引用的檔案也不給學生');
  assert.equal((await f.call(`/api/sessions/${session.id}/slides/p3/html`,'GET',null,'student')).status,403);
  // 老師：全部看得到、全部讀得到
  const tv=(await f.call(`/api/sessions/${session.id}`)).body;
  assert.equal(tv.lesson.slides[2].title,'SECRET-TITLE');assert.equal(tv.lesson.description,'SECRET-DESC');
  for(const file of ['shared.png','p2.png','p3.png','unused.png'])assert.equal(await asset(file,'teacher'),200,file);
  assert.equal((await f.call(`/api/sessions/${session.id}/slides/p3/html`)).status,200);
  // 老師在第 3 頁畫的筆跡（還沒翻到）不送給學生
  assert.equal((await f.call(`/api/sessions/${session.id}/whiteboard`,'PUT',{slideId:'p3--fig1',strokes:[]})).status,200);
  assert.equal((await f.call(`/api/sessions/${session.id}/whiteboard`,'PUT',{slideId:'p0',strokes:[]})).status,200);
  view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.deepEqual(Object.keys(view.whiteboard),['p0']);
  // 老師翻到第 3 頁（index 2）：學生拿得到這一頁，第 4 頁還是佔位
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:2});
  view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(view.session.maxSlide,2);
  assert.equal(view.lesson.slides[2].title,'SECRET-TITLE');assert.equal(view.lesson.slides[2].body,'SECRET-BODY');
  assert.deepEqual(view.lesson.slides[2].figures,[fig('reach/p2.png')]);
  assert.equal(view.lesson.slides[2].activity.prompt,'SECRET-PROMPT');assert(!('correct'in view.lesson.slides[2].activity),'答案仍然要等公布');
  assert.equal(view.lesson.slides[3].pending,true);
  assert.equal(await asset('p2.png'),200);assert.equal(await asset('p3.png'),403);
  // 在第 3 頁作答、老師發回批改（之後用來測舊場次的過濾）
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'activity',value:true});
  assert.equal((await f.call(`/api/sessions/${session.id}/answers`,'POST',{submissionId:'a2',activityId:'q2',value:0},'student')).status,200);
  // 老師往回翻：已經翻過的頁不收回
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:0});
  view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(view.session.slideIndex,0);assert.equal(view.session.maxSlide,2);
  assert.equal(view.lesson.slides[2].title,'SECRET-TITLE');assert.equal(view.lesson.slides[3].pending,true);
  assert.equal(await asset('p2.png'),200);
  assert.equal(view.answers.length,1);
  // 舊場次（部署前開的課，沒有 maxSlide）：只看得到目前頁以前，後面頁的作答、批改、releaseRev 也不送
  const stored=f.data.sessions[session.id];
  stored.session.releaseRev={q2:1};const keep=stored.session.maxSlide;delete stored.session.maxSlide;
  const old=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert.equal(old.lesson.slides[2].pending,true);assert.deepEqual(old.answers,[]);assert(!('releaseRev'in old.session));
  assert.equal(await asset('p2.png'),403);
  assert.deepEqual((await f.call(`/api/sessions/${session.id}`)).body.session.releaseRev,{q2:1},'老師端照常');
  f.data.sessions[session.id].session.maxSlide=keep;
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:3});
  view=(await f.call(`/api/sessions/${session.id}`,'GET',null,'student')).body;
  assert(view.lesson.slides.every(s=>!s.pending));assert.equal(await asset('p3.png'),200);
  assert.equal((await f.call(`/api/sessions/${session.id}/slides/p3/html`,'GET',null,'student')).status,200);
  assert.deepEqual(Object.keys(view.whiteboard).sort(),['p0','p3--fig1']);
  // 別班的學生：讀不到（即使是共用圖）
  const other=(await f.call('/api/classes','POST',{name:'別班',seats:3})).body.classroom;
  assert.equal((await f.call('/api/login','POST',{role:'student',classCode:other.code,seat:1},'other')).status,200);
  assert.equal(await asset('shared.png','other'),403);
  // 翻回第 1 頁再結束（備份要分別保留 slideIndex 與 maxSlide）
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'slide',index:0});
  // 課堂結束：學生讀不到課本截圖；老師照常
  await f.call(`/api/sessions/${session.id}/control`,'POST',{action:'end'});
  assert.equal(await asset('shared.png'),403);assert.equal(await asset('p3.png','teacher'),200);
  // 備份還原保留 maxSlide 與放大截圖的筆跡（翻到後頁、翻回、備份、還原、讀回）
  const backup=(await f.call('/api/backup')).body;
  assert.equal(backup.sessions.find(s=>s.session.id===session.id).session.maxSlide,3);
  await f.call(`/api/sessions/${session.id}`,'DELETE');
  const restored=await f.call('/api/restore','POST',{backup});assert.equal(restored.status,200,JSON.stringify(restored.body));
  const back=(await f.call(`/api/sessions/${session.id}`)).body;
  assert.equal(back.session.maxSlide,3);assert.equal(back.session.slideIndex,0);assert.deepEqual(Object.keys(back.whiteboard).sort(),['p0','p3--fig1']);
  // 教材裡寫了 pending 也不會保留（只由伺服器設定）
  assert(!('pending'in validateLesson({...lesson,slides:[{...lesson.slides[1],pending:true}]}).slides[0]));
  // 「--」保留給白板鍵：頁 ID 不能含「--」（否則 p0--fig0 分不清是哪一頁的筆跡）
  assert.throws(()=>validateLesson({...lesson,slides:[lesson.slides[0],{...lesson.slides[1],id:'p0--fig0'}]}),/--/);
  assert.equal(validateLesson({...lesson,slides:[lesson.slides[0],{...lesson.slides[1],id:'p0--fig0'}]},{legacy:true}).slides[1].id,'p0--fig0','備份還原接受舊版允許的頁 ID');
  assert.deepEqual(inkOwners('p0--fig0',[{id:'p0'},{id:'p0--fig0'}]),['p0--fig0','p0'],'舊資料有歧義時兩頁都算');
  assert.deepEqual(inkOwners('p0--anim',[{id:'p0'}]),['p0']);assert.deepEqual(inkOwners('zz--fig1',[{id:'p0'}]),[]);
});

test('練功坊問身分（/api/practice/_whoami）：老師拿自己的班級，學生拿自己的班，沒登入 401',async()=>{
  const f=fixture();
  assert.equal((await f.call('/api/practice/_whoami','GET',null,'nobody')).status,401);
  await f.call('/api/login','POST',TEACHER);
  const t=await f.call('/api/practice/_whoami');
  assert.equal(t.status,200);
  assert.equal(t.body.who.user.role,'teacher');
  const demo=t.body.who.classes.find(c=>c.name.includes('DEMO')||c.seats===40);
  assert.ok(demo&&demo.seats>0);
  assert.equal(t.body.who.classroom,undefined);
  await f.call('/api/login','POST',{role:'student',classCode:'DEMO801',seat:5},'s5');
  const s=await f.call('/api/practice/_whoami','GET',null,'s5');
  assert.equal(s.status,200);
  assert.equal(s.body.who.user.seat,5);
  assert.equal(s.body.who.classroom.id,s.body.who.user.classId);
  assert.equal(s.body.who.classes,undefined,'學生拿不到班級清單');
});

test('儀表板輕量版（?lite=1）不含 slides 且含 raids，GET /api/lessons/:id 按需讀取完整課程',async()=>{
  const {f}=await setup();
  const full=await f.call('/api/dashboard');
  const lite=await f.call('/api/dashboard?lite=1');
  assert.equal(full.status,200);assert.equal(lite.status,200);
  assert.equal(lite.body.lessons.length,full.body.lessons.length);
  assert.ok(lite.body.lessons.length>0);
  const first=lite.body.lessons[0];
  assert.equal('slides' in first,false,'lite 版課程不可帶 slides');
  assert.equal(typeof first.slideCount,'number');
  assert.equal(typeof first.vizCount,'number');
  assert.equal(typeof first.activityCount,'number');
  assert.ok(Array.isArray(first.phases));
  assert.ok(Array.isArray(lite.body.raids)&&lite.body.raids.some(g=>g.lessonId==='g8-2-2d'));
  assert.ok(JSON.stringify(lite.body).length < JSON.stringify(full.body).length);

  // GET /api/lessons/:id 按需讀取完整課程，並守住權限與 404
  assert.equal((await f.call('/api/dashboard?lite=1','GET',null,'student')).status,403);
  const one=await f.call(`/api/lessons/${first.id}`);
  assert.equal(one.status,200);
  assert.ok(Array.isArray(one.body.lesson.slides)&&one.body.lesson.slides.length===first.slideCount);
  assert.equal((await f.call('/api/lessons/no-such-lesson-id')).status,404);
  assert.equal((await f.call(`/api/lessons/${first.id}`,'GET',null,'student')).status,403);
  f.data.lessons.foreign={...one.body.lesson,id:'foreign',ownerId:'teacher-two'};
  assert.equal((await f.call('/api/lessons/foreign')).status,403);
});

test('課前暖身與課後後設認知自評頁禁止規則（含正規化、誤殺防護與 legacy 例外）',async()=>{
  const {f,lesson}=await setup();
  const s0=lesson.slides[0];
  const mid={...s0,id:'mid-compare',phase:'比較分析',eyebrow:'02 / 比較解法',title:'哪一個不一樣？比較兩種解法',activity:{id:'mid-q',type:'single',prompt:'哪一個作法較簡潔？',options:['甲','乙'],correct:[0]}};
  const tail={...s0,id:'tail-practice',phase:'精熟練習',eyebrow:'03 / 練習',title:'隨堂練習',activity:{id:'tail-q',type:'numeric',prompt:'計算 2+3',answer:'5'}};
  // 正向：第 1 頁「提取練習」含「哪一個不一樣」但有標準答案的正式數學題＋中段正課含「哪一個不一樣」皆應放行
  const firstGraded={...s0,id:'first-wodb-graded',phase:'提取練習',eyebrow:'01 / 提取練習',title:'哪一個不一樣？比較四個算式的值',activity:{id:'first-q',type:'single',prompt:'哪一個的值和其他三個不同？',options:['2+3','1+4','5+0','2×3'],correct:[3]}};
  const okLesson={...lesson,slides:[firstGraded,mid,tail]};
  assert.equal(validateLesson(okLesson).slides[1].title,'哪一個不一樣？比較兩種解法');
  assert.equal((await f.call(`/api/lessons/${lesson.id}`,'PUT',{lesson:okLesson})).status,200);
  // 負向：第 1 頁含空白／全形無正解「哪一個不一樣」、「估一估」或 phase「暖身」
  const badWarm1={...lesson,slides:[{...s0,title:'　哪　一　個　不　一　樣 ？',activity:{id:'w1',type:'single',prompt:'選一個',options:['A','B']}},tail]};
  const badWarm2={...lesson,slides:[{...s0,title:'估 一 估：面積大約是多少'},tail]};
  const badWarm3={...lesson,slides:[s0,{...mid,phase:' 暖 身 '},tail]};
  for(const bad of [badWarm1,badWarm2,badWarm3]){
    assert.throws(()=>validateLesson(bad));
    assert.equal((await f.call(`/api/lessons/${lesson.id}`,'PUT',{lesson:bad})).status,400);
  }
  // 負向：結尾自評量表（含標題、題幹「掌握了多少」、後設認知，或接在課後檢核／單元總測驗／魔王戰前面）
  const badScale={...lesson,slides:[s0,{id:'end-rate',phase:'回顧',eyebrow:'最後 / 自評',title:'給自己打分數',body:'評估掌握度',activity:{id:'end-rate-q',type:'scale',prompt:'給自己幾分？',min:1,max:5}}]};
  const badPromptScale={...lesson,slides:[s0,{id:'end-prompt-rate',phase:'回顧',eyebrow:'02 / 小結',title:'本節回顧',body:'自評',activity:{id:'end-prompt-q',type:'scale',prompt:'今天的內容，我掌握了多少？',min:1,max:5}}]};
  const badEyebrowScale={...lesson,slides:[s0,{id:'end-eyebrow-rate',phase:'回顧',eyebrow:'02 / 今天的內容，我掌握了多少？',title:'本節回顧',body:'自評',activity:{id:'end-eyebrow-q',type:'scale',prompt:'學習回饋',min:1,max:5}}]};
  const badBeforeQuizRaid={...lesson,slides:[s0,{id:'end-before-special',phase:'回顧',eyebrow:'02 / 小結',title:'學習把握度',body:'自評',activity:{id:'end-sp-q',type:'scale',prompt:'今天的內容，我掌握了多少？',min:1,max:5}},{id:'q1',phase:'測驗',title:'課後檢核',body:'',quizPage:true},{id:'u1',phase:'總測驗',title:'單元總測驗',body:'',unitQuizPage:true},{id:'r1',phase:'魔王戰',title:'魔王戰',body:'',raidPage:true}]};
  const badMeta={...lesson,slides:[s0,{...mid,phase:'後設認知'}]};
  for(const bad of [badScale,badPromptScale,badEyebrowScale,badBeforeQuizRaid,badMeta]){
    assert.throws(()=>validateLesson(bad));
    assert.equal((await f.call(`/api/lessons/${lesson.id}`,'PUT',{lesson:bad})).status,400);
  }
  // legacy 還原允許保留舊課程
  assert.equal(validateLesson(badWarm1,{legacy:true}).slides.length,2);
  assert.equal(validateLesson(badScale,{legacy:true}).slides.length,2);
});

test('全堂 AI 整理全班迷思（session-summary）：彙整選擇／數值／手寫作答、未確認不外傳自由文字、36KB 總預算、異圖同題幹分離、跨教師 403，且舊版遷移不覆寫自訂或還原課程',async()=>{
  const {f,lesson,session}=await setup();
  // 1) 驗證 GET /api/dashboard：
  // (a) 新版未遭修改的目錄課程（即使 updatedAt 不同）會自動同步
  const origTitle=f.data.lessons[lesson.id].title;
  const curCatalogHash = f.data.catalog[lesson.id];
  f.data.lessons[lesson.id] = { ...f.data.lessons[lesson.id], updatedAt: '2026-10-01T00:00:00.000Z' };
  f.data.catalog[lesson.id] = 'stale-hash';
  const synced=await f.call('/api/dashboard?lite=1');
  assert.equal(synced.status,200);
  assert.equal(synced.body.lessons.find(l=>l.id===lesson.id).title,origTitle);
  assert.equal(f.data.catalog[lesson.id],curCatalogHash,'新版未遭修改的目錄課程（排除 updatedAt）會自動同步最新雜湊');

  // (b) 實際模擬從舊版 d2e2618（無 catalogLessonHash、帶舊 updatedAt、尚含 a-exit 短答出場券）升級：
  //     改讀固定 fixture（tests/fixtures/legacy-g8-1-1a-d2e2618.json），不依賴 git 歷史，確保淺層 CI checkout 也能通過！
  const { readFile } = await import('node:fs/promises');
  const oldG811aRaw = JSON.parse(await readFile(resolve('tests/fixtures/legacy-g8-1-1a-d2e2618.json'), 'utf8'));
  const contentHashLocal = (txt) => { let h = 0x811c9dc5; for (let i = 0; i < txt.length; i++) h = Math.imul(h ^ txt.charCodeAt(i), 0x01000193); return (h >>> 0).toString(16); };
  const oldCatHash = contentHashLocal(JSON.stringify(oldG811aRaw));
  const oldValidated = validateLesson(oldG811aRaw, { legacy: true });
  oldValidated.updatedAt = '2026-10-01T00:00:00.000Z';
  assert.ok(oldValidated.slides.some((s) => s.id === 'a-exit'), 'd2e2618 舊版 g8-1-1a 原本含有 a-exit');
  f.data.lessons['g8-1-1a'] = { ...oldValidated, ownerId: 'teacher' };
  f.data.catalog['g8-1-1a'] = oldCatHash;
  delete f.data.catalogLessonHash['g8-1-1a'];
  const upgraded = await f.call('/api/dashboard?lite=1');
  assert.equal(upgraded.status, 200);
  assert.ok(!f.data.lessons['g8-1-1a'].slides.some((s) => s.id === 'a-exit'), '未修改之 d2e2618 舊版課程應成功自動升級並移除 a-exit');
  assert.ok(f.data.catalogLessonHash['g8-1-1a'], '升級後應寫入新版 catalogLessonHash');

  // (c) 模擬舊版升級遷移：state.catalog[id] 仍殘留、沒有 catalogLessonHash，但課程曾被教師手動改過標題 → 不得覆寫！
  f.data.lessons[lesson.id]={...f.data.lessons[lesson.id],title:'舊版已手動編輯標題'};
  f.data.catalog[lesson.id]='legacy-stale-hash';
  delete f.data.catalogLessonHash[lesson.id];
  const afterLegacyEdited=await f.call('/api/dashboard?lite=1');
  assert.equal(afterLegacyEdited.body.lessons.find(l=>l.id===lesson.id).title,'舊版已手動編輯標題','舊版殘留 catalog 標記之自訂課程絕不被覆寫');

  // 教師自行編輯（PUT）同 ID 課程後，不再被目錄自動覆寫
  const customEdited={...lesson,title:'教師自訂修改版'};
  assert.equal((await f.call(`/api/lessons/${lesson.id}`,'PUT',{lesson:customEdited})).status,200);
  assert.equal(f.data.catalog[lesson.id],undefined);
  const afterCustom=await f.call('/api/dashboard?lite=1');
  assert.equal(afterCustom.body.lessons.find(l=>l.id===lesson.id).title,'教師自訂修改版','教師自訂課程不被 syncCatalog 覆寫');

  // 還原備份（POST /api/restore）後，還原的課程即使同 ID 也不會被 GET /api/dashboard 覆寫
  const bak=(await f.call('/api/backup')).body;
  const targetInBak=bak.lessons.find(l=>l.id===lesson.id);
  targetInBak.title='備份還原舊版標題';
  assert.equal((await f.call('/api/restore','POST',{backup:bak})).status,200);
  const afterRestore=await f.call('/api/dashboard?lite=1');
  assert.equal(afterRestore.body.lessons.find(l=>l.id===lesson.id).title,'備份還原舊版標題','剛還原的課程不被 syncCatalog 覆寫');

  // 2) 建立含選擇、未授權數值、已授權數值、未授權拍照數值、已授權手寫、敏感題、未授權手寫、未授權短答的課程
  const rub={criteria:[{id:'c1',label:'作法',points:2,levels:[{score:0,description:'無'},{score:2,description:'正確'}]}],reference:'正確解法'};
  const mixLesson={
    schemaVersion:1,id:'mix-summary-test',title:'全堂迷思測試課',description:'測試',subject:'數學',duration:45,objectives:['測試'],
    slides:[
      {id:'p1',phase:'預測',eyebrow:'01 / 預測',title:'面積選擇',body:'選一項',activity:{id:'q-single',type:'single',prompt:'(a+b)² 展開有幾項？',options:['2 項','3 項','4 項'],correct:[1]}},
      {id:'p2',phase:'隨堂練習',eyebrow:'02 / 隨堂未授權',title:'未授權數值',body:'算一算',activity:{id:'q-num-noai',type:'numeric',prompt:'計算 11²',answer:'121',aiAllowed:false}},
      {id:'p2b',phase:'隨堂練習',eyebrow:'02b / 隨堂授權',title:'已授權數值',body:'算一算',activity:{id:'q-num-ai',type:'numeric',prompt:'計算 13²',answer:'169',aiAllowed:true}},
      {id:'p3',phase:'隨堂練習',eyebrow:'03 / 未授權拍照',title:'未授權拍照數值',body:'算一算',activity:{id:'q-photo-noai',type:'numeric',prompt:'計算 12²',answer:'144',photoWork:{},rubric:rub,aiAllowed:false}},
      {id:'p4',phase:'錯誤分析',eyebrow:'04 / 手寫',title:'手寫理由',body:'寫出理由',activity:{id:'q-canvas',type:'canvas',prompt:'說明錯在哪裡',aiAllowed:true,rubric:rub}},
      {id:'p5',phase:'錯誤分析',eyebrow:'05 / 敏感',title:'敏感回饋',body:'敏感',activity:{id:'q-sens',type:'canvas',prompt:'私密回饋',sensitive:true,aiAllowed:true,rubric:rub}},
      {id:'p6',phase:'錯誤分析',eyebrow:'06 / 禁止AI',title:'禁止 AI 手寫',body:'不送 AI',activity:{id:'q-noai',type:'canvas',prompt:'不傳 AI',aiAllowed:false,rubric:rub}},
      {id:'p7',phase:'概念整理',eyebrow:'07 / 禁止AI短答',title:'禁止 AI 短答',body:'不送 AI',activity:{id:'q-short-noai',type:'short',prompt:'不傳 AI',aiAllowed:false}},
    ],
  };
  assert.equal((await f.call('/api/lessons/mix-summary-test','PUT',{lesson:mixLesson})).status,200);
  const s2=(await f.call('/api/sessions','POST',{lessonId:'mix-summary-test',classId:session.classId})).body.session;
  assert.equal((await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id},'student')).status,403);
  const emptyRes=await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id});
  assert.equal(emptyRes.status,200);
  assert.match(emptyRes.body.text,/尚未收到任何學生作答/);
  // 空場次帶偽造憑證與 confirmedTexts 亦直接回 400
  assert.equal((await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id,confirmedTexts:['偷渡'],confirmToken:'bad.tok'})).status,400);

  // 僅有敏感題／未授權手寫與短答作答時，回報「目前沒有可供 AI 分析的作答」
  for (const [idx,actId,val] of [[5,'q-sens',{text:'PRIVATE_SENSITIVE_TEXT'}],[6,'q-noai',{text:'DISALLOWED_CANVAS_TEXT'}],[7,'q-short-noai','DISALLOWED_SHORT_TEXT']]) {
    await f.call(`/api/sessions/${s2.id}/control`,'POST',{action:'slide',index:idx});
    await f.call(`/api/sessions/${s2.id}/control`,'POST',{action:'activity',value:true});
    assert.equal((await f.call(`/api/sessions/${s2.id}/answers`,'POST',{submissionId:`sub-ex-${idx}`,activityId:actId,value:val},'student')).status,200);
  }
  const allExcluded=await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id});
  assert.equal(allExcluded.status,200);
  assert.match(allExcluded.body.text,/目前沒有可供 AI 分析的作答/);

  // 補上選擇、未授權數值（輸入單人原始數值 111）、已授權數值（輸入 155 與 8 位數字學號 11203456）、已授權手寫（含未標註姓名「陳大文」與 PII）
  for (const [idx,actId,val] of [[0,'q-single',0],[1,'q-num-noai','111'],[2,'q-num-ai','155'],[4,'q-canvas',{text:'陳大文寫的：漏掉 2ab，test@school.edu.tw',work:'10+1=11'}]]) {
    await f.call(`/api/sessions/${s2.id}/control`,'POST',{action:'slide',index:idx});
    await f.call(`/api/sessions/${s2.id}/control`,'POST',{action:'activity',value:true});
    assert.equal((await f.call(`/api/sessions/${s2.id}/answers`,'POST',{submissionId:`sub-ok-${idx}`,activityId:actId,value:val},'student')).status,200);
  }
  const st2=f.data.sessions[s2.id];
  // 已授權數值題補：座號 2 也答錯 155（使 155 達 count >= 2）、座號 3 單人錯答 149（count=1 應被抑制）、座號 4 與 5 皆輸入帶連字號市話 02-2345-6789（應被排除）與 8 位學號 11203456（應被排除）
  st2.answers.push({id:'ans-num-dup',submissionId:'sub-ndup',userId:'demo-class-2',seat:2,activityId:'q-num-ai',value:'155',correct:false,submittedAt:new Date().toISOString()});
  st2.answers.push({id:'ans-num-solo',submissionId:'sub-nsolo',userId:'demo-class-3',seat:3,activityId:'q-num-ai',value:'149',correct:false,submittedAt:new Date().toISOString()});
  st2.answers.push({id:'ans-num-tel1',submissionId:'sub-ntel1',userId:'demo-class-4',seat:4,activityId:'q-num-ai',value:'02-2345-6789',correct:false,submittedAt:new Date().toISOString()});
  st2.answers.push({id:'ans-num-tel2',submissionId:'sub-ntel2',userId:'demo-class-5',seat:5,activityId:'q-num-ai',value:'02-2345-6789',correct:false,submittedAt:new Date().toISOString()});
  st2.answers.push({id:'ans-num-id',submissionId:'sub-nid',userId:'demo-class-6',seat:6,activityId:'q-num-ai',value:'11203456',correct:false,submittedAt:new Date().toISOString()});
  st2.answers.push({id:'ans-photo-noai',submissionId:'sub-pnoai',userId:'demo-class-1',seat:1,activityId:'q-photo-noai',value:{strokes:[],imageId:'SECRET_IMG_1',ocr:'SECRET_OCR_NOAI',work:'SECRET_WORK_NOAI'},correct:false,submittedAt:new Date().toISOString()});
  st2.grades={...(st2.grades||{}),'ans-photo-noai':{answerId:'ans-photo-noai',mode:'mock',scores:[],total:0,max:1,correct:false,feedback:'錯',finals:['UNPARSED_FREE_TEXT_FINALS'],gradedAt:new Date().toISOString()}};
  st2.answers.push({id:'ans-canvas-imgonly',submissionId:'sub-cimg',userId:'demo-class-2',seat:2,activityId:'q-canvas',value:{strokes:[],imageId:'SECRET_IMAGE_ID_99',ocr:'raw_ocr_email@example.com'},submittedAt:new Date().toISOString()});

  // 模擬同題幹、同選項、但附圖與正解不同的兩場測驗 → 不得合併！
  const makeUnitRun=(id,stem,opts,answer,figure)=>({
    id,mode:'class',unit:true,startedAt:Date.now(),seconds:60,endedAt:Date.now()-500,graceUntil:Date.now()-500,
    paper:{picks:[{variant:0,order:[0,1]}]},
    bank:{section:'1-1',title:'總測驗',slots:[{id:'slot-1',topic:'t1',variants:[{stem,options:opts,answer,figure}]}]},
  });
  st2.quizRuns=[
    makeUnitRun('run-1','如圖，求角度 x',['30°','60°'],0,'<svg>fig-A</svg>'),
    makeUnitRun('run-2','如圖，求角度 x',['30°','60°'],1,'<svg>fig-B</svg>'),
  ];
  st2.quizSheets={
    'run-1':{'1':{answers:[1],startedAt:Date.now(),submittedAt:Date.now()}},
    'run-2':{'1':{answers:[0],startedAt:Date.now(),submittedAt:Date.now()}},
  };

  const mockSum=await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id});
  assert.equal(mockSum.status,200);
  assert.equal(mockSum.body.mode,'mock');
  assert.match(mockSum.body.text,/選擇題 1 題、數值題 3 題、手寫／拍照題 1 題/);
  assert.match(mockSum.body.text,/2 題課後測驗統計/);

  const origFetch=globalThis.fetch;
  let capturedBody='';
  let fetchCalls=0;
  try {
    f.env.AI_API_KEY='test-key';
    f.env.AI_MODEL='test-model';
    f.env.AI_BASE_URL='https://provider.example/v1';
    globalThis.fetch=async(_u,init)=>{
      fetchCalls++;
      capturedBody=String(init?.body||'');
      return Response.json({choices:[{message:{content:'全班迷思整理結果'}}]});
    };

    // 跨教師存取 session-summary → 403 且絕不呼叫供應商
    f.data.sessions['foreign-sess']={...structuredClone(st2),ownerId:'other-teacher',session:{...st2.session,id:'foreign-sess'}};
    const crossRes=await f.call('/api/ai','POST',{task:'session-summary',sessionId:'foreign-sess'});
    assert.equal(crossRes.status,403);
    assert.equal(fetchCalls,0,'跨教師 403 不得呼叫 AI 供應商');

    // 單題數值 response-summary：排除帶連字號電話與低頻單人錯答（149），只保留 count>=2 的純數學值（155）
    const singleNum=await f.call('/api/ai','POST',{task:'response-summary',sessionId:s2.id,activityId:'q-num-ai'});
    assert.equal(singleNum.status,200);
    const singleNumPayload=JSON.parse(JSON.parse(capturedBody).messages.find(m=>m.role==='user').content);
    assert.deepEqual(singleNumPayload.answerDistribution,[{answer:'155',count:2}]);
    assert.doesNotMatch(capturedBody,/02-2345-6789|11203456|"149"/);

    // response-summary 含自由文字時未確認直接回 confirm 預覽＋confirmToken（不呼叫供應商、不洩漏 imageId/ocr）
    const callsBeforeConfirm=fetchCalls;
    const singleConfirm=await f.call('/api/ai','POST',{task:'response-summary',sessionId:s2.id,activityId:'q-canvas'});
    assert.equal(singleConfirm.status,200);
    assert.equal(singleConfirm.body.mode,'confirm');
    assert.ok(singleConfirm.body.confirmToken,'應核發伺服器短效確認憑證');
    assert.equal(fetchCalls,callsBeforeConfirm,'未確認自由文字前不得呼叫供應商');
    assert.doesNotMatch(JSON.stringify(singleConfirm.body),/SECRET_IMAGE_ID_99|raw_ocr_email@example\.com|test@school\.edu\.tw/);
    // 偽造／缺少 confirmToken 送出 confirmedTexts → 400 且 0 呼叫、不扣額度
    const usageBeforeBad=Object.values(f.data.aiUsage)[0]||0;
    const badTokRes=await f.call('/api/ai','POST',{task:'response-summary',sessionId:s2.id,activityId:'q-canvas',confirmedTexts:['未經預覽的文字'],confirmToken:'forged.token'});
    assert.equal(badTokRes.status,400);
    assert.equal(fetchCalls,callsBeforeConfirm);
    assert.equal(Object.values(f.data.aiUsage)[0]||0,usageBeforeBad);
    // 教師刪除姓名後帶合法 confirmToken 確認送出 → 呼叫供應商且只含確認後文字
    const singleLive=await f.call('/api/ai','POST',{task:'response-summary',sessionId:s2.id,activityId:'q-canvas',confirmedTexts:['漏掉 2ab'],confirmToken:singleConfirm.body.confirmToken});
    assert.equal(singleLive.status,200);
    assert.equal(singleLive.body.mode,'live');
    assert.equal(fetchCalls,callsBeforeConfirm+1);
    assert.match(capturedBody,/漏掉 2ab/);
    assert.doesNotMatch(capturedBody,/陳大文|SECRET_IMAGE_ID_99|raw_ocr_email@example\.com/);

    // session-summary 預設（未帶 confirmedTexts）只送匿名統計，絕不送出未經教師確認之自由文字、未授權數值原值、單人低頻值或電話／學號
    const liveStatsOnly=await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id});
    assert.equal(liveStatsOnly.status,200);
    assert.equal(liveStatsOnly.body.mode,'live');
    const userPayload=JSON.parse(JSON.parse(capturedBody).messages.find(m=>m.role==='user').content);
    assert.equal(userPayload.quiz.length,2,'同題幹同選項但異圖異解之兩題不得合併');
    assert.equal(userPayload.numeric.find(x=>x.slide==='未授權數值').topWrong,undefined,'未授權數值題不得送出個別填答值');
    assert.deepEqual(userPayload.numeric.find(x=>x.slide==='已授權數值').topWrong,[{answer:'155',count:2}],'已授權數值題排除電話／學號與單人低頻值，只保留 count>=2 純數學值');
    assert.doesNotMatch(capturedBody,/陳大文|漏掉 2ab|PRIVATE_SENSITIVE_TEXT|DISALLOWED_CANVAS_TEXT|DISALLOWED_SHORT_TEXT|UNPARSED_FREE_TEXT_FINALS|SECRET_IMG_1|SECRET_OCR_NOAI|SECRET_WORK_NOAI|SECRET_IMAGE_ID_99|raw_ocr_email@example\.com|02-2345-6789|11203456|"149"|demo-class-1/);
    assert.doesNotMatch(JSON.stringify(userPayload.numeric),/"111"/);

    // session-summary 未取憑證直接帶 confirmedTexts → 400 且不呼叫供應商
    const callsBeforeSessBad=fetchCalls;
    assert.equal((await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id,confirmedTexts:['偷渡文字']})).status,400);
    assert.equal(fetchCalls,callsBeforeSessBad);

    // session-summary 預覽模式回 confirm＋confirmToken（不扣額度、不呼叫供應商），教師去姓名後帶 confirmToken 送出
    const prevRes=await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id,preview:true});
    assert.equal(prevRes.status,200);
    assert.equal(prevRes.body.mode,'confirm');
    assert.ok(prevRes.body.confirmToken);
    assert.equal(fetchCalls,callsBeforeSessBad);
    const liveWithConfirmed=await f.call('/api/ai','POST',{task:'session-summary',sessionId:s2.id,confirmedTexts:['漏掉 2ab'],confirmToken:prevRes.body.confirmToken});
    assert.equal(liveWithConfirmed.status,200);
    assert.match(capturedBody,/漏掉 2ab/);
    assert.doesNotMatch(capturedBody,/陳大文/);

    // 驗證純基礎選擇題超大課程（40 頁長題幹長選項）也嚴格受 36,000 UTF-8 位元組上限控管，且無合格手寫題時帶 confirmedTexts 會被拒 400
    const hugeSlides=Array.from({length:40},(_,i)=>({
      id:`hc-${i}`,phase:'預測',eyebrow:`0${i+1}`,title:`很長的選擇題標題第${i+1}頁`.repeat(4),body:'選',
      activity:{id:`hc-q-${i}`,type:'single',prompt:`這是一段很長的數學選擇題題幹說明第${i+1}題`.repeat(6),options:['很長選項一'.repeat(12),'很長選項二'.repeat(12),'很長選項三'.repeat(12),'很長選項四'.repeat(12)],correct:[0]},
    }));
    const hugeLesson={schemaVersion:1,id:'huge-choice-test',title:'超大選擇題測試',description:'測試',subject:'數學',duration:45,objectives:['測試'],slides:hugeSlides};
    assert.equal((await f.call('/api/lessons/huge-choice-test','PUT',{lesson:hugeLesson})).status,200);
    const sHuge=(await f.call('/api/sessions','POST',{lessonId:'huge-choice-test',classId:session.classId})).body.session;
    const hugeStore=f.data.sessions[sHuge.id];
    for (let i=0;i<40;i++) hugeStore.answers.push({id:`ha-${i}`,submissionId:`hs-${i}`,userId:'demo-class-1',seat:1,activityId:`hc-q-${i}`,value:1,correct:false,submittedAt:new Date().toISOString()});
    assert.equal((await f.call('/api/ai','POST',{task:'session-summary',sessionId:sHuge.id,confirmedTexts:['無手寫題不應接受']})).status,400);
    const hugeSum=await f.call('/api/ai','POST',{task:'session-summary',sessionId:sHuge.id});
    assert.equal(hugeSum.status,200);
    assert.equal(hugeSum.body.truncated,true);
    const hugeUserMsg=JSON.parse(capturedBody).messages.find(m=>m.role==='user').content;
    assert.ok(Buffer.byteLength(hugeUserMsg,'utf8')<=36_000,`基礎統計本身也必須 <= 36,000 bytes，實際 ${Buffer.byteLength(hugeUserMsg,'utf8')}B`);
    assert.equal(JSON.parse(hugeUserMsg).samplesTruncated,true);
  } finally {
    globalThis.fetch=origFetch;
    delete f.env.AI_API_KEY;
    delete f.env.AI_MODEL;
    delete f.env.AI_BASE_URL;
  }
});
