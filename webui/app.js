const feed = document.getElementById('feed');
const msg = document.getElementById('msg');
const send = document.getElementById('send');
const clock = document.getElementById('clock');
const openInput = document.getElementById('openInput');
const openBtn = document.getElementById('openBtn');
const modesWrap = document.getElementById('modes');
const quickWrap = document.getElementById('quick');

function tick(){ const d=new Date(); clock.textContent = d.toLocaleString(); }
setInterval(tick, 1000); tick();

function push(role, text){
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.textContent = text;
  feed.appendChild(div); feed.scrollTop = feed.scrollHeight;
}

async function callAPI(name, payload){
  if (window.pywebview && window.pywebview.api && typeof window.pywebview.api[name] === 'function'){
    return await window.pywebview.api[name](payload);
  }
  const res = await fetch(`/api/${name}`,{method:'POST',headers:{'Content-Type':'application/json'},body: JSON.stringify(payload ?? {})});
  const data = await res.json();
  return data.result;
}

async function refreshLists(){
  const info = await callAPI('info', null);
  modesWrap.innerHTML = ''; Object.keys(info.modes).forEach(m => {
    const b = document.createElement('button'); b.className = 'chip'; b.textContent = m;
    b.onclick = async ()=>{ const r = await callAPI('open', m); push('bot', `🤖 ${r}`); };
    modesWrap.appendChild(b);
  });
  quickWrap.innerHTML=''; info.quick.forEach(q=>{
    const b=document.createElement('button'); b.className='chip'; b.textContent=q;
    b.onclick = async ()=>{ const r=await callAPI('open', q); push('bot', `🤖 ${r}`); };
    quickWrap.appendChild(b);
  });
}

send.onclick = async ()=>{
  const text = msg.value.trim(); if(!text) return; msg.value=''; push('me', text);
  if(/^\s*(open|start)\s+/i.test(text)){
    const target = text.replace(/^\s*(open|start)\s+/i,'').trim();
    const r = await callAPI('open', target); push('bot', `🤖 ${r}`); return;
  }
  const r = await callAPI('chat', text); push('bot', `🤖 ${r}`);
}

openBtn.onclick = async ()=>{ const target=openInput.value.trim(); if(!target) return; const r=await callAPI('open', target); push('bot', `🤖 ${r}`); }
msg.addEventListener('keydown', (e)=>{ if(e.key==='Enter') send.click(); });

push('bot', "Hello! I'm your friendly Jarvis. Type below.");
refreshLists();
const feed = document.getElementById('feed');
const msg = document.getElementById('msg');
const send = document.getElementById('send');
const clock = document.getElementById('clock');
const openInput = document.getElementById('openInput');
const openBtn = document.getElementById('openBtn');
const modesWrap = document.getElementById('modes');
const quickWrap = document.getElementById('quick');

function tick(){ const d=new Date(); clock.textContent = d.toLocaleString(); }
setInterval(tick, 1000); tick();

function push(role, text){
  const div = document.createElement('div');
  div.className = `msg ${role}`;
  div.textContent = text;
  feed.appendChild(div); feed.scrollTop = feed.scrollHeight;
}

async function callAPI(name, payload){
  if (window.pywebview && window.pywebview.api && typeof window.pywebview.api[name] === 'function'){
    return await window.pywebview.api[name](payload);
  }
  const res = await fetch(`/api/${name}`,{method:'POST',headers:{'Content-Type':'application/json'},body: JSON.stringify(payload ?? {})});
  const data = await res.json();
  return data.result;
}

async function refreshLists(){
  const info = await callAPI('info', null);
  modesWrap.innerHTML = ''; Object.keys(info.modes).forEach(m => {
    const b = document.createElement('button'); b.className = 'chip'; b.textContent = m;
    b.onclick = async ()=>{ const r = await callAPI('open', m); push('bot', `🤖 ${r}`); };
    modesWrap.appendChild(b);
  });
  quickWrap.innerHTML=''; info.quick.forEach(q=>{
    const b=document.createElement('button'); b.className='chip'; b.textContent=q;
    b.onclick = async ()=>{ const r=await callAPI('open', q); push('bot', `🤖 ${r}`); };
    quickWrap.appendChild(b);
  });
}

send.onclick = async ()=>{
  const text = msg.value.trim(); if(!text) return; msg.value=''; push('me', text);
  if(/^\s*(open|start)\s+/i.test(text)){
    const target = text.replace(/^\s*(open|start)\s+/i,'').trim();
    const r = await callAPI('open', target); push('bot', `🤖 ${r}`); return;
  }
  const r = await callAPI('chat', text); push('bot', `🤖 ${r}`);
}

openBtn.onclick = async ()=>{ const target=openInput.value.trim(); if(!target) return; const r=await callAPI('open', target); push('bot', `🤖 ${r}`); }
msg.addEventListener('keydown', (e)=>{ if(e.key==='Enter') send.click(); });

push('bot', "Hello! I'm your friendly Jarvis. Type below.");
refreshLists();
