import os
import json
import random
import urllib.parse
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="NEXUS AI • 3D Voice & Reel Studio",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def get_secret(key, default=""):
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.environ.get(key, default).strip()

# --- PREMIUM DARK 3D NEON & GOLD UI ---
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', sans-serif; color: #F8FAFC; }
  .stApp {
    background: radial-gradient(circle at 12% 12%, #151F47 0%, #070A16 55%, #04050B 100%);
  }
  .block-container { padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1220px; }
  .studio-bar {
    background: linear-gradient(135deg, rgba(18, 26, 56, 0.94), rgba(9, 13, 28, 0.96));
    border: 1px solid rgba(255, 214, 0, 0.35);
    border-radius: 18px;
    padding: 16px 22px;
    margin-bottom: 16px;
    box-shadow: 0 12px 35px rgba(0, 0, 0, 0.6);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }
  .brand-title {
    font-size: 1.4rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FFD600, #00E5FF, #A855F7);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 0.5px;
  }
  .brand-sub { color: #94A3B8; font-size: 0.82rem; margin-top: 2px; }
  .live-pill {
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(52, 211, 153, 0.5);
    color: #34D399;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.6px;
  }
  .msg-user {
    background: linear-gradient(135deg, #1E293B, #0F172A);
    border-left: 3px solid #00E5FF;
    padding: 10px 14px;
    border-radius: 12px;
    margin: 7px 0;
    font-size: 0.9rem;
  }
  .msg-ai {
    background: linear-gradient(135deg, rgba(38, 29, 10, 0.9), rgba(17, 22, 40, 0.95));
    border-left: 3px solid #FFD600;
    padding: 11px 14px;
    border-radius: 12px;
    margin: 7px 0;
    color: #FEF08A;
    font-size: 0.91rem;
  }
  .stButton > button {
    background: linear-gradient(135deg, #1E293B, #0F172A);
    color: #F8FAFC;
    border: 1px solid rgba(255, 214, 0, 0.38);
    border-radius: 12px;
    font-weight: 600;
  }
  .stButton > button:hover {
    border-color: #FFD600;
    color: #FFD600;
    background: #1E293B;
  }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Namaste! Main aapka hands-free 3D AI Voice Assistant hoon. Seedha boliye—koi bhi sawaal poochhein ya kisi bhi topic ka naam lein, main turant 3D video bana dunga!"
        }
    ]
if "last_spoken" not in st.session_state:
    st.session_state.last_spoken = st.session_state.messages[0]["content"]
if "speak_mode" not in st.session_state:
    st.session_state.speak_mode = "orb"
if "nonce" not in st.session_state:
    st.session_state.nonce = 1
if "video_project" not in st.session_state:
    st.session_state.video_project = None

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### ⚙️ Studio Control")
    GEMINI_API_KEY = st.text_input("Gemini API Key", value=get_secret("GEMINI_API_KEY"), type="password").strip()
    voice_lang = st.selectbox("Voice Language", ["hi-IN", "en-IN"], index=0)
    bgm_enabled = st.toggle("Studio Background Beat", value=True)
    if st.button("🔄 Reset Studio", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.session_state.video_project = None
        st.session_state.speak_mode = "orb"
        st.session_state.last_spoken = st.session_state.messages[0]["content"]
        st.session_state.nonce += 1
        st.rerun()

# --- GEMINI API ---
def ask_gemini(prompt):
    if not GEMINI_API_KEY:
        return None
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    for model in ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            r = requests.post(url, json=payload, timeout=40)
            r.raise_for_status()
            return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception:
            continue
    return None

def make_video_script(topic):
    t = topic.strip() or "Success & Hard Motivation"
    prompt = (
        f"Create a high-retention 16-second viral vertical Reel script in Roman Hinglish (NO Devanagari) on topic: '{t}'. "
        "Keep it non-political, emotional, and sharp. Return ONLY valid JSON with keys: "
        "'category' (2-3 uppercase words like 'VIRAL FACT' or 'HARD MOTIVATION'), "
        "'title' (clean 3-5 word title), "
        "'hook' (explosive 4-6 word hook), "
        "'lines' (list of 4 punchy lines, max 9 words each), "
        "'visuals' (list of 5 cinematic 3D dark-gold/cyan English scene descriptions with NO text in image), "
        "'caption' (engaging Hinglish caption with 5 viral hashtags)."
    )
    res = ask_gemini(prompt)
    if res and "hook" in res and isinstance(res.get("lines"), list) and len(res["lines"]) >= 3:
        res.setdefault("category", "AI REEL STUDIO")
        res.setdefault("title", t.title()[:32])
        return res

    short_t = t.title()[:32]
    return {
        "category": "VOICE TOPIC REEL",
        "title": short_t,
        "hook": f"{short_t}: Asli Sach!",
        "lines": [
            f"Aaj hum baat karenge {t} ke sabse bade raaz par.",
            "Zyadatar log is baat ko nazarandaaz kar dete hain.",
            "Lekin jo isse samajh leta hai, uski life badal jaati hai.",
            "Aise hi smart videos ke liye jude rahein!"
        ],
        "visuals": [
            f"Ultra detailed 3D dark gold cinematic art representing {t}, glowing rim lights, no text",
            "Futuristic glowing golden neural orb floating in dark space, 3D Unreal Engine render, no text",
            "Silhouette of a focused achiever looking at golden sunrise over city skyline, 3D art, no text",
            "Glowing golden chess king standing tall in dark dramatic spotlight, 3D macro render, no text",
            "Abstract dark gold and cyan energy waves with rising sparks, 3D cinema background, no text"
        ],
        "caption": f"{short_t} — Yeh video end tak zaroor dekhein! 🔥✨ #ViralReels #Mindset #Facts #Motivation #India"
    }

def handle_input(text):
    q = text.strip()
    if not q:
        return
    prompt = (
        "You are NEXUS AI, an executive-grade 3D Voice Assistant for India. "
        "Analyze the user's message. If the user asks to create, make, generate, or put a video or reel on any topic, "
        "set intent='video' and extract the clean 'topic'. Otherwise set intent='chat'. "
        "Reply in natural Roman Hinglish (NO Devanagari) in max 2 short sentences so it sounds crisp aloud. "
        f"Return ONLY JSON: {{\"intent\": \"video\" or \"chat\", \"topic\": \"...\", \"reply\": \"...\"}}.\nUser: {q}"
    )
    res = ask_gemini(prompt)
    if res and "reply" in res:
        intent = res.get("intent", "chat")
        topic = res.get("topic", "").strip()
        reply = res["reply"]
    else:
        low = q.lower()
        if any(w in low for w in ["video", "reel", "banao", "bana", "dal", "daal", "create", "make"]):
            intent = "video"
            cleaned = q
            for w in ["make a video on", "create a video on", "video banao", "video bana do", "video dal do", "video daal do", "par", "pe", "topic"]:
                cleaned = cleaned.replace(w, " ")
            topic = " ".join(cleaned.split()).strip() or "Mindset & Success"
            reply = f"Bilkul! '{topic}' par aapka 3D animated video taiyar hai aur play ho raha hai."
        else:
            intent, topic = "chat", ""
            reply = "Main sun raha hoon! Kisi bhi topic ka naam bolein aur main us par turant video bana dunga."

    st.session_state.messages.append({"role": "user", "content": q})
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.last_spoken = reply
    st.session_state.nonce += 1

    if intent == "video":
        st.session_state.speak_mode = "video"
        st.session_state.video_project = make_video_script(topic or q)
    else:
        st.session_state.speak_mode = "orb"

# --- HEADER ---
st.markdown("""
<div class="studio-bar">
  <div>
    <div class="brand-title">NEXUS AI • 3D VOICE & REEL STUDIO</div>
    <div class="brand-sub">Hands-Free 3D Voice Core • Instant Topic-to-Video Generator • Script Studio</div>
  </div>
  <div class="live-pill">● AUTO-VOICE ACTIVE • ZERO ERRORS</div>
</div>
""", unsafe_allow_html=True)

tab_studio, tab_editor = st.tabs(["🎙️ 3D Voice & Reel Studio", "📝 Script & Hashtag Editor"])

with tab_studio:
    c_left, c_right = st.columns([1.02, 1.12], gap="large")

    with c_left:
        spoken_js = json.dumps(st.session_state.last_spoken if st.session_state.speak_mode == "orb" else "")
        mode_js = json.dumps(st.session_state.speak_mode)
        lang_js = json.dumps(voice_lang)

        # 3D HOLOGRAPHIC GYRO-ORB + HANDS-FREE SPEECH RECOGNITION
        components.html(f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
          body {{
            margin: 0;
            background: radial-gradient(circle at center, #16214A 0%, #080C1C 78%);
            border: 1px solid rgba(255, 214, 0, 0.35);
            border-radius: 18px;
            height: 280px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-family: 'Inter', system-ui, sans-serif;
            overflow: hidden;
          }}
          .gyro {{
            position: relative;
            width: 148px;
            height: 148px;
            display: flex;
            align-items: center;
            justify-content: center;
          }}
          .ring {{
            position: absolute;
            border-radius: 50%;
            border: 2.5px solid transparent;
          }}
          .r1 {{
            width: 146px; height: 146px;
            border-top-color: #FFD600; border-right-color: rgba(255,214,0,0.35);
            animation: spin 6s linear infinite;
          }}
          .r2 {{
            width: 120px; height: 120px;
            border-left-color: #00E5FF; border-bottom-color: rgba(0,229,255,0.35);
            animation: spinRev 4.5s linear infinite;
          }}
          .r3 {{
            width: 98px; height: 98px;
            border-top-color: #A855F7;
            animation: spin 3s linear infinite;
          }}
          .core {{
            width: 76px; height: 76px;
            border-radius: 50%;
            background: radial-gradient(circle at 30% 30%, #00E5FF, #1D4ED8 60%, #090D1E);
            box-shadow: 0 0 32px rgba(0, 229, 255, 0.8), inset 0 0 14px rgba(255,214,0,0.6);
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 3px;
            transition: all 0.25s ease;
          }}
          .listening .core {{
            background: radial-gradient(circle at 30% 30%, #34D399, #059669 60%, #064E3B);
            box-shadow: 0 0 40px rgba(52, 211, 153, 0.88);
          }}
          .speaking .core {{
            background: radial-gradient(circle at 30% 30%, #FFD600, #F59E0B 55%, #7C2D12);
            box-shadow: 0 0 48px rgba(255, 214, 0, 0.95);
            transform: scale(1.08);
          }}
          .bar {{ width: 3.5px; height: 8px; background: #fff; border-radius: 4px; }}
          .listening .bar, .speaking .bar {{ animation: eq 0.4s ease-in-out infinite alternate; }}
          .bar:nth-child(2) {{ animation-delay: 0.1s; }}
          .bar:nth-child(3) {{ animation-delay: 0.2s; }}
          .bar:nth-child(4) {{ animation-delay: 0.12s; }}
          @keyframes spin {{ 100% {{ transform: rotate(360deg); }} }}
          @keyframes spinRev {{ 100% {{ transform: rotate(-360deg); }} }}
          @keyframes eq {{ 0% {{ height: 6px; }} 100% {{ height: 24px; }} }}
          .lbl {{ margin-top: 12px; font-weight: 800; color: #FFD600; letter-spacing: 1.2px; font-size: 13px; }}
          .st {{
            margin-top: 6px; font-size: 11.5px; color: #34D399;
            background: rgba(255,255,255,0.06); padding: 4px 12px; border-radius: 999px;
          }}
          .cap {{ margin-top: 6px; font-size: 11px; color: #CBD5E1; max-width: 90%; text-align: center; min-height: 15px; }}
        </style>
        </head>
        <body>
          <div class="gyro" id="gyro">
            <div class="ring r1"></div><div class="ring r2"></div><div class="ring r3"></div>
            <div class="core">
              <div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div>
            </div>
          </div>
          <div class="lbl">NEXUS 3D HOLOGRAPHIC CORE</div>
          <div class="st" id="st">Starting auto-voice...</div>
          <div class="cap" id="cap"></div>

          <script>
            const txt = {spoken_js}, mode = {mode_js}, lang = {lang_js}, nonce = {st.session_state.nonce};
            const gyro = document.getElementById('gyro'), stEl = document.getElementById('st'), capEl = document.getElementById('cap');
            let busy = false, sent = false;

            function dispatch(val) {{
              if (!val || sent) return;
              sent = true;
              capEl.innerText = 'Heard: "' + val + '"';
              stEl.innerText = 'Generating response...';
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
              if (!SR) {{ stEl.innerText = 'Type topic below'; return; }}
              const rec = new SR();
              rec.lang = lang;
              rec.interimResults = true;
              rec.onstart = () => {{
                gyro.classList.remove('speaking');
                gyro.classList.add('listening');
                stEl.innerText = '🎙️ Listening automatically... Speak any topic';
              }};
              rec.onresult = (e) => {{
                let fin = '', inter = '';
                for (let i = e.resultIndex; i < e.results.length; i++) {{
                  if (e.results[i].isFinal) fin += e.results[i][0].transcript;
                  else inter += e.results[i][0].transcript;
                }}
                if (inter) capEl.innerText = inter + '...';
                if (fin.trim()) {{ try {{ rec.stop(); }} catch(x) {{}} dispatch(fin.trim()); }}
              }};
              rec.onend = () => {{
                gyro.classList.remove('listening');
                if (!busy && !sent) setTimeout(listen, 450);
              }};
              try {{ rec.start(); }} catch(e) {{ setTimeout(listen, 1000); }}
            }}

            function speak() {{
              if (mode === 'video') {{
                stEl.innerText = '🎬 Playing 9:16 Reel with voiceover...';
                setTimeout(listen, 15500);
                return;
              }}
              if (!txt || !('speechSynthesis' in window)) {{ listen(); return; }}
              window.speechSynthesis.cancel();
              const u = new SpeechSynthesisUtterance(txt);
              u.lang = lang;
              u.onstart = () => {{
                busy = true;
                gyro.classList.remove('listening');
                gyro.classList.add('speaking');
                stEl.innerText = '🔊 NEXUS AI Speaking...';
              }};
              u.onend = () => {{
                busy = false;
                gyro.classList.remove('speaking');
                setTimeout(listen, 350);
              }};
              u.onerror = () => {{ busy = false; gyro.classList.remove('speaking'); listen(); }};
              window.speechSynthesis.speak(u);
            }}

            window.addEventListener('load', () => setTimeout(speak, 250));
            window.parent.document.addEventListener('click', () => {{ if (!busy && !sent) listen(); }}, {{ once: true }});
          </script>
        </body>
        </html>
        """, height=290)

        st.markdown("**⚡ One-Tap Viral Topics:**")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("🔥 Hard Motivation Reel", use_container_width=True):
                handle_input("Make a video on Hard Motivation & Discipline")
                st.rerun()
            if st.button("🧠 Dark Psychology Facts", use_container_width=True):
                handle_input("Make a video on Human Psychology Secrets")
                st.rerun()
        with b2:
            if st.button("🚀 Space & Universe Facts", use_container_width=True):
                handle_input("Make a video on Mind-Blowing Space Facts")
                st.rerun()
            if st.button("💎 Life Reality & Focus", use_container_width=True):
                handle_input("Make a video on Life Reality & Self Respect")
                st.rerun()

        for m in st.session_state.messages[-4:]:
            cls = "msg-user" if m["role"] == "user" else "msg-ai"
            who = "🗣️ You" if m["role"] == "user" else "🤖 NEXUS AI"
            st.markdown(f'<div class="{cls}"><b>{who}:</b> {m["content"]}</div>', unsafe_allow_html=True)

        typed = st.chat_input("Speak hands-free or type any topic/question...")
        if typed:
            handle_input(typed)
            st.rerun()

    # --- RIGHT COLUMN: AUTO-PLAYING 9:16 REEL CANVAS ---
    with c_right:
        proj = st.session_state.video_project
        if not proj:
            st.markdown("""
            <div style="background:rgba(15,20,38,0.82);border:1px dashed rgba(255,214,0,0.42);border-radius:18px;padding:56px 24px;text-align:center;">
              <div style="font-size:2.6rem;">🎬</div>
              <div style="font-size:1.15rem;font-weight:800;color:#FFD600;margin-top:8px;">Automatic 9:16 Reel Studio</div>
              <div style="color:#94A3B8;font-size:0.88rem;margin-top:8px;line-height:1.55;">
                Bina button dabaye seedha kisi bhi topic ka naam bolein — jaise:<br>
                <b>"Success mindset par video banao"</b> ya <b>"Ocean mysteries par video bana do"</b>.<br>
                Video ban kar apne aap full voiceover, zoom animation, aur progress bar ke saath play hoga!
              </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"### 🎥 Live Reel: `{proj.get('title', 'AI Video')}`")
            slides = [proj["hook"]] + proj["lines"]
            visuals = proj.get("visuals", [])
            urls = [
                f"https://image.pollinations.ai/prompt/{urllib.parse.quote((visuals[i] if i < len(visuals) else proj['title']) + ', 3d dark gold cinematic render, no text')}?width=540&height=960&nologo=true&seed={random.randint(1,99999)}"
                for i in range(len(slides))
            ]
            payload_js = json.dumps({
                "cat": proj.get("category", "AI REEL"),
                "slides": slides,
                "urls": urls,
                "lang": voice_lang,
                "bgm": bgm_enabled,
                "nonce": st.session_state.nonce
            })
            components.html(f"""
            <!DOCTYPE html>
            <html>
            <head>
            <style>
              body {{
                margin: 0;
                background: #080B16;
                border: 1px solid rgba(255, 214, 0, 0.35);
                border-radius: 18px;
                padding: 12px;
                text-align: center;
                font-family: 'Inter', system-ui, sans-serif;
                color: #fff;
              }}
              canvas {{
                width: 276px; height: 490px;
                border-radius: 16px;
                border: 2px solid #FFD600;
                box-shadow: 0 12px 35px rgba(0,0,0,0.8);
              }}
              .dl-btn {{
                margin-top: 10px;
                background: linear-gradient(135deg, #FFD600, #F59E0B);
                color: #090D16;
                border: none;
                padding: 9px 18px;
                border-radius: 10px;
                font-weight: 800;
                font-size: 12px;
                cursor: pointer;
              }}
              #vst {{ font-size: 11px; color: #34D399; margin-top: 7px; }}
            </style>
            </head>
            <body>
              <canvas id="cv" width="540" height="960"></canvas><br>
              <button class="dl-btn" onclick="dl()">⬇️ Export HD Reel (.webm)</button>
              <div id="vst">Auto-playing 9:16 Reel with AI voiceover...</div>

              <script>
                const D = {payload_js}, cv = document.getElementById('cv'), ctx = cv.getContext('2d'), imgs = [];
                let idx = 0, t0 = performance.now(), MS = 3200;

                D.urls.forEach((u, i) => {{
                  const im = new Image();
                  im.crossOrigin = "anonymous";
                  im.onload = () => imgs[i] = im;
                  im.src = u;
                }});

                function wrap(t, mw) {{
                  let w = t.split(' '), out = [], c = '';
                  for (let x of w) {{
                    let n = c ? c + ' ' + x : x;
                    if (ctx.measureText(n).width > mw && c) {{ out.push(c); c = x; }}
                    else c = n;
                  }}
                  if (c) out.push(c);
                  return out;
                }}

                function draw(now) {{
                  if (now - t0 > MS) {{ idx = (idx + 1) % D.slides.length; t0 = now; }}
                  let p = Math.min((now - t0) / MS, 1);
                  const im = imgs[idx];
                  if (im && im.complete && im.naturalWidth > 0) {{
                    let s = 1 + p * 0.13;
                    ctx.drawImage(im, (540 - 540*s)/2, (960 - 960*s)/2, 540*s, 960*s);
                  }} else {{
                    const g = ctx.createLinearGradient(0, 0, 540, 960);
                    g.addColorStop(0, '#0F172A'); g.addColorStop(1, '#311042');
                    ctx.fillStyle = g; ctx.fillRect(0, 0, 540, 960);
                    ctx.strokeStyle = 'rgba(255,214,0,0.25)'; ctx.lineWidth = 3;
                    ctx.beginPath(); ctx.arc(270, 350, 95 + p * 40, 0, Math.PI * 2); ctx.stroke();
                  }}

                  // Cinematic gradient vignette
                  const ov = ctx.createLinearGradient(0, 0, 0, 960);
                  ov.addColorStop(0, 'rgba(6,8,18,0.82)');
                  ov.addColorStop(0.45, 'rgba(6,8,18,0.18)');
                  ov.addColorStop(1, 'rgba(6,8,18,0.92)');
                  ctx.fillStyle = ov; ctx.fillRect(0, 0, 540, 960);

                  // Segmented story progress bar
                  const tot = D.slides.length, gap = 8, bw = (492 - gap * (tot - 1)) / tot;
                  for (let s = 0; s < tot; s++) {{
                    const bx = 24 + s * (bw + gap);
                    ctx.fillStyle = s < idx ? '#FFD600' : 'rgba(255,255,255,0.25)';
                    ctx.fillRect(bx, 24, bw, 5);
                    if (s === idx) {{ ctx.fillStyle = '#FFD600'; ctx.fillRect(bx, 24, bw * p, 5); }}
                  }}

                  // Category pill & studio branding
                  ctx.fillStyle = '#DC2626'; ctx.fillRect(24, 46, 195, 30);
                  ctx.fillStyle = '#FFF'; ctx.font = 'bold 14px Inter, sans-serif';
                  ctx.fillText(D.cat.toUpperCase().slice(0, 19), 34, 66);
                  ctx.fillStyle = '#FFD600'; ctx.font = 'bold 14px Inter, sans-serif';
                  ctx.fillText('NEXUS AI • STUDIO REEL', 24, 96);

                  // Glass caption card
                  ctx.font = 'bold 28px Inter, sans-serif';
                  const lns = wrap(D.slides[idx], 430), bh = lns.length * 38 + 42, by = 640 - bh / 2;
                  ctx.fillStyle = 'rgba(10,13,26,0.88)'; ctx.strokeStyle = '#FFD600'; ctx.lineWidth = 2.5;
                  ctx.fillRect(26, by, 488, bh); ctx.strokeRect(26, by, 488, bh);
                  lns.forEach((l, k) => {{
                    ctx.fillStyle = k === 0 ? '#FFD600' : '#FFF';
                    ctx.fillText(l, (540 - ctx.measureText(l).width) / 2, by + 37 + k * 38);
                  }});

                  // Bottom ticker
                  ctx.fillStyle = '#FFD600'; ctx.fillRect(0, 892, 540, 34);
                  ctx.fillStyle = '#090D16'; ctx.font = 'bold 13px Inter, sans-serif';
                  ctx.fillText(`AUTO VOICE REEL  •  SCENE ${{idx + 1}}/${{tot}}`, 24, 914);

                  requestAnimationFrame(draw);
                }}

                function playBeatAndVoice() {{
                  if (D.bgm && (window.AudioContext || window.webkitAudioContext)) {{
                    try {{
                      const AC = window.AudioContext || window.webkitAudioContext;
                      const ac = new AC();
                      const osc = ac.createOscillator();
                      const gain = ac.createGain();
                      osc.type = 'triangle';
                      osc.frequency.setValueAtTime(95, ac.currentTime);
                      gain.gain.setValueAtTime(0.03, ac.currentTime);
                      osc.connect(gain); gain.connect(ac.destination);
                      osc.start();
                      setTimeout(() => {{ try {{ osc.stop(); ac.close(); }} catch(e) {{}} }}, D.slides.length * MS);
                    }} catch(e) {{}}
                  }}
                  if ('speechSynthesis' in window) {{
                    window.speechSynthesis.cancel();
                    const u = new SpeechSynthesisUtterance(D.slides.join('. '));
                    u.lang = D.lang;
                    u.rate = 1.02;
                    u.onend = () => {{ document.getElementById('vst').innerText = 'Reel finished — speak next topic anytime!'; }};
                    window.speechSynthesis.speak(u);
                  }}
                }}

                function dl() {{
                  document.getElementById('vst').innerText = 'Recording 16s HD video... please wait...';
                  idx = 0; t0 = performance.now();
                  const rec = new MediaRecorder(cv.captureStream(25), {{ mimeType: 'video/webm' }}), ch = [];
                  rec.ondataavailable = e => {{ if (e.data.size) ch.push(e.data); }};
                  rec.onstop = () => {{
                    const a = document.createElement('a');
                    a.href = URL.createObjectURL(new Blob(ch, {{ type: 'video/webm' }}));
                    a.download = 'nexus_studio_reel.webm';
                    a.click();
                    document.getElementById('vst').innerText = 'Downloaded (nexus_studio_reel.webm)!';
                  }};
                  rec.start();
                  setTimeout(() => rec.stop(), D.slides.length * MS);
                }}

                window.addEventListener('load', () => setTimeout(playBeatAndVoice, 250));
                requestAnimationFrame(draw);
              </script>
            </body>
            </html>
            """, height=580)
            st.caption(proj.get("caption", ""))

# --- TAB 2: SCRIPT & HASHTAG PRO EDITOR ---
with tab_editor:
    proj = st.session_state.video_project
    if not proj:
        st.info("Pehle Voice Studio tab mein kisi bhi topic par video banayein—phir aap yahan uski har line aur caption edit karke re-render kar sakte hain!")
    else:
        st.subheader("✏️ Customize Script & Re-Render Video")
        ed_title = st.text_input("Reel Title", value=proj.get("title", ""))
        ed_hook = st.text_input("Opening Hook (Scene 1)", value=proj.get("hook", ""))
        ed_lines = []
        for i, ln in enumerate(proj.get("lines", [])):
            ed_lines.append(st.text_input(f"Scene {i + 2}", value=ln))
        ed_caption = st.text_area("Viral Caption & Hashtags", value=proj.get("caption", ""), height=90)
        if st.button("🎬 Apply Edits & Play Updated Video", use_container_width=True):
            st.session_state.video_project["title"] = ed_title
            st.session_state.video_project["hook"] = ed_hook
            st.session_state.video_project["lines"] = ed_lines
            st.session_state.video_project["caption"] = ed_caption
            st.session_state.speak_mode = "video"
            st.session_state.nonce += 1
            st.success("Script updated! Pehle tab par jakar updated video dekhein.")
