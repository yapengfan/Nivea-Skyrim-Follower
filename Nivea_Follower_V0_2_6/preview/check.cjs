// Run with Playwright and a local Chrome. All audio is muted. No server needed.
const {chromium}=require('playwright');
const path=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
const fs=require('node:fs'),{createHash}=require('node:crypto');
const file=path.resolve(__dirname,'../dist/Nivea_Daily_01_Audition.html');
const mapping=path.resolve(__dirname,'../qa/integration.tsv');
const digest=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-background-networking']});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1310,height:960}});
    const errors=[];
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Network request');});
    await page.goto(pathToFileURL(file).href);
    await page.waitForSelector('[data-line]');
    assert.equal(await page.locator('[data-group]').count(),92);
    assert.match(await page.title(),/V0\.2\.6/);
    assert.match(await page.locator('#status').innerText(),/174 句已接入，待实机验收/);
    const exported=await page.evaluate(()=>JSON.parse(document.getElementById('data').textContent)
      .map(({Slot,LineID,GateZH,Route,MinBond,PlayerZH,VoiceEN,ResponseZH})=>
            ({Slot:String(Slot),LineID,GateZH,Route,MinBond,PlayerZH,VoiceEN,ResponseZH})));
    const [header,...lines]=fs.readFileSync(mapping,'utf8').trim().split(/\r?\n/);
    const keys=header.split('\t');
    const expected=new Map(lines.map(line=>{
      const parts=line.split('\t').map(value=>value.startsWith('"')?value.slice(1,-1).replaceAll('""','"'):value);
      const row=Object.fromEntries(keys.map((k,i)=>[k,parts[i]]));
      return [row.LineID,row];
    }));
    assert.equal(expected.size,174);
    for(const row of exported){
      for(const [k,v] of Object.entries(row))assert.equal(v,expected.get(row.LineID)[k],row.LineID+' '+k);
    }
    assert.equal(await page.locator('#audio').evaluate(a=>a.paused&&!a.hasAttribute('src')),true);
    const widths=[1310,390,320,780];
    for(const width of widths){
      await page.setViewportSize({width,height:960});
      if(width===1310||width===390)await page.screenshot({path:path.resolve(__dirname,'view-'+width+'.png'),fullPage:true});
      const excess=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
      assert.ok(excess<=0,'page overflow '+width+' '+excess);
      const slots=await page.evaluate(()=>{
        const data=JSON.parse(document.getElementById('data').textContent);
        const search=document.getElementById('search');
        const find=s=>{search.value=s;search.dispatchEvent(new Event('input'));};
        for(const r of data){
          find('#'+String(r.Slot).padStart(3,'0'));
          const match=document.querySelector('.slot.match');
          if(match?.closest('[data-line]').dataset.line!==r.LineID)throw Error('slot search '+r.Slot);
          const detail=match.closest('[data-line]').querySelector('details');
          detail.open=true;
          if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow '+r.Slot+' at '+innerWidth);
        }
        find('');
        return new Set(data.map(r=>r.Slot)).size;
      });
      assert.equal(slots,174);
    }
    await page.setViewportSize({width:1310,height:900});
    const counts=await page.evaluate(async()=>{
      const check=(ok,msg)=>{if(!ok)throw Error(msg);};
      const data=JSON.parse(document.querySelector('#data').textContent);
      check(data.length===174,'row count');
      const map=new Map(data.map(r=>[r.LineID,r]));
      const seen=new Set();
      let options=0,groups=0,later=0,decoded=0,minEnvelopeMatch=1;
      const assertCards=()=>{
        for(const card of document.querySelectorAll('[data-line]')){
          const id=card.dataset.line;
          check(card.querySelector('.quote').innerText===map.get(id).ResponseZH,id+' zh');
          check(card.querySelector('.english').innerText===map.get(id).VoiceEN,id+' en');
          check(card.querySelector('.playbar').dataset.id===id,id+' clip');
          const row=map.get(id);
          check(row.Integrated&&card.querySelector('.gate').innerText===row.GateZH,id+' gate');
          check(card.querySelector('.gateName').innerText===row.Route,id+' route');
          check(card.querySelector('.bond').innerText===row.MinBond,id+' bond');
          check(card.querySelector('.lab code').textContent==='set NivLabLine to '+row.Slot,id+' lab');
          check(card.querySelector('.lab summary').textContent.includes('仅限独立 QA'),id+' lab safety');
          seen.add(id);
        }
      };
      for(const button of document.querySelectorAll('[data-group]')){
        button.click();
        assertCards();
        const ids=data.filter(r=>r.GroupID===button.dataset.group);
        const picks=ids.filter(r=>r.PlayerZH);
        if(!picks.length)continue;
        check(picks.length===2,button.dataset.group);
        groups++;
        for(const pick of picks){
          const key=pick.Node.slice(-1);
          const toggle=document.querySelector('[data-choice="'+key+'"]');
          check(toggle.innerText.includes(pick.PlayerZH),pick.LineID+' option');
          toggle.click();options++;
          check(document.querySelector('[data-line="'+pick.LineID+'"]'),pick.LineID+' absent');
          const wrong=picks.find(r=>r!==pick);
          check(!document.querySelector('[data-line="'+wrong.LineID+'"]'),pick.LineID+' wrong response');
          const next=ids.find(r=>r.RequiresHeard===pick.LineID);
          if(next){later++;check(document.querySelector('.later').dataset.line===next.LineID,next.LineID+' follow-up');}
          else check(!document.querySelector('.later'),'orphan follow-up');
          assertCards();
        }
      }
      check(seen.size===174&&groups===26&&options===52&&later===12,'branch counts');
      const ctx=new OfflineAudioContext(1,22050,22050);
      for(let i=0;i<data.length;i+=8)await Promise.all(data.slice(i,i+8).map(async r=>{
        const b=Uint8Array.from(atob(r.mp3),c=>c.charCodeAt(0));
        const audio=await ctx.decodeAudioData(b.buffer);
        check(audio.numberOfChannels===1&&Math.abs(audio.duration-r.seconds)<.1,r.LineID+' duration');
        const samples=audio.getChannelData(0);
        check(samples.some(v=>Math.abs(v)>.05),r.LineID+' silence');
        // Compare the decoded waveform with the 64-bin master WAV envelope.
        // Some MP3 decoders preserve leading encoder/decoder padding.
        const n=Math.round(r.seconds*22050), k=r.peaks.length;
        const score=offset=>{
          const energy=[];
          for(let b=0;b<k;b++){
            const boundary=i=>offset+i*Math.floor(n/k)+Math.min(n%k,i);
            const start=boundary(b),end=Math.min(samples.length,boundary(b+1));
            let sum=0;for(let j=start;j<end;j++)sum+=samples[j]*samples[j];
            energy.push(Math.pow(sum/Math.max(1,end-start),.25));
          }
          const mean=x=>x.reduce((a,b)=>a+b,0)/k;
          const center=x=>{const m=mean(x);return x.map(a=>a-m);};
          const dot=(x,y)=>x.reduce((sum,v,i)=>sum+v*y[i],0);
          const x=center(energy),y=center(r.peaks);
          return dot(x,y)/Math.sqrt(dot(x,x)*dot(y,y));
        };
        const corr=Math.max(...[0,529,576,1105].map(score));
        check(corr>.90,r.LineID+' MP3/WAV envelope '+corr);
        minEnvelopeMatch=Math.min(minEnvelopeMatch,corr);decoded++;
      }));
      return {seen:seen.size,groups,options,later,decoded,minEnvelopeMatch};
    });
    console.log(counts);
    await page.locator('#reset').click();
    await page.locator('#search').fill('037');
    assert.equal(await page.locator('[data-choice=B]').getAttribute('aria-pressed'),'true');
    await page.locator('.later summary').click();
    assert.equal(await page.locator('.later code').innerText(),'set NivLabLine to 37');
    await page.locator('#search').fill('我在呢');
    assert.equal(await page.locator('[data-choice=B]').getAttribute('aria-pressed'),'true');
    assert.equal(await page.locator('.later').getAttribute('data-line'),'NV_D1_CHAT_QUIET_B2');
    await page.locator('#search').fill('apple pie');
    assert.ok(await page.locator('[data-group]').count()>0);
    await page.locator('#search').fill('莱迪亚');
    assert.ok(await page.locator('[data-group=NV_D1_WHO_LYD]').count()>0);
    await page.locator('#search').fill('zzzz-nothing');
    assert.equal(await page.locator('.empty').count(),1);
    await page.locator('[data-reset]').click();
    await page.locator('#bond').selectOption('挚友');
    assert.match(await page.locator('#count').innerText(),/14 句/);
    await page.locator('#reset').click();
    await page.locator('[data-cat=九城见闻]').click();
    assert.equal(await page.locator('[data-group]').count(),9);
    await page.locator('#audio').evaluate(a=>a.muted=true);
    await page.locator('.play').first().click();
    await page.waitForFunction(()=>!document.getElementById('audio').paused&&document.getElementById('audio').currentTime>0.05);
    await page.locator('.play').first().click();
    assert.equal(await page.locator('#audio').evaluate(a=>a.paused),true);
    await page.locator('.play').last().click();
    await page.waitForFunction(()=>!document.getElementById('audio').paused&&document.getElementById('audio').currentTime>0.05);
    await page.locator('[data-step="1"]').click();
    assert.equal(await page.locator('#audio').evaluate(a=>a.paused),true);
    await page.setViewportSize({width:375,height:740});
    await page.locator('#mobile').selectOption('NV_D1_CITY_RIF');
    assert.equal(await page.locator('[data-line]').count(),3);
    assert.deepEqual(errors,[]);
    fs.writeFileSync(path.resolve(__dirname,'../qa/preview.json'),JSON.stringify({
      version:'0.2.6',status:'PASS',browser:browser.version(),sha256:digest(file),integration_sha256:digest(mapping),
      topics:92,...counts,slotSearches:174*widths.length,viewportWidths:widths,labCommands:counts.seen,gateLabels:counts.seen,
      offline:true,noAutoplay:true,playPause:true,stopsOnChange:true,mobileSelection:true,
      scope:'Local offline browser and MP3 tests only. No in-game validation.'
    },null,2)+'\n');
    console.log('PASS offline, no autoplay, branches, MP3, filters, manual playback and mobile selection');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
