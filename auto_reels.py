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

# --- SAFE SECRET LOADER ---
def get_secret(key_name, default=""):
    try:
        if key_name in st.secrets:
            return str(st.secrets[key_name]).strip()
    except Exception:
        pass
    return os.environ.get(key_name, default).strip()

# --- CUSTOM PROFESSIONAL DARK 3D UI CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #060811;
        color: #F3F4F6;
    }
    .stApp {
        background: radial-gradient(circle at 15% 15%, #111936 0%, #060811 55%, #04050A 100%);
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1200px;
    }
    .studio-header {
        background: linear-gradient(135deg, rgba(18, 24, 48, 0.92), rgba(10, 13, 26, 0.95));
        border: 1px solid rgba(255, 214, 0, 0.28);
        border-radius: 18px;
        padding: 18px 24px;
        margin-bottom: 18px;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.55);
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
    }
    .studio-title {
        font-size: 1.45rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FFD600, #00E5FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        letter-spacing: 0.4px;
    }
    .studio-sub {
        color: #9CA3AF;
        font-size: 0.85rem;
        margin-top: 3px;
    }
    .status-pill {
        background: rgba(16, 185, 129, 0.14);
        border: 1px solid rgba(16, 185, 129, 0.45);
        color: #34D399;
        padding: 6px 14px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.5px;
    }
    .glass-card {
        background: rgba(15, 20, 38, 0.78);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 18px;
        padding: 18px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.4);
        margin-bottom: 14px;
    }
    .chat-bubble-user {
        background: linear-gradient(135deg, #1E293B, #0F172A);
        border: 1px solid rgba(0, 229, 255, 0.3);
        border-radius: 14px 14px 4px 14px;
        padding: 11px 15px;
        margin: 8px 0;
        color: #E2E8F0;
        font-size: 0.92rem;
    }
    .chat-bubble-ai {
        background: linear-gradient(135deg, rgba(35, 27, 12, 0.85), rgba(18, 22, 38, 0.92));
        border: 1px solid rgba(255, 214, 0, 0.35);
        border-radius: 14px 14px 14px 4px;
        padding: 12px 15px;
        margin: 8px 0;
        color: #FEF9C3;
        font-size: 0.93rem;
    }
    .stButton > button {
        background: linear-gradient(135deg, #1E293B, #111827);
        color: #F9FAFB;
        border: 1px solid rgba(255, 214, 0, 0.35);
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        border-color: #FFD600;
        background: linear-gradient(135deg, #293548, #182032);
        color: #FFD600;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INIT ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Namaste! Main aapka automatic 3D AI Voice Assistant hoon. Seedha boliye—koi bhi sawaal poochhein ya kisi bhi topic ka naam lein, main turant video bana dunga!"
        }
    ]
if "last_spoken" not in st.session_state:
    st.session_state.last_spoken = st.session_state.messages[0]["content"]
if "speak_mode" not in st.session_state:
    st.session_state.speak_mode = "orb"  # "orb" or "video"
if "turn_nonce" not in st.session_state:
    st.session_state.turn_nonce = 1
if "video_project" not in st.session_state:
    st.session_state.video_project = None

# --- SIDEBAR SETTINGS ---
with st.sidebar:
    st.markdown("### ⚙️ Studio Configuration")
    saved_gemini = get_secret("GEMINI_API_KEY")
    api_key_input = st.text_input(
        "Gemini API Key",
        value=saved_gemini,
        type="password",
        help="Loaded automatically from Streamlit Secrets if configured."
    )
    GEMINI_API_KEY = api_key_input.strip()
    voice_lang = st.selectbox("AI Voice Language", ["hi-IN", "en-IN"], index=0)
    if st.button("🗑️ Reset Studio", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.session_state.video_project = None
        st.session_state.speak_mode = "orb"
        st.session_state.last_spoken = st.session_state.messages[0]["content"]
        st.session_state.turn_nonce += 1
        st.rerun()

# --- GEMINI API HELPERS ---
def call_gemini_json(prompt_text):
    if not GEMINI_API_KEY:
        return None
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    models = ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"]
    for model in models:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            res = requests.post(url, json=payload, timeout=45)
            res.raise_for_status()
            raw_text = res.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw_text)
        except Exception:
            continue
    return None

def build_video_data(topic_text):
    clean_topic = topic_text.strip() or "Success & Hard Motivation"
    prompt = (
        f"Create a high-retention 16-second viral vertical Reel script in Roman Hinglish (NO Devanagari script) "
        f"on the exact topic: '{clean_topic}'. "
        "STRICT RULE: Keep it engaging, dramatic, and non-political. "
        "Return ONLY valid JSON with keys: "
        "'category' (short 2-3 word uppercase badge like 'VIRAL TOPIC' or 'SHOCKING FACT'), "
        "'topic_title' (clean 3-5 word title), "
        "'hook' (explosive 4-6 word opening hook), "
        "'lines' (list of 4 short punchy lines, max 9 words each), "
        "'visuals' (list of 5 cinematic 3D dark-gold/cyan scene descriptions in English with NO text in image, matching hook + 4 lines), and "
        "'caption' (engaging caption with 5 viral hashtags)."
    )
    ai_data = call_gemini_json(prompt)
    if ai_data and "hook" in ai_data and isinstance(ai_data.get("lines"), list):
        ai_data.setdefault("category", "AI REEL STUDIO")
        ai_data.setdefault("topic_title", clean_topic.title()[:32])
        return ai_data

    short_t = clean_topic.title()[:34]
    return {
        "category": "VOICE TOPIC REEL",
        "topic_title": short_t,
        "hook": f"{short_t}: Asli Sach!",
        "lines": [
            f"Aaj hum baat karenge {clean_topic} ke sabse bade raaz par.",
            "Zyadatar log is baat ko nazarandaaz kar dete hain.",
            "Lekin jo isse samajh leta hai, uski soch aur life badal jaati hai.",
            "Aise hi smart videos ke liye jude rahein!"
        ],
        "visuals": [
            f"Dramatic 3D cinematic concept art representing {clean_topic}, dark gold and cyan rim lighting, no text",
            "Glowing golden neural energy sphere floating in dark futuristic studio, 3D render, no text",
            "Silhouette of a focused creator looking at glowing holographic light beams at night, 3D art",
            "Epic golden sunrise breaking through dark storm clouds over a modern city skyline, 3D render",
            "Futuristic dark gold geometric monument with rising sparks, ultra detailed 3D background"
        ],
        "caption": f"{short_t} — Yeh video end tak zaroor dekhein! 🔥✨ #ViralReels #Trending #Mindset #Facts #India"
    }

def process_user_command(user_text):
    transcript = user_text.strip()
    if not transcript:
        return

    system_instruction = (
        "You are NEXUS AI, a warm, smart, executive-grade 3D Voice Assistant for India. "
        "Analyze the user's message. "
        "If the user asks to make, create, generate, or put a video/reel on any topic (e.g., 'video banao', 'make a video', 'reel dal do', 'video on X'), "
        "set intent='video' and extract the exact 'topic'. Otherwise set intent='chat'. "
        "Reply in natural Roman Hinglish/English (NO Devanagari script) in max 2 crisp sentences so it sounds great when spoken aloud. "
        "Return ONLY valid JSON with keys: 'intent' ('video' or 'chat'), 'topic' (string), 'reply' (string)."
        f"\nUser message: {transcript}"
    )

    res = call_gemini_json(system_instruction)

    if res and "reply" in res:
        intent = res.get("intent", "chat")
        topic = res.get("topic", "").strip()
        reply = res.get("reply", "Done!")
    else:
        lower_t = transcript.lower()
        video_triggers = ["video", "reel", "banao", "bana", "dal", "daal", "create", "make", "topic"]
        if any(w in lower_t for w in video_triggers):
            intent = "video"
            cleaned = transcript
            for noise in ["make a video on", "create a video on", "video banao", "video bana do", "video dal do", "video daal do", "par", "pe", "topic"]:
                cleaned = cleaned.replace(noise, " ")
            topic = " ".join(cleaned.split()).strip() or "Mindset & Success"
            reply = f"Bilkul! '{topic}' par aapka 3D animated video taiyar hai aur play ho raha hai."
        else:
            intent = "chat"
            topic = ""
            reply = "Main sun raha hoon! Kisi bhi topic ka naam bolein aur main us par turant video bana dunga."

    st.session_state.messages.append({"role": "user", "content": transcript})
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.session_state.last_spoken = reply
    st.session_state.turn_nonce += 1

    if intent == "video":
        st.session_state.speak_mode = "video"
        st.session_state.video_project = build_video_data(topic or transcript)
    else:
        st.session_state.speak_mode = "orb"

# --- HEADER ---
st.markdown("""
<div class="studio-header">
    <div>
        <div class="studio-title">NEXUS AI • 3D VOICE & REEL STUDIO</div>
        <div class="studio-sub">Hands-Free Continuous Voice AI + Automatic Topic-to-Video Creator</div>
    </div>
    <div class="status-pill">● AUTO-VOICE ACTIVE • HANDS-FREE</div>
</div>
""", unsafe_allow_html=True)

col_left, col_right = st.columns([1.05, 1.15], gap="large")

# --- LEFT COLUMN: HANDS-FREE 3D VOICE CORE ---
with col_left:
    spoken_json = json.dumps(st.session_state.last_spoken if st.session_state.speak_mode == "orb" else "")
    speak_mode_json = json.dumps(st.session_state.speak_mode)
    lang_json = json.dumps(voice_lang)
    nonce_val = st.session_state.turn_nonce

    avatar_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <style>
      body {{
        margin: 0;
        background: radial-gradient(circle at center, #131B3A 0%, #090D1E 75%);
        font-family: 'Inter', system-ui, sans-serif;
        color: #fff;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 290px;
        border-radius: 18px;
        border: 1px solid rgba(255, 214, 0, 0.32);
        overflow: hidden;
        position: relative;
      }}
      .orb-stage {{
        position: relative;
        width: 154px;
        height: 154px;
        display: flex;
        align-items: center;
        justify-content: center;
      }}
      .ring {{
        position: absolute;
        border-radius: 50%;
        border: 2px solid rgba(0, 229, 255, 0.45);
        animation: spin 8s linear infinite;
      }}
      .r1 {{ width: 150px; height: 150px; border-top-color: #FFD600; border-bottom-color: transparent; }}
      .r2 {{ width: 124px; height: 124px; border-left-color: #00E5FF; border-right-color: transparent; animation-direction: reverse; animation-duration: 5s; }}
      .core {{
        width: 90px;
        height: 90px;
        border-radius: 50%;
        background: radial-gradient(circle at 30% 30%, #00E5FF, #1D4ED8 55%, #0F172A 90%);
        box-shadow: 0 0 32px rgba(0, 229, 255, 0.65), inset 0 0 18px rgba(255, 214, 0, 0.55);
        display: flex;
        align-items: center;
        justify-content: center;
        transition: all 0.25s ease;
      }}
      .listening .core {{
        background: radial-gradient(circle at 30% 30%, #34D399, #059669 55%, #064E3B 95%);
        box-shadow: 0 0 38px rgba(52, 211, 153, 0.78);
        animation: pulseListen 1.2s ease-in-out infinite alternate;
      }}
      .speaking .core {{
        animation: pulseSpeak 0.42s ease-in-out infinite alternate;
        background: radial-gradient(circle at 30% 30%, #FFD600, #F59E0B 50%, #7C2D12 95%);
        box-shadow: 0 0 48px rgba(255, 214, 0, 0.92), 0 0 80px rgba(0, 229, 255, 0.45);
      }}
      .bars {{
        display: flex;
        gap: 4px;
        align-items: center;
        height: 28px;
      }}
      .bar {{
        width: 4px;
        height: 8px;
        background: #FFFFFF;
        border-radius: 4px;
        transition: height 0.15s ease;
      }}
      .speaking .bar, .listening .bar {{
        animation: wave 0.45s ease-in-out infinite alternate;
      }}
      .bar:nth-child(2) {{ animation-delay: 0.1s; }}
      .bar:nth-child(3) {{ animation-delay: 0.2s; }}
      .bar:nth-child(4) {{ animation-delay: 0.12s; }}
      .bar:nth-child(5) {{ animation-delay: 0.05s; }}
      @keyframes spin {{ 100% {{ transform: rotate(360deg); }} }}
      @keyframes pulseSpeak {{
        0% {{ transform: scale(0.96); }}
        100% {{ transform: scale(1.11); }}
      }}
      @keyframes pulseListen {{
        0% {{ transform: scale(0.98); }}
        100% {{ transform: scale(1.05); }}
      }}
      @keyframes wave {{
        0% {{ height: 7px; }}
        100% {{ height: 26px; }}
      }}
      .ai-label {{
        margin-top: 14px;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 1.2px;
        color: #FFD600;
      }}
      .ai-state {{
        font-size: 12px;
        color: #E2E8F0;
        margin-top: 6px;
        background: rgba(255, 255, 255, 0.06);
        padding: 5px 14px;
        border-radius: 999px;
        border: 1px solid rgba(255, 255, 255, 0.1);
      }}
      .live-caption {{
        font-size: 11px;
        color: #34D399;
        margin-top: 8px;
        min-height: 16px;
        max-width: 90%;
        text-align: center;
      }}
    </style>
    </head>
    <body>
      <div class="orb-stage" id="stage">
        <div class="ring r1"></div>
        <div class="ring r2"></div>
        <div class="core">
          <div class="bars">
            <div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div><div class="bar"></div>
          </div>
        </div>
      </div>
      <div class="ai-label">NEXUS 3D VOICE CORE</div>
      <div class="ai-state" id="stateText">Initializing hands-free voice...</div>
      <div class="live-caption" id="liveCap"></div>

      <script>
        const textToSpeak = {spoken_json};
        const speakMode = {speak_mode_json};
        const voiceLang = {lang_json};
        const nonce = {nonce_val};
        const stage = document.getElementById('stage');
        const stateText = document.getElementById('stateText');
        const liveCap = document.getElementById('liveCap');

        let recognition = null;
        let isSpeakingNow = false;
        let commandDispatched = false;

        function sendCommandToStreamlit(spokenText) {{
          if (!spokenText || commandDispatched) return;
          commandDispatched = true;
          liveCap.innerText = 'Heard: "' + spokenText + '"';
          stateText.innerText = 'Processing your voice...';
          try {{
            const parentDoc = window.parent.document;
            const chatBox = parentDoc.querySelector('textarea[data-testid="stChatInputTextArea"]');
            if (chatBox) {{
              const nativeSetter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
              nativeSetter.call(chatBox, spokenText);
              chatBox.dispatchEvent(new Event('input', {{ bubbles: true }}));
              setTimeout(() => {{
                const submitBtn = parentDoc.querySelector('button[data-testid="stChatInputSubmitButton"]');
                if (submitBtn) {{
                  submitBtn.click();
                }} else {{
                  chatBox.dispatchEvent(new KeyboardEvent('keydown', {{
                    key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true
                  }}));
                }}
              }}, 120);
            }}
          }} catch (e) {{
            console.log('Bridge error:', e);
          }}
        }}

        function startAutoListening() {{
          if (isSpeakingNow || commandDispatched) return;
          const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
          if (!SpeechRec) {{
            stateText.innerText = 'Auto-Voice Ready (Type below if mic blocked)';
            return;
          }}
          try {{
            if (recognition) {{
              try {{ recognition.abort(); }} catch (e) {{}}
            }}
            recognition = new SpeechRec();
            recognition.lang = voiceLang;
            recognition.continuous = false;
            recognition.interimResults = true;

            recognition.onstart = () => {{
              stage.classList.remove('speaking');
              stage.classList.add('listening');
              stateText.innerText = '🎙️ Listening automatically... Speak now';
            }};

            recognition.onresult = (event) => {{
              let interim = '';
              let finalStr = '';
              for (let i = event.resultIndex; i < event.results.length; ++i) {{
                if (event.results[i].isFinal) {{
                  finalStr += event.results[i][0].transcript;
                }} else {{
                  interim += event.results[i][0].transcript;
                }}
              }}
              if (interim) {{
                liveCap.innerText = interim + '...';
              }}
              if (finalStr.trim()) {{
                try {{ recognition.stop(); }} catch (e) {{}}
                sendCommandToStreamlit(finalStr.trim());
              }}
            }};

            recognition.onerror = (ev) => {{
              if (ev.error === 'not-allowed') {{
                stage.classList.remove('listening');
                stateText.innerText = 'Tap screen once to enable auto-mic';
              }}
            }};

            recognition.onend = () => {{
              stage.classList.remove('listening');
              if (!isSpeakingNow && !commandDispatched) {{
                setTimeout(startAutoListening, 450);
              }}
            }};

            recognition.start();
          }} catch (err) {{
            setTimeout(startAutoListening, 1000);
          }}
        }}

        function speakReplyAuto() {{
          if (speakMode === 'video') {{
            stateText.innerText = '🎬 Video playing with voiceover...';
            setTimeout(startAutoListening, 15500);
            return;
          }}
          if (!textToSpeak || !('speechSynthesis' in window)) {{
            startAutoListening();
            return;
          }}
          window.speechSynthesis.cancel();
          const utter = new SpeechSynthesisUtterance(textToSpeak);
          utter.lang = voiceLang;
          utter.rate = 1.03;
          utter.onstart = () => {{
            isSpeakingNow = true;
            stage.classList.remove('listening');
            stage.classList.add('speaking');
            stateText.innerText = '🔊 NEXUS AI Speaking...';
          }};
          utter.onend = () => {{
            isSpeakingNow = false;
            stage.classList.remove('speaking');
            setTimeout(startAutoListening, 350);
          }};
          utter.onerror = () => {{
            isSpeakingNow = false;
            stage.classList.remove('speaking');
            startAutoListening();
          }};
          window.speechSynthesis.speak(utter);
        }}

        window.addEventListener('load', () => {{
          setTimeout(speakReplyAuto, 250);
        }});

        // Unlock audio/mic on first screen tap if mobile browser pauses autoplay
        window.parent.document.addEventListener('click', () => {{
          if (!isSpeakingNow && !commandDispatched) {{
            startAutoListening();
          }}
        }}, {{ once: true }});
      </script>
    </body>
    </html>
    """
    components.html(avatar_html, height=298)

    # Quick Topic Chips (Optional 1-tap shortcuts)
    st.markdown("**⚡ Instant Topic Shortcuts:**")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🎬 Hard Motivation", use_container_width=True):
            with st.spinner("Creating Motivation Reel..."):
                process_user_command("Make a video on Hard Motivation & Discipline")
            st.rerun()
        if st.button("🧠 Psychology Facts", use_container_width=True):
            with st.spinner("Creating Psychology Reel..."):
                process_user_command("Create a video on Dark Psychology & Focus")
            st.rerun()
    with c2:
        if st.button("🚀 Space & Science", use_container_width=True):
            with st.spinner("Creating Space Facts Reel..."):
                process_user_command("Make a video on Mind-Blowing Space Facts")
            st.rerun()
        if st.button("💎 Life Reality", use_container_width=True):
            with st.spinner("Creating Life Reality Reel..."):
                process_user_command("Make a video on Life Reality & Self Respect")
            st.rerun()

    # Chat Transcript
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    for msg in st.session_state.messages[-4:]:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-bubble-user">🗣️ <b>You:</b> {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bubble-ai">🤖 <b>NEXUS AI:</b> {msg["content"]}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    typed_prompt = st.chat_input("Speak automatically or type any topic/message here...")
    if typed_prompt:
        with st.spinner("Processing..."):
            process_user_command(typed_prompt)
        st.rerun()

# --- RIGHT COLUMN: AUTO-PLAYING 9:16 TOPIC-TO-VIDEO STUDIO ---
with col_right:
    proj = st.session_state.video_project
    if not proj:
        st.markdown("""
        <div class="glass-card" style="text-align:center; padding: 54px 24px; border: 1px dashed rgba(255, 214, 0, 0.38);">
            <div style="font-size: 2.6rem; margin-bottom: 10px;">🎬</div>
            <div style="font-size: 1.15rem; font-weight: 700; color: #FFD600;">Automatic Voice-to-Video Studio</div>
            <div style="color: #9CA3AF; font-size: 0.9rem; margin-top: 8px; line-height: 1.55;">
                Bina koi button dabaye seedha kisi bhi topic ka naam bolein — jaise:<br>
                <b>"Success mindset par video banao"</b> ya <b>"Ocean mysteries par video bana do"</b>.<br>
                Video ban kar apne aap full voiceover ke saath play hoga!
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"### 🎥 Auto-Playing Reel: `{proj.get('topic_title', 'AI Video')}`")
        slides = [proj["hook"]] + proj["lines"]
        visuals = proj.get("visuals", [])
        img_urls = []
        for idx in range(len(slides)):
            vp = visuals[idx] if idx < len(visuals) else f"Cinematic 3D dark gold background for {proj.get('topic_title')}"
            encoded = urllib.parse.quote(f"{vp}, 3d render, dark moody gold lighting, no text")
            seed = random.randint(100, 99999)
            img_urls.append(f"https://image.pollinations.ai/prompt/{encoded}?width=540&height=960&nologo=true&seed={seed}")

        video_payload = json.dumps({
            "category": proj.get("category", "AI STUDIO"),
            "slides": slides,
            "imgUrls": img_urls,
            "lang": voice_lang,
            "nonce": st.session_state.turn_nonce
        })

        player_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <style>
          body {{
            margin: 0;
            background: #080B16;
            font-family: 'Inter', system-ui, sans-serif;
            color: #fff;
            display: flex;
            flex-direction: column;
            align-items: center;
            padding: 12px;
            border-radius: 18px;
            border: 1px solid rgba(255, 214, 0, 0.35);
          }}
          canvas {{
            width: 280px;
            height: 498px;
            border-radius: 16px;
            border: 2px solid #FFD600;
            box-shadow: 0 12px 35px rgba(0,0,0,0.75);
            background: #0B0F1E;
          }}
          .btn-row {{
            display: flex;
            gap: 10px;
            margin-top: 12px;
            justify-content: center;
          }}
          button {{
            background: linear-gradient(135deg, #FFD600, #F59E0B);
            color: #090D16;
            border: none;
            padding: 8px 18px;
            border-radius: 10px;
            font-weight: 800;
            font-size: 12px;
            cursor: pointer;
          }}
          #status {{
            font-size: 11px;
            color: #34D399;
            margin-top: 8px;
          }}
        </style>
        </head>
        <body>
          <canvas id="reelCanvas" width="540" height="960"></canvas>
          <div class="btn-row">
            <button onclick="downloadReel()">⬇️ Export Video (.webm)</button>
          </div>
          <div id="status">Auto-playing 9:16 Reel with voiceover...</div>

          <script>
            const DATA = {video_payload};
            const canvas = document.getElementById('reelCanvas');
            const ctx = canvas.getContext('2d');
            const statusEl = document.getElementById('status');

            const loadedImgs = [];
            let currentSlide = 0;
            let slideStart = performance.now();
            const SLIDE_MS = 3200;

            DATA.imgUrls.forEach((u, i) => {{
              const im = new Image();
              im.crossOrigin = "anonymous";
              im.onload = () => {{ loadedImgs[i] = im; }};
              im.src = u;
            }});

            function wrapText(text, maxWidth) {{
              const words = text.split(' ');
              const lines = [];
              let cur = '';
              for (let w of words) {{
                const test = cur ? cur + ' ' + w : w;
                if (ctx.measureText(test).width > maxWidth && cur) {{
                  lines.push(cur);
                  cur = w;
                }} else {{
                  cur = test;
                }}
              }}
              if (cur) lines.push(cur);
              return lines;
            }}

            function drawFallbackBg(idx, progress) {{
              const hues = [220, 265, 340, 190, 35];
              const h = hues[idx % hues.length];
              const grad = ctx.createLinearGradient(0, 0, 540, 960);
              grad.addColorStop(0, `hsl(${{h}}, 65%, 12%)`);
              grad.addColorStop(1, `hsl(${{(h + 40) % 360}}, 75%, 22%)`);
              ctx.fillStyle = grad;
              ctx.fillRect(0, 0, 540, 960);

              ctx.strokeStyle = 'rgba(255, 214, 0, 0.22)';
              ctx.lineWidth = 3;
              const rad = 110 + progress * 45;
              ctx.beginPath();
              ctx.arc(270, 360, rad, 0, Math.PI * 2);
              ctx.stroke();
            }}

            function renderFrame(now) {{
              if (now - slideStart > SLIDE_MS) {{
                currentSlide = (currentSlide + 1) % DATA.slides.length;
                slideStart = now;
              }}
              const progress = Math.min((now - slideStart) / SLIDE_MS, 1);
              ctx.clearRect(0, 0, 540, 960);

              const img = loadedImgs[currentSlide];
              if (img && img.complete && img.naturalWidth > 0) {{
                const scale = 1.0 + progress * 0.12;
                const w = 540 * scale;
                const h = 960 * scale;
                ctx.drawImage(img, (540 - w) / 2, (960 - h) / 2, w, h);
              }} else {{
                drawFallbackBg(currentSlide, progress);
              }}

              const ov = ctx.createLinearGradient(0, 0, 0, 960);
              ov.addColorStop(0, 'rgba(6, 8, 18, 0.78)');
              ov.addColorStop(0.45, 'rgba(6, 8, 18, 0.18)');
              ov.addColorStop(1, 'rgba(6, 8, 18, 0.92)');
              ctx.fillStyle = ov;
              ctx.fillRect(0, 0, 540, 960);

              const total = DATA.slides.length;
              const gap = 8;
              const barW = (492 - gap * (total - 1)) / total;
              for (let s = 0; s < total; s++) {{
                const bx = 24 + s * (barW + gap);
                ctx.fillStyle = s < currentSlide ? '#FFD600' : 'rgba(255,255,255,0.25)';
                ctx.fillRect(bx, 28, barW, 5);
                if (s === currentSlide) {{
                  ctx.fillStyle = '#FFD600';
                  ctx.fillRect(bx, 28, barW * progress, 5);
                }}
              }}

              ctx.fillStyle = '#DC2626';
              ctx.beginPath();
              ctx.roundRect(24, 52, 195, 32, 10);
              ctx.fill();
              ctx.fillStyle = '#FFFFFF';
              ctx.font = 'bold 14px Inter, sans-serif';
              ctx.fillText(DATA.category.toUpperCase().slice(0, 20), 38, 73);

              ctx.fillStyle = '#FFD600';
              ctx.font = 'bold 15px Inter, sans-serif';
              ctx.fillText('NEXUS AI • STUDIO REEL', 24, 106);

              ctx.font = 'bold 28px Inter, sans-serif';
              const lines = wrapText(DATA.slides[currentSlide], 430);
              const lineH = 38;
              const boxH = lines.length * lineH + 44;
              const boxY = 640 - boxH / 2;

              ctx.fillStyle = 'rgba(10, 13, 26, 0.86)';
              ctx.strokeStyle = '#FFD600';
              ctx.lineWidth = 2.5;
              ctx.beginPath();
              ctx.roundRect(26, boxY, 488, boxH, 18);
              ctx.fill();
              ctx.stroke();

              lines.forEach((ln, idx) => {{
                ctx.fillStyle = idx === 0 ? '#FFD600' : '#FFFFFF';
                const lw = ctx.measureText(ln).width;
                ctx.fillText(ln, (540 - lw) / 2, boxY + 38 + idx * lineH);
              }});

              ctx.fillStyle = '#FFD600';
              ctx.fillRect(0, 885, 540, 36);
              ctx.fillStyle = '#090D16';
              ctx.font = 'bold 13px Inter, sans-serif';
              ctx.fillText(`AUTO VOICE REEL  •  SCENE ${{currentSlide + 1}}/${{total}}`, 24, 908);

              requestAnimationFrame(renderFrame);
            }}

            function autoSpeakVideo() {{
              if (!('speechSynthesis' in window)) return;
              window.speechSynthesis.cancel();
              const fullText = DATA.slides.join('. ');
              const u = new SpeechSynthesisUtterance(fullText);
              u.lang = DATA.lang;
              u.rate = 1.02;
              u.onend = () => {{
                statusEl.innerText = 'Reel finished — speak next topic anytime!';
              }};
              window.speechSynthesis.speak(u);
            }}

            function downloadReel() {{
              statusEl.innerText = 'Exporting 16s video file... please wait...';
              currentSlide = 0;
              slideStart = performance.now();
              const stream = canvas.captureStream(25);
              const rec = new MediaRecorder(stream, {{ mimeType: 'video/webm' }});
              const chunks = [];
              rec.ondataavailable = e => {{ if (e.data.size > 0) chunks.push(e.data); }};
              rec.onstop = () => {{
                const blob = new Blob(chunks, {{ type: 'video/webm' }});
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'nexus_ai_reel.webm';
                a.click();
                statusEl.innerText = 'Video downloaded (nexus_ai_reel.webm)!';
              }};
              rec.start();
              setTimeout(() => rec.stop(), DATA.slides.length * SLIDE_MS);
            }}

            window.addEventListener('load', () => {{
              currentSlide = 0;
              slideStart = performance.now();
              setTimeout(autoSpeakVideo, 300);
            }});

            requestAnimationFrame(renderFrame);
          </script>
        </body>
        </html>
        """
        components.html(player_html, height=580)
        st.caption(proj.get("caption", ""))
