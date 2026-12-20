// Verify the self-contained audition file with an offline, muted headless browser.
'use strict';
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const html=path.join(root,'dist','Nivea_Romance_01_Audition.html');
const report=path.join(root,'qa','r01preview.json');
const json=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,''));
const sha=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const data=json('data/handoff/R01.json');
const intro=json('preview/prologue.json');
const items=data.lines.map((r,i)=>({...r,number:i+1,sha:sha(path.join(__dirname,'audio',r.LineID+'.mp3'))}));
const old=Object.entries(intro).map(([LineID,r])=>({LineID,number:r.number,sha:r.mp3_sha256,VoiceEN:r.voice,ResponseZH:r.text}));
const out={status:'PASS',version:'0.2.8',html_sha256:sha(html),offline:true,
           mode:'headless Chrome, muted audio. Preview routes only. No game run.',slots_per_viewport:{}};
const save=r=>fs.writeFileSync(report,JSON.stringify(r,null,2)+'\n');
async function run() {
  const browser=await chromium.launch({channel:'chrome',headless:true,
    args:['--mute-audio','--disable-background-networking']});
  const issues=[];
  async function open(opts) {
    const p=await browser.newPage({offline:true,...opts});
    p.setDefaultTimeout(7000);
    p.on('pageerror',e=>issues.push(String(e)));
    p.on('request',r=>{if(/^https?:/.test(r.url()))issues.push('HTTP request')});
    await p.goto(pathToFileURL(html).href);
    return p;
  }
  try {
    const page=await open({viewport:{width:1280,height:960}});
    const loc=x=>page.locator(x);
    assert.equal(await loc('#read article').count(),38);
    assert.equal(await loc('#read .voice').count(),100);
    assert.equal(await loc('#origin option').count(),32);
    assert.equal(await loc('audio').count(),1);
    assert.equal(await loc('#audition').evaluate(el=>el.paused&&!el.hasAttribute('src')),true);
    out.no_autoplay=true;
    out.browser=browser.version();
    if(process.argv.includes('--screens')){
      const folder=path.join(root,'local','voice');
      fs.mkdirSync(folder,{recursive:true});
      for (const width of [1280,390,320,780]) {
        await page.setViewportSize({width,height:930});
        await page.screenshot({path:path.join(folder,'preview-'+width+'.png')});
      }
      await page.setViewportSize({width:1280,height:960});
    }
    const checks=await page.evaluate(async ({items,old,data})=>{
      const check=(ok,why)=>{if(!ok)throw Error(why)};
      const clips=JSON.parse(document.querySelector('#clips').textContent);
      const catalog=JSON.parse(document.querySelector('#data').textContent);
      const audio=new OfflineAudioContext(1,512,22050);
      check(Object.keys(clips).length===103,'missing audio');
      check(JSON.stringify(catalog.edges)===JSON.stringify(data.edges),'source route text');
      let decoded=0,minMatch=1,maxDurationError=0;
      for(const r of items.concat(old)) {
        const id=r.LineID,clip=clips[id];
        check(clip && clip.number===r.number,id+' clip or index');
        if(r.number<200) {
          const row=document.querySelector('.entry[data-id="'+id+'"]');
          check(row && row.querySelector('.voice').dataset.line===id,id+' player mapping');
          check(row.querySelector('.her .zh').textContent===r.ResponseZH,id+' Chinese response');
          check(row.querySelector('.her .en').textContent===r.VoiceEN,id+' English response');
          check(row.querySelector('.tech').textContent.includes(id),id+' identifier');
          check(row.querySelector('.serial').textContent==='#'+String(r.number).padStart(3,'0'),id+' label');
          check(row.closest('article').querySelector('h3').textContent===r.Title,id+' scene title');
          for(const e of data.edges.filter(e=>e.LineID===id&&e.Kind==='PLAYER')) {
            const opts=[...row.querySelectorAll('.you')];
            check(opts.some(o=>o.querySelector('.zh').textContent===e.PlayerZH&&o.querySelector('.en').textContent===e.PlayerEN),id+' choice '+e.EdgeID);
          }
        }
        const bytes=Uint8Array.from(atob(clip.mp3),c=>c.charCodeAt(0));
        const fingerprint=await crypto.subtle.digest('SHA-256',bytes);
        const hex=Array.from(new Uint8Array(fingerprint)).map(n=>n.toString(16).padStart(2,'0')).join('');
        check(r.sha===hex,id+' MP3 bytes');
        const buffer=await audio.decodeAudioData(bytes.buffer);
        check(buffer.numberOfChannels===1&&buffer.sampleRate===22050,id+' format');
        const error=Math.abs(buffer.duration-clip.seconds);
        maxDurationError=Math.max(maxDurationError,error);
        check(error<.08,id+' duration '+error);
        const x=buffer.getChannelData(0);
        const energy=clip.peaks.map((value,i)=>{
          const lo=Math.round(i*x.length/clip.peaks.length),hi=Math.round((i+1)*x.length/clip.peaks.length);
          let s=0;
          for(let j=lo;j<hi;j++)s+=x[j]*x[j];
          return (s/(hi-lo))**.25;
        });
        const dot=(a,b)=>a.reduce((acc,v,i)=>acc+v*b[i],0);
        const match=dot(energy,clip.peaks)/Math.sqrt(dot(energy,energy)*dot(clip.peaks,clip.peaks));
        check(match>.93,id+' waveform alignment '+match);
        minMatch=Math.min(minMatch,match);
        decoded++;
      }
      return {lines:items.length,groups:data.groups.length,d2_prologue:old.length,decoded_mp3:decoded,
        verified_mp3_hashes:decoded,min_waveform_match:+minMatch.toFixed(6),
        max_duration_error_s:+maxDurationError.toFixed(6)};
    },{data,items,old});
    Object.assign(out,checks);
    const routes=await page.evaluate(({data,old})=>{
      const check=(ok,why)=>{if(!ok)throw Error(why)};
      const q=s=>document.querySelector(s);
      const all=s=>Array.from(document.querySelectorAll(s));
      const seen=new Set(), voiced=new Set(), options=new Set(), choices=new Set();
      const start=q('#origin'), links=new Map(data.edges.map(e=>[e.EdgeID,e]));
      const rows=[...data.lines,...old], originIds=[...start.options].map(o=>o.value);
      const change=(control,value)=>{control.value=value;control.dispatchEvent(new Event('change'))};
      const button=id=>q('button[data-edge="'+id+'"]');
      const shown=()=>all('#talk .voice').map(v=>{
        const id=v.dataset.line,line=rows.find(l=>l.LineID===id),text=v.previousElementSibling;
        check(text.querySelector('.zh').textContent===line.ResponseZH&&text.querySelector('.en').textContent===line.VoiceEN,'text '+id);
        voiced.add(id);return id;
      });
      for(const origin of originIds){
        change(start,origin);
        const labels=shown().map(n=>n.at(-1)).join('');
        const expected=origin.startsWith('NOW')?'O'+origin.at(-1):origin.startsWith('OLD')?origin.at(-1):'';
        check(labels===expected,'prologue '+origin);
        const visited=new Set();
        function walk(state,engine='') {
          const node=state+(state==='RETRY'?engine:'');
          if(visited.has(node)) return;
          visited.add(node);
          const settings=q('#setting select')?['OTHER_TIME','NIGHT_CAMP']:[''];
          for(const moment of settings) {
            if(moment) change(q('#setting select'),moment);
            const list=all('button[data-edge]').map(b=>b.dataset.edge);
            if(state==='RETRY') check(list.join()===(engine==='MISSED'?'R062':'R063'),'missed vs cancel');
            if(state==='HOME') check(list.join()===(origin==='NEUTRAL'?'R074':origin.endsWith('A')?'R072':'R073'),'origin ending');
            if(state==='ANSWER') check(list.length===3,'confession alternatives');
            if(state==='AGAIN') check(list.length===2,'reconsider');
            for(const id of list){
              const e=links.get(id),control=button(id);
              check(e.From===state,id+' from '+state);
              if(e.Kind==='PLAYER') {
                check(control.querySelector('.zh').textContent===e.PlayerZH&&control.querySelector('.en').textContent===e.PlayerEN,id+' player text');
                choices.add(id);options.add(e.PlayerZH);
              }
              if(e.Guard==='NIGHT_CAMP'||e.Guard==='OTHER_TIME') check(moment===e.Guard,'wrong time');
              if(state==='START')check(origin===e.Guard,'wrong start');
              control.click();
              const expected=e.LineID||(id==='R059'?'NV_R01_IDO':'');
              check(shown().join()===expected,id+' playback');
              if(expected)check(all('#trail .voice').at(-1).dataset.line===expected,id+' history');
              seen.add(id);
              walk(e.To,e.Kind==='ENGINE'?e.Guard:engine);
              q('#back').click();
              if(moment) change(q('#setting select'),moment);
              check(button(id),id+' backtracking');
            }
          }
        }
        walk(origin.startsWith('@')?origin:'START');
        q('#reset').click();
        check(q('#back').disabled,'reset');
      }
      check(!all('#error:not([hidden])').length,'audio error');
      change(start,'NOW_B');
      return {origins:originIds.length,route_edges:seen.size,choices:choices.size,unique_player_text:options.size,
        playable_ids_in_story:voiced.size,untested_routes:data.edges.filter(e=>!seen.has(e.EdgeID)).map(e=>e.EdgeID)};
    },{data,old});
    Object.assign(out,routes);
    assert.deepEqual([routes.origins,routes.route_edges,routes.choices,routes.unique_player_text,routes.playable_ids_in_story],[32,117,83,68,103]);
    const playing=selector=>page.waitForFunction(s=>!document.querySelector('audio').paused &&
        document.querySelector(s)&&document.querySelector('audio').currentTime>.01,selector);
    const goEnd=()=>loc('audio').evaluate(a=>a.currentTime=a.duration-.08);
    await loc('#follow').check();
    await loc('button[data-edge="R005"]').click();
    await playing('#talk .playing[data-line="NV_R01_WAIT"]');
    await loc('#back').click();
    assert.equal(await loc('audio').evaluate(a=>a.paused),true);
    await loc('#listenStory').click();
    await playing('#trail .playing[data-line="NV_D2_BOND_FUTURE_O"]');
    await goEnd();
    await playing('#trail .playing[data-line="NV_D2_BOND_FUTURE_B"]');
    await loc('#play summary').click();
    await page.waitForFunction(()=>document.querySelector('audio').paused);
    await loc('#rBtn').click();
    for(const k of ['01','02','03','04','05','06','all']){
      await loc('#chapter').selectOption(k);
      const n=items.filter(x=>k==='all'||x.Chapter.startsWith(k)).length;
      assert.equal(await loc('#read .voice:visible').count(),n);
    }
    for(const lang of ['zh','en','both']){
      await loc('#lang').selectOption(lang);
      for(const mode of ['zh','en'])assert.equal(await loc('#read .her .'+mode).first().isVisible(),lang===mode||lang==='both');
    }
    await loc('#details').check();
    await loc('#chapter').selectOption('05');
    for(const width of [1280,390,320,780]){
      await page.setViewportSize({width,height:900});
      const hits=await page.evaluate(items=>{
        const find=document.querySelector('#find');
        for(const {LineID,number} of items) {
          find.value='#'+String(number).padStart(3,'0');
          find.dispatchEvent(new Event('input'));
          const target=document.querySelector('.voice.target');
          if(target?.dataset.line!==LineID||target.getBoundingClientRect().width<50)throw Error('Hidden '+LineID);
          if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow '+innerWidth+' '+LineID);
        }
        return items.length;
      },items);
      assert.equal(hits,100);
      out.slots_per_viewport[width]=hits;
    }
    await page.setViewportSize({width:1280,height:940});
    await loc('#find').fill('NV_R01_IDO');
    const action=loc('.target button');
    await action.click();
    await playing('.voice.target.playing');
    await action.click();
    assert.equal(await loc('audio').evaluate(a=>a.paused),true);
    await loc('.target input').evaluate(el=>{el.value=500;el.dispatchEvent(new Event('input'))});
    assert.ok(Math.abs((await loc('audio').evaluate(a=>a.currentTime/a.duration))-.5)<.03);
    await action.click();
    await playing('.voice.target.playing');
    await goEnd();
    await page.waitForFunction(()=>document.querySelector('audio').ended&&!document.querySelector('.playing'));
    await loc('#find').fill('');
    await loc('#chapter').selectOption('all');
    const order=await loc('#read .voice').evaluateAll(rs=>rs.map(el=>el.dataset.line));
    await loc('#listenList').click();
    await playing('#read .playing[data-line="'+order[0]+'"]');
    await goEnd();
    await playing('#read .playing[data-line="'+order[1]+'"]');
    await loc('#find').fill('unknown_key_9901');
    assert.equal(await loc('audio').evaluate(p=>p.paused),true);
    assert.equal(await loc('#read .voice:visible').count(),0);
    assert.equal(await loc('#listenList').isDisabled(),true);
    await loc('#find').fill('七个');
    assert.equal(await loc('#read .entry[data-id="NV_R01_REREAD"]').isVisible(),true);
    await loc('#find').fill('grinning');
    assert.equal(await loc('#read .entry[data-id="NV_R01_WAIT"]').isVisible(),true);
    assert.equal(await loc('#error').isVisible(),false);
    out.search_language_filters=true;
    out.play_pause_seek_end_history_batch=true;
    const phone=await open({isMobile:true,hasTouch:true,viewport:{width:390,height:844}});
    await phone.locator('#origin').selectOption('@KISS');
    await phone.locator('[data-edge="R082"]').tap();
    await phone.locator('[data-edge="R084"]').tap();
    await phone.locator('#talk .voice button').tap();
    await phone.waitForFunction(()=>!document.querySelector('audio').paused&&document.querySelector('#talk .playing[data-line="NV_R01_KISS_B"]'));
    await phone.locator('#rBtn').tap();
    assert.equal(await phone.locator('audio').evaluate(a=>a.paused),true);
    out.touch=true;
    assert.deepEqual(issues,[]);
    out.browser_errors=issues;
    save(out);
    console.log(out);
  } finally {await browser.close()}
}
run().catch(e=>{console.error(e);save({...out,status:'FAIL',error:String(e)});process.exitCode=1});
