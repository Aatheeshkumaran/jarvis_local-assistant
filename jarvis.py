import os
import difflib
import webbrowser as _wb
import random
import threading
from datetime import datetime
import json

"""
Jarvis — Samurai Build (Modes as text field)
- Samurai theme (red/black/gold/white)
- Compact floating window (right pinned), frameless, draggable, always-on-top
- MODES input = plain text field + Activate button (no dropdown, no arrow)
- Clean spacing; nothing gets cropped
- All CSS/JS inlined (no caching bugs)
- If `pywebview` is missing, opens in browser with local server
"""

# -----------------------------
# Optional small-talk model
# -----------------------------
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore
    _HAS_TRANSFORMERS = True
except Exception:
    _HAS_TRANSFORMERS = False

MODEL_NAME = "microsoft/DialoGPT-small"
_tokenizer = None
_model = None

def _load_model_if_needed():
    global _tokenizer, _model
    if not _HAS_TRANSFORMERS:
        return False
    if _tokenizer is None or _model is None:
        try:
            _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
            _model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
            return True
        except Exception:
            return False
    return True

# -----------------------------
# Desktop integration (open apps / modes)
# -----------------------------
def get_installed_apps():
    apps = {}
    paths = [r"C:\Program Files", r"C:\Program Files (x86)"]
    for base_path in paths:
        for root, dirs, files in os.walk(base_path):
            for file in files:
                if file.endswith(".exe"):
                    name = file.lower().replace(".exe", "")
                    full_path = os.path.join(root, file)
                    apps[name] = full_path

    apps.update({
        "file explorer": "explorer",
        "notepad": "notepad",
        "calculator": "calc",
        "chrome": "chrome",
        "firefox": "firefox",
        "edge": "msedge",
        "opera": "opera",
        "word": "winword",
        "excel": "excel",
        "whatsapp": "start whatsapp",
        "vs": r"C:\Users\Aatheeshkumaran P\AppData\Local\Programs\Microsoft VS Code\Code.exe",
        "armor": r"C:\Program Files\ASUS\ARMOURY CRATE Service\ArmouryCrate.Service.exe",
    })
    return apps

INSTALLED_APPS = get_installed_apps()

MODES = {
    "coding mode": [
        INSTALLED_APPS.get("vs"),
        "https://stackoverflow.com",
        "https://www.youtube.com",
    ],
    "study mode": [
        INSTALLED_APPS.get("opera"),
        "https://chat.openai.com",
        "https://www.geeksforgeeks.org",
    ],
    "chill mode": [
        INSTALLED_APPS.get("firefox"),
        "https://open.spotify.com",
        "https://www.youtube.com",
    ],
}

def open_app_or_mode(name: str) -> str:
    name = (name or "").lower().strip()

    if name in MODES:
        for target in MODES[name]:
            if target is None:
                continue
            if str(target).startswith("http"):
                _wb.open(target)
            else:
                try:
                    os.startfile(target)
                except Exception:
                    pass
        return f"Activating {name} 🚀"

    closest = difflib.get_close_matches(name, INSTALLED_APPS.keys(), n=1, cutoff=0.5)
    if closest:
        app_to_open = INSTALLED_APPS[closest[0]]
        try:
            if os.path.exists(app_to_open):
                os.startfile(app_to_open)
            else:
                os.system(f"start {app_to_open}")
            return f"Opening {closest[0]}..."
        except Exception as e:
            return f"Failed to open {closest[0]}: {e}"
    else:
        return "Sorry, I couldn't find that software."

# -----------------------------
# Chat logic
# -----------------------------
def rule_based_reply(user_input: str):
    u = user_input.lower()
    if any(greet in u for greet in ["hi", "hello", "hey"]):
        return "Hey macha! How are you doing today?"
    if any(q in u for q in ["how are you", "how r u", "how are u"]):
        return "I'm fine da macha, just ready to help you!"
    if "time" in u:
        now = datetime.now().strftime("%H:%M:%S")
        return f"The current time is {now}"
    if "joke" in u:
        return random.choice([
            "Why don’t programmers like nature? Too many bugs!",
            "I told my computer I needed a break, and it said 'I'll go to sleep!'",
            "Why did the Java developer wear glasses? They didn’t C#!",
        ])
    return None

def model_reply(user_input: str) -> str:
    if not _load_model_if_needed():
        return "(Small talk disabled) Install 'transformers' to enable model replies."
    inputs = _tokenizer.encode(user_input + _tokenizer.eos_token, return_tensors="pt")
    reply_ids = _model.generate(inputs, max_new_tokens=200, pad_token_id=_tokenizer.eos_token_id)
    return _tokenizer.decode(reply_ids[:, inputs.shape[-1]:][0], skip_special_tokens=True)

