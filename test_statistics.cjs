'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('src/index.html','utf8');
const code=html.match(/<script id="optional-statistics">([\s\S]*?)<\/script>/)[1];
function run({enabled=true,host='molmate.github.io',path='/karacsonyi_jatek/',networkFails=false,saved=null}={}){
  const events={},ui={},requests=[],queue=[];
  const element=()=>({hidden:true,addEventListener(n,f){this[n]=f;},closest(){return {open:false};},appendChild(){}});
  const context={puzzle:{label:'2026-12-01'},location:{hostname:host,pathname:path},URL,
    document:{getElementById(id){return ui[id]??=element();},createElement:element},
    window:{addEventListener(n,f){events[n]=f;}},
    sessionStorage:{getItem(){return saved;},setItem(){}},
    setTimeout(f){queue.push(f);},
    fetch(url,options){requests.push({url,options});if(networkFails)throw Error('offline');return Promise.resolve();}};
  vm.runInNewContext(enabled?code.replace("const endpoint = '';","const endpoint = 'https://example-test.goatcounter.com/count';"):code,context);
  return {events,ui,requests,flush(){while(queue.length)queue.shift()();}};
}
{
 const t=run({enabled:false});assert.equal(t.requests.length,0);assert.equal(Object.keys(t.events).length,0);
}
{
 const t=run({path:'/Kari_teszt/'});assert.equal(Object.keys(t.events).length,0);
}
{
 const t=run();t.events['kari-stat-start']();t.events['kari-stat-solved']({detail:123});t.flush();assert.equal(t.requests.length,0);
 t.ui['stats-yes'].click();t.events['kari-stat-start']();t.events['kari-stat-start']();t.events['kari-stat-solved']({detail:123});t.events['kari-stat-solved']({detail:123});t.flush();
 assert.deepEqual(t.requests.map(r=>new URL(r.url).searchParams.get('p')),['/advent/2026-12-01/open','/advent/2026-12-01/start','/advent/2026-12-01/solved','/advent/2026-12-01/time-2-5min']);
 assert(t.requests.every(r=>r.options.credentials==='omit'&&r.options.referrerPolicy==='no-referrer'));
 t.ui['stats-withdraw'].click();t.events['kari-stat-start']();t.flush();assert.equal(t.requests.length,4);
}
{
 const t=run({networkFails:true});t.ui['stats-yes'].click();t.events['kari-stat-start']();t.events['kari-stat-solved']({detail:0});assert.doesNotThrow(()=>t.flush());assert.equal(t.requests.length,4);
}
{
 const t=run();t.ui['stats-yes'].click();t.ui['stats-withdraw'].click();t.flush();assert.equal(t.requests.length,0);
}
{
 const t=run({saved:'no'});assert.equal(t.ui['stats-choice'].hidden,true);t.flush();assert.equal(t.requests.length,0);
}
console.log('6 analytics isolation/consent tests passed');