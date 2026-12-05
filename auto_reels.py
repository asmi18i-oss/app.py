import os
import json
import random
import urllib.parse
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="NEXUS AI • 3D Voice & Reel Studio", page_icon="🎙️", layout="wide")

def get_secret(key, default=""):
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.environ.get(key, default).strip()

st.markdown("""
<style>
  .stApp { background: radial-gradient(circle at 15% 15%, #111936 0%, #060811 65%); color: #F3F4F6; }
  .hdr { background: rgba(16,22,44,0.92); border: 1px solid rgba(255,214,0,0.35); border-radius: 16px; padding: 16px 22px; margin-bottom: 16px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; }
  .ttl { font-size: 1.35rem; font-weight: 800; color: #FFD600; }
  .pill { background: rgba(16,185,129,0.16); border: 1px solid #34D399; color: #34D399; padding: 5px 12px; border-radius: 999px; font-size: 0.75rem; font-weight: 700; }
  .msg-u { background: #1E293B; border-left: 3px solid #00E5FF; padding: 10px 14px; border-radius: 10px; margin: 6px 0; }
  .msg-a { background: #1A160B; border-left: 3px solid #FFD600; padding: 10px 14px; border-radius: 10px; margin: 6px 0; color: #FEF08A; }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Namaste! Main aapka automatic 3D AI Voice Assistant hoon. Seedha boliye—koi bhi sawaal poochhein ya kisi topic par video banane ke liye bolein!"}]
if "last_spoken" not in st.session_state:
    st.session_state.last_spoken = st.session_state.messages[0]["content"]
if "speak_mode" not in st.session_state:
    st.session_state.speak_mode = "orb"
if "nonce" not in st.session_state:
    st.session_state.nonce = 1
if "video_project" not in st.session_state:
    st.session_state.video_project = None

with st.sidebar:
    st.markdown("### ⚙️ Studio Settings")
    GEMINI_API_KEY = st.text_input("Gemini API Key", value=get_secret("GEMINI_API_KEY"), type="password").strip()
    voice_lang = st.selectbox("Voice Language", ["hi-IN", "en-IN"], index=0)

def ask_gemini(prompt):
    if not GEMINI_API_KEY:
        return None
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"responseMimeType": "application/json"}}
    for model in ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"]:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}", json=payload, timeout=40)
            r.raise_for_status()
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception:
            continue
    return None

def make_video_script(topic):
    t = topic.strip() or "Success & Hard Motivation"
    prompt = (
        f"Create a 16-second viral vertical Reel script in Roman Hinglish (NO Devanagari) on topic: '{t}'. "
        "Keep it non-political and engaging. Return ONLY JSON with keys: "
        "'category' (2-3 uppercase words), 'title' (short title), 'hook' (4-6 words), "
        "'lines' (list of 4 punchy lines, max 9 words each), "
        "'visuals' (list of 5 cinematic 3D dark-gold English scene prompts, no text), 'caption' (caption with 4 hashtags)."
    )
    res = ask_gemini(prompt)
    if res and "hook" in res and isinstance(res.get("lines"), list):
        res.setdefault("category", "AI REEL STUDIO")
        res.setdefault("title", t.title()[:30])
        return res
    return {
        "category": "VOICE TOPIC REEL",
        "title": t.title()[:30],
        "hook": f"{t.title()[:26]}: Asli Sach!",
        "lines": [
            f"Aaj hum baat karenge {t} ke sabse bade raaz par.",
            "Zyadatar log is baat ko nazarandaaz kar dete hain.",
            "Lekin jo isse samajh leta hai, uski life badal jaati hai.",
            "Aise hi smart videos ke liye jude rahein!"
        ],
        "visuals": [f"3D cinematic dark gold render about {t}, dramatic rim light, no text"] * 5,
        "caption": f"{t.title()} — End tak dekhein! 🔥 #ViralReels #Mindset #Facts #Trending"
    }

def handle_input(text):
    q = text.strip()
    if not q:
        return
    prompt = (
        "You are NEXUS AI, a smart 3D Voice Assistant. Analyze the user's text. "
        "If user asks to create/make/put a video or reel on any topic, set intent='video' and extract 'topic'. "
        "Otherwise set intent='chat'. Reply in natural Roman Hinglish (NO Devanagari) in max 2 short sentences. "
        f"Return ONLY JSON: {{\"intent\": \"video\" or \"chat\", \"topic\": \"...\", \"reply\": \"...\"}}.\nUser: {q}"
    )
    res = ask_gemini(prompt)
    if res and "reply" in res:
        intent, topic, reply = res.get("intent", "chat"), res.get("topic", ""), res["reply"]
    else:
        low = q.lower()
        if any(w in low for w in ["video", "reel", "banao", "bana", "dal", "daal", "create", "make"]):
            intent = "video"
            topic = q
            for w in ["make a video on", "create a video on", "video banao", "video bana do", "video dal do", "par", "pe"]:
                topic = topic.replace(w, " ")
            topic = " ".join(topic.split()).strip() or "Mindset & Success"
            reply = f"Bilkul! '{topic}' par aapka 3D animated video taiyar hai aur play ho raha hai."
        else:
            intent, topic, reply = "chat", "", "Main sun raha hoon! Kisi bhi topic ka naam bolein aur main us par turant video bana dunga."

    st.session_state.messages.append({"role": "user", "content": q})
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.last_spoken = reply
    st.session_state.nonce += 1
    if intent == "video":
        st.session_state.speak_mode = "video"
        st.session_state.video_project = make_video_script(topic or q)
    else:
        st.session_state.speak_mode = "orb"

st.markdown('<div class="hdr"><div><div class="ttl">NEXUS AI • 3D VOICE & REEL STUDIO</div><div style="color:#9CA3AF;font-size:0.82rem;">Hands-Free Voice Assistant + Instant Topic-to-Video Creator</div></div><div class="pill">● AUTO-VOICE ACTIVE</div></div>', unsafe_allow_html=True)

c_left, c_right = st.columns([1, 1.1], gap="large")

with c_left:
    spoken_js = json.dumps(st.session_state.last_spoken if st.session_state.speak_mode == "orb" else "")
    mode_js = json.dumps(st.session_state.speak_mode)
    lang_js = json.dumps(voice_lang)
    components.html(f"""
    <div style="background:radial-gradient(circle,#141E42,#080B18);border:1px solid rgba(255,214,0,0.35);border-radius:16px;height:260px;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;font-family:sans-serif;text-align:center;">
      <div id="orb" style="width:96px;height:96px;border-radius:50%;background:radial-gradient(circle at 30% 30%,#00E5FF,#1D4ED8 60%,#0F172A);box-shadow:0 0 35px rgba(0,229,255,0.75);transition:all 0.25s;"></div>
      <div style="margin-top:14px;font-weight:800;color:#FFD600;letter-spacing:1px;font-size:13px;">NEXUS 3D VOICE CORE</div>
      <div id="st" style="margin-top:6px;font-size:12px;color:#34D399;">Starting hands-free voice...</div>
      <div id="cap" style="margin-top:6px;font-size:11px;color:#CBD5E1;max-width:90%;"></div>
    </div>
    <script>
      const txt = {spoken_js}, mode = {mode_js}, lang = {lang_js}, nonce = {st.session_state.nonce};
      const orb = document.getElementById('orb'), stEl = document.getElementById('st'), capEl = document.getElementById('cap');
      let busy = false, sent = false;

      function dispatch(val) {{
        if (!val || sent) return;
        sent = true;
        capEl.innerText = 'Heard: "' + val + '"';
        stEl.innerText = 'Processing...';
        try {{
          const doc = window.parent.document;
          const box = doc.querySelector('textarea[data-testid="stChatInputTextArea"]');
          if (box) {{
            Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set.call(box, val);
            box.dispatchEvent(new Event('input', {{ bubbles: true }}));
            setTimeout(() => {{
              const btn = doc.querySelector('button[data-testid="stChatInputSubmitButton"]');
              if (btn) btn.click();
            }}, 120);
          }}
        }} catch(e) {{}}
      }}

      function listen() {{
        if (busy || sent) return;
        const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SR) {{ stEl.innerText = 'Type command below'; return; }}
        const rec = new SR();
        rec.lang = lang;
        rec.interimResults = true;
        rec.onstart = () => {{ orb.style.boxShadow = '0 0 42px #34D399'; stEl.innerText = '🎙️ Listening automatically... Speak now'; }};
        rec.onresult = (e) => {{
          let fin = '', inter = '';
          for (let i = e.resultIndex; i < e.results.length; i++) {{
            if (e.results[i].isFinal) fin += e.results[i][0].transcript;
            else inter += e.results[i][0].transcript;
          }}
          if (inter) capEl.innerText = inter + '...';
          if (fin.trim()) {{ try {{ rec.stop(); }} catch(x) {{}} dispatch(fin.trim()); }}
        }};
        rec.onend = () => {{ if (!busy && !sent) setTimeout(listen, 450); }};
        try {{ rec.start(); }} catch(e) {{ setTimeout(listen, 1000); }}
      }}

      function speak() {{
        if (mode === 'video') {{ stEl.innerText = '🎬 Video playing with voiceover...'; setTimeout(listen, 15500); return; }}
        if (!txt || !('speechSynthesis' in window)) {{ listen(); return; }}
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(txt);
        u.lang = lang;
        u.onstart = () => {{ busy = true; orb.style.boxShadow = '0 0 50px #FFD600'; orb.style.transform = 'scale(1.08)'; stEl.innerText = '🔊 Speaking...'; }};
        u.onend = () => {{ busy = false; orb.style.transform = 'scale(1)'; setTimeout(listen, 350); }};
        u.onerror = () => {{ busy = false; listen(); }};
        window.speechSynthesis.speak(u);
      }}
      window.addEventListener('load', () => setTimeout(speak, 250));
      window.parent.document.addEventListener('click', () => {{ if (!busy && !sent) listen(); }}, {{ once: true }});
    </script>
    """, height=272)

    b1, b2 = st.columns(2)
    with b1:
        if st.button("🎬 Motivation Video", use_container_width=True):
            handle_input("Make a video on Hard Motivation")
            st.rerun()
    with b2:
        if st.button("🚀 Space Facts Video", use_container_width=True):
            handle_input("Make a video on Space Facts")
            st.rerun()

    for m in st.session_state.messages[-4:]:
        cls = "msg-u" if m["role"] == "user" else "msg-a"
        who = "🗣️ You" if m["role"] == "user" else "🤖 NEXUS AI"
        st.markdown(f'<div class="{cls}"><b>{who}:</b> {m["content"]}</div>', unsafe_allow_html=True)

    typed = st.chat_input("Speak automatically or type any topic/question...")
    if typed:
        handle_input(typed)
        st.rerun()

with c_right:
    proj = st.session_state.video_project
    if not proj:
        st.info("🎬 Bina button dabaye kisi bhi topic ka naam bolein (jaise: 'Success mindset par video banao') — video yahin auto-play hoga!")
    else:
        st.subheader(f"🎥 {proj.get('title', 'AI Video')}")
        slides = [proj["hook"]] + proj["lines"]
        visuals = proj.get("visuals", [])
        urls = [f"https://image.pollinations.ai/prompt/{urllib.parse.quote((visuals[i] if i < len(visuals) else proj['title']) + ', 3d dark gold render, no text')}?width=540&height=960&nologo=true&seed={random.randint(1,99999)}" for i in range(len(slides))]
        payload_js = json.dumps({"cat": proj.get("category", "AI REEL"), "slides": slides, "urls": urls, "lang": voice_lang, "nonce": st.session_state.nonce})
        components.html(f"""
        <div style="background:#080B16;border:1px solid rgba(255,214,0,0.35);border-radius:16px;padding:12px;text-align:center;font-family:sans-serif;color:#fff;">
          <canvas id="cv" width="540" height="960" style="width:270px;height:480px;border-radius:14px;border:2px solid #FFD600;"></canvas><br>
          <button onclick="dl()" style="margin-top:10px;background:#FFD600;color:#000;border:none;padding:8px 16px;border-radius:8px;font-weight:800;cursor:pointer;">⬇️ Download Video (.webm)</button>
          <div id="vst" style="font-size:11px;color:#34D399;margin-top:6px;">Playing with voiceover...</div>
        </div>
        <script>
          const D = {payload_js}, cv = document.getElementById('cv'), ctx = cv.getContext('2d'), imgs = [];
          let idx = 0, t0 = performance.now(), MS = 3200;
          D.urls.forEach((u, i) => {{ const im = new Image(); im.crossOrigin = "anonymous"; im.onload = () => imgs[i] = im; im.src = u; }});
          function wrap(t, mw) {{
            let w = t.split(' '), out = [], c = '';
            for (let x of w) {{ let n = c ? c + ' ' + x : x; if (ctx.measureText(n).width > mw && c) {{ out.push(c); c = x; }} else c = n; }}
            if (c) out.push(c); return out;
          }}
          function draw(now) {{
            if (now - t0 > MS) {{ idx = (idx + 1) % D.slides.length; t0 = now; }}
            let p = Math.min((now - t0) / MS, 1);
            const im = imgs[idx];
            if (im && im.complete && im.naturalWidth > 0) {{
              let s = 1 + p * 0.12; ctx.drawImage(im, (540 - 540*s)/2, (960 - 960*s)/2, 540*s, 960*s);
            }} else {{
              const g = ctx.createLinearGradient(0,0,540,960); g.addColorStop(0,'#0F172A'); g.addColorStop(1,'#311042');
              ctx.fillStyle = g; ctx.fillRect(0,0,540,960);
            }}
            ctx.fillStyle = 'rgba(6,8,18,0.55)'; ctx.fillRect(0,0,540,960);
            ctx.fillStyle = '#DC2626'; ctx.fillRect(24, 36, 190, 30);
            ctx.fillStyle = '#FFF'; ctx.font = 'bold 14px sans-serif'; ctx.fillText(D.cat.toUpperCase().slice(0,18), 34, 56);
            ctx.font = 'bold 28px sans-serif';
            const lns = wrap(D.slides[idx], 430), bh = lns.length * 38 + 40, by = 640 - bh/2;
            ctx.fillStyle = 'rgba(10,13,26,0.88)'; ctx.strokeStyle = '#FFD600'; ctx.lineWidth = 3;
            ctx.fillRect(26, by, 488, bh); ctx.strokeRect(26, by, 488, bh);
            lns.forEach((l, k) => {{ ctx.fillStyle = k === 0 ? '#FFD600' : '#FFF'; ctx.fillText(l, (540 - ctx.measureText(l).width)/2, by + 36 + k*38); }});
            requestAnimationFrame(draw);
          }}
          function dl() {{
            document.getElementById('vst').innerText = 'Recording 16s video...';
            idx = 0; t0 = performance.now();
            const rec = new MediaRecorder(cv.captureStream(25), {{ mimeType: 'video/webm' }}), ch = [];
            rec.ondataavailable = e => {{ if (e.data.size) ch.push(e.data); }};
            rec.onstop = () => {{ const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(ch, {{type:'video/webm'}})); a.download = 'nexus_reel.webm'; a.click(); document.getElementById('vst').innerText = 'Downloaded!'; }};
            rec.start(); setTimeout(() => rec.stop(), D.slides.length * MS);
          }}
          window.addEventListener('load', () => {{
            if ('speechSynthesis' in window) {{ window.speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(D.slides.join('. ')); u.lang = D.lang; window.speechSynthesis.speak(u); }}
          }});
          requestAnimationFrame(draw);
        </script>
        """, height=565)
        st.caption(proj.get("caption", ""))
