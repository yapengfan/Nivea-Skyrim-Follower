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
      row.previousElementSibling.scrollIntoView({block:'center'});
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
    const serial=(key.startsWith("NV_D2_")?"D2 ":"")+"#"+number(row);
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

  const $=id=>document.getElementById(id);
  const data=JSON.parse($('data').textContent), lines=data.lines, edges=data.edges;
  const origin=$('origin'), trail=get('#play details'), origins=[...origin.options];
  const storyGroup=document.createElement('optgroup');
  storyGroup.label='故事开头';
  origin.appendChild(storyGroup);
  for (const option of origins) storyGroup.appendChild(option);
  const extras=edges.filter(e=>e.From.startsWith('@'));
  const groups=new Map();
  for (const edge of extras) {
    const item=lines[edge.LineID], native=edge.Kind==='NATIVE_VOICE';
    const group=native?'原版婚礼与居所':item.Chapter;
    if(!groups.has(group)) {
      const optGroup=document.createElement('optgroup');
      optGroup.label=group;
      groups.set(group, optGroup);
      origin.appendChild(optGroup);
    }
    const label=({S_IDO:'誓词',S_WHERE:'商量住处',S_MOVE:'确认搬家',S_STILL:'稍后再定'})[edge.To];
    groups.get(group).appendChild(new Option(label || data.names[edge.To],edge.From));
  }
  origin.value=origins[0].value;
  const sceneNames={MORNING:'次日清晨，一起醒来',REUNION:'错过早安，后来才有空聊',SITE_RIVER:'来到河边',SITE_MARKET:'来到集市',SITE_INN:'在旅店坐下',AFTER_DATE:'离开约会的地方，慢慢往回走',BOOKED_NV:'婚礼已预约，等候仪式',SPOUSE_NV:'礼成，确认与妮薇娅结婚',MISSED:'模拟错过婚礼',CANCELLED:'模拟婚礼取消'};
  const hints={THINK:'她会等你自己再提。下面是另一次见面的入口。',LOVERS:'可以一直当恋人。下面的求婚只在你主动重提时出现。',LOVE:'另一天的私聊。你也可以停在这里，继续恋人的日常。',END:'这一页先写到这里。婚后还有十组日常可以翻看。',FRIEND:'你们继续做朋友。同行不受影响，她不会再次追问。',BOOKED:'以下是三种互斥的游戏结果。',HOME:'另一天的休息时间。',REPLAN:'预演假设原版已允许重约或解除，实机以真实状态为准。',RETRY:'预演假设双方都清楚发生了什么。'};
  const clean=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const pair=(z,e)=>'<span class="zh">'+clean(z)+'</span><span class="en" lang="en">'+clean(e)+'</span>';
  const me=t=>'<div class="you">'+pair(t.PlayerZH,t.PlayerEN)+'</div>';
  const her=x=>'<div class="her">'+pair(x.ResponseZH,x.VoiceEN)+'</div><div class="voice" data-line="'+x.LineID+'"></div>';
  const aside=s=>'<div class="stage">'+clean(s)+'</div>';
  let past=[], moment='';
  function intro() {
    const o=origin.value, ref=data.ref[o.slice(-1)];
    if(o.startsWith('NOW')) return aside('第二辑原句 · 夜里并排坐在家中。接下去由你选。')+her(data.ref.O)+me(ref)+her(ref);
    if(o.startsWith('OLD')) return aside('上回的回答已听过。今晚重新聊起那件事。')+me(ref)+her(ref);
    if(o.startsWith('@')) return aside(extras.find(x=>x.From===o).WhenZH);
    return aside('相伴已久。旅店安静下来，只剩炉火偶尔响一声。你们还站在炉边，正好有一会儿独处的时间。');
  }
  function sceneDesc(t) {
    if(!t) return intro();
    const vow=t.Kind==='ENGINE' && t.Guard==='SPOUSE_NV'?aside('婚礼上 · 轮到她说誓词')+her(lines.NV_R01_IDO):'';
    const before=t.Kind==='PLAYER'?me(t):aside(t.EventZH||t.WhenZH);
    return vow+before+(t.LineID?her(lines[t.LineID]):aside('模拟原版游戏结果，不写入游戏。'));
  }
  function options(state) {
    const missed=past.slice().reverse().find(p=>p.Kind==='ENGINE')?.Guard==='MISSED';
    const choice=origin.value==='NEUTRAL'?'N':origin.value.slice(-1);
    return edges.filter(e=>{
      if (e.From!==state) return false;
      if (state==='START') return e.Guard===origin.value;
      if (state==='HOME') return e.Guard==='ORIGIN_'+choice;
      if (state==='RETRY') return e.Guard===(missed?'MISS_KNOWN':'CANCEL_OR_UNKNOWN');
      if (e.Guard==='NOT_SEATED') return origin.value==='NEUTRAL';
      if (e.Guard==='SEATED') return origin.value!=='NEUTRAL';
      if (e.Guard==='OTHER_TIME'||e.Guard==='NIGHT_CAMP') return e.Guard===moment;
      return true;
    });
  }
  function choices(state) {
    const dest=$('choices');
    dest.replaceChildren();
    if(state==='ANSWER'||state==='AGAIN') {
      if(!moment) moment=state==='ANSWER'?'NIGHT_CAMP':'OTHER_TIME';
      const label=document.createElement('label');
      label.id='setting';
      label.textContent='场景';
      const select=document.createElement('select');
      select.add(new Option('夜里一起留宿','NIGHT_CAMP'));
      select.add(new Option('另一次私聊','OTHER_TIME'));
      select.value=moment;
      select.onchange=()=>{moment=select.value;choices(state);get('#setting select').focus()};
      label.appendChild(select);
      dest.appendChild(label);
    }
    const list=options(state), tip=document.createElement('div');
    tip.className='quiet';
    tip.textContent=hints[state] || (!list.length?'这一段到这里。可以从上方换一个场景。':
      list.some(t=>t.Kind==='PLAYER')?'你怎么接？':'接下来');
    dest.appendChild(tip);
    for (const e of list) {
      const btn=document.createElement('button');
      btn.dataset.edge=e.EdgeID;
      if(e.Kind==='PLAYER') btn.innerHTML=pair(e.PlayerZH,e.PlayerEN);
      else {
        btn.className='scene';
        btn.textContent='› '+(e.From.startsWith('@')?'听听她怎么说':sceneNames[e.Guard]||e.EventZH||e.WhenZH);
      }
      btn.onclick=()=>{past.push(e);moment='';play(true)};
      dest.appendChild(btn);
    }
  }
  function play(advance=false) {
    stop();
    const t=past.at(-1), side=origin.value.startsWith('@');
    const state=t?t.To:(side?origin.value:'START');
    const focus=t?.LineID?lines[t.LineID]:side?lines[extras.find(e=>e.From===origin.value).LineID]:null;
    const chapter=focus?focus.Chapter:(t?'03 要不要结婚':'01 说出口');
    $('cap').textContent=chapter+'　 /　'+(past.length?'第 '+past.length+' 步':(side?'片段':'序章'));
    $('title').textContent=(side?focus.Title:data.names[state])||state;
    $('talk').innerHTML=sceneDesc(t);
    all('#talk .voice').forEach(wire);
    choices(state);
    $('back').disabled=!past.length;
    $('trail').innerHTML='<div>'+intro()+'</div>'+past.map(e=>'<div>'+sceneDesc(e)+'</div>').join('');
    all('#trail .voice').forEach(wire);
    $('listenStory').disabled=!get('#trail .voice');
    if(advance) {
      if($('scene').getBoundingClientRect().top<0) $('scene').scrollIntoView({block:'start'});
      if($('follow').checked && get('#talk .voice')) toggle(get('#talk .voice'));
    }
  }
  $('listenStory').onclick=()=>{
    trail.open=true;
    sequence($('listenStory'),all('#trail .voice'));
  };
  trail.addEventListener('toggle',()=>{if(!trail.open&&current?.closest('#trail')) stop()});
  function restart(){past=[];moment='';trail.open=false;play()}
  $('reset').onclick=restart;
  origin.onchange=restart;
  $('back').onclick=()=>{
    const last=past.pop();
    moment=['OTHER_TIME','NIGHT_CAMP'].includes(last?.Guard)?last.Guard:'';
    play();
  };
  const articles=all('#read article').map(card=>({card,text:card.textContent.toLowerCase()}));
  const byId=new Map(), byNum=new Map();
  for (const item of all('#read .entry')){
    const key=item.dataset.id;
    const row=document.createElement('div');
    row.className='voice';
    row.dataset.line=key;
    item.querySelector('.her').after(row);
    wire(row);
    byNum.set(clips[key].number,row);
    byId.set(key.toLowerCase(),row);
  }
  function filter() {
    stop();
    const chapter=$('chapter').value, query=search.value.toLowerCase().trim();
    const code=/^#?(\d{1,3})$/.exec(query);
    const match=code?byNum.get(Number(code[1])):byId.get(query);
    get('#read .target')?.classList.remove('target');
    let n=0,total=0;
    for(const {card,text} of articles) {
      const ch=card.closest('.chapter').dataset.ch;
      const ok=match?card.contains(match):((chapter==='all'||ch===chapter) && text.includes(query));
      card.hidden=!ok;
      for(const entry of card.querySelectorAll('.entry')){
        entry.hidden=Boolean(match&&!entry.contains(match));
        if(ok&&!entry.hidden) total++;
      }
      if(ok) n++;
    }
    for(const s of all('.chapter')) s.hidden=!s.querySelector('article:not([hidden])');
    if(match) match.classList.add('target');
    $('tally').textContent=match?'已跨章节定位到 #'+number(match)+'，清空搜索可恢复筛选。':
      n?n+' 组 · '+total+' 句':'没有找到。试试全部章节或其他关键词。';
    $('listenList').disabled=!n;
  }
  $('listenList').onclick=()=>sequence($('listenList'),all('#read article:not([hidden]) .entry:not([hidden]) .voice'));
  function tab(story){
    stop();
    $('read').hidden=story;
    $('play').hidden=!story;
    $('rBtn').setAttribute('aria-pressed',String(!story));
    $('pBtn').setAttribute('aria-pressed',String(story));
    if(!story)filter();
  }
  $('pBtn').onclick=()=>tab(true);
  $('rBtn').onclick=()=>tab(false);
  $('side').onclick=()=>{
    $('chapter').value=['MARRIED','WHISPER','WORDS','PROMISE','HOME','END'].includes(past.at(-1)?.To) ||
      lines[past.at(-1)?.LineID]?.Chapter.startsWith('06')?'06':'05';
    search.value='';tab(false);
    $('bar').scrollIntoView({block:'start'});
  };
  search.oninput=filter;
  $('chapter').onchange=()=>{
    if(get('#read .target')) search.value='';
    filter();
  };
  $('details').onchange=()=>document.body.classList.toggle('show',$('details').checked);
  $('lang').onchange=()=>document.body.dataset.lang=$('lang').value;
  play();
  $('bar').hidden=false;
  $('toolbar').hidden=false;
  tab(true);
})();
