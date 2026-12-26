// Verify the self-contained audition file with an offline, muted headless browser.
'use strict';
const {chromium}=require('playwright');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto');
const assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const html=path.join(root,'dist','Nivea_Quest_030_Audition.html');
const report=path.join(root,'qa','q30preview.json');
const json=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8').replace(/^\uFEFF/,''));
const sha=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const data=json('data/handoff/quest.json');
const items=data.voices.map((r,i)=>({...r,number:i+1,sha:sha(path.join(__dirname,'audio',r.LineID+'.mp3'))}));
const out={status:'PASS',version:'0.3.0',html_sha256:sha(html),offline:true,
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
    assert.deepEqual(await page.evaluate(()=>JSON.parse(document.getElementById('data').textContent)),data);
    assert.equal(await loc('#nav button').count(),5);
    await loc('#browse').click();
    assert.equal(await loc('#results .voice').count(),125);
    assert.equal(await loc('#journey .voice').count(),2);
    assert.equal(await loc('#audition').evaluate(a=>a.paused),true);
    const audioCheck=await page.evaluate(async items=>{
      const ctx=new OfflineAudioContext(1,22050,22050);
      const clips=JSON.parse(document.querySelector('#clips').textContent);
      const rows=[...document.querySelectorAll('#results .speech')];
      const ok=(x,msg)=>{if(!x)throw new Error(msg)};
      ok(Object.keys(clips).length===items.length,'Clip count');
      let min=100,max=0;
      for(const item of items) {
        const k=item.LineID, row=rows[item.number-1], clip=clips[k];
        ok(clip.number===item.number&&row.querySelector('.voice').dataset.line===k,k);
        ok(row.querySelector('.z').textContent===item.ResponseZH,k+' subtitle');
        ok(row.querySelector('.e').textContent===item.VoiceEN,k+' voice text');
        ok(row.querySelector('.direct').textContent.includes(item.DeliveryZH),k+' performance note');
        const bytes=Uint8Array.from(atob(clip.mp3),c=>c.charCodeAt(0));
        const h=await crypto.subtle.digest('SHA-256',bytes);
        ok(Array.from(new Uint8Array(h),c=>c.toString(16).padStart(2,'0')).join('')===item.sha,k+' SHA256');
        const pcm=await ctx.decodeAudioData(bytes.buffer);
        ok(pcm.numberOfChannels===1&&Math.abs(pcm.duration-clip.seconds)<.10,k+' audio');
        ok(pcm.getChannelData(0).some(s=>Math.abs(s)>.05),k+' silence');
        ok(clip.peaks.length===80&&Math.max(...clip.peaks)===28,k+' waveform');
        min=Math.min(min,pcm.duration);max=Math.max(max,pcm.duration);
      }
      return {mp3_hashes:items.length,decoded:items.length,bilingual_text:items.length,
              waveforms:items.length,min_s:min,max_s:max};
    },items);
    Object.assign(out,audioCheck);


    await loc('#talk').click();
    async function drive(p) {
      return await p.evaluate(data=>{
        const q=s=>document.querySelector(s), many=s=>Array.from(document.querySelectorAll(s));
        const ok=(v,m)=>{if(!v)throw new Error(m)};
        const eq=(a,b,m)=>ok(JSON.stringify(a)===JSON.stringify(b),m+' '+JSON.stringify([a,b]));
        const seen={keys:new Set(),lines:new Set(),actions:new Set(),words:new Set(),pages:new Set(),cues:new Set()};
        const edgesAt=k=>data.routes.filter(r=>r.src===k);
        let scenes=0, clicks=0, captions=0, undos=0;
        const flagsAt=new Set();
        function invariant(id) {
          ok(document.documentElement.scrollWidth<=window.innerWidth,id+' viewport overflow');
          ok(!q('#journey .playing')&&q('#audition').paused,id+' silent mode');
          ok(q('#error').hidden,id+' audio error');
          ok(!q('#journey .ancient .voice')&&!q('#journey .paper .voice'),id+' non-voice audio');
        }
        function advance(b){
          ok(b&&!b.disabled,'No button');
          const before=q('#journey').textContent+'|'+q('#jump').value+'|'+q('#decide').innerText;
          b.click();clicks++;
          const after=q('#journey').textContent+'|'+q('#jump').value+'|'+q('#decide').innerText;
          ok(before!==after,'no progress');
          if(clicks%13===0) {
            q('#undo').click();undos++;
            eq(q('#journey').textContent+'|'+q('#jump').value+'|'+q('#decide').innerText,before,'undo');
            const target=b.dataset.route?q('[data-route="'+b.dataset.route+'"]'):q('#confirm');
            target.click();
            eq(q('#journey').textContent+'|'+q('#jump').value+'|'+q('#decide').innerText,after,'redo');
          }
        }
        q('#auto').checked=false;
        for(let pass=0;pass<4;pass++){
          q('#reset').click();
          const memory=pass===1||pass===2;
          for(const c of many('#pref input'))if(c.checked!==memory)c.click();
          const story={}, shelf=new Set();
          let key='A10', depth=0;
          const choice=(k,routes)=>{
            if(k==='A21') return [0,1,2,2][pass];
            if(k==='A25') return pass===2?1:0;
            if(k==='C12'||k==='C13') return (pass===1||pass===2)?1:0;
            return pass%2===0?0:routes.length-1;
          };
          while(key!=='DONE'&&depth++<60){
            seen.keys.add(key);
            eq(q('#jump').value,key,'expected node');
            const n=data.nodes.find(n=>n.key===key);
            eq(q('#title').textContent,n.title,key+' heading');
            const pending=[];
            const cue=data.cues.find(r=>r.node===key);
            if(cue) pending.push({type:'cue',ref:cue.before});
            for (const item of data.parts.filter(o=>o.key===key)) {
              if(item.guard) {
                let [f,v]=item.guard.split('=');
                if (story[f]!==v) continue;
              }
              const replace=memory&&data.memories.find(o=>o.base===item.ref);
              pending.push({type:item.type,ref:replace?replace.variant:item.ref});
            }
            while (pending.length) {
              invariant(key);scenes++;
              const item=pending.shift();
              const row=q('#journey');
              if(item.type==='line'){
                const sequence=[item.ref];
                while(pending[0]?.type==='line')sequence.push(pending.shift().ref);
                eq(many('#journey .voice').map(v=>v.dataset.line),sequence,key+' dialogue variants');
                sequence.forEach(id=>seen.lines.add(id));
                const list=many('#journey .speech');
                sequence.forEach((id,i)=>{
                  const v=data.voices.find(v=>v.LineID===id);
                  eq(list[i].querySelector('.words .z').textContent,v.ResponseZH,id+' zh');
                  eq(list[i].querySelector('.words .e').textContent,v.VoiceEN,id+' en');
                });
                ok(!q('#journey .ancient')&&!q('#journey .paper'),key+' voice alone');
                if(!pending.length)break;
              } else {
                eq(many('#journey .voice').length,0,key+' no phonemes');
                if(item.type==='caption'){
                  captions++;
                  seen.words.add(item.ref);
                  let line=data.captions.find(c=>c.id===item.ref);
                  eq(many('#journey .ancient').length,1,'one caption');
                  eq(q('#journey .ancient').dataset.caption,item.ref,key+' caption id');
                  eq(many('#journey .ancient .role span').map(el=>el.textContent),[line.speaker,line.speakerEN],'named speaker');
                  eq(many('#journey .ancient .words span').map(el=>el.textContent),[line.zh,line.en],key+' caption');
                } else if(item.type==='page'){
                  seen.pages.add(item.ref);
                  const t=data.texts.find(t=>t.item===item.ref);
                  eq(q('#journey .paper').dataset.page,item.ref,key+' page id');
                  eq(q('#journey h4 .z').textContent,t.title,'page title');
                  eq(q('#journey h4 .e').textContent,t.titleEN,'page title');
                  eq(many('#journey .paper p .z').map(s=>s.textContent),t.zh.split('~'),'page zh');
                  eq(many('#journey .paper p .e').map(s=>s.textContent),t.en.split('~'),'page en');
                  eq(Number(q('#count').textContent),shelf.size,'unconfirmed pages');
                  shelf.add(item.ref);
                } else {
                  seen.cues.add(item.ref);
                  const c=data.ui.find(o=>o.id===item.ref);
                  eq(q('#journey .stage').dataset.cue,item.ref,key+' cue');
                  eq(q('#journey .stage .z').textContent,c.zh,key+' cue zh');
                  eq(q('#journey .stage .e').textContent,c.en,key+' cue en');
                }
              }
              eq(many('#decide [data-route]').length,0,key+' routes revealed too soon');
              advance(q('#confirm'));
              eq(Number(q('#count').textContent),shelf.size,'shelf');
            }
            invariant(key);
            let options=edgesAt(key);
            if(options[0].kind==='F'){
              const f=options[0];
              eq(options.length,1,'single automatic');
              eq(q('#journey [data-auto]').dataset.auto,f.route,'F automatic continuation');
              seen.actions.add(f.route);
              key=f.dst;seen.keys.add(key);
              options=edgesAt(key);
            }
            eq(many('#decide button').map(b=>b.dataset.route),options.map(o=>o.route),key+' choices');
            eq(many('#decide button .z').map(b=>b.textContent),options.map(o=>o.zh),'zh choices');
            eq(many('#decide button .e').map(b=>b.textContent),options.map(o=>o.en),'en choices');
            const option=options[choice(key,options)];
            seen.actions.add(option.route);
            if(option.write){const [k,v]=option.write.split('=');story[k]=v}
            if(option.afterHours){
              const id=option.afterHours.startsWith('post1')?'wait1':'wait2';
              eq(q('#waiting .z').textContent,data.ui.find(d=>d.id===id).zh,'two postal waits');
            }
            advance(q('[data-route="'+option.route+'"]'));
            key=option.dst;
          }
          eq(q('#jump').value,'DONE','completion');
          eq(q('#journey .stage').dataset.cue,'done','proof received');
          eq(q('#journey .paper').dataset.page,'PROOF','proof available');
          q('#pages').click();
          eq(many('#manuscripts details').map(p=>p.dataset.page),[...shelf],'read pages only');
          ok(shelf.has('PROOF')&&shelf.has('CORRECT'),'proof and correction');
          ok(shelf.has(story.edition==='desk'?'DESKNOTE':'ROADNOTE'),'selected edition');
          flagsAt.add(story.edition+' '+story.future+' '+story.method);
          q('#return').click();
          eq(q('#jump').value,'DONE','shelf returned');
        }
        const coverage=Object.fromEntries(Object.entries(seen).map(([k,s])=>[k,s.size]));
        eq(Object.values(coverage),[51,125,71,11,18,3],'coverage');
        eq(captions,44,'all four caption sequences');
        q('#reset').click();
        for (const box of many('#pref input')) if(box.checked)box.click();
        for(const b of many('#nav button')){
          const ch=b.dataset.chapter;b.click();
          ok(q('#jump').value===ch+'10','chapter navigation');
        }
        for(const n of data.nodes){
          const select=q('#jump');select.value=n.key;select.dispatchEvent(new Event('change'));
          eq(q('#jump').value,n.key,'direct jump');
          invariant(n.key);
        }
        q('#reset').click();
        return {coverage,full_runs:4,clicks,undos,scenes,captions,direct_jumps:51};
      },data);
    }
    out.slots_per_viewport['1280']=await drive(page);
    const wait=predicate=>page.waitForFunction(predicate,null,{timeout:7500});
    await loc('#note').check();
    assert(await loc('#journey .direct').first().isVisible());
    await loc('#lang').selectOption('e');
    assert(!(await loc('#journey .words .z').first().isVisible()));
    await loc('#lang').selectOption('z');
    assert(!(await loc('#journey .words .e').first().isVisible()));
    await loc('#lang').selectOption('both');
    await loc('#journey .voice button').first().click();
    await wait(()=>document.querySelector('#journey .voice.playing'));
    await loc('#journey .voice button').first().click();
    await wait(()=>document.querySelector('#audition').paused);
    await loc('#journey .voice input').first().evaluate(e=>{e.value=500;e.dispatchEvent(new Event('input'))});
    await wait(()=>Math.abs(document.querySelector('#audition').currentTime/document.querySelector('#audition').duration-.5)<.08);
    await loc('#auto').check();
    await loc('#audition').evaluate(a=>{a.defaultPlaybackRate=5;a.playbackRate=5});
    await loc('#decide button').first().click();
    await wait(()=>document.querySelector('#journey .playing')?.dataset.line==='NV_PQ_A11_01');
    await wait(()=>document.querySelector('#journey .playing')?.dataset.line==='NV_PQ_A11_03');
    await wait(()=>!document.querySelector('.active')&&document.querySelector('#replay').textContent==='连播本段');
    await loc('#replay').click();
    await wait(()=>document.querySelector('#journey .playing')?.dataset.line==='NV_PQ_A11_01');
    await loc('#reset').click();
    await loc('#browse').click();
    for(const term of ['NV_PQ_A10','#001','Pinecone','塔娅','0XXX0','']) {
      await loc('#find').fill(term);
      const expected=items.filter(i=>[i.LineID,data.nodes.find(n=>n.key===i.Node).title,'#'+String(i.number).padStart(3,'0'),i.VoiceEN,i.ResponseZH,i.DeliveryZH].join(' ').toLowerCase().includes(term.toLowerCase())).length;
      assert.equal(await loc('#results .speech').count(),expected,term);
      assert.equal(await loc('#all').isDisabled(),!expected);
    }
    await loc('#find').fill('NV_PQ_A10');
    await loc('#all').click();
    await wait(()=>document.querySelector('.playing')?.dataset.line==='NV_PQ_A10_01');
    await wait(()=>document.querySelector('.playing')?.dataset.line==='NV_PQ_A10_02');
    await loc('#all').click();
    assert.equal(await loc('.active').count(),0);
    assert.equal(await loc('#error').isVisible(),false);
    await loc('#talk').click();
    out.controls=['play','pause','seek','autoplay','replay','reset','undo','catalog filter','filtered playlist','stop','language','performance notes','shelf','memories','chapter navigation','direct jump'];
    for(const width of [320,390,780]){
      const mobile=await open({viewport:{width,height:880}});
      out.slots_per_viewport[width]=await drive(mobile);
      await mobile.close();
    }
    out.reachable_lines=out.slots_per_viewport['1280'].coverage.lines;
    out.nodes=51;out.routes=71;out.pages=18;out.captions=11;out.errors=issues;
    assert.equal(issues.length,0);
  } finally {
    await browser.close();
  }
}
run().then(()=>{save(out);console.log(JSON.stringify(out,null,2))})
     .catch(e=>{save({...out,status:'FAIL',error:String(e)});console.error(e);process.exitCode=1;});
