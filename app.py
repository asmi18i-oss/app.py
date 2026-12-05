import os
import json
import base64
import asyncio
import pandas as pd
import edge_tts
import streamlit as st
import streamlit.components.v1 as components
from google import genai

st.set_page_config(page_title="3D AI Team Update Meeting", page_icon="🤖", layout="wide")

# Session States
if "messages" not in st.session_state:
    st.session_state.messages = []
if "hands_free" not in st.session_state:
    st.session_state.hands_free = False
if "audio_playlist" not in st.session_state:
    st.session_state.audio_playlist = []
if "business_context" not in st.session_state:
    st.session_state.business_context = ""

AGENTS = {
    "Lead Agent": {
        "voice": "en-IN-PrabhatNeural",
        "role": "Client Inquiries & Proposals",
        "hex": "#00D4FF"
    },
    "Accounts Agent": {
        "voice": "en-IN-NeerjaNeural",
        "role": "Sales, Profit & Orders Audit",
        "hex": "#FF8C00"
    },
    "Content Agent": {
        "voice": "hi-IN-MadhurNeural",
        "role": "Facebook Auto-Reels & Hooks",
        "hex": "#A855F7"
    },
    "Editor Agent": {
        "voice": "hi-IN-SwaraNeural",
        "role": "Copyright Safety & Video Polish",
        "hex": "#10B981"
    }
}

# Dark High-Contrast Orange & Black Theme
st.markdown("""
<style>
    .stApp {
        background-color: #080A0F;
        color: #F3F4F6;
    }
    .top-pill {
        background: #121620;
        border: 1px solid #2A3241;
        border-radius: 30px;
        padding: 10px 22px;
        display: inline-flex;
        align-items: center;
        gap: 10px;
        font-weight: 600;
        font-size: 15px;
        margin-bottom: 12px;
    }
    .boss-banner {
        background: linear-gradient(135deg, #11151E, #1B2130);
        border: 1px solid #FF8C0055;
        border-radius: 16px;
        padding: 14px 20px;
        text-align: center;
        margin-bottom: 14px;
    }
</style>
""", unsafe_allow_html=True)