# -----------------------------
# Assets (INLINE)
# -----------------------------
APP_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), 'samurai_ui'))
INDEX_HTML = os.path.join(APP_DIR, 'index.html')

HTML = r"""<!doctype html>
<html>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>Jarvis — Samurai</title>
<style>
:root{--black:#0a0a0a;--red:#ff2a2a;--gold:#f7c744;--white:#f0f0f0;--muted:#a1a1a1;--stroke:rgba(255,255,255,.12)}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:radial-gradient(1000px 700px at 85% 10%, rgba(247,199,68,.18), transparent 60%),linear-gradient(#0b0b0f,#0a0a0a 50%, #050505);color:var(--white);font-family:Segoe UI,system-ui,sans-serif;overflow:hidden}
body::before{content:'';position:fixed;inset:0;background:url('bg.jpg') center/cover no-repeat;opacity:.25;filter:blur(6px);pointer-events:none}
.container{display:grid;grid-template-columns: 300px 1fr;gap:12px;height:100vh;max-height:100vh;padding:12px;overflow:hidden}
.panel{background:rgba(255,255,255,.04);border:1px solid var(--stroke);border-radius:12px;min-height:0}
.left{padding:14px;display:flex;flex-direction:column}
.h1{font-size:22px;letter-spacing:.12em;text-transform:uppercase;color:var(--gold);text-shadow:0 0 12px rgba(247,199,68,.5)}
.clock{font-size:12px;color:var(--muted);margin:6px 0 12px}
.section{margin:10px 0}
.section-title{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.18em;margin:0 0 6px}
.row{display:flex;gap:8px;align-items:center}
.input{flex:1;padding:10px 12px;border-radius:10px;border:1px solid var(--stroke);background:rgba(255,255,255,.06);color:var(--white)}
.btn{padding:10px 14px;border-radius:10px;border:1px solid var(--stroke);background:linear-gradient(135deg, var(--red), var(--gold));color:#101010;font-weight:700;cursor:pointer;white-space:nowrap}
.right{display:flex;flex-direction:column;padding:14px;min-height:0}
.feed{flex:1;min-height:0;overflow:auto;padding-right:6px}
.feed::-webkit-scrollbar{width:0}
.msg{max-width:80%;padding:10px 12px;margin:6px 0;border-radius:10px;border:1px solid var(--stroke)}
.me{margin-left:auto;background:rgba(247,199,68,.12)}
.bot{background:rgba(255,42,42,.12)}
.composer{display:flex;gap:8px;margin-top:8px}
.drag{position:absolute;inset:0 0 auto 0;height:28px;-webkit-app-region: drag}
.close{position:absolute;top:6px;right:10px;padding:6px 10px;border-radius:6px;border:1px solid var(--stroke);background:linear-gradient(135deg, var(--gold), var(--red));cursor:pointer}
.chips{display:none} /* old chips hidden */
</style>
</head>
<body>
<div class='drag'></div>
<button class='close' id='close'>×</button>
<div class='container'>
  <aside class='panel left'>
    <div class='h1'>Jarvis</div>
    <div class='clock' id='clock'></div>

    <div class='section'>
      <div class='section-title'>Modes</div>
      <div class='row'>
        <input id='modeInput' class='input' placeholder="coding mode / study mode / chill mode" value=''>
        <button id='activateMode' class='btn'>Activate</button>
      </div>
    </div>

    <div class='section'>
      <div class='section-title'>Quick Apps</div>
      <div id='quick' class='chips'></div>
    </div>

    <div class='section'>
      <div class='section-title'>Open anything</div>
      <div class='row'>
        <input id='openInput' class='input' placeholder='chrome / notepad / calc / edge' value=''>
        <button id='openBtn' class='btn'>Open</button>
      </div>
    </div>
  </aside>

  <main class='panel right'>
    <div id='feed' class='feed'></div>
    <div class='composer'>
      <input id='msg' class='input' placeholder="Type a message… (try: 'joke', 'time', 'open chrome')" value=''>
      <button id='send' class='btn'>Send</button>
    </div>
  </main>
</div>
<script>
const feed = document.getElementById('feed');
const msg = document.getElementById('msg');
const send = document.getElementById('send');
const clock = document.getElementById('clock');
const openInput = document.getElementById('openInput');
const openBtn = document.getElementById('openBtn');
const quickWrap = document.getElementById('quick');
const modeInput = document.getElementById('modeInput');
const activateMode = document.getElementById('activateMode');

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
  // (we keep quick apps hidden, but you can show as chips if needed)
  quickWrap.innerHTML='';
  info.quick.forEach(q=>{
    const b=document.createElement('button'); b.className='chips'; b.textContent=q;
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
};

openBtn.onclick = async ()=>{
  const target=openInput.value.trim(); if(!target) return;
  const r=await callAPI('open', target); push('bot', `🤖 ${r}`);
};

activateMode.onclick = async ()=>{
  const m = modeInput.value.trim(); if(!m) return;
  const r = await callAPI('open', m); push('bot', `🤖 ${r}`);
};

// Close button (works in both modes)
document.getElementById('close').onclick = async ()=>{
  try{
    if (window.pywebview && window.pywebview.api && window.pywebview.api.close){ await window.pywebview.api.close(); }
    else { window.close(); }
  }catch(e){ window.close(); }
};

push('bot', "Hello! I'm your friendly Jarvis. Type below.");
refreshLists();
</script>
</body>
</html>
"""

