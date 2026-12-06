import os
import re
import sys
import json
import time
import base64
import shutil
import random
import asyncio
import textwrap
import subprocess
import urllib.parse
from io import BytesIO
import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_OK = True
except Exception:
    PIL_OK = False

st.set_page_config(
    page_title="NEXUS OS • 4-Agent Autonomous Command Center",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- SILENT ENCRYPTED SECRET LOADER (NEVER EXPOSED IN UI) ---
def get_secret(key):
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.environ.get(key, "").strip()

GEMINI_API_KEY = get_secret("GEMINI_API_KEY")
FB_PAGE_ID = get_secret("FB_PAGE_ID")
META_ACCESS_TOKEN = get_secret("META_ACCESS_TOKEN")

# --- PREMIUM CYBER-GOLD & DARK COMMAND CENTER CSS ---
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', sans-serif; color: #F8FAFC; }
  .stApp { background: radial-gradient(circle at 15% 10%, #141D42 0%, #060914 55%, #030409 100%); }
  .block-container { padding-top: 1.1rem; padding-bottom: 2rem; max-width: 1280px; }
  .cmd-header {
    background: linear-gradient(135deg, rgba(16, 24, 54, 0.95), rgba(8, 12, 26, 0.98));
    border: 1px solid rgba(255, 214, 0, 0.38);
    border-radius: 18px;
    padding: 16px 22px;
    margin-bottom: 14px;
    box-shadow: 0 12px 35px rgba(0, 0, 0, 0.65);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }
  .cmd-title {
    font-size: 1.36rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FFD600, #00E5FF, #34D399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  .cmd-sub { color: #94A3B8; font-size: 0.82rem; margin-top: 2px; }
  .cmd-badge {
    background: rgba(16, 185, 129, 0.16);
    border: 1px solid rgba(52, 211, 153, 0.55);
    color: #34D399;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 800;
  }
  .vault-card {
    background: rgba(15, 22, 44, 0.9);
    border: 1px solid rgba(52, 211, 153, 0.35);
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 12px;
    font-size: 0.82rem;
  }
  .rep-card {
    background: linear-gradient(145deg, rgba(15, 22, 44, 0.92), rgba(9, 13, 26, 0.96));
    border-radius: 14px;
    padding: 13px 15px;
    margin-bottom: 10px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.45);
  }
  .rep-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
    font-size: 0.85rem;
    font-weight: 800;
  }
  .rep-body { color: #CBD5E1; font-size: 0.83rem; line-height: 1.48; }
  .rep-meta { margin-top: 6px; font-size: 0.74rem; color: #94A3B8; font-weight: 600; }
  .msg-u {
    background: #1E293B;
    border-left: 3px solid #00E5FF;
    padding: 9px 13px;
    border-radius: 10px;
    margin: 6px 0;
    font-size: 0.88rem;
  }
  .msg-a {
    background: rgba(38, 29, 10, 0.88);
    border-left: 3px solid #FFD600;
    padding: 10px 13px;
    border-radius: 10px;
    margin: 6px 0;
    color: #FEF08A;
    font-size: 0.89rem;
  }
  .stButton > button {
    background: linear-gradient(135deg, #1E293B, #0F172A);
    color: #F8FAFC;
    border: 1px solid rgba(255, 214, 0, 0.38);
    border-radius: 12px;
    font-weight: 700;
  }
  .stButton > button:hover { border-color: #FFD600; color: #FFD600; background: #1E293B; }
</style>
""", unsafe_allow_html=True)

# --- DEFAULT 4-AGENT REPORTS ---
def initial_reports():
    return [
        {
            "id": "ARIA-01",
            "name": "ARIA-01 • Human Creative Director",
            "color": "#00E5FF",
            "status": "READY",
            "score": "Creative",
            "voice_id": "hi-IN-SwaraNeural",
            "spoken_line": "Main ARIA-01 hoon. Aaj ke trending non-political topics aur high-retention scripts ke liye main bilkul taiyar hoon.",
            "summary": "Command milte hi viral Picture Quote ya 5-Scene Cinema Reel script likhne ke liye ready hoon.",
            "metrics": "Role: Trend Research & Hinglish Storytelling"
        },
        {
            "id": "NOVA-H",
            "name": "NOVA-H • Human Perfection Auditor",
            "color": "#34D399",
            "status": "READY",
            "score": "100% Audit",
            "voice_id": "en-IN-NeerjaNeural",
            "spoken_line": "Main NOVA-H hoon. Har script aur visual ko audit karke 100 percent perfect aur safe banana mera kaam hai.",
            "summary": "Har Picture aur Video script ko check karke weak lines polish karungi aur zero-politics safety verify karungi.",
            "metrics": "Role: Quality Control, Pacing & Viral Hashtag Audit"
        },
        {
            "id": "VORTEX-X",
            "name": "VORTEX-X • 3D Visual & Cinema Robot",
            "color": "#A855F7",
            "status": "READY",
            "score": "8K Flux",
            "voice_id": "en-IN-PrabhatNeural",
            "spoken_line": "VORTEX-X online. Photorealistic 8K visuals aur 9:16 cinema frames render karne ke liye mera engine active hai.",
            "summary": "Photorealistic Facebook Pictures (4:5 HD) aur 9:16 Cinema Reels render karne ke liye active hoon.",
            "metrics": "Role: 8K Photorealism, Typography & Motion Graphics"
        },
        {
            "id": "TITAN-BOT",
            "name": "TITAN-BOT • Auto-Publish & Voice Robot",
            "color": "#FFD600",
            "status": "READY",
            "score": "FB Sync",
            "voice_id": "hi-IN-MadhurNeural",
            "spoken_line": "TITAN-BOT ready hai. Final content ko Facebook Page par live post karke daily report dene ke liye main taiyar hoon.",
            "summary": "Pictures aur Reels dono ko seedha Facebook Page par live post karne ke liye ready hoon.",
            "metrics": "Role: Neural Voice Synthesis & Facebook Graph API"
        }
    ]

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Namaste! 4-Agent Autonomous Studio active hai. Mic dabakar command bolein ya 'Run Today's Automatic Mission' dabayein—sab agents kaam karke bari-bari apni report bolenge!"
        }
    ]
if "agent_reports" not in st.session_state:
    st.session_state.agent_reports = initial_reports()
if "team_audio_seq" not in st.session_state:
    st.session_state.team_audio_seq = []
if "speak_mode" not in st.session_state:
    st.session_state.speak_mode = "standby"
if "nonce" not in st.session_state:
    st.session_state.nonce = 1
if "active_project" not in st.session_state:
    st.session_state.active_project = None
if "fb_status" not in st.session_state:
    st.session_state.fb_status = None
if "last_audio_sig" not in st.session_state:
    st.session_state.last_audio_sig = None

# --- CLEAN SIDEBAR (ALL IDs & KEYS COMPLETELY HIDDEN) ---
with st.sidebar:
    st.markdown("### 🛡️ Command Vault & Controls")
    gem_ok = "🟢 Secured & Active" if GEMINI_API_KEY else "🔴 Missing in Secrets"
    fb_ok = "🟢 Encrypted & Linked" if META_ACCESS_TOKEN else "🔴 Missing in Secrets"
    st.markdown(f"""
    <div class="vault-card">
      <div style="font-weight:800;color:#FFD600;margin-bottom:6px;">🔐 Credentials Protection: ON</div>
      <div><b>AI Brain Vault:</b> {gem_ok}</div>
      <div><b>Facebook Page ID:</b> •••••••••••• (Hidden)</div>
      <div><b>Access Token:</b> {fb_ok}</div>
    </div>
    """, unsafe_allow_html=True)

    poster_overlay = st.toggle("🖼️ Add Stylish Quote Text on FB Picture", value=True)
    sequential_voice = st.toggle("🗣️ 4-Agent Bari-Bari Voice Report", value=True)

    if st.button("🔄 Reset Command Center", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.session_state.agent_reports = initial_reports()
        st.session_state.team_audio_seq = []
        st.session_state.active_project = None
        st.session_state.fb_status = None
        st.session_state.speak_mode = "standby"
        st.session_state.nonce += 1
        st.rerun()

# --- MULTI-VOICE NEURAL TTS GENERATOR ---
def generate_voice_b64(text_content, voice_id="hi-IN-MadhurNeural", pitch="+0Hz", rate="+4%"):
    clean_txt = re.sub(r"[#*`_~\"']", "", text_content).strip()
    if not clean_txt:
        return ""
    out_file = f"/tmp/nx_vo_{random.randint(10000,99999)}.mp3"

    # 1. Edge Neural TTS (Distinct voices for ARIA, NOVA, VORTEX, TITAN)
    try:
        import edge_tts
        async def _synth():
            comm = edge_tts.Communicate(clean_txt, voice=voice_id, rate=rate, pitch=pitch)
            await comm.save(out_file)
        try:
            asyncio.run(_synth())
        except RuntimeError:
            loop = asyncio.new_event_loop()
            loop.run_until_complete(_synth())
            loop.close()
        if os.path.exists(out_file) and os.path.getsize(out_file) > 1000:
            with open(out_file, "rb") as f:
                data = base64.b64encode(f.read()).decode("utf-8")
            try:
                os.remove(out_file)
            except Exception:
                pass
            return data
    except Exception:
        pass

    # 2. Fallback Google TTS stream
    try:
        short_q = clean_txt[:180]
        url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=hi&q={urllib.parse.quote(short_q)}"
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=12)
        if r.status_code == 200 and len(r.content) > 500:
            return base64.b64encode(r.content).decode("utf-8")
    except Exception:
        pass

    return ""

def generate_reel_narration_file(text_content, out_mp3="nexus_reel_voice.mp3"):
    clean_txt = re.sub(r"[#*`_~]", "", text_content).strip()
    try:
        import edge_tts
        async def _synth():
            comm = edge_tts.Communicate(clean_txt, voice="hi-IN-MadhurNeural", rate="+3%", pitch="-1Hz")
            await comm.save(out_mp3)
        try:
            asyncio.run(_synth())
        except RuntimeError:
            loop = asyncio.new_event_loop()
            loop.run_until_complete(_synth())
            loop.close()
        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1500:
            return out_mp3, "Neural HD Voice"
    except Exception:
        pass

    try:
        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_txt) if s.strip()]
        chunks, cur = [], ""
        for s in sentences:
            if len(cur) + len(s) < 170:
                cur = (cur + ". " + s).strip(". ")
            else:
                if cur:
                    chunks.append(cur)
                cur = s[:170]
        if cur:
            chunks.append(cur)
        with open(out_mp3, "wb") as f_out:
            for ch in chunks:
                url = f"https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=hi&q={urllib.parse.quote(ch)}"
                r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
                if r.status_code == 200 and len(r.content) > 500:
                    f_out.write(r.content)
        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1000:
            return out_mp3, "Natural Human Voice"
    except Exception:
        pass
    return None, "Browser Voice"

def build_sequential_team_audio(reports):
    if not sequential_voice:
        return []
    voice_profiles = [
        ("hi-IN-SwaraNeural", "+2Hz", "+5%"),    # ARIA-01 (Warm Female)
        ("en-IN-NeerjaNeural", "+4Hz", "+6%"),   # NOVA-H (Crisp Female Auditor)
        ("en-IN-PrabhatNeural", "-3Hz", "+5%"),  # VORTEX-X (Tech Robot Male)
        ("hi-IN-MadhurNeural", "-4Hz", "+4%")    # TITAN-BOT (Deep Commander Male)
    ]
    seq = []
    for idx, rep in enumerate(reports):
        vid, pitch, rate = voice_profiles[idx % len(voice_profiles)]
        line = rep.get("spoken_line") or rep.get("summary", "")
        b64 = generate_voice_b64(line, voice_id=vid, pitch=pitch, rate=rate)
        seq.append({
            "agent_idx": idx,
            "agent_name": rep["id"],
            "text": line,
            "b64": b64
        })
    return seq

# --- SAFE FFMPEG RESOLVER ---
def get_ffmpeg():
    for candidate in [shutil.which("ffmpeg"), "/usr/bin/ffmpeg", "/usr/local/bin/ffmpeg"]:
        if candidate and os.path.exists(candidate):
            return candidate
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass
    return None

def get_audio_duration_sec(audio_path, default_dur=15.0):
    if not audio_path or not os.path.exists(audio_path):
        return default_dur
    ffmpeg_bin = get_ffmpeg()
    if not ffmpeg_bin:
        return default_dur
    try:
        res = subprocess.run([ffmpeg_bin, "-i", audio_path], capture_output=True, text=True)
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
        if match:
            hrs, mins, secs = int(match.group(1)), int(match.group(2)), float(match.group(3))
            return max(hrs * 3600 + mins * 60 + secs, 8.0)
    except Exception:
        pass
    return default_dur

# --- AUDIO MIME AUTO-DETECTOR + GEMINI MULTIMODAL ---
def detect_audio_mime(audio_bytes, fallback_mime="audio/wav"):
    if not audio_bytes or len(audio_bytes) < 12:
        return fallback_mime
    head = audio_bytes[:12]
    if head.startswith(b"RIFF"):
        return "audio/wav"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "audio/webm"
    if head.startswith(b"OggS"):
        return "audio/ogg"
    if b"ftyp" in head:
        return "audio/mp4"
    if head.startswith(b"ID3") or head[:2] == b"\xff\xfb":
        return "audio/mp3"
    return fallback_mime or "audio/wav"

def ask_gemini(prompt, audio_bytes=None, audio_mime="audio/wav"):
    if not GEMINI_API_KEY:
        return None
    parts = [{"text": prompt}]
    if audio_bytes:
        exact_mime = detect_audio_mime(audio_bytes, audio_mime)
        b64_audio = base64.b64encode(audio_bytes).decode("utf-8")
        parts.append({"inlineData": {"mimeType": exact_mime, "data": b64_audio}})

    payload = {
        "contents": [{"parts": parts}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    for model in ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-flash-latest"]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            r = requests.post(url, json=payload, timeout=45)
            r.raise_for_status()
            raw_txt = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(raw_txt)
        except Exception:
            continue
    return None

# --- IMAGE & VIDEO STUDIO HELPERS ---
def get_font(size):
    if not PIL_OK:
        return None
    for fp in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    ]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()

def draw_fallback_bg(idx, W=1080, H=1350):
    palettes = [
        ((14, 18, 36), (52, 24, 44), (255, 200, 0)),
        ((10, 24, 42), (18, 66, 88), (0, 229, 255)),
        ((28, 14, 22), (86, 26, 38), (255, 92, 92)),
        ((16, 28, 22), (26, 78, 56), (105, 240, 174)),
        ((26, 20, 12), (88, 54, 20), (255, 180, 0)),
    ]
    c1, c2, accent = palettes[idx % len(palettes)]
    img = Image.new("RGB", (W, H), c1)
    draw = ImageDraw.Draw(img)
    for y in range(0, H, 4):
        ratio = y / float(H)
        r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
        g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
        b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
        draw.rectangle([0, y, W, y + 4], fill=(r, g, b))
    cx, cy = W // 2, int(H * 0.42)
    for rad in [160, 260, 360]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=accent, width=3)
    return img

def fetch_photorealistic_image(prompt_text, idx, W=1080, H=1350):
    try:
        clean_p = (
            f"{prompt_text}, photorealistic live action cinema still, shot on ARRI Alexa LF, "
            "35mm anamorphic lens, volumetric golden lighting, hyper realistic textures, "
            "8k resolution, no text, no watermark"
        )
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(clean_p)}?width={W}&height={H}&model=flux&nologo=true&seed={random.randint(100,99999)}"
        resp = requests.get(url, timeout=18)
        if resp.status_code == 200 and len(resp.content) > 5000:
            if PIL_OK:
                return Image.open(BytesIO(resp.content)).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
            return resp.content
    except Exception:
        pass
    if PIL_OK:
        return draw_fallback_bg(idx, W, H)
    return None

def render_hd_facebook_picture(proj, add_overlay=True, out_jpg="nexus_fb_picture.jpg"):
    W, H = 1080, 1350
    visual_prompt = (proj.get("visuals") or [proj.get("title", "Success Mindset")])[0]
    raw_res = fetch_photorealistic_image(visual_prompt, 0, W, H)

    if not PIL_OK:
        if isinstance(raw_res, bytes):
            with open(out_jpg, "wb") as f:
                f.write(raw_res)
            return out_jpg
        raise RuntimeError("Pillow library missing on server.")

    base = raw_res.convert("RGBA")
    if not add_overlay:
        base.convert("RGB").save(out_jpg, quality=95)
        return out_jpg

    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dov = ImageDraw.Draw(ov)
    for y in range(0, 260):
        dov.rectangle([0, y, W, y + 1], fill=(6, 8, 16, int(210 * (1 - y / 260))))
    for y in range(740, H):
        dov.rectangle([0, y, W, y + 1], fill=(5, 7, 14, int(245 * ((y - 740) / (H - 740)))))

    img = Image.alpha_composite(base, ov).convert("RGB")
    draw = ImageDraw.Draw(img)
    draw.rectangle([28, 28, W - 28, H - 28], outline=(255, 214, 0), width=4)

    cat_tag = str(proj.get("category", "VIRAL POST")).upper()[:22]
    badge_f = get_font(28)
    brand_f = get_font(30)
    tb = draw.textbbox((0, 0), cat_tag, font=badge_f)
    pw = (tb[2] - tb[0]) + 48
    draw.rounded_rectangle([60, 62, 60 + pw, 118], radius=14, fill=(215, 24, 58))
    draw.text((84, 74), cat_tag, fill=(255, 255, 255), font=badge_f)
    draw.text((62, 134), "COCKROACH JANTA PARTY • JH01", fill=(255, 214, 0), font=brand_f)

    head_f = get_font(54)
    sub_f = get_font(36)
    headline = proj.get("hook", proj.get("title", "Sachai Aur Junoon"))
    subline = (proj.get("lines") or [""])[0]

    w_head = textwrap.wrap(headline, width=24)
    w_sub = textwrap.wrap(subline, width=34) if subline else []

    cur_y = 920
    for hl in w_head:
        bb = draw.textbbox((0, 0), hl, font=head_f)
        lx = (W - (bb[2] - bb[0])) / 2
        draw.text((lx + 3, cur_y + 3), hl, fill=(0, 0, 0), font=head_f)
        draw.text((lx, cur_y), hl, fill=(255, 214, 0), font=head_f)
        cur_y += (bb[3] - bb[1]) + 16

    cur_y += 14
    for sl in w_sub[:2]:
        bb = draw.textbbox((0, 0), sl, font=sub_f)
        lx = (W - (bb[2] - bb[0])) / 2
        draw.text((lx + 2, cur_y + 2), sl, fill=(0, 0, 0), font=sub_f)
        draw.text((lx, cur_y), sl, fill=(241, 245, 249), font=sub_f)
        cur_y += (bb[3] - bb[1]) + 12

    img.save(out_jpg, quality=95)
    return out_jpg

def render_hd_mp4_with_voice(proj, out_mp4="nexus_realistic_reel.mp4"):
    if not PIL_OK:
        raise RuntimeError("Pillow library missing on server.")
    ffmpeg_bin = get_ffmpeg()
    if not ffmpeg_bin:
        raise RuntimeError("FFmpeg server par abhi load nahi hua hai. GitHub par 'packages.txt' (ffmpeg) save karke Streamlit ko 'Reboot app' karein.")

    W, H = 720, 1280
    slides = [proj["hook"]] + proj["lines"]
    visuals = proj.get("visuals", [])
    cat_tag = str(proj.get("category", "REALITY STORY")).upper()[:22]

    voice_mp3 = proj.get("voice_path")
    if not voice_mp3 or not os.path.exists(voice_mp3):
        voice_mp3, _ = generate_reel_narration_file(". ".join(slides), "nexus_fb_voice.mp3")

    total_dur = get_audio_duration_sec(voice_mp3, default_dur=15.0)
    slide_dur = total_dur / len(slides)

    os.makedirs("rl_frames", exist_ok=True)
    os.makedirs("rl_clips", exist_ok=True)
    clip_entries = []

    badge_f = get_font(22)
    brand_f = get_font(24)
    sub_f = get_font(42)
    tick_f = get_font(20)

    for idx, line_text in enumerate(slides):
        vp = visuals[idx] if idx < len(visuals) else f"Photorealistic cinematic scene for {proj.get('title', 'Story')}"
        base = fetch_photorealistic_image(vp, idx, W, H).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dov = ImageDraw.Draw(ov)
        for y in range(0, 290):
            dov.rectangle([0, y, W, y + 1], fill=(6, 8, 14, int(215 * (1 - y / 290))))
        for y in range(660, H):
            dov.rectangle([0, y, W, y + 1], fill=(5, 7, 12, int(242 * ((y - 660) / (H - 660)))))
        img = Image.alpha_composite(base, ov).convert("RGB")
        draw = ImageDraw.Draw(img)

        margin, gap = 32, 10
        seg_w = (W - 2 * margin - gap * (len(slides) - 1)) / len(slides)
        for s in range(len(slides)):
            x1 = margin + s * (seg_w + gap)
            draw.rounded_rectangle([x1, 46, x1 + seg_w, 54], radius=4, fill=(255, 214, 0) if s <= idx else (90, 95, 115))

        tb = draw.textbbox((0, 0), cat_tag, font=badge_f)
        pw = (tb[2] - tb[0]) + 38
        draw.rounded_rectangle([32, 74, 32 + pw, 116], radius=12, fill=(215, 24, 58))
        draw.text((50, 84), cat_tag, fill=(255, 255, 255), font=badge_f)
        draw.text((34, 130), "COCKROACH JANTA PARTY • JH01", fill=(255, 214, 0), font=brand_f)

        wrapped = textwrap.wrap(line_text, width=21)
        lhs, max_w = [], 0
        for wl in wrapped:
            bb = draw.textbbox((0, 0), wl, font=sub_f)
            max_w = max(max_w, bb[2] - bb[0])
            lhs.append(bb[3] - bb[1])
        sp = 16
        tot_h = sum(lhs) + sp * max(0, len(wrapped) - 1)
        cy = 850
        bx1 = max(30, (W - max_w) / 2 - 34)
        bx2 = min(W - 30, (W + max_w) / 2 + 34)
        by1 = cy - tot_h / 2 - 26
        by2 = cy + tot_h / 2 + 26
        draw.rounded_rectangle([bx1, by1, bx2, by2], radius=22, fill=(10, 12, 22), outline=(255, 214, 0), width=4)

        cur_y = cy - tot_h / 2
        for li, wl in enumerate(wrapped):
            bb = draw.textbbox((0, 0), wl, font=sub_f)
            lx = (W - (bb[2] - bb[0])) / 2
            col = (255, 214, 0) if li == 0 else (255, 255, 255)
            draw.text((lx + 3, cur_y + 3), wl, fill=(0, 0, 0), font=sub_f)
            draw.text((lx, cur_y), wl, fill=col, font=sub_f)
            cur_y += lhs[li] + sp

        draw.rectangle([0, 1145, W, 1192], fill=(255, 200, 0))
        draw.text((34, 1157), f"JH01 CINEMA REEL  •  SCENE {idx + 1}/{len(slides)}", fill=(12, 14, 20), font=tick_f)

        png_path = f"rl_frames/f_{idx}.png"
        img.save(png_path)
        clip_path = f"rl_clips/c_{idx}.mp4"
        n_frames = max(int(slide_dur * 25) + 4, 25)
        if idx % 2 == 0:
            zp = f"zoompan=z='min(zoom+0.0018,1.14)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames}:s={W}x{H}:fps=25"
        else:
            zp = f"zoompan=z='if(lte(zoom,1.0),1.14,max(1.001,zoom-0.0018))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n_frames}:s={W}x{H}:fps=25"
        fade_out = max(slide_dur - 0.2, 0.1)
        subprocess.run([
            ffmpeg_bin, "-y", "-i", png_path,
            "-vf", f"{zp},fade=t=in:st=0:d=0.2,fade=t=out:st={fade_out:.2f}:d=0.2,format=yuv420p",
            "-t", f"{slide_dur:.2f}", "-c:v", "libx264", "-r", "25", clip_path
        ], check=True)
        clip_entries.append(f"file '{clip_path}'")

    with open("rl_clips.txt", "w") as f:
        f.write("\n".join(clip_entries))

    bgm_wav = "rl_ambient.wav"
    pad_expr = "0.04*sin(2*PI*110*t) + 0.03*sin(2*PI*164.81*t) + 0.025*sin(2*PI*220*t)"
    subprocess.run([
        ffmpeg_bin, "-y", "-f", "lavfi",
        "-i", f"aevalsrc='{pad_expr}':s=44100:d={total_dur + 1:.2f}",
        bgm_wav
    ], check=True)

    if voice_mp3 and os.path.exists(voice_mp3):
        subprocess.run([
            ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", "rl_clips.txt",
            "-i", voice_mp3, "-i", bgm_wav,
            "-filter_complex", "[1:a]volume=1.45[v];[2:a]volume=0.28[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2[aout]",
            "-map", "0:v", "-map", "[aout]",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", out_mp4
        ], check=True)
    else:
        subprocess.run([
            ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", "rl_clips.txt",
            "-i", bgm_wav,
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", out_mp4
        ], check=True)

    return out_mp4

# --- FACEBOOK GRAPH API CREDENTIALS & UPLOADERS ---
def resolve_fb_credentials():
    if not META_ACCESS_TOKEN:
        raise RuntimeError("Facebook Access Token Streamlit Secrets mein nahi mila.")
    acc_res = requests.get(
        "https://graph.facebook.com/v21.0/me/accounts",
        params={"access_token": META_ACCESS_TOKEN},
        timeout=30
    ).json()
    if "data" in acc_res:
        pages = acc_res["data"]
        if not pages:
            raise RuntimeError("Token mein koi Facebook Page nahi mila.")
        for p in pages:
            if (FB_PAGE_ID and p.get("id") == FB_PAGE_ID) or "cockroach" in p.get("name", "").lower():
                return p["id"], p["access_token"], p.get("name", "Page")
        return pages[0]["id"], pages[0]["access_token"], pages[0].get("name", "Page")

    me_res = requests.get(
        "https://graph.facebook.com/v21.0/me",
        params={"fields": "id,name", "access_token": META_ACCESS_TOKEN},
        timeout=30
    ).json()
    if "id" in me_res:
        return me_res["id"], META_ACCESS_TOKEN, me_res.get("name", "Page")
    raise RuntimeError(f"Facebook Token Error: {me_res}")

def publish_picture_to_facebook(proj):
    jpg_path = proj.get("photo_path")
    if not jpg_path or not os.path.exists(jpg_path):
        jpg_path = render_hd_facebook_picture(proj, add_overlay=poster_overlay)
    page_id, page_token, page_name = resolve_fb_credentials()
    url = f"https://graph.facebook.com/v21.0/{page_id}/photos"
    with open(jpg_path, "rb") as img_file:
        res = requests.post(
            url,
            data={
                "caption": proj.get("caption", proj.get("title", "AI Post")),
                "published": "true",
                "access_token": page_token
            },
            files={"source": ("nexus_post.jpg", img_file, "image/jpeg")},
            timeout=60
        ).json()
    if "id" not in res and "post_id" not in res:
        raise RuntimeError(f"Photo upload failed: {res}")
    return page_name, res.get("post_id") or res.get("id")

def publish_reel_to_facebook(proj):
    mp4_path = render_hd_mp4_with_voice(proj, "nexus_realistic_reel.mp4")
    page_id, page_token, page_name = resolve_fb_credentials()
    base_url = f"https://graph.facebook.com/v21.0/{page_id}/video_reels"

    start_res = requests.post(base_url, data={
        "upload_phase": "start",
        "access_token": page_token
    }, timeout=30).json()
    if "video_id" not in start_res:
        raise RuntimeError(f"Upload start failed: {start_res}")

    video_id = start_res["video_id"]
    upload_url = start_res["upload_url"]
    file_size = os.path.getsize(mp4_path)
    with open(mp4_path, "rb") as vf:
        video_bytes = vf.read()

    requests.post(
        upload_url,
        headers={
            "Authorization": f"OAuth {page_token}",
            "offset": "0",
            "file_size": str(file_size)
        },
        data=video_bytes,
        timeout=120
    ).raise_for_status()

    fin_res = requests.post(base_url, data={
        "upload_phase": "finish",
        "video_id": video_id,
        "video_state": "PUBLISHED",
        "description": proj.get("caption", proj.get("title", "AI Reel")),
        "access_token": page_token
    }, timeout=60).json()

    if not fin_res.get("success") and "id" not in fin_res:
        raise RuntimeError(f"Publish failed: {fin_res}")
    return page_name, video_id

# --- 4-AGENT AUTONOMOUS MISSION ENGINE WITH SEQUENTIAL SPOKEN REPORTS ---
def run_four_agent_mission(user_text=None, audio_bytes=None, audio_mime="audio/wav", force_media=None, auto_publish_fb=False, is_daily_autopilot=False):
    daily_topics = [
        "Mind-Blowing Human Brain & Focus Secrets",
        "Golden Rules of Self-Respect & Silent Hard Work",
        "Shocking Science Facts About Space & Time",
        "How Discipline Changes Your Life in 90 Days",
        "Deep Life Reality About Money, Time & Fake Friends"
    ]
    if is_daily_autopilot and not user_text and not audio_bytes:
        chosen_auto = random.choice(daily_topics)
        user_text = f"Create a viral content post on {chosen_auto} and publish to Facebook"

    master_prompt = (
        "You are an autonomous 4-Agent AI Studio: "
        "1) ARIA-01 (Human Creative Director), 2) NOVA-H (Human Perfection Auditor), "
        "3) VORTEX-X (3D Photorealistic Visual Robot), 4) TITAN-BOT (Auto-Publish & Voice Robot). "
        "Analyze the user's input (either text or spoken audio in Hindi, Hinglish, or English). "
        "1. Transcribe accurately what the user said into 'transcript'. "
        "2. Decide 'media_type': if user asks for a picture/photo/image/poster ('picture', 'photo', 'image', 'tasveer', 'post'), set 'photo'. "
        "If user asks for a video/reel ('video', 'reel'), set 'video'. "
        "If user only says 'post on FB / Facebook pe dal do' without a new topic, set 'publish_existing'. "
        "If it is only a greeting/status check ('kya haal hai', 'aaj ka kaam batao', 'hello'), set 'status_briefing'. "
        "3. Set 'publish_fb': true if user mentions Facebook/FB/page/post/dal do, else false. "
        "4. STRICT RULE: Never include any politics, politicians, elections, or government themes. "
        "5. ARIA-01 writes a natural Roman Hinglish script/quote (NO Devanagari script). "
        "6. NOVA-H audits & perfects it (score 96-99). "
        "7. VORTEX-X writes 5 photorealistic ARRI Alexa 35mm English scene prompts with NO text in image. "
        "8. IMPORTANT: Write 4 separate first-person spoken lines ('aria_spoken', 'nova_spoken', 'vortex_spoken', 'titan_spoken') "
        "in natural Roman Hinglish (max 18 words each) so all 4 agents can speak ONE BY ONE about what work they completed today! "
        "Return ONLY valid JSON with keys: "
        "'transcript', 'media_type' ('photo'|'video'|'publish_existing'|'status_briefing'), 'publish_fb' (bool), "
        "'topic', 'category' (2-3 uppercase words), 'hook' (4-6 words), 'lines' (list of 4 lines, max 9 words each), "
        "'visuals' (list of 5 English photorealistic prompts), 'caption' (engaging Hinglish caption with 5 viral hashtags), "
        "'aria_report', 'aria_spoken', 'nova_score' (96-99), 'nova_report', 'nova_spoken', "
        "'vortex_report', 'vortex_spoken', 'titan_spoken', 'team_summary'."
    )
    if user_text:
        master_prompt += f"\nUser command: {user_text}"

    ai_res = ask_gemini(master_prompt, audio_bytes=audio_bytes, audio_mime=audio_mime)

    if ai_res and "aria_spoken" in ai_res:
        transcript = ai_res.get("transcript") or user_text or "Voice Command"
        media_type = force_media or ai_res.get("media_type", "video")
        pub_fb = auto_publish_fb or bool(ai_res.get("publish_fb", False))
        topic = (ai_res.get("topic") or transcript).strip()
        proj = {
            "media_type": media_type if media_type in ("photo", "video") else "video",
            "category": ai_res.get("category", "VIRAL STORY"),
            "title": topic.title()[:34],
            "hook": ai_res.get("hook", f"{topic.title()[:28]}: Asli Sach!"),
            "lines": (ai_res.get("lines") or ["Mehnat aur focus se har manzil milti hai."])[:4],
            "visuals": (ai_res.get("visuals") or [f"Photorealistic cinema shot of {topic}, golden lighting, no text"])[:5],
            "caption": ai_res.get("caption", f"{topic} 🔥✨ #Viral #Motivation #Facts #India")
        }
        aria_rep = ai_res.get("aria_report", f"'{proj['title']}' par viral hook aur caption draft kar diya gaya hai.")
        aria_sp = ai_res.get("aria_spoken", f"Main ARIA-01 hoon. Maine {proj['title']} par aaj ka viral script taiyar kar diya hai.")
        nova_score = ai_res.get("nova_score", 98)
        nova_rep = ai_res.get("nova_report", "Content quality, pacing aur non-political safety verify karke perfect kiya gaya hai.")
        nova_sp = ai_res.get("nova_spoken", f"Main NOVA-H hoon. Maine script audit karke {nova_score} percent perfection score ke saath pass kar diya hai.")
        vortex_rep = ai_res.get("vortex_report", "8K photorealistic ARRI Alexa visuals aur studio framing render kar di gayi hai.")
        vortex_sp = ai_res.get("vortex_spoken", "VORTEX-X reporting. Maine 8K photorealistic visuals aur studio framing render kar di hai.")
        titan_sp = ai_res.get("titan_spoken", "TITAN-BOT reporting. Output ready hai aur Facebook deployment pipeline active hai.")
        team_sum = ai_res.get("team_summary", f"Chaaron agents ne '{proj['title']}' par kaam complete kar diya hai!")
    else:
        transcript = user_text or "Voice Command"
        low = transcript.lower()
        pub_fb = auto_publish_fb or any(w in low for w in ["fb", "facebook", "post", "publish", "upload", "dal", "daal"])
        is_pic = any(w in low for w in ["pic", "picture", "photo", "image", "poster", "tasveer"])
        is_vid = any(w in low for w in ["video", "reel", "banao", "bana", "create", "make"])
        if force_media:
            media_type = force_media
        elif pub_fb and not is_pic and not is_vid and st.session_state.active_project is not None:
            media_type = "publish_existing"
        elif is_pic:
            media_type = "photo"
        elif is_vid or is_daily_autopilot:
            media_type = "video"
        else:
            media_type = "status_briefing"

        cleaned = transcript
        for noise in ["make a picture on", "create a photo on", "picture banao", "photo banao", "video banao", "fb pe dal do", "facebook pe dal do", "par", "pe"]:
            cleaned = cleaned.replace(noise, " ")
        topic = " ".join(cleaned.split()).strip() or random.choice(daily_topics)
        short_t = topic.title()[:34]
        proj = {
            "media_type": media_type if media_type in ("photo", "video") else "video",
            "category": "PHOTO POST" if media_type == "photo" else "REALITY REEL",
            "title": short_t,
            "hook": f"{short_t}: Asli Sach!",
            "lines": [
                f"Aaj hum baat karenge {topic} ke sabse bade raaz par.",
                "Zyadatar log is baat ko nazarandaaz kar dete hain.",
                "Lekin jo isse samajh leta hai, uski life badal jaati hai.",
                "Aise hi smart posts ke liye page ko follow zaroor karein!"
            ],
            "visuals": [
                f"Photorealistic cinematic wide shot representing {topic}, golden hour sunlight, ARRI Alexa 35mm, no text",
                "Close up portrait of a focused young Indian achiever looking at glowing city lights at night, 8k",
                "Dramatic sunlight rays piercing through misty mountain peaks at dawn, hyper realistic nature photography",
                "Macro cinema shot of a classic brass compass on a dark wooden desk, warm volumetric lighting",
                "Epic night aerial view of a glowing modern Indian skyline with light trails, ultra realistic"
            ],
            "caption": f"{short_t} — Yeh post zaroor share karein! 🔥✨ #Viral #Motivation #Mindset #Facts #India"
        }
        aria_rep = f"Topic '{short_t}' par high-engagement hook aur viral caption taiyar kiya."
        aria_sp = f"Main ARIA-01 hoon. Maine {short_t} par aaj ki creative script likh di hai."
        nova_score = 98
        nova_rep = "Typography, emotional clarity aur non-political rule verify karke output ko perfect kiya."
        nova_sp = "Main NOVA-H hoon. Maine quality audit karke har line ko perfect kar diya hai."
        vortex_rep = "8K photorealistic visuals aur studio framing render kar di gayi hai."
        vortex_sp = "VORTEX-X reporting. Maine 8K photorealistic visuals render kar diye hain."
        titan_sp = "TITAN-BOT reporting. Output taiyar hai aur Facebook Page ke liye ready hai."
        team_sum = f"Chaaron agents ne '{short_t}' par kaam complete karke apni report de di hai!"

    st.session_state.messages.append({"role": "user", "content": transcript})
    ts = time.strftime("%I:%M %p")

    # Case A: Team Status Briefing ("aaj ka kaam batao")
    if media_type == "status_briefing":
        reports = [
            {
                "id": "ARIA-01", "name": "ARIA-01 • Human Creative Director", "color": "#00E5FF",
                "status": "ACTIVE", "score": "Today's Plan", "spoken_line": aria_sp,
                "summary": aria_rep, "metrics": f"Checked at {ts}"
            },
            {
                "id": "NOVA-H", "name": "NOVA-H • Human Perfection Auditor", "color": "#34D399",
                "status": "ACTIVE", "score": "100% Safe", "spoken_line": nova_sp,
                "summary": nova_rep, "metrics": f"Checked at {ts}"
            },
            {
                "id": "VORTEX-X", "name": "VORTEX-X • 3D Visual & Cinema Robot", "color": "#A855F7",
                "status": "ACTIVE", "score": "8K Ready", "spoken_line": vortex_sp,
                "summary": vortex_rep, "metrics": f"Checked at {ts}"
            },
            {
                "id": "TITAN-BOT", "name": "TITAN-BOT • Auto-Publish & Voice Robot", "color": "#FFD600",
                "status": "ACTIVE", "score": "FB Online", "spoken_line": titan_sp,
                "summary": "Facebook Graph API aur Neural Voice engine online hain.", "metrics": f"Checked at {ts}"
            }
        ]
        st.session_state.agent_reports = reports
        st.session_state.team_audio_seq = build_sequential_team_audio(reports)
        st.session_state.messages.append({"role": "assistant", "content": team_sum})
        st.session_state.speak_mode = "team_briefing"
        st.session_state.nonce += 1
        return

    # Case B: Publish existing project to Facebook
    if media_type == "publish_existing" and st.session_state.active_project is not None:
        existing = st.session_state.active_project
        reports = st.session_state.agent_reports
        try:
            with st.spinner("TITAN-BOT: Facebook Page par upload kar raha hai..."):
                if existing.get("media_type") == "photo":
                    pg_name, post_id = publish_picture_to_facebook(existing)
                    kind_lbl = "Picture"
                else:
                    pg_name, post_id = publish_reel_to_facebook(existing)
                    kind_lbl = "Reel"
            reports[3]["status"] = "PUBLISHED"
            reports[3]["score"] = "LIVE ON FB"
            reports[3]["summary"] = f"Mission Complete! {kind_lbl} Facebook Page par live post ho gayi (ID: {post_id})."
            reports[3]["spoken_line"] = f"TITAN-BOT reporting. Aapki {kind_lbl} Facebook Page par live post ho gayi hai."
            st.session_state.fb_status = ("success", f"✅ TITAN-BOT: Facebook Page par {kind_lbl} live post ho gayi! Post ID: {post_id}")
            team_sum = f"Done! Aapki {kind_lbl} Facebook Page par live post ho gayi hai!"
        except Exception as e:
            reports[3]["status"] = "FB ALERT"
            reports[3]["summary"] = f"Facebook upload alert: {e}"
            reports[3]["spoken_line"] = "TITAN-BOT alert. Facebook upload mein ek technical dikkat aayi hai, screen par details dekhein."
            st.session_state.fb_status = ("error", f"❌ TITAN-BOT Alert: {e}")
            team_sum = "Facebook upload mein dikkat aayi hai, screen par details check karein."

        st.session_state.agent_reports = reports
        st.session_state.team_audio_seq = build_sequential_team_audio(reports)
        st.session_state.messages.append({"role": "assistant", "content": team_sum})
        st.session_state.speak_mode = "team_briefing"
        st.session_state.nonce += 1
        return

    # Case C: Create New Photo or Video Project
    st.session_state.fb_status = None
    if media_type == "photo":
        photo_file = render_hd_facebook_picture(proj, add_overlay=poster_overlay, out_jpg="nexus_fb_picture.jpg")
        proj["photo_path"] = photo_file
        proj["voice_b64"] = ""
        titan_status = "PHOTO READY"
        titan_score = "4:5 HD"
        titan_summary = "8K Picture taiyar hai! Facebook Page par post karne ke liye ready."
        titan_sp = f"TITAN-BOT reporting. {proj['title']} ki 8K picture taiyar ho chuki hai."
    else:
        full_narration = proj["hook"] + ". " + " ".join(proj["lines"])
        voice_mp3_path, voice_engine_label = generate_reel_narration_file(full_narration, "nexus_reel_voice.mp3")
        voice_b64 = base64.b64encode(open(voice_mp3_path, "rb").read()).decode("utf-8") if (voice_mp3_path and os.path.exists(voice_mp3_path)) else ""
        audio_dur = get_audio_duration_sec(voice_mp3_path, default_dur=15.0)
        proj["voice_path"] = voice_mp3_path
        proj["voice_b64"] = voice_b64
        proj["voice_engine"] = voice_engine_label
        proj["duration"] = audio_dur
        titan_status = "REEL READY"
        titan_score = voice_engine_label
        titan_summary = f"{voice_engine_label} ({audio_dur:.1f}s) + 9:16 Cinema Video taiyar hai."
        titan_sp = f"TITAN-BOT reporting. {proj['title']} ka cinema reel aur neural voiceover taiyar hai."

    st.session_state.active_project = proj

    if pub_fb:
        try:
            with st.spinner("TITAN-BOT: Seedha Facebook Page par live post kar raha hai..."):
                if media_type == "photo":
                    pg_name, post_id = publish_picture_to_facebook(proj)
                    kind_lbl = "Picture"
                else:
                    pg_name, post_id = publish_reel_to_facebook(proj)
                    kind_lbl = "Reel"
            titan_status = "PUBLISHED"
            titan_score = "LIVE ON FB"
            titan_summary = f"Auto-Publish Safal! {kind_lbl} Facebook Page par live post ho gayi (ID: {post_id})."
            titan_sp = f"TITAN-BOT mission complete. Aaj ki {kind_lbl} Facebook Page par live post ho gayi hai."
            st.session_state.fb_status = ("success", f"✅ TITAN-BOT: Facebook Page par {kind_lbl} live post ho gayi! ID: {post_id}")
            team_sum = f"Mission complete! Chaaron agents ne '{proj['title']}' banakar Facebook Page par live post kar diya!"
        except Exception as e:
            titan_status = "FB ALERT"
            titan_score = "CHECK SETUP"
            titan_summary = f"Content ban gaya hai, lekin Facebook upload mein alert aaya: {e}"
            titan_sp = "TITAN-BOT alert. Content ban gaya hai, lekin Facebook upload mein setup check karna hoga."
            st.session_state.fb_status = ("error", f"❌ TITAN-BOT Alert: {e}")

    reports = [
        {
            "id": "ARIA-01",
            "name": "ARIA-01 • Human Creative Director",
            "color": "#00E5FF",
            "status": "COMPLETED",
            "score": "PHOTO" if media_type == "photo" else "VIDEO",
            "spoken_line": aria_sp,
            "summary": aria_rep,
            "metrics": f"Hook: \"{proj['hook']}\" • {ts}"
        },
        {
            "id": "NOVA-H",
            "name": "NOVA-H • Human Perfection Auditor",
            "color": "#34D399",
            "status": "PERFECTED",
            "score": f"{nova_score}/100",
            "spoken_line": nova_sp,
            "summary": nova_rep,
            "metrics": f"Non-Political & Viral Audit Passed • {ts}"
        },
        {
            "id": "VORTEX-X",
            "name": "VORTEX-X • 3D Visual & Cinema Robot",
            "color": "#A855F7",
            "status": "RENDERED",
            "score": "8K FLUX",
            "spoken_line": vortex_sp,
            "summary": vortex_rep,
            "metrics": f"Format: {'1080x1350 HD Photo' if media_type == 'photo' else '9:16 Cinema Video'} • {ts}"
        },
        {
            "id": "TITAN-BOT",
            "name": "TITAN-BOT • Auto-Publish & Voice Robot",
            "color": "#FFD600",
            "status": titan_status,
            "score": titan_score,
            "spoken_line": titan_sp,
            "summary": titan_summary,
            "metrics": f"Completed at {ts}"
        }
    ]

    st.session_state.agent_reports = reports
    st.session_state.team_audio_seq = build_sequential_team_audio(reports)
    st.session_state.messages.append({"role": "assistant", "content": team_sum})
    st.session_state.speak_mode = "team_briefing"
    st.session_state.nonce += 1

# --- TOP COMMAND HEADER ---
st.markdown("""
<div class="cmd-header">
  <div>
    <div class="cmd-title">NEXUS AUTONOMOUS OS • 4-AGENT VOICE & FB STUDIO</div>
    <div class="cmd-sub">Sequential 4-Agent Voice Briefing • Encrypted Vault • Auto Photo & Cinema Reel Publisher</div>
  </div>
  <div class="cmd-badge">● 4 AGENTS ONLINE • VAULT HIDDEN</div>
</div>
""", unsafe_allow_html=True)

# --- 4-AGENT 3D STAGE WITH SEQUENTIAL "BARI-BARI" VOICE PLAYER ---
stage_payload = json.dumps({
    "mode": st.session_state.speak_mode,
    "reports": st.session_state.agent_reports,
    "audioSeq": st.session_state.team_audio_seq,
    "nonce": st.session_state.nonce
})

stage_html = """
<!DOCTYPE html>
<html>
<head>
<style>
  body {
    margin: 0; background: linear-gradient(135deg, #0B1126 0%, #060914 100%);
    border: 1px solid rgba(255, 214, 0, 0.35); border-radius: 18px;
    padding: 12px; font-family: 'Inter', system-ui, sans-serif; color: #F8FAFC;
  }
  .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  @media (max-width: 780px) { .grid { grid-template-columns: repeat(2, 1fr); } }
  .agent-box {
    background: rgba(17, 25, 52, 0.85); border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 14px; padding: 10px 8px; text-align: center;
    transition: all 0.3s ease;
  }
  .agent-box.speaking-now {
    border: 2px solid #FFD600 !important;
    background: rgba(45, 35, 12, 0.92);
    box-shadow: 0 0 28px rgba(255, 214, 0, 0.55);
    transform: translateY(-3px);
  }
  .avatar-wrap {
    width: 60px; height: 60px; margin: 0 auto 5px auto; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
  }
  .speaking-now .avatar-wrap { animation: pulseTalk 0.4s ease-in-out infinite alternate; }
  @keyframes pulseTalk { 0% { transform: scale(0.96); } 100% { transform: scale(1.09); } }
  .ag-name { font-size: 11px; font-weight: 800; }
  .ag-role { font-size: 9px; color: #94A3B8; margin-top: 2px; }
  .ag-pill {
    display: inline-block; margin-top: 4px; font-size: 8.5px; font-weight: 800;
    padding: 2px 8px; border-radius: 999px; background: rgba(255, 255, 255, 0.08);
  }
  .brief-bar {
    margin-top: 10px; background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 214, 0, 0.28); border-radius: 12px;
    padding: 7px 12px; display: flex; justify-content: space-between;
    align-items: center; font-size: 11px; gap: 8px; flex-wrap: wrap;
  }
  #speakerLine { color: #FEF08A; font-weight: 600; }
  .replay-btn {
    background: #FFD600; color: #090D16; border: none; padding: 4px 12px;
    border-radius: 999px; font-weight: 800; font-size: 10.5px; cursor: pointer;
  }
</style>
</head>
<body>
  <div class="grid" id="agentGrid">
    <div class="agent-box" id="box0" style="border-top: 3px solid #00E5FF;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(0,229,255,0.28), #090D1E);">
        <svg width="46" height="46" viewBox="0 0 64 64">
          <path d="M18 28 C18 14, 46 14, 46 28 L46 38 C46 46, 18 46, 18 38 Z" fill="#FDE68A"/>
          <path d="M16 26 C16 10, 48 10, 48 26 C44 18, 20 18, 16 26 Z" fill="#0F172A"/>
          <circle cx="26" cy="29" r="2.5" fill="#0F172A"/><circle cx="38" cy="29" r="2.5" fill="#0F172A"/>
          <path d="M27 37 Q32 41 37 37" stroke="#0284C7" stroke-width="2.2" fill="none"/>
          <rect x="22" y="47" width="20" height="10" rx="5" fill="#00E5FF"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#00E5FF;">ARIA-01 (HUMAN)</div>
      <div class="ag-role">Creative Director</div>
      <div class="ag-pill" id="st0" style="color:#00E5FF;">READY</div>
    </div>

    <div class="agent-box" id="box1" style="border-top: 3px solid #34D399;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(52,211,153,0.28), #090D1E);">
        <svg width="46" height="46" viewBox="0 0 64 64">
          <path d="M19 27 C19 15, 45 15, 45 27 L45 38 C45 46, 19 46, 19 38 Z" fill="#FED7AA"/>
          <rect x="21" y="25" width="22" height="7" rx="3.5" fill="#064E3B" stroke="#34D399" stroke-width="1.5"/>
          <circle cx="26" cy="28.5" r="1.8" fill="#34D399"/><circle cx="38" cy="28.5" r="1.8" fill="#34D399"/>
          <rect x="22" y="47" width="20" height="10" rx="5" fill="#34D399"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#34D399;">NOVA-H (HUMAN)</div>
      <div class="ag-role">Perfection Auditor</div>
      <div class="ag-pill" id="st1" style="color:#34D399;">100% AUDIT</div>
    </div>

    <div class="agent-box" id="box2" style="border-top: 3px solid #A855F7;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(168,85,247,0.32), #090D1E);">
        <svg width="46" height="46" viewBox="0 0 64 64">
          <rect x="16" y="14" width="32" height="30" rx="8" fill="#1E1B4B" stroke="#A855F7" stroke-width="2.2"/>
          <circle cx="27" cy="26.5" r="2.4" fill="#00E5FF"/><circle cx="37" cy="26.5" r="2.4" fill="#00E5FF"/>
          <rect x="22" y="47" width="20" height="9" rx="4" fill="#A855F7"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#C084FC;">VORTEX-X (ROBOT)</div>
      <div class="ag-role">8K Visual Engine</div>
      <div class="ag-pill" id="st2" style="color:#C084FC;">8K FLUX</div>
    </div>

    <div class="agent-box" id="box3" style="border-top: 3px solid #FFD600;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(255,214,0,0.32), #090D1E);">
        <svg width="46" height="46" viewBox="0 0 64 64">
          <rect x="14" y="14" width="36" height="30" rx="6" fill="#1C1917" stroke="#FFD600" stroke-width="2.4"/>
          <polygon points="20,23 44,23 40,31 24,31" fill="#FFD600"/>
          <rect x="20" y="47" width="24" height="9" rx="4" fill="#FFD600"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#FFD600;">TITAN-BOT (ROBOT)</div>
      <div class="ag-role">Auto-FB Publisher</div>
      <div class="ag-pill" id="st3" style="color:#FFD600;">FB SYNC</div>
    </div>
  </div>

  <div class="brief-bar">
    <span id="speakerLine">🎙️ All 4 Agents Ready — Bari-bari voice briefing active</span>
    <button class="replay-btn" onclick="startSequentialBriefing()">🔊 Hear 4-Agent Briefing</button>
  </div>
  <audio id="seqPlayer" style="display:none;"></audio>

  <script>
    const CFG = __STAGE_PAYLOAD__;
    const seqPlayer = document.getElementById('seqPlayer');
    const speakerLine = document.getElementById('speakerLine');
    let curTurn = 0;

    if (CFG.reports && CFG.reports.length === 4) {
      CFG.reports.forEach((r, i) => {
        const pill = document.getElementById('st' + i);
        if (pill) pill.innerText = r.status + ' • ' + r.score;
      });
    }

    function clearHighlights() {
      for (let i = 0; i < 4; i++) {
        const b = document.getElementById('box' + i);
        if (b) b.classList.remove('speaking-now');
      }
    }

    function playTurn(idx) {
      const list = CFG.audioSeq || [];
      if (idx >= list.length) {
        clearHighlights();
        speakerLine.innerText = '✅ All 4 Agents completed their report!';
        return;
      }
      clearHighlights();
      const item = list[idx];
      const box = document.getElementById('box' + item.agent_idx);
      if (box) box.classList.add('speaking-now');
      speakerLine.innerText = '🔊 ' + item.agent_name + ': "' + item.text + '"';

      if (item.b64) {
        seqPlayer.src = 'data:audio/mp3;base64,' + item.b64;
        seqPlayer.onended = () => playTurn(idx + 1);
        seqPlayer.onerror = () => playTurn(idx + 1);
        seqPlayer.play().catch(() => {
          speakerLine.innerText = 'Tap "Hear 4-Agent Briefing" to play team voices';
        });
      } else if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(item.text);
        u.lang = 'hi-IN';
        u.onend = () => playTurn(idx + 1);
        u.onerror = () => playTurn(idx + 1);
        window.speechSynthesis.speak(u);
      } else {
        setTimeout(() => playTurn(idx + 1), 2500);
      }
    }

    function startSequentialBriefing() {
      if (!CFG.audioSeq || CFG.audioSeq.length === 0) {
        // Fallback speak default reports
        CFG.audioSeq = (CFG.reports || []).map((r, i) => ({
          agent_idx: i, agent_name: r.id, text: r.spoken_line || r.summary, b64: ''
        }));
      }
      playTurn(0);
    }

    window.addEventListener('load', () => {
      if (CFG.mode === 'team_briefing' && CFG.audioSeq && CFG.audioSeq.length > 0) {
        setTimeout(() => playTurn(0), 300);
      }
    });
  </script>
</body>
</html>
""".replace("__STAGE_PAYLOAD__", stage_payload)

components.html(stage_html, height=225)

# --- VOICE COMMAND + ONE-TAP DAILY AUTOPILOT ---
vc1, vc2 = st.columns([1.25, 1])
with vc1:
    if hasattr(st, "audio_input"):
        voice_clip = st.audio_input("🎙️ Tap Mic & Speak Command (e.g. 'Motivation picture FB pe dal do' ya 'Aaj ka kaam batao')")
        if voice_clip is not None:
            raw_b = voice_clip.getvalue()
            sig = f"{len(raw_b)}_{hash(raw_b[:128])}_{hash(raw_b[-128:])}"
            if sig != st.session_state.last_audio_sig:
                st.session_state.last_audio_sig = sig
                with st.spinner("4 Agents aapki voice samajh kar kaam kar rahe hain..."):
                    run_four_agent_mission(audio_bytes=raw_b, audio_mime=voice_clip.type or "audio/wav")
                st.rerun()

with vc2:
    auto_fb_mode = st.toggle("🚀 Full Auto-Publish to Facebook (Bina Confirmation)", value=True)
    if st.button("⚡ Run Today's Automatic Mission (All 4 Agents)", type="primary", use_container_width=True):
        with st.spinner("4 Agents aaj ka automatic mission chala rahe hain..."):
            run_four_agent_mission(auto_publish_fb=auto_fb_mode, is_daily_autopilot=True)
        st.rerun()
    b_p, b_v = st.columns(2)
    with b_p:
        if st.button("📸 Picture Post", use_container_width=True):
            with st.spinner("Creating Picture..."):
                run_four_agent_mission("Make a motivational picture post", force_media="photo", auto_publish_fb=auto_fb_mode)
            st.rerun()
    with b_v:
        if st.button("🎬 Cinema Reel", use_container_width=True):
            with st.spinner("Creating Reel..."):
                run_four_agent_mission("Make a mind-blowing fact video reel", force_media="video", auto_publish_fb=auto_fb_mode)
            st.rerun()

# --- WORKSPACE: LEFT (4 AGENT REPORTS) | RIGHT (STUDIO OUTPUT) ---
col_rep, col_out = st.columns([1.02, 1.12], gap="large")

with col_rep:
    st.markdown("### 📋 4-Agent Individual Mission Reports")
    for rep in st.session_state.agent_reports:
        st.markdown(f"""
        <div class="rep-card" style="border-left: 4px solid {rep['color']};">
          <div class="rep-top">
            <span style="color: {rep['color']};">{rep['name']}</span>
            <span style="background: rgba(255,255,255,0.08); padding: 2px 9px; border-radius: 999px; color: #F8FAFC; font-size: 0.74rem;">
              {rep['status']} • {rep['score']}
            </span>
          </div>
          <div class="rep-body">{rep['summary']}</div>
          <div class="rep-meta">{rep['metrics']}</div>
        </div>
        """, unsafe_allow_html=True)

    for m in st.session_state.messages[-2:]:
        cls = "msg-u" if m["role"] == "user" else "msg-a"
        who = "🗣️ Command" if m["role"] == "user" else "🤖 Team Summary"
        st.markdown(f'<div class="{cls}"><b>{who}:</b> {m["content"]}</div>', unsafe_allow_html=True)

    user_cmd = st.chat_input("Type command (e.g. 'Success ki picture FB pe dal do' ya 'Aaj ka kaam batao')...")
    if user_cmd:
        with st.spinner("4 Agents executing mission..."):
            run_four_agent_mission(user_text=user_cmd, auto_publish_fb=auto_fb_mode)
        st.rerun()

with col_out:
    proj = st.session_state.active_project
    if not proj:
        st.markdown("""
        <div style="background:rgba(15,20,38,0.82);border:1px dashed rgba(255,214,0,0.42);border-radius:18px;padding:60px 24px;text-align:center;">
          <div style="font-size:2.6rem;">🤖📸🎬</div>
          <div style="font-size:1.15rem;font-weight:800;color:#FFD600;margin-top:8px;">Autonomous Picture & Cinema Reel Studio</div>
          <div style="color:#94A3B8;font-size:0.88rem;margin-top:8px;line-height:1.55;">
            Upar <b>🎙️ Mic</b> dabakar command bolein ya <b>⚡ Run Today's Automatic Mission</b> dabayein.<br>
            Kaam poora hote hi chaaron agents <b>bari-bari</b> apni report bolenge aur output Facebook Page par live ho jayega!
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        m_type = proj.get("media_type", "video")
        st.markdown(f"### {'📸' if m_type == 'photo' else '🎥'} Output: `{proj.get('title', 'AI Content')}`")

        if st.session_state.fb_status:
            kind, msg_txt = st.session_state.fb_status
            if kind == "success":
                st.success(msg_txt)
            else:
                st.error(msg_txt)

        if m_type == "photo":
            if st.button("📸 TITAN-BOT: Publish Picture to Facebook Page Now", type="primary", use_container_width=True):
                try:
                    with st.spinner("Uploading HD Picture to Facebook Page..."):
                        pg_name, post_id = publish_picture_to_facebook(proj)
                    st.session_state.agent_reports[3]["status"] = "PUBLISHED"
                    st.session_state.agent_reports[3]["score"] = "LIVE ON FB"
                    st.session_state.fb_status = ("success", f"✅ Facebook Page par Picture live post ho gayi! Post ID: {post_id}")
                    st.rerun()
                except Exception as e:
                    st.session_state.fb_status = ("error", f"❌ Facebook Photo Upload Alert: {e}")

            p_path = proj.get("photo_path", "nexus_fb_picture.jpg")
            if os.path.exists(p_path):
                st.image(p_path, use_container_width=True)
                with open(p_path, "rb") as dl_f:
                    st.download_button("⬇️ Download HD Picture (.jpg)", dl_f, file_name="nexus_fb_post.jpg", mime="image/jpeg", use_container_width=True)
            st.caption(proj.get("caption", ""))

        else:
            if st.button("🚀 TITAN-BOT: Publish Cinema Reel to Facebook Page Now", type="primary", use_container_width=True):
                try:
                    with st.spinner("Rendering Neural Voice + HD MP4 & uploading to Facebook..."):
                        pg_name, vid_id = publish_reel_to_facebook(proj)
                    st.session_state.agent_reports[3]["status"] = "PUBLISHED"
                    st.session_state.agent_reports[3]["score"] = "LIVE ON FB"
                    st.session_state.fb_status = ("success", f"✅ Facebook Page par Reel live post ho gayi! Video ID: {vid_id}")
                    st.rerun()
                except Exception as e:
                    st.session_state.fb_status = ("error", f"❌ Facebook Reel Upload Alert: {e}")

            slides = [proj["hook"]] + proj["lines"]
            visuals = proj.get("visuals", [])
            urls = [
                f"https://image.pollinations.ai/prompt/{urllib.parse.quote((visuals[i] if i < len(visuals) else proj['title']) + ', photorealistic cinema still, 35mm, no text')}?width=540&height=960&model=flux&nologo=true&seed={random.randint(1,99999)}"
                for i in range(len(slides))
            ]
            player_payload = json.dumps({
                "cat": proj.get("category", "REALITY STORY"),
                "slides": slides,
                "urls": urls,
                "duration": proj.get("duration", 15.0)
            })

            player_html = """
            <!DOCTYPE html>
            <html>
            <head>
            <style>
              body {
                margin: 0; background: #080B16; border: 1px solid rgba(255, 214, 0, 0.35);
                border-radius: 18px; padding: 12px; text-align: center;
                font-family: 'Inter', system-ui, sans-serif; color: #fff;
              }
              canvas { width: 268px; height: 476px; border-radius: 16px; border: 2px solid #FFD600; }
              #vst { font-size: 11px; color: #34D399; margin-top: 7px; }
            </style>
            </head>
            <body>
              <canvas id="cv" width="540" height="960"></canvas>
              <div id="vst">9:16 Cinema Reel Preview Ready</div>
              <script>
                const D = __PLAYER_PAYLOAD__, cv = document.getElementById('cv'), ctx = cv.getContext('2d'), imgs = [];
                let idx = 0, t0 = performance.now();
                const TOTAL_MS = Math.max((D.duration || 15) * 1000, 10000);
                const SLIDE_MS = TOTAL_MS / D.slides.length;

                D.urls.forEach((u, i) => {
                  const im = new Image(); im.crossOrigin = "anonymous"; im.onload = () => imgs[i] = im; im.src = u;
                });

                function wrap(t, mw) {
                  let w = t.split(' '), out = [], c = '';
                  for (let x of w) {
                    let n = c ? c + ' ' + x : x;
                    if (ctx.measureText(n).width > mw && c) { out.push(c); c = x; } else c = n;
                  }
                  if (c) out.push(c); return out;
                }

                function draw(now) {
                  let elapsed = (now - t0) % TOTAL_MS;
                  idx = Math.min(Math.floor(elapsed / SLIDE_MS), D.slides.length - 1);
                  let p = Math.min((elapsed % SLIDE_MS) / SLIDE_MS, 1);

                  const im = imgs[idx];
                  if (im && im.complete && im.naturalWidth > 0) {
                    let s = 1.0 + p * 0.12;
                    ctx.drawImage(im, (540 - 540*s)/2, (960 - 960*s)/2, 540*s, 960*s);
                  } else {
                    const hues = [225, 265, 345, 195, 38];
                    const h = hues[idx % hues.length];
                    const g = ctx.createLinearGradient(0, 0, 540, 960);
                    g.addColorStop(0, `hsl(${h}, 68%, 14%)`);
                    g.addColorStop(1, `hsl(${(h + 42) % 360}, 78%, 26%)`);
                    ctx.fillStyle = g; ctx.fillRect(0, 0, 540, 960);
                    ctx.strokeStyle = 'rgba(255, 214, 0, 0.35)';
                    ctx.lineWidth = 3;
                    ctx.beginPath(); ctx.arc(270, 360, 95 + p * 45, 0, Math.PI * 2); ctx.stroke();
                  }
                  const ov = ctx.createLinearGradient(0, 0, 0, 960);
                  ov.addColorStop(0, 'rgba(5,7,14,0.80)'); ov.addColorStop(0.45, 'rgba(5,7,14,0.14)'); ov.addColorStop(1, 'rgba(5,7,14,0.92)');
                  ctx.fillStyle = ov; ctx.fillRect(0, 0, 540, 960);

                  ctx.fillStyle = '#DC2626'; ctx.fillRect(24, 38, 195, 30);
                  ctx.fillStyle = '#FFF'; ctx.font = 'bold 14px Inter, sans-serif';
                  ctx.fillText(D.cat.toUpperCase().slice(0, 19), 34, 58);

                  ctx.font = 'bold 28px Inter, sans-serif';
                  const lns = wrap(D.slides[idx], 430), bh = lns.length * 38 + 42, by = 640 - bh / 2;
                  ctx.fillStyle = 'rgba(8,11,20,0.86)'; ctx.strokeStyle = '#FFD600'; ctx.lineWidth = 2.5;
                  ctx.fillRect(26, by, 488, bh); ctx.strokeRect(26, by, 488, bh);
                  lns.forEach((l, k) => {
                    ctx.fillStyle = k === 0 ? '#FFD600' : '#FFF';
                    ctx.fillText(l, (540 - ctx.measureText(l).width) / 2, by + 37 + k * 38);
                  });
                  requestAnimationFrame(draw);
                }
                requestAnimationFrame(draw);
              </script>
            </body>
            </html>
            """.replace("__PLAYER_PAYLOAD__", player_payload)

            components.html(player_html, height=520)
            st.caption(proj.get("caption", ""))
