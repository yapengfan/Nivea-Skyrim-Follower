'use strict';
(() => {
  const get=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s));
  const clips=JSON.parse(get('#clips').textContent), player=get('#audition'), search=get('#find');
  let current=null, queue=[], batch=null;
  const number=r=>String(clips[r.dataset.line].number).padStart(3,'0');
  const clock=x=>Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0');

  function state(row, playing) {
    row.classList.toggle('playing',playing);
    const label=(playing?'暂停':'播放')+'第 '+number(row)+' 句英语试音';
    row.querySelector('button').setAttribute('aria-label',label);
    row.querySelector('button').title=label;
  }
  function draw(row, elapsed=0) {
    const seconds=clips[row.dataset.line].seconds;
    const slider=row.querySelector('input');
    const fraction=Math.max(0,Math.min(1,elapsed/seconds));
    slider.value=Math.round(fraction*1000);
    slider.setAttribute('aria-valuetext',clock(elapsed)+'，全长 '+clock(seconds));
    row.style.setProperty('--played',(fraction*100)+'%');
    row.querySelector('.when').textContent=clock(Math.max(0,Math.round(seconds-elapsed)));
  }
  function finishList() {
    if (batch) batch.textContent=batch.dataset.action;
    batch=null;
    queue=[];
  }
  function stop(clear=true) {
    if (clear) finishList();
    if (!current) return;
    const previous=current;
    current=null;
    player.pause();
    previous.classList.remove('active');
    state(previous,false);
    draw(previous);
  }
  function load(row) {
    if (row===current) return;
    stop(false);
    get('#error').hidden=true;
    current=row;
    row.classList.add('active');
    player.src='data:audio/mpeg;base64,'+clips[row.dataset.line].mp3;
    player.load();
  }
  function error(row) {
    if (!row || row!==current) return;
    get('#error').textContent='第 '+number(row)+' 句播放失败，请重新打开本地试听页。';
    get('#error').hidden=false;
    stop();
  }
  function toggle(row,inList=false) {
    if(!inList && row!==current) finishList();
    load(row);
    if (player.paused) {
      if (player.ended) player.currentTime=0;
      player.play().catch(e=>{if(e.name!=='AbortError') error(row)});
    } else player.pause();
  }
  player.addEventListener('playing',()=>{ if(current&&!player.paused) state(current,true) });
  player.addEventListener('pause',()=>{ if(current&&player.paused) state(current,false) });
  player.addEventListener('timeupdate',()=>{ if(current) draw(current,player.currentTime) });
  function next() {
    if (!queue.length) return stop();
    const row=queue.shift();
    toggle(row,true);
    const bounds=row.getBoundingClientRect();
    if (bounds.top<90 || bounds.bottom>innerHeight)
      row.closest('.speech').scrollIntoView({block:'center'});
  }
  function sequence(btn,rows) {
    if (batch===btn) return stop();
    stop();
    if(!rows.length) return;
    batch=btn;
    batch.dataset.action=btn.textContent;
    batch.textContent='停止连播';
    queue=rows;
    next();
  }
  player.addEventListener('ended',()=>{if (player.ended) next()});
  player.addEventListener('error',()=>{if(player.error)error(current)});
  window.addEventListener('pagehide',()=>stop());

  function wire(row) {
    const key=row.dataset.line, data=clips[key];
    const serial="#"+number(row);
    const stroke=data.peaks.map((h,i)=>'M'+(2+4*i)+' '+(18-h/2)+'v'+h).join('');
    const bars='<path d="'+stroke+'"></path></svg>';
    row.innerHTML='<button type="button">'+
      '<svg aria-hidden="true" class="start" viewBox="0 0 20 20"><path d="M5 3v14l12-7z"/></svg>'+
      '<svg aria-hidden="true" class="pause" viewBox="0 0 20 20"><path d="M4 3h4v14H4zm8 0h4v14h-4z"/></svg></button>'+
      '<div class="wave"><svg aria-hidden="true" viewBox="0 0 320 36" preserveAspectRatio="none">'+bars+
      '<svg aria-hidden="true" class="live" viewBox="0 0 320 36" preserveAspectRatio="none">'+bars+
      '<input type="range" min="0" max="1000" step="1" value="0" aria-label="第 '+number(row)+' 句进度"></div>'+
      '<span class="when"></span><span class="serial">'+serial+'</span>';
    state(row,false);
    draw(row);
    row.querySelector('button').addEventListener('click',()=>toggle(row));
    row.querySelector('input').addEventListener('input',e=>{
      const target=Number(e.target.value)*data.seconds/1000;
      if(current!==row) finishList();
      load(row);
      player.currentTime=target;
      draw(row,target);
    });
  }



  const data=JSON.parse(get('#data').textContent);
  const lookup=(table,key)=>Object.fromEntries(table.map(o=>[o[key],o]));
  const voices=lookup(data.voices,'LineID'),nodes=lookup(data.nodes,'key'),
        captions=lookup(data.captions,'id'),texts=lookup(data.texts,'item'),
        memories=lookup(data.memories,'base'),places=lookup(data.places,'id'),
        ui=lookup(data.ui,'id'),cues=lookup(data.cues,'node'),routes=lookup(data.routes,'route');
  const out=key=>data.routes.filter(r=>r.src===key);
  const chapters=Object.keys(data.chapters);
  const inChapter=ch=>data.nodes.filter(n=>n.chapter===ch);
  const escape=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
  const bi=(zh,en)=>'<span class="z">'+escape(zh)+'</span><span class="e">'+escape(en)+'</span>';
  const pair=p=>bi(p.zh,p.en);
  const pad=(n,w=2)=>String(n).padStart(w,'0');
  const nav=get('#nav'), journey=get('#journey'), decide=get('#decide'), replay=get('#replay'), jump=get('#jump');
  // A frame stores only the preview position and its selected route IDs. No game-state access.
  let stateAt={key:'A10',segment:0,trail:[]}, stack=[];
  const chosen=()=>Object.fromEntries(stateAt.trail.map(r=>routes[r].write).filter(Boolean).map(w=>w.split('=')));
  const recalls=()=>new Set(all('#pref input:checked').map(i=>i.value));
  function blocks(key,flags) {
    const enabled=recalls(), batches=[];
    if(cues[key]) batches.push([{type:'cue',ref:cues[key].before}]);
    for (const p of data.parts.filter(p=>p.key===key)) {
      if (p.guard) {
        const [field,wanted]=p.guard.split('=');
        if (flags[field]!==wanted) continue;
      }
      const m=memories[p.ref];
      const ref=m&&enabled.has(m.flag)?m.variant:p.ref;
      const item={type:p.type,ref};
      if(p.type==='line'&&batches.at(-1)?.[0]?.type==='line') batches.at(-1).push(item);
      else batches.push([item]);
    }
    return batches;
  }
  function collected(){
    const flags=chosen(), visited=new Set();
    const account=block=>{if (block?.[0]?.type==='page') visited.add(block[0].ref)};
    for (const rid of stateAt.trail) blocks(routes[rid].src,flags).forEach(account);
    if (stateAt.key!=='DONE') blocks(stateAt.key,flags).slice(0,stateAt.segment).forEach(account);
    return Array.from(visited);
  }
  function sheet(ref,summary=false) {
    const p=texts[ref], title=bi(p.title,p.titleEN);
    const zh=p.zh.split('~'),en=p.en.split('~');
    const parts=zh.length===en.length
        ? zh.map((z,i)=>'<p>'+bi(z,en[i])+'</p>').join('')
        : zh.map(z=>'<p class="z">'+escape(z)+'</p>').join('')+en.map(e=>'<p class="e">'+escape(e)+'</p>').join('');
    return summary
      ? '<details class="paper" data-page="'+ref+'"><summary>'+title+'</summary>'+parts+'</details>'
      : '<article class="paper" data-page="'+ref+'"><h4>'+title+'</h4>'+parts+'</article>';
  }
  function speech(ref,catalog=false){
    const v=voices[ref], n=nodes[v.Node], m=data.memories.find(x=>x.variant===ref);
    const role=catalog ? pad(chapters.indexOf(n.chapter)+1)+'　'+escape(n.title)+'<br><small>'+n.key+(m?' · 回忆替换':'')+'</small>'
                       : bi(v.Speaker,'Nivea');
    return '<div class="speech"><div class="role">'+role+'</div><div class="words">'+bi(v.ResponseZH,v.VoiceEN)
      +'<div class="direct">'+escape(v.DeliveryZH)+'　·　'+escape(ref)+'</div>'
      +'<div class="voice" data-line="'+ref+'"></div></div></div>';
  }
  function display(item){
    if(item.type==='line') return speech(item.ref);
    if(item.type==='page') return sheet(item.ref);
    if(item.type==='cue') return '<div class="stage" data-cue="'+item.ref+'">'+pair(ui[item.ref])+'</div>';
    const c=captions[item.ref];
    return '<div class="speech ancient" data-caption="'+item.ref+'"><div class="role">'+bi(c.speaker,c.speakerEN)
      +'</div><div class="words">'+pair(c)+'<div class="direct">'+escape(c.cue)+'　·　'+item.ref+'</div></div></div>';
  }
  function remember(){
    stack.push({key:stateAt.key,segment:stateAt.segment,trail:[...stateAt.trail]});
  }
  function go(state,autoplay=false){
    stop();
    stateAt=state;
    render();
    get('#title').focus({preventScroll:true});
    const panel=get('#panel').getBoundingClientRect();
    if(panel.top < 0 || panel.top > innerHeight*.42) get('#panel').scrollIntoView({block:'start'});
    if(autoplay&&get('#auto').checked&&!replay.disabled) replay.click();
  }
  function pathTo(key){
    const prior=stateAt.trail.findIndex(r=>routes[r].src===key);
    if(prior>=0) return stateAt.trail.slice(0,prior);
    const start=stateAt.key===key?stateAt.trail:[];
    if(start.length) return [...start];
    function route(at,seen){
      if(at===key) return [];
      if(seen.has(at)) return null;
      seen.add(at);
      const edges=out(at).sort((a,b)=>Number(stateAt.trail.includes(b.route))-Number(stateAt.trail.includes(a.route)));
      for(const e of edges){
        const rest=route(e.dst,seen);
        if(rest) return [e.route,...rest];
      }
      return null;
    }
    return route('A10',new Set());
  }
  function visit(key){
    remember();
    go({key,segment:0,trail:pathTo(key)});
  }
  function control(html,id,action,index,badge){
    const b=document.createElement('button');
    if(action) b.className='action';
    if(id) b.dataset.route=id;
    else b.id='confirm';
    b.innerHTML='<span class="num">'+(index||'›')+'</span><span class="word">'+html+'</span>'+
      (badge?'<span class="stamp">'+escape(badge)+'</span>':'');
    decide.append(b);
    return b;
  }
  function choices(key,implicit=[]){
    out(key).forEach((r,i)=>{
      if(r.kind==='F'){
        journey.insertAdjacentHTML('beforeend','<div class="stage" data-auto="'+r.route+'">'+pair(r)+'</div>');
        choices(r.dst,[...implicit,r.route]);
        return;
      }
      if(r.afterHours){
        const u=ui[r.afterHours.startsWith('post1')?'wait1':'wait2'];
        journey.insertAdjacentHTML('beforeend','<div id="waiting">'+pair(u)+'</div>');
      }
      const b=control(pair(r),r.route,r.kind==='I',i+1,r.afterHours?'模拟 48h':'');
      b.addEventListener('click',()=>{
        remember();
        go({key:r.dst,segment:0,trail:[...stateAt.trail,...implicit,r.route]},true);
      });
    });
  }
  function header(n,done){
    const ch=n.chapter;
    nav.replaceChildren();
    for(const c of chapters){
      const b=document.createElement('button');
      b.dataset.chapter=c;
      b.setAttribute('aria-pressed',String(ch===c));
      b.innerHTML='<i>'+pad(chapters.indexOf(c)+1)+'</i><span class="chapter">'+bi(data.chapters[c],data.chaptersEN[c])+
        '<span class="progress">'+inChapter(c).length+' 段</span></span>';
      b.addEventListener('click',()=>visit(inChapter(c)[0].key));
      nav.append(b);
      if(c===ch&&nav.scrollWidth>nav.clientWidth) nav.scrollLeft=b.offsetLeft-nav.offsetLeft;
    }
    const selected=nav.querySelector('[aria-pressed=true]');
    if(nav.scrollWidth>nav.clientWidth) nav.scrollLeft=selected.offsetLeft-nav.offsetLeft;
    nav.insertAdjacentHTML('beforeend','<p>在旅途中替她选择回答，或跳到任一章试听。<br>守风者的话需要逐句确认。</p>');
    jump.replaceChildren();
    for(const c of chapters){
      const group=document.createElement('optgroup');
      group.label=data.chapters[c];
      for(const s of inChapter(c)) group.append(new Option(s.key+' · '+s.title,s.key));
      jump.append(group);
    }
    if(done) jump.append(new Option('旅程结束','DONE'));
    jump.value=stateAt.key;
    get('#title').innerHTML=done?bi('两人的校样','Our Proof Copy'):escape(n.title);
    get('#location').innerHTML=done?bi('尾声','Epilogue'):bi(n.where,places[n.site].whereEN);
    get('#goal').innerHTML=done?'':bi(n.objective,n.objectiveEN);
  }
  function render(){
    const {key,trail,segment}=stateAt, done=key==='DONE', n=nodes[done?'E18':key];
    header(n,done);
    const previous=routes[trail.at(-1)];
    const recap=key==='A10'?'<div class="recap">'+pair(ui.start)+'</div>':previous&&previous.kind==='P' ? '<div class="recap">'+pair(previous)+'</div>' : '';
    const divisions=done?[]:blocks(key,chosen()), batchItems=divisions[segment]||[];
    delete journey.dataset.confirmed;
    journey.innerHTML=(segment===0?recap:'')+batchItems.map(display).join('');
    decide.replaceChildren();
    if(done){
      journey.innerHTML='<div class="stage" data-cue="done">'+pair(ui.done)+'</div>'+sheet('PROOF');
      control(pair(ui.read),null,false).addEventListener('click',()=>get('#pages').click());
    } else if((batchItems.length && batchItems[0].type!=='line') || segment+1<divisions.length) {
      const upcoming=divisions[segment+1]?.[0];
      const label=upcoming?.type==='page' ? bi('翻开《'+texts[upcoming.ref].title+'》','Read '+texts[upcoming.ref].titleEN)
        :batchItems[0]?.type==='page'?bi('读完了，继续','Finish reading')
        :pair(ui.next);
      control(label,null,true).addEventListener('click',()=>{
        remember();
        go({...stateAt,segment:segment+1},true);
      });
    } else {
      if(segment && !batchItems.length){
        const last=divisions.at(-1)[0];
        journey.innerHTML=last.type==='page'?sheet(last.ref,true):display(last);
        journey.dataset.confirmed='true';
      }
      choices(key);
    }
    all('#journey .voice').forEach(wire);
    replay.disabled=!get('#journey .voice');
    get('.listen').hidden=replay.disabled;
    get('#undo').disabled=!stack.length;
    get('#memory').textContent=recalls().size+' / 3';
    get('#count').textContent=collected().length;
    get('#steps').textContent=trail.length+' 步';
    const trailPanel=get('#trail');
    trailPanel.replaceChildren();
    if(!trail.length) trailPanel.textContent='从一次提问开始。';
    trail.forEach((rid,i)=>{
      const r=routes[rid];
      const b=document.createElement('button');
      b.innerHTML='<small>'+escape(r.src)+' · '+escape(nodes[r.src].title)+'</small>'+pair(r);
      b.addEventListener('click',()=>{remember();go({key:r.src,segment:0,trail:trail.slice(0,i)});get('#path').open=false});
      trailPanel.append(b);
    });
  }
  get('#undo').addEventListener('click',()=>{if(stack.length)go(stack.pop())});
  get('#reset').addEventListener('click',()=>{stack=[];go({key:'A10',segment:0,trail:[]})});
  jump.addEventListener('change',()=>visit(jump.value));
  get('#pref').addEventListener('change',()=>{stop();render()});
  get('#note').addEventListener('change',e=>document.body.classList.toggle('inspect',e.target.checked));
  get('#lang').addEventListener('change',e=>document.body.dataset.l=e.target.value);
  replay.addEventListener('click',()=>sequence(replay,all('#journey .voice')));
  const results=get('#results'), playAll=get('#all');
  function catalogue(){
    stop();
    const needle=search.value.trim().toLowerCase();
    const selection=data.voices.filter(v=>{
      const n=nodes[v.Node];
      return [v.LineID,v.Node,n.title,data.chapters[n.chapter],v.VoiceEN,v.ResponseZH,v.DeliveryZH,'#'+pad(clips[v.LineID].number,3)]
        .join(' ').toLowerCase().includes(needle);
    });
    get('#matches').textContent=selection.length+' / '+data.voices.length;
    playAll.disabled=!selection.length;
    results.innerHTML=selection.length?selection.map(s=>speech(s.LineID,true)).join(''):'<p class="sub">没有匹配的台词。</p>';
    all('#results .voice').forEach(wire);
  }
  search.addEventListener('input',catalogue);
  playAll.addEventListener('click',()=>sequence(playAll,all('#results .voice')));
  for(const b of all('#tabs button')) b.addEventListener('click',()=>{
    stop();
    for(const btn of all('#tabs button')) btn.setAttribute('aria-pressed',String(b===btn));
    get('#layout').hidden=b.id!=='talk';
    get('#book').hidden=b.id!=='browse';
    get('#shelf').hidden=b.id!=='pages';
    if(b.id==='browse') catalogue();
    if(b.id==='pages') {
      const seen=collected();
      get('#manuscripts').innerHTML=seen.length?seen.map(ref=>sheet(ref,true)).join(''):
        '<p>在旅程中读完并确认纸页后，就能在这里重新翻阅。</p>';
    }
  });
  get('#return').addEventListener('click',()=>{get('#talk').click();get('#panel').scrollIntoView()});
  render();
})();