# -----------------------------
# Write assets (inline-only HTML)
# -----------------------------
def ensure_assets():
    os.makedirs(APP_DIR, exist_ok=True)
    with open(INDEX_HTML, 'w', encoding='utf-8') as f:
        f.write(HTML)

# -----------------------------
# Launchers
# -----------------------------
try:
    import ctypes
    def _screen_size():
        u=ctypes.windll.user32; return int(u.GetSystemMetrics(0)), int(u.GetSystemMetrics(1))
except Exception:
    def _screen_size(): return 1280, 800

def _run_webview():
    import webview  # type: ignore
    class API:
        def info(self, payload=None):
            return {"modes": MODES, "quick": ["chrome", "notepad", "calculator", "vs", "file explorer"]}
        def open(self, target: str):
            return open_app_or_mode(target)
        def chat(self, text: str):
            return rule_based_reply(text) or model_reply(text)
        def close(self):
            if webview.windows:
                webview.windows[0].destroy()
            else:
                webview.destroy_window()
            return "bye"

    # Right-pinned, fully visible
    sw, sh = _screen_size()
    W = 640 if sw >= 900 else max(560, min(640, sw - 32))
    H = min(int(sh * 0.92), 820)
    x = max(8, sw - W - 16)
    y = 16

    webview.create_window(
        "Jarvis — Samurai",
        INDEX_HTML,
        width=W, height=H, x=x, y=y,
        resizable=True, frameless=True, easy_drag=True, on_top=True,
        js_api=API()
    )
    webview.start(http_server=True)

def _run_http_server_and_open():
    import http.server, socketserver, socket, contextlib
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kw):
            super().__init__(*args, directory=APP_DIR, **kw)
        def log_message(self, f, *a): pass
        def end_headers(self):
            self.send_header('Cache-Control','no-cache, no-store, must-revalidate')
            self.send_header('Pragma','no-cache')
            self.send_header('Expires','0')
            super().end_headers()
        def do_POST(self):
            n=int(self.headers.get('Content-Length','0') or 0)
            raw=self.rfile.read(n) if n else b'{}'
            try:
                data=json.loads(raw.decode('utf-8')) if raw else {}
            except Exception:
                data={}
            def ok(payload):
                b=json.dumps(payload).encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type','application/json')
                self.send_header('Content-Length',str(len(b)))
                self.end_headers()
                self.wfile.write(b)
            if self.path=='/api/info':
                return ok({"result":{"modes":MODES,"quick":["chrome","notepad","calculator","vs","file explorer"]}})
            if self.path=='/api/open':
                target = data if isinstance(data,str) else data.get('target') or data
                return ok({"result":open_app_or_mode(target)})
            if self.path=='/api/chat':
                text=data if isinstance(data,str) else data.get('text') or ''
                r=rule_based_reply(text)
                if r is None:
                    try: r=model_reply(text)
                    except Exception as e: r=f"(AI small talk error) {e}"
                return ok({"result":r})
            self.send_error(404,'Unknown endpoint')

    with contextlib.closing(socket.socket()) as s:
        s.bind(("127.0.0.1",0))
        host,port=s.getsockname()
    httpd=socketserver.TCPServer(("127.0.0.1",port),Handler)
    threading.Thread(target=httpd.serve_forever,daemon=True).start()
    _wb.open(f"http://127.0.0.1:{port}/index.html")
    return httpd

def main():
    ensure_assets()
    try:
        import importlib; importlib.import_module('webview')
    except ImportError:
        server=_run_http_server_and_open()
        try: threading.Event().wait()
        finally: server.shutdown()
    else:
        _run_webview()

if __name__ == '__main__':
    main()
