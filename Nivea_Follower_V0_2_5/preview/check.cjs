// Run with Playwright and a local Chrome. All audio is muted. No server needed.
const {chromium}=require('playwright');
const path=require('node:path'),{pathToFileURL}=require('node:url');
const assert=require('node:assert/strict');
(async()=>{
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio','--disable-background-networking']});
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1310,height:960}});
    const errors=[];
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Network request');});
    await page.goto(pathToFileURL(path.resolve(__dirname,'../dist/Nivea_Daily_01_Audition.html')).href);
    await page.waitForSelector('[data-line]');
    assert.equal(await page.locator('[data-group]').count(),92);
    assert.equal(await page.locator('#audio').evaluate(a=>a.paused&&!a.hasAttribute('src')),true);
    for(const width of [1310,390,320,780]){
      await page.setViewportSize({width,height:960});
      if(width===1310||width===390)await page.screenshot({path:path.resolve(__dirname,'view-'+width+'.png'),fullPage:true});
      const excess=await page.evaluate(()=>document.documentElement.scrollWidth-innerWidth);
      assert.ok(excess<=0,'page overflow '+width+' '+excess);
    }
    await page.setViewportSize({width:1310,height:900});
    const counts=await page.evaluate(async()=>{
      const check=(ok,msg)=>{if(!ok)throw Error(msg);};
      const data=JSON.parse(document.querySelector('#data').textContent);
      check(data.length===174,'row count');
      const map=new Map(data.map(r=>[r.LineID,r]));
      const seen=new Set();
      let options=0,groups=0,later=0,decoded=0;
      const assertCards=()=>{
        for(const card of document.querySelectorAll('[data-line]')){
          const id=card.dataset.line;
          check(card.querySelector('.quote').innerText===map.get(id).ResponseZH,id+' zh');
          check(card.querySelector('.english').innerText===map.get(id).VoiceEN,id+' en');
          check(card.querySelector('.playbar').dataset.id===id,id+' clip');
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
        check(audio.getChannelData(0).some(v=>Math.abs(v)>.05),r.LineID+' silence');decoded++;
      }));
      return {seen:seen.size,groups,options,later,decoded};
    });
    console.log(counts);
    await page.locator('#reset').click();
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
    console.log('PASS offline, no autoplay, branches, MP3, filters, manual playback and mobile selection');
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