def load_fb_reports():
    if os.path.exists("team_report.json"):
        with open("team_report.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return [{"info": "Abhi tak koi Facebook Reel auto-post log nahi hui hai."}]


async def synthesize_playlist(turns):
    playlist = []
    for idx, turn in enumerate(turns):
        speaker = turn.get("speaker", "Content Agent")
        if speaker not in AGENTS:
            speaker = "Content Agent"
        voice = AGENTS[speaker]["voice"]
        out_file = f"reply_turn_{idx}.mp3"

        communicate = edge_tts.Communicate(turn["spoken_reply"], voice, rate="+4%")
        await communicate.save(out_file)

        with open(out_file, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("utf-8")

        playlist.append({
            "speaker": speaker,
            "audio": f"data:audio/mp3;base64,{b64}"
        })
    return playlist


def ask_ai_team(user_query, api_key):
    client = genai.Client(api_key=api_key)
    fb_reports = load_fb_reports()

    system_prompt = f"""
    Tum 4 AI Robot Agents ki team ho jo Boss ke saath live 3D voice meeting mein baat kar rahe ho:
    1. Lead Agent: Client inquiries, freelance proposals aur leads follow-up handle karta hai.
    2. Accounts Agent: Sales CSV data, orders aur profit-loss hisab batata hai.
    3. Content Agent: Facebook Auto-Reels bot ki report aur trending video ideas batata hai.
    4. Editor Agent: Copyright safety check, captions aur video quality report deta hai.

    Latest Facebook Auto-Reels Reports: {json.dumps(fb_reports[:5], ensure_ascii=False)}
    Uploaded Business/Sales/Client Data: {st.session_state.business_context[:3000]}

    Rules:
    - Agar Boss kisi ek specific agent ya topic (jaise sirf sales ya sirf client proposal) ke baare mein pooche, toh "turns" list mein sirf 1 best agent ka object rakho.
    - Agar Boss "full report", "morning update", "sab batao" ya "team update" maange, toh "turns" list mein chaaron agents (Lead Agent, Accounts Agent, Content Agent, Editor Agent) ke 4 alag-alag short updates rakho taaki woh ek ke baad ek bole.
    - Har spoken_reply natural Hinglish mein 1-2 crisp sentences ka rakho (bina emoji ya markdown symbols ke).
    - Output strictly valid JSON format mein do:
      {{
        "turns": [
          {{
            "speaker": "Lead Agent",
            "spoken_reply": "Jo robot voice mein bolega",
            "summary_text": "Screen par dikhane ke liye clean update"
          }}
        ]
      }}
    """
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"{system_prompt}\n\nBoss said: {user_query}",
        config={"response_mime_type": "application/json"}
    )
    return json.loads(res.text)


# Sidebar Controls
with st.sidebar:
    st.header("⚙️ 3D Robot Squad Control")
    api_key = st.text_input("Gemini API Key", value=os.environ.get("GEMINI_API_KEY", ""), type="password")

    st.subheader("📂 Business & Sales Data")
    uploaded_csv = st.file_uploader("Sales / Orders CSV Upload Karein", type=["csv"])
    if uploaded_csv is not None:
        df = pd.read_csv(uploaded_csv)
        st.session_state.business_context = f"CSV Data ({len(df)} rows):\n{df.head(25).to_string()}"
        st.success("Sales sheet Accounts Agent ko mil gayi hai!")

    client_note = st.text_area("Client Inquiry / Notes Paste Karein", height=95)
    if client_note:
        st.session_state.business_context += f"\nClient Inquiry:\n{client_note}"

    if st.button("📊 Full Team Briefing (All 4 Robots)", use_container_width=True):
        st.session_state.trigger_briefing = True

# Header & Hands-Free Toggle
c1, c2 = st.columns([3, 1])
with c1:
    st.markdown('<div class="top-pill">🤖 3D AI Team Meeting &nbsp;|&nbsp; <span style="color:#FF8C00;">● Sequential Voice Engine</span></div>', unsafe_allow_html=True)
with c2:
    btn_label = "🎙️ Hands-Free ON" if not st.session_state.hands_free else "🛑 Stop Hands-Free"
    if st.button(btn_label, use_container_width=True):
        st.session_state.hands_free = not st.session_state.hands_free
        st.rerun()

mic_msg = "Hands-Free Active: Sabhi robots ke bolne ke baad mic khud aapki awaaz sunega..." if st.session_state.hands_free else "Hands-Free OFF: Upar button dabayein ya neeche command likhein"
st.markdown(f'<div class="boss-banner"><b>👤 You (Host)</b> &nbsp;—&nbsp; <span style="color:#00D4FF;">{mic_msg}</span></div>', unsafe_allow_html=True)

# Handle Input / Briefing Trigger
user_input = st.chat_input("Command dein (e.g. 'Team full report do' ya 'Accounts Agent sales batao')...")

if st.session_state.get("trigger_briefing"):
    st.session_state.trigger_briefing = False
    user_input = "Morning team, chaaron agents ek-ek karke apne kaam ki full update report do."

if user_input:
    if not api_key:
        st.error("Sidebar mein apni Gemini API Key dalein.")
    else:
        st.session_state.messages.append({"role": "You", "text": user_input})
        with st.spinner("3D Robots preparing report..."):
            reply_data = ask_ai_team(user_input, api_key)
            turns = reply_data.get("turns", [])
            for t in turns:
                st.session_state.messages.append({
                    "role": t.get("speaker", "Content Agent"),
                    "text": t.get("summary_text", t.get("spoken_reply", ""))
                })
            st.session_state.audio_playlist = asyncio.run(synthesize_playlist(turns))
        st.rerun()

# Prepare Playlist for 3D Stage
playlist_json = json.dumps(st.session_state.audio_playlist)
st.session_state.audio_playlist = []
hands_free_js = "true" if st.session_state.hands_free else "false"

# Interactive 3D Three.js Stage + Sequential Audio Queue Engine
components.html(f"""
<!DOCTYPE html>
<html>
<head>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<style>
  body {{
    margin: 0;
    background: transparent;
    font-family: 'Segoe UI', sans-serif;
    color: white;
    overflow-x: hidden;
  }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
    padding: 4px;
  }}
  .card {{
    background: radial-gradient(circle at top, #1A2234 0%, #0D111A 100%);
    border: 2px solid #242D3F;
    border-radius: 18px;
    padding: 12px;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
  }}
  .card.speaking {{
    border-color: #FF8C00;
    box-shadow: 0 0 28px rgba(255, 140, 0, 0.55);
    transform: translateY(-2px);
  }}
  .canvas-box {{
    width: 100%;
    height: 155px;
    display: flex;
    justify-content: center;
    align-items: center;
  }}
  .name {{
    font-size: 17px;
    font-weight: 700;
    margin-top: 4px;
  }}
  .role {{
    font-size: 12px;
    color: #9CA3AF;
    margin-top: 2px;
  }}
  .status {{
    font-size: 12px;
    font-weight: 700;
    margin-top: 6px;
    letter-spacing: 0.5px;
  }}
</style>
</head>
<body>
<div class="grid">
  <div class="card" id="card-Lead Agent">
    <div class="canvas-box" id="3d-Lead Agent"></div>
    <div class="name">Lead Agent</div>
    <div class="role">Client Inquiries & Proposals</div>
    <div class="status" id="st-Lead Agent" style="color:#00D4FF;">● STANDBY</div>
  </div>
  <div class="card" id="card-Accounts Agent">
    <div class="canvas-box" id="3d-Accounts Agent"></div>
    <div class="name">Accounts Agent</div>
    <div class="role">Sales, Profit & Orders Audit</div>
    <div class="status" id="st-Accounts Agent" style="color:#FF8C00;">● STANDBY</div>
  </div>
  <div class="card" id="card-Content Agent">
    <div class="canvas-box" id="3d-Content Agent"></div>
    <div class="name">Content Agent</div>
    <div class="role">Facebook Auto-Reels & Hooks</div>
    <div class="status" id="st-Content Agent" style="color:#A855F7;">● STANDBY</div>
  </div>
  <div class="card" id="card-Editor Agent">
    <div class="canvas-box" id="3d-Editor Agent"></div>
    <div class="name">Editor Agent</div>
    <div class="role">Copyright Safety & Video Polish</div>
    <div class="status" id="st-Editor Agent" style="color:#10B981;">● STANDBY</div>
  </div>
</div>

<script>
const agentsConfig = [
  {{ name: "Lead Agent", color: 0x00D4FF, hex: "#00D4FF" }},
  {{ name: "Accounts Agent", color: 0xFF8C00, hex: "#FF8C00" }},
  {{ name: "Content Agent", color: 0xA855F7, hex: "#A855F7" }},
  {{ name: "Editor Agent", color: 0x10B981, hex: "#10B981" }}
];

const scenes = {{}};
let activeSpeaker = "None";

// Build 3D Futuristic Robot for each Agent
agentsConfig.forEach(cfg => {{
  const container = document.getElementById("3d-" + cfg.name);
  const w = container.clientWidth || 260;
  const h = 155;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, w / h, 0.1, 100);
  camera.position.set(0, 0.2, 4.3);

  const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
  renderer.setSize(w, h);
  container.appendChild(renderer.domElement);

  const ambient = new THREE.AmbientLight(0xffffff, 0.7);
  scene.add(ambient);
  const pointLight = new THREE.PointLight(cfg.color, 2.2, 12);
  pointLight.position.set(2, 3, 4);
  scene.add(pointLight);

  const robotGroup = new THREE.Group();

  // Metallic Robot Head
  const headGeo = new THREE.BoxGeometry(1.35, 1.05, 1.15);
  const headMat = new THREE.MeshStandardMaterial({{ color: 0x1E2638, metalness: 0.75, roughness: 0.25 }});
  const head = new THREE.Mesh(headGeo, headMat);
  robotGroup.add(head);

  // Dark Glass Visor
  const visorGeo = new THREE.BoxGeometry(1.12, 0.45, 0.1);
  const visorMat = new THREE.MeshStandardMaterial({{ color: 0x05070B, metalness: 0.9, roughness: 0.1 }});
  const visor = new THREE.Mesh(visorGeo, visorMat);
  visor.position.set(0, 0.08, 0.56);
  robotGroup.add(visor);

  // Glowing Neon Eyes
  const eyeGeo = new THREE.SphereGeometry(0.11, 16, 16);
  const eyeMat = new THREE.MeshBasicMaterial({{ color: cfg.color }});
  const leftEye = new THREE.Mesh(eyeGeo, eyeMat);
  leftEye.position.set(-0.28, 0.08, 0.61);
  const rightEye = new THREE.Mesh(eyeGeo, eyeMat);
  rightEye.position.set(0.28, 0.08, 0.61);
  robotGroup.add(leftEye, rightEye);

  // Voice Equalizer Bar (Mouth)
  const mouthGeo = new THREE.BoxGeometry(0.55, 0.08, 0.08);
  const mouthMat = new THREE.MeshBasicMaterial({{ color: cfg.color }});
  const mouth = new THREE.Mesh(mouthGeo, mouthMat);
  mouth.position.set(0, -0.28, 0.58);
  robotGroup.add(mouth);

  // Antenna
  const antStem = new THREE.Mesh(
    new THREE.CylinderGeometry(0.04, 0.04, 0.38, 12),
    headMat
  );
  antStem.position.set(0, 0.7, 0);
  const antTip = new THREE.Mesh(
    new THREE.SphereGeometry(0.1, 16, 16),
    eyeMat
  );
  antTip.position.set(0, 0.92, 0);
  robotGroup.add(antStem, antTip);

  // Holographic 3D Orbit Ring
  const ringGeo = new THREE.TorusGeometry(1.35, 0.03, 12, 64);
  const ringMat = new THREE.MeshBasicMaterial({{ color: cfg.color, transparent: true, opacity: 0.65 }});
  const ring = new THREE.Mesh(ringGeo, ringMat);
  ring.rotation.x = Math.PI / 2.4;
  scene.add(ring);

  scene.add(robotGroup);
  scenes[cfg.name] = {{ scene, camera, renderer, robotGroup, mouth, ring, hex: cfg.hex }};
}});

// 60FPS Animation Loop
let clock = 0;
function animate() {{
  requestAnimationFrame(animate);
  clock += 0.04;

  Object.keys(scenes).forEach((name, i) => {{
    const s = scenes[name];
    const isSpeaking = (activeSpeaker === name);

    // Gentle hover
    s.robotGroup.position.y = Math.sin(clock + i) * 0.08;

    if (isSpeaking) {{
      s.robotGroup.rotation.y = Math.sin(clock * 2.5) * 0.22;
      s.robotGroup.rotation.x = Math.sin(clock * 4) * 0.08;
      s.mouth.scale.y = 0.8 + Math.abs(Math.sin(clock * 9)) * 2.4;
      s.ring.rotation.z += 0.08;
      s.ring.scale.setScalar(1.08);
    }} else {{
      s.robotGroup.rotation.y = Math.sin(clock * 0.6 + i) * 0.08;
      s.robotGroup.rotation.x = 0;
      s.mouth.scale.y = 0.6;
      s.ring.rotation.z += 0.012;
      s.ring.scale.setScalar(1.0);
    }}

    s.renderer.render(s.scene, s.camera);
  }});
}}
animate();

function setSpeakingUI(speakerName) {{
  activeSpeaker = speakerName;
  agentsConfig.forEach(cfg => {{
    const card = document.getElementById("card-" + cfg.name);
    const st = document.getElementById("st-" + cfg.name);
    if (cfg.name === speakerName) {{
      card.classList.add("speaking");
      st.innerText = "🔊 SPEAKING LIVE...";
      st.style.color = "#FF8C00";
    }} else {{
      card.classList.remove("speaking");
      st.innerText = "● STANDBY";
      st.style.color = cfg.hex;
    }}
  }});
}}

// Sequential Audio Queue Player (One-by-One, Never Overlapping)
const playlist = {playlist_json};
const handsFree = {hands_free_js};

function sendSpeechToParent(transcript) {{
  const parentDoc = window.parent.document;
  const chatInput = parentDoc.querySelector('textarea[data-testid="stChatInputTextArea"]');
  if (chatInput) {{
    const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, "value").set;
    setter.call(chatInput, transcript);
    chatInput.dispatchEvent(new Event("input", {{ bubbles: true }}));
    setTimeout(() => {{
      const btn = parentDoc.querySelector('button[data-testid="stChatInputSubmitButton"]');
      if (btn) btn.click();
    }}, 200);
  }}
}}

function startHandsFreeMic() {{
  if (!handsFree) return;
  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRec) return;

  const rec = new SpeechRec();
  rec.lang = "hi-IN";
  rec.interimResults = false;
  rec.continuous = false;

  rec.onresult = (e) => {{
    const text = e.results[0][0].transcript;
    if (text && text.trim().length > 1) {{
      sendSpeechToParent(text.trim());
    }}
  }};

  rec.onend = () => {{
    if (handsFree && activeSpeaker === "None") {{
      setTimeout(startHandsFreeMic, 600);
    }}
  }};

  try {{ rec.start(); }} catch (err) {{}}
}}

function playQueue(index) {{
  if (index >= playlist.length) {{
    setSpeakingUI("None");
    if (handsFree) setTimeout(startHandsFreeMic, 500);
    return;
  }}

  const item = playlist[index];
  setSpeakingUI(item.speaker);

  const audio = new Audio(item.audio);
  audio.onended = () => {{
    setTimeout(() => playQueue(index + 1), 350);
  }};
  audio.onerror = () => {{
    playQueue(index + 1);
  }};
  audio.play().catch(() => {{
    setSpeakingUI("None");
  }});
}}

if (playlist.length > 0) {{
  playQueue(0);
}} else if (handsFree) {{
  setTimeout(startHandsFreeMic, 700);
}}
</script>
</body>
</html>
""", height=390)

# Live Transcript Log
if st.session_state.messages:
    st.markdown("### 📝 Live Meeting Transcript")
    for msg in st.session_state.messages[-6:]:
        st.markdown(f"**{msg['role']}:** {msg['text']}")
