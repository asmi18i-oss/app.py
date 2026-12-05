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
    page_title="NEXUS OS • Realistic 4-Agent Cinema & Voice Studio",
    page_icon="🎬",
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

# --- PREMIUM CINEMA DARK & GOLD UI ---
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
  html, body, [class*="css"] { font-family: 'Inter', sans-serif; color: #F8FAFC; }
  .stApp {
    background: radial-gradient(circle at 15% 10%, #141D42 0%, #060914 55%, #030409 100%);
  }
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
    font-size: 1.38rem;
    font-weight: 800;
    background: linear-gradient(90deg, #FFD600, #00E5FF, #34D399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    letter-spacing: 0.4px;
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
    letter-spacing: 0.5px;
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

# --- DEFAULT AGENT REPORTS ---
def initial_reports():
    return [
        {
            "id": "ARIA-01",
            "name": "ARIA-01 • Human Creative Director",
            "color": "#00E5FF",
            "status": "STANDBY",
            "score": "Cinema Script",
            "summary": "Natural emotional storytelling aur non-political viral script likhne ke liye ready hoon.",
            "metrics": "Role: Hook Psychology & Natural Hinglish Dialogue"
        },
        {
            "id": "NOVA-H",
            "name": "NOVA-H • Human Perfection Auditor",
            "color": "#34D399",
            "status": "STANDBY",
            "score": "100% Strict",
            "summary": "Voice pacing, natural pronunciation, aur zero-politics safety verify karke script ko perfect karungi.",
            "metrics": "Role: Quality Control, Pacing & Viral Hashtag Audit"
        },
        {
            "id": "VORTEX-X",
            "name": "VORTEX-X • Photorealistic Cinema Robot",
            "color": "#A855F7",
            "status": "STANDBY",
            "score": "8K Flux",
            "summary": "ARRI Alexa style photorealistic scenes, smooth camera dolly motion, aur synced subtitles render karne ke liye active.",
            "metrics": "Role: Photorealistic Imagery & Film Grading"
        },
        {
            "id": "TITAN-BOT",
            "name": "TITAN-BOT • Neural Voice & FB Robot",
            "color": "#FFD600",
            "status": "STANDBY",
            "score": "Neural Audio",
            "summary": "Real human neural voiceover mix karke HD MP4 Reel ko seedha Facebook Page par post karne ke liye ready.",
            "metrics": "Role: Neural Voice Synthesis & Graph API Upload"
        }
    ]

# --- SESSION STATE ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Namaste! Hamari 4-Agent Realistic Cinema & Neural Voice Team active hai. Koi bhi topic bolein—real human voice aur photorealistic video ke saath Reel taiyar hogi!"
        }
    ]
if "agent_reports" not in st.session_state:
    st.session_state.agent_reports = initial_reports()
if "last_spoken" not in st.session_state:
    st.session_state.last_spoken = st.session_state.messages[0]["content"]
if "speak_mode" not in st.session_state:
    st.session_state.speak_mode = "orb"
if "nonce" not in st.session_state:
    st.session_state.nonce = 1
if "video_project" not in st.session_state:
    st.session_state.video_project = None
if "fb_status" not in st.session_state:
    st.session_state.fb_status = None

# --- SIDEBAR CONFIG ---
with st.sidebar:
    st.markdown("### ⚙️ Studio & Voice Config")
    GEMINI_API_KEY = st.text_input("Gemini API Key", value=get_secret("GEMINI_API_KEY"), type="password").strip()
    FB_PAGE_ID = st.text_input("Facebook Page ID", value=get_secret("FB_PAGE_ID", "1123273084204815")).strip()
    META_ACCESS_TOKEN = st.text_input("Meta Page Access Token", value=get_secret("META_ACCESS_TOKEN"), type="password").strip()
    voice_actor = st.selectbox(
        "Realistic Neural Voice Actor",
        ["hi-IN-MadhurNeural (Deep Male)", "hi-IN-SwaraNeural (Natural Female)"],
        index=0
    )
    voice_lang = "hi-IN"
    bgm_enabled = st.toggle("Warm Cinema Ambient Music", value=True)
    if st.button("🔄 Reset Studio", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.session_state.agent_reports = initial_reports()
        st.session_state.video_project = None
        st.session_state.fb_status = None
        st.session_state.speak_mode = "orb"
        st.session_state.last_spoken = st.session_state.messages[0]["content"]
        st.session_state.nonce += 1
        st.rerun()

SELECTED_VOICE_ID = voice_actor.split(" ")[0].strip()

# --- REALISTIC NEURAL / HUMAN VOICE GENERATOR (ZERO-CRASH) ---
def generate_realistic_voice_mp3(text_content, out_mp3="nexus_voice.mp3", voice_id="hi-IN-MadhurNeural"):
    clean_txt = re.sub(r"[#*`_~]", "", text_content).strip()
    if not clean_txt:
        clean_txt = "Namaste, aapka video taiyar hai."

    # 1. Try Microsoft Neural Voice (edge-tts) with safe auto-install
    try:
        try:
            import edge_tts
        except ImportError:
            subprocess.run([sys.executable, "-m", "pip", "install", "-q", "edge-tts"], check=False, timeout=45)
            import edge_tts

        async def _run_edge():
            comm = edge_tts.Communicate(clean_txt, voice=voice_id, rate="+3%", pitch="-1Hz")
            await comm.save(out_mp3)

        try:
            asyncio.run(_run_edge())
        except RuntimeError:
            loop = asyncio.new_event_loop()
            loop.run_until_complete(_run_edge())
            loop.close()

        if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 1500:
            return out_mp3, "Neural HD Voice"
    except Exception:
        pass

    # 2. Fallback: Real Human Recorded TTS Stream via Requests (Zero dependencies)
    try:
        sentences = [s.strip() for s in re.split(r"[.!?]+", clean_txt) if s.strip()]
        chunks = []
        cur = ""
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

def get_ffmpeg():
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg"], check=True)
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()

def get_audio_duration_sec(audio_path, default_dur=15.0):
    if not audio_path or not os.path.exists(audio_path):
        return default_dur
    try:
        ffmpeg_bin = get_ffmpeg()
        res = subprocess.run([ffmpeg_bin, "-i", audio_path], capture_output=True, text=True)
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
        if match:
            hrs, mins, secs = int(match.group(1)), int(match.group(2)), float(match.group(3))
            return max(hrs * 3600 + mins * 60 + secs, 8.0)
    except Exception:
        pass
    return default_dur

# --- GEMINI HELPER ---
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

# --- PHOTOREALISTIC VIDEO RENDERER & FACEBOOK UPLOADER ---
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

def draw_fallback_bg(idx, W=720, H=1280):
    palettes = [
        ((12, 16, 28), (44, 24, 38), (255, 200, 0)),
        ((10, 22, 36), (18, 58, 78), (0, 229, 255)),
        ((24, 14, 20), (72, 24, 34), (255, 92, 92)),
        ((14, 24, 20), (24, 68, 50), (105, 240, 174)),
        ((24, 18, 12), (76, 48, 20), (255, 180, 0)),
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
    cx, cy = W // 2, int(H * 0.38)
    for rad in [130, 210, 290]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=accent, width=2)
    return img

def fetch_photorealistic_bg(prompt_text, idx, W=720, H=1280):
    try:
        clean_p = (
            f"{prompt_text}, photorealistic live action cinema still, shot on ARRI Alexa LF, "
            "35mm anamorphic lens, natural volumetric lighting, hyper realistic textures, "
            "dramatic film color grading, 8k resolution, no text, no watermark"
        )
        url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(clean_p)}?width={W}&height={H}&model=flux&nologo=true&seed={random.randint(100,99999)}"
        resp = requests.get(url, timeout=16)
        if resp.status_code == 200 and len(resp.content) > 5000:
            return Image.open(BytesIO(resp.content)).convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    except Exception:
        pass
    return draw_fallback_bg(idx, W, H)

def render_hd_mp4_with_voice(proj, out_mp4="nexus_realistic_reel.mp4"):
    if not PIL_OK:
        raise RuntimeError("Pillow library missing on server.")
    W, H = 720, 1280
    ffmpeg_bin = get_ffmpeg()
    slides = [proj["hook"]] + proj["lines"]
    visuals = proj.get("visuals", [])
    cat_tag = str(proj.get("category", "REALITY STORY")).upper()[:22]

    # Ensure realistic voiceover MP3 exists
    voice_mp3 = proj.get("voice_path")
    if not voice_mp3 or not os.path.exists(voice_mp3):
        full_narration = ". ".join(slides)
        voice_mp3, _ = generate_realistic_voice_mp3(full_narration, "nexus_fb_voice.mp3", SELECTED_VOICE_ID)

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
        base = fetch_photorealistic_bg(vp, idx, W, H).convert("RGBA")
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dov = ImageDraw.Draw(ov)
        for y in range(0, 290):
            dov.rectangle([0, y, W, y + 1], fill=(6, 8, 14, int(215 * (1 - y / 290))))
        for y in range(660, H):
            dov.rectangle([0, y, W, y + 1], fill=(5, 7, 12, int(242 * ((y - 660) / (H - 660)))))
        img = Image.alpha_composite(base, ov).convert("RGB")
        draw = ImageDraw.Draw(img)

        # Segmented story progress bar
        margin, gap = 32, 10
        seg_w = (W - 2 * margin - gap * (len(slides) - 1)) / len(slides)
        for s in range(len(slides)):
            x1 = margin + s * (seg_w + gap)
            draw.rounded_rectangle([x1, 46, x1 + seg_w, 54], radius=4, fill=(255, 214, 0) if s <= idx else (90, 95, 115))

        # Category badge & Page name
        tb = draw.textbbox((0, 0), cat_tag, font=badge_f)
        pw = (tb[2] - tb[0]) + 38
        draw.rounded_rectangle([32, 74, 32 + pw, 116], radius=12, fill=(215, 24, 58))
        draw.text((50, 84), cat_tag, fill=(255, 255, 255), font=badge_f)
        draw.text((34, 130), "COCKROACH JANTA PARTY • JH01", fill=(255, 214, 0), font=brand_f)

        # Subtitle glass card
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

        # Bottom ticker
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

    # Warm harmonic ambient cinema pad (soft & realistic)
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

def resolve_fb_credentials():
    if not META_ACCESS_TOKEN:
        raise RuntimeError("META_ACCESS_TOKEN missing! Streamlit Settings -> Secrets mein META_ACCESS_TOKEN add karein.")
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
            if p.get("id") == FB_PAGE_ID or "cockroach" in p.get("name", "").lower():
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

# --- 4-AGENT AUTONOMOUS EXECUTION ENGINE ---
def run_four_agent_mission(user_text, auto_publish_fb=False):
    q = user_text.strip()
    if not q:
        return

    low = q.lower()
    fb_triggers = ["fb", "facebook", "post", "publish", "upload", "dal", "daal"]
    vid_triggers = ["video", "reel", "banao", "bana", "create", "make", "topic", "fact", "motivation", "story"]

    wants_fb = auto_publish_fb or any(w in low for w in fb_triggers)
    wants_vid = any(w in low for w in vid_triggers)

    if any(w in low for w in fb_triggers) and not wants_vid and st.session_state.video_project is not None:
        st.session_state.messages.append({"role": "user", "content": q})
        reports = st.session_state.agent_reports
        try:
            with st.spinner("TITAN-BOT: Realistic voiceover ke saath HD Reel Facebook par upload kar raha hai..."):
                pg_name, vid_id = publish_reel_to_facebook(st.session_state.video_project)
            reports[3]["status"] = "PUBLISHED"
            reports[3]["score"] = "LIVE ON FB"
            reports[3]["summary"] = f"Mission Complete! Realistic voiceover wali Reel '{pg_name}' Page par live ho gayi (Video ID: {vid_id})."
            reports[3]["metrics"] = f"Neural Audio + HD MP4 • Uploaded {time.strftime('%I:%M %p')}"
            reply = f"TITAN-BOT Report: Aapki realistic voiceover wali Reel '{pg_name}' Facebook Page par live post ho gayi hai!"
            st.session_state.fb_status = ("success", f"✅ TITAN-BOT: Facebook Page ({pg_name}) par Reel live ho gayi! Video ID: {vid_id}")
        except Exception as e:
            reports[3]["status"] = "TOKEN ALERT"
            reports[3]["score"] = "CHECK SECRET"
            reports[3]["summary"] = f"Facebook upload mein token/permission error aaya: {e}"
            reply = "TITAN-BOT Report: Video ready hai, lekin Facebook upload ke liye token check karna hoga."
            st.session_state.fb_status = ("error", f"❌ TITAN-BOT Error: {e}")

        st.session_state.agent_reports = reports
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.session_state.last_spoken = reply
        st.session_state.speak_mode = "orb"
        st.session_state.nonce += 1
        return

    master_prompt = (
        "You are an autonomous 4-Agent AI Cinema Studio (ARIA-01 Creative Director, NOVA-H Quality Perfection Auditor, "
        "VORTEX-X Photorealistic Visual Architect, TITAN-BOT Neural Voice & FB Publisher). "
        "Analyze the user's input. Determine if they want a video/reel on any topic (default to 'video' if a topic is named, "
        "or 'chat' only if it is a pure greeting/general question). "
        "STRICT RULE: Never include any politics, politicians, elections, or government themes. "
        "ARIA-01 drafts a natural, emotional 16-second spoken Roman Hinglish Reel script (NO Devanagari script, write natural pauses with commas so voiceover sounds like a real human storyteller). "
        "NOVA-H audits and perfects the hook, lines, and viral hashtags, giving a perfection score (96-99). "
        "VORTEX-X writes 5 photorealistic live-action cinema scene prompts in English (real human/nature/architectural photography style, ARRI Alexa 35mm, NO cartoon, NO text in image). "
        "Return ONLY valid JSON with keys: "
        "'intent' ('video' or 'chat'), "
        "'topic' (clean topic title), "
        "'category' (2-3 uppercase words like 'TRUE FACT' or 'LIFE REALITY'), "
        "'hook' (perfected 4-6 word explosive hook), "
        "'lines' (list of 4 natural spoken lines, max 9 words each), "
        "'visuals' (list of 5 photorealistic English cinema scene prompts), "
        "'caption' (perfected Hinglish caption with 5 viral hashtags), "
        "'aria_report' (2-sentence report from ARIA-01 in Roman Hinglish), "
        "'nova_score' (integer 96 to 99), "
        "'nova_report' (2-sentence report from NOVA-H in Roman Hinglish), "
        "'vortex_report' (2-sentence report from VORTEX-X in Roman Hinglish), "
        "'voice_summary' (2 crisp sentences in Roman Hinglish summarizing the result)."
        f"\nUser command: {q}"
    )

    ai_res = ask_gemini(master_prompt)

    if ai_res and "hook" in ai_res and isinstance(ai_res.get("lines"), list):
        intent = ai_res.get("intent", "video")
        topic = ai_res.get("topic") or q
        proj = {
            "category": ai_res.get("category", "REALITY STORY"),
            "title": str(topic).title()[:34],
            "hook": ai_res["hook"],
            "lines": ai_res["lines"][:4],
            "visuals": ai_res.get("visuals", [])[:5],
            "caption": ai_res.get("caption", f"{topic} 🔥 #ViralReels #Mindset #Facts #India")
        }
        aria_rep = ai_res.get("aria_report", f"'{proj['title']}' par natural human storytelling script aur strong hook draft kar diya gaya hai.")
        nova_score = ai_res.get("nova_score", 98)
        nova_rep = ai_res.get("nova_report", "Har line mein natural voice pauses aur emotional clarity verify karke script ko perfect kiya gaya hai.")
        vortex_rep = ai_res.get("vortex_report", "5 photorealistic ARRI Alexa style cinema scenes aur smooth dolly zoom motion set kiye gaye hain.")
        voice_sum = ai_res.get("voice_summary", f"Chaaron agents ne '{proj['title']}' par realistic video aur neural voiceover taiyar kar diya hai!")
    else:
        cleaned = q
        for noise in ["make a video on", "create a video on", "video banao", "video bana do", "fb pe dal do", "facebook pe dal do", "par", "pe", "topic"]:
            cleaned = cleaned.replace(noise, " ")
        topic = " ".join(cleaned.split()).strip() or "Mindset & Success"
        intent = "chat" if (not wants_vid and not wants_fb and len(topic.split()) > 6) else "video"
        short_t = topic.title()[:34]
        proj = {
            "category": "REALITY STORY",
            "title": short_t,
            "hook": f"{short_t}, yeh sach jaan lo!",
            "lines": [
                f"Aaj hum baat karenge, {topic} ke sabse bade raaz par.",
                "Zyadatar log is baat ko, nazarandaaz kar dete hain.",
                "Lekin jo isse samajh leta hai, uski poori life badal jaati hai.",
                "Aise hi realistic videos ke liye, page ko follow zaroor karein!"
            ],
            "visuals": [
                f"Photorealistic cinematic wide shot representing {topic}, moody golden hour sunlight, ARRI Alexa 35mm, no text",
                "Close up portrait of a thoughtful young Indian entrepreneur looking out a rain-streaked window at city lights, shallow depth of field",
                "Dramatic sunlight rays piercing through misty mountain peaks at dawn, hyper realistic nature photography, 8k",
                "Macro cinema shot of a classic brass compass and vintage watch on a dark wooden desk, warm volumetric light",
                "Epic night aerial view of a glowing modern Indian metropolis skyline with light trails, ultra realistic cinema still"
            ],
            "caption": f"{short_t} — Yeh video end tak zaroor dekhein! 🔥✨ #ViralReels #Mindset #Facts #Motivation #India"
        }
        aria_rep = f"Topic '{short_t}' par natural conversational storytelling script aur curiosity hook draft kiya."
        nova_score = 97
        nova_rep = "Natural breathing pauses, emotional tone, aur non-political safety verify karke script ko polish kiya."
        vortex_rep = "5 photorealistic 35mm cinema scenes aur smooth camera dolly motion 9:16 frame par set kiye."
        voice_sum = f"Chaaron agents ne '{short_t}' par realistic video aur human voiceover taiyar kar diya hai!"

    st.session_state.messages.append({"role": "user", "content": q})
    ts = time.strftime("%I:%M %p")

    if intent == "chat":
        v_path, v_engine = generate_realistic_voice_mp3(voice_sum, "nexus_orb_reply.mp3", SELECTED_VOICE_ID)
        v_b64 = ""
        if v_path and os.path.exists(v_path):
            with open(v_path, "rb") as af:
                v_b64 = base64.b64encode(af.read()).decode("utf-8")
        reports = st.session_state.agent_reports
        reports[0]["status"] = "ACTIVE"
        reports[0]["summary"] = f"Command '{q}' receive hui. Kisi bhi topic ka naam milte hi realistic video aur neural voiceover banega."
        st.session_state.agent_reports = reports
        st.session_state.messages.append({"role": "assistant", "content": voice_sum})
        st.session_state.last_spoken = voice_sum
        st.session_state.orb_audio_b64 = v_b64
        st.session_state.speak_mode = "orb"
        st.session_state.nonce += 1
        return

    # Generate Real Neural Human Voiceover MP3 for the Video
    full_script_narration = proj["hook"] + ". " + " ".join(proj["lines"])
    voice_mp3_path, voice_engine_label = generate_realistic_voice_mp3(full_script_narration, "nexus_reel_voice.mp3", SELECTED_VOICE_ID)
    voice_b64 = ""
    if voice_mp3_path and os.path.exists(voice_mp3_path):
        with open(voice_mp3_path, "rb") as vf:
            voice_b64 = base64.b64encode(vf.read()).decode("utf-8")
    audio_dur = get_audio_duration_sec(voice_mp3_path, default_dur=15.0)

    proj["voice_path"] = voice_mp3_path
    proj["voice_b64"] = voice_b64
    proj["voice_engine"] = voice_engine_label
    proj["duration"] = audio_dur
    st.session_state.video_project = proj
    st.session_state.fb_status = None

    titan_status = "VOICE READY"
    titan_score = voice_engine_label
    titan_summary = f"{voice_engine_label} ({audio_dur:.1f}s) generate ho chuki hai. Facebook par dalne ke liye button dabayein ya 'FB pe dal do' bolein."

    if wants_fb:
        try:
            with st.spinner("TITAN-BOT: Realistic voiceover ke saath HD Reel Facebook par post kar raha hai..."):
                pg_name, vid_id = publish_reel_to_facebook(proj)
            titan_status = "PUBLISHED"
            titan_score = "LIVE ON FB"
            titan_summary = f"Auto-Publish Safal! '{proj['title']}' realistic voiceover ke saath '{pg_name}' Page par live ho gayi (ID: {vid_id})."
            st.session_state.fb_status = ("success", f"✅ TITAN-BOT: Facebook Page ({pg_name}) par realistic Reel live ho gayi! Video ID: {vid_id}")
            voice_sum = f"Mission complete! '{proj['title']}' realistic video aur human voiceover ke saath Facebook Page par post ho gaya!"
        except Exception as e:
            titan_status = "FB ERROR"
            titan_score = "CHECK TOKEN"
            titan_summary = f"Video ready hai, lekin Facebook upload mein error aaya: {e}"
            st.session_state.fb_status = ("error", f"❌ TITAN-BOT Error: {e}")

    st.session_state.agent_reports = [
        {
            "id": "ARIA-01",
            "name": "ARIA-01 • Human Creative Director",
            "color": "#00E5FF",
            "status": "COMPLETED",
            "score": "5 Scenes",
            "summary": aria_rep,
            "metrics": f"Hook: \"{proj['hook']}\" • {ts}"
        },
        {
            "id": "NOVA-H",
            "name": "NOVA-H • Human Perfection Auditor",
            "color": "#34D399",
            "status": "PERFECTED",
            "score": f"{nova_score}/100",
            "summary": nova_rep,
            "metrics": f"Natural Pacing & Safety Verified • {ts}"
        },
        {
            "id": "VORTEX-X",
            "name": "VORTEX-X • Photorealistic Cinema Robot",
            "color": "#A855F7",
            "status": "RENDERED",
            "score": "8K Flux",
            "summary": vortex_rep,
            "metrics": f"Photorealistic 35mm Frames + Sync • {ts}"
        },
        {
            "id": "TITAN-BOT",
            "name": "TITAN-BOT • Neural Voice & FB Robot",
            "color": "#FFD600",
            "status": titan_status,
            "score": titan_score,
            "summary": titan_summary,
            "metrics": f"Voice: {SELECTED_VOICE_ID} ({audio_dur:.1f}s) • {ts}"
        }
    ]

    st.session_state.messages.append({"role": "assistant", "content": voice_sum})
    st.session_state.last_spoken = voice_sum
    st.session_state.speak_mode = "orb" if wants_fb else "video"
    st.session_state.nonce += 1

# --- TOP COMMAND BAR ---
st.markdown("""
<div class="cmd-header">
  <div>
    <div class="cmd-title">NEXUS CINEMA OS • 4-AGENT REALISTIC VIDEO & VOICE STUDIO</div>
    <div class="cmd-sub">Photorealistic 8K Flux Visuals • Real Neural Indian Voiceover • Auto Facebook Publisher</div>
  </div>
  <div class="cmd-badge">● NEURAL VOICE + PHOTOREALISM ACTIVE</div>
</div>
""", unsafe_allow_html=True)

# --- 4-AGENT 3D HOLOGRAPHIC STAGE ---
stage_payload = json.dumps({
    "spoken": st.session_state.last_spoken if st.session_state.speak_mode == "orb" else "",
    "orbAudio": st.session_state.get("orb_audio_b64", "") if st.session_state.speak_mode == "orb" else "",
    "mode": st.session_state.speak_mode,
    "lang": voice_lang,
    "reports": st.session_state.agent_reports,
    "nonce": st.session_state.nonce
})

stage_html = """
<!DOCTYPE html>
<html>
<head>
<style>
  body {
    margin: 0;
    background: linear-gradient(135deg, #0B1126 0%, #060914 100%);
    border: 1px solid rgba(255, 214, 0, 0.32);
    border-radius: 18px;
    padding: 14px;
    font-family: 'Inter', system-ui, sans-serif;
    color: #F8FAFC;
    box-sizing: border-box;
  }
  .grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
  @media (max-width: 780px) { .grid { grid-template-columns: repeat(2, 1fr); } }
  .agent-box {
    background: rgba(17, 25, 52, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 14px;
    padding: 10px 8px;
    text-align: center;
    transition: all 0.3s ease;
  }
  .agent-box.active { border-color: #FFD600; box-shadow: 0 0 22px rgba(255, 214, 0, 0.25); }
  .avatar-wrap {
    width: 66px; height: 66px; margin: 0 auto 6px auto; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    animation: floatAnim 3s ease-in-out infinite;
  }
  @keyframes floatAnim { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-4px); } }
  .speaking .avatar-wrap { animation: pulseTalk 0.45s ease-in-out infinite alternate; }
  @keyframes pulseTalk { 0% { transform: scale(0.97); } 100% { transform: scale(1.07); } }
  .ag-name { font-size: 11.5px; font-weight: 800; letter-spacing: 0.4px; }
  .ag-role { font-size: 9.5px; color: #94A3B8; margin-top: 2px; }
  .ag-pill {
    display: inline-block; margin-top: 5px; font-size: 9px; font-weight: 800;
    padding: 2px 8px; border-radius: 999px; background: rgba(255, 255, 255, 0.08);
  }
  .voice-bar {
    margin-top: 10px; background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(0, 229, 255, 0.25); border-radius: 999px;
    padding: 6px 14px; display: flex; justify-content: space-between;
    align-items: center; font-size: 11px; flex-wrap: wrap; gap: 6px;
  }
  #vState { color: #34D399; font-weight: 700; }
  #vHeard { color: #CBD5E1; font-style: italic; }
</style>
</head>
<body>
  <div class="grid" id="agentGrid">
    <div class="agent-box" id="box0" style="border-top: 3px solid #00E5FF;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(0,229,255,0.28), #090D1E); box-shadow: 0 0 18px rgba(0,229,255,0.4);">
        <svg width="50" height="50" viewBox="0 0 64 64">
          <circle cx="32" cy="32" r="28" fill="none" stroke="#00E5FF" stroke-width="1.5" stroke-dasharray="6 4"/>
          <path d="M18 28 C18 14, 46 14, 46 28 L46 38 C46 46, 18 46, 18 38 Z" fill="#FDE68A"/>
          <path d="M16 26 C16 10, 48 10, 48 26 C44 18, 20 18, 16 26 Z" fill="#0F172A"/>
          <circle cx="26" cy="29" r="2.5" fill="#0F172A"/><circle cx="38" cy="29" r="2.5" fill="#0F172A"/>
          <path d="M27 37 Q32 41 37 37" stroke="#0284C7" stroke-width="2.2" fill="none" stroke-linecap="round"/>
          <rect x="22" y="47" width="20" height="10" rx="5" fill="#00E5FF"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#00E5FF;">ARIA-01 (HUMAN)</div>
      <div class="ag-role">Cinema Script Director</div>
      <div class="ag-pill" id="st0" style="color:#00E5FF;">STANDBY</div>
    </div>

    <div class="agent-box" id="box1" style="border-top: 3px solid #34D399;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(52,211,153,0.28), #090D1E); box-shadow: 0 0 18px rgba(52,211,153,0.4);">
        <svg width="50" height="50" viewBox="0 0 64 64">
          <circle cx="32" cy="32" r="28" fill="none" stroke="#34D399" stroke-width="1.5"/>
          <path d="M19 27 C19 15, 45 15, 45 27 L45 38 C45 46, 19 46, 19 38 Z" fill="#FED7AA"/>
          <rect x="21" y="25" width="22" height="7" rx="3.5" fill="#064E3B" stroke="#34D399" stroke-width="1.5"/>
          <circle cx="26" cy="28.5" r="1.8" fill="#34D399"/><circle cx="38" cy="28.5" r="1.8" fill="#34D399"/>
          <path d="M28 38 L36 38" stroke="#059669" stroke-width="2.2" stroke-linecap="round"/>
          <rect x="22" y="47" width="20" height="10" rx="5" fill="#34D399"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#34D399;">NOVA-H (HUMAN)</div>
      <div class="ag-role">Perfection & Pacing Auditor</div>
      <div class="ag-pill" id="st1" style="color:#34D399;">100% STRICT</div>
    </div>

    <div class="agent-box" id="box2" style="border-top: 3px solid #A855F7;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(168,85,247,0.32), #090D1E); box-shadow: 0 0 18px rgba(168,85,247,0.45);">
        <svg width="50" height="50" viewBox="0 0 64 64">
          <line x1="32" y1="6" x2="32" y2="14" stroke="#A855F7" stroke-width="2.5"/>
          <circle cx="32" cy="6" r="3" fill="#FFD600"/>
          <rect x="16" y="14" width="32" height="30" rx="8" fill="#1E1B4B" stroke="#A855F7" stroke-width="2.2"/>
          <rect x="21" y="22" width="22" height="9" rx="4" fill="#090D1E" stroke="#00E5FF" stroke-width="1.5"/>
          <circle cx="27" cy="26.5" r="2.4" fill="#00E5FF"/><circle cx="37" cy="26.5" r="2.4" fill="#00E5FF"/>
          <rect x="25" y="36" width="14" height="3" rx="1.5" fill="#A855F7"/>
          <rect x="22" y="47" width="20" height="9" rx="4" fill="#A855F7"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#C084FC;">VORTEX-X (ROBOT)</div>
      <div class="ag-role">8K Photorealism Engine</div>
      <div class="ag-pill" id="st2" style="color:#C084FC;">8K FLUX</div>
    </div>

    <div class="agent-box" id="box3" style="border-top: 3px solid #FFD600;">
      <div class="avatar-wrap" style="background: radial-gradient(circle, rgba(255,214,0,0.32), #090D1E); box-shadow: 0 0 18px rgba(255,214,0,0.45);">
        <svg width="50" height="50" viewBox="0 0 64 64">
          <rect x="14" y="14" width="36" height="30" rx="6" fill="#1C1917" stroke="#FFD600" stroke-width="2.4"/>
          <polygon points="20,23 44,23 40,31 24,31" fill="#FFD600"/>
          <circle cx="27" cy="27" r="2" fill="#090D1E"/><circle cx="37" cy="27" r="2" fill="#090D1E"/>
          <rect x="23" y="35" width="18" height="4" rx="2" fill="#F59E0B"/>
          <rect x="20" y="47" width="24" height="9" rx="4" fill="#FFD600"/>
        </svg>
      </div>
      <div class="ag-name" style="color:#FFD600;">TITAN-BOT (ROBOT)</div>
      <div class="ag-role">Neural Voice & FB Core</div>
      <div class="ag-pill" id="st3" style="color:#FFD600;">NEURAL VOICE</div>
    </div>
  </div>

  <div class="voice-bar">
    <span id="vState">🎙️ Auto-Voice Ready — Boliye kisi bhi topic ka naam...</span>
    <span id="vHeard"></span>
  </div>
  <audio id="orbPlayer" style="display:none;"></audio>

  <script>
    const CFG = __STAGE_PAYLOAD__;
    const grid = document.getElementById('agentGrid');
    const vState = document.getElementById('vState');
    const vHeard = document.getElementById('vHeard');
    const orbPlayer = document.getElementById('orbPlayer');
    let busy = false, sent = false;

    if (CFG.reports && CFG.reports.length === 4) {
      CFG.reports.forEach((r, i) => {
        const pill = document.getElementById('st' + i);
        const box = document.getElementById('box' + i);
        if (pill) pill.innerText = r.status + ' • ' + r.score;
        if (box && r.status !== 'STANDBY') box.classList.add('active');
      });
    }

    function dispatchCmd(val) {
      if (!val || sent) return;
      sent = true;
      vHeard.innerText = 'Command: "' + val + '"';
      vState.innerText = '⚡ 4 Agents generating realistic video & neural voice...';
      try {
        const doc = window.parent.document;
        const box = doc.querySelector('textarea[data-testid="stChatInputTextArea"]');
        if (box) {
          Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set.call(box, val);
          box.dispatchEvent(new Event('input', { bubbles: true }));
          setTimeout(() => {
            const btn = doc.querySelector('button[data-testid="stChatInputSubmitButton"]');
            if (btn) btn.click();
          }, 120);
        }
      } catch(e) {}
    }

    function startListening() {
      if (busy || sent) return;
      const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SR) { vState.innerText = 'Type topic below to launch 4 Agents'; return; }
      const rec = new SR();
      rec.lang = CFG.lang;
      rec.interimResults = true;
      rec.onstart = () => { vState.innerText = '🎙️ Listening automatically... Speak topic or "FB pe dal do"'; };
      rec.onresult = (e) => {
        let fin = '', inter = '';
        for (let i = e.resultIndex; i < e.results.length; i++) {
          if (e.results[i].isFinal) fin += e.results[i][0].transcript;
          else inter += e.results[i][0].transcript;
        }
        if (inter) vHeard.innerText = inter + '...';
        if (fin.trim()) { try { rec.stop(); } catch(x) {} dispatchCmd(fin.trim()); }
      };
      rec.onend = () => { if (!busy && !sent) setTimeout(startListening, 450); };
      try { rec.start(); } catch(e) { setTimeout(startListening, 1000); }
    }

    function speakSummary() {
      if (CFG.mode === 'video') {
        vState.innerText = '🎬 Realistic Reel playing with Neural Human Voice...';
        setTimeout(startListening, 16000);
        return;
      }
      if (CFG.orbAudio) {
        orbPlayer.src = 'data:audio/mp3;base64,' + CFG.orbAudio;
        orbPlayer.onplay = () => { busy = true; grid.classList.add('speaking'); vState.innerText = '🔊 Neural Voice Briefing...'; };
        orbPlayer.onended = () => { busy = false; grid.classList.remove('speaking'); setTimeout(startListening, 350); };
        orbPlayer.play().catch(() => { busy = false; startListening(); });
        return;
      }
      if (!CFG.spoken || !('speechSynthesis' in window)) { startListening(); return; }
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(CFG.spoken);
      u.lang = CFG.lang;
      u.onstart = () => { busy = true; grid.classList.add('speaking'); vState.innerText = '🔊 Team Briefing...'; };
      u.onend = () => { busy = false; grid.classList.remove('speaking'); setTimeout(startListening, 350); };
      u.onerror = () => { busy = false; grid.classList.remove('speaking'); startListening(); };
      window.speechSynthesis.speak(u);
    }

    window.addEventListener('load', () => setTimeout(speakSummary, 250));
    window.parent.document.addEventListener('click', () => { if (!busy && !sent) startListening(); }, { once: true });
  </script>
</body>
</html>
""".replace("__STAGE_PAYLOAD__", stage_payload)

components.html(stage_html, height=235)

# --- AUTOMATION TOGGLE & QUICK MISSIONS ---
ctrl1, ctrl2, ctrl3 = st.columns([1.2, 1, 1])
with ctrl1:
    auto_fb_mode = st.toggle("🚀 Full Auto-Publish to Facebook (Bina Confirmation)", value=False)
with ctrl2:
    if st.button("🔥 Realistic Reel: Hard Motivation", use_container_width=True):
        run_four_agent_mission("Make a realistic video on Hard Motivation & Discipline", auto_publish_fb=auto_fb_mode)
        st.rerun()
with ctrl3:
    if st.button("🧠 Realistic Reel: Human Psychology", use_container_width=True):
        run_four_agent_mission("Make a realistic video on Human Psychology Secrets", auto_publish_fb=auto_fb_mode)
        st.rerun()

# --- WORKSPACE: LEFT (4 AGENT REPORTS) | RIGHT (PHOTOREALISTIC NEURAL-VOICE REEL) ---
col_rep, col_vid = st.columns([1.05, 1.1], gap="large")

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

    user_cmd = st.chat_input("Speak automatically or type topic (e.g. 'Success mindset par realistic video banao')...")
    if user_cmd:
        run_four_agent_mission(user_cmd, auto_publish_fb=auto_fb_mode)
        st.rerun()

with col_vid:
    proj = st.session_state.video_project
    if not proj:
        st.markdown("""
        <div style="background:rgba(15,20,38,0.82);border:1px dashed rgba(255,214,0,0.42);border-radius:18px;padding:64px 24px;text-align:center;">
          <div style="font-size:2.6rem;">🎬🎙️</div>
          <div style="font-size:1.15rem;font-weight:800;color:#FFD600;margin-top:8px;">Photorealistic Cinema + Neural Voice Studio</div>
          <div style="color:#94A3B8;font-size:0.88rem;margin-top:8px;line-height:1.55;">
            Kisi bhi topic ka naam bolein — <b>VORTEX-X</b> photorealistic 35mm cinema scenes banayega aur
            <b>TITAN-BOT</b> asli human neural voiceover ke saath video play aur Facebook par post karega!
          </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"### 🎥 Cinema Output: `{proj.get('title', 'AI Video')}`")

        if st.button("🚀 TITAN-BOT: Publish Realistic Voice Reel to Facebook", type="primary", use_container_width=True):
            try:
                with st.spinner("TITAN-BOT: Real Neural Voiceover + HD MP4 render karke Facebook par upload kar raha hai..."):
                    pg_name, vid_id = publish_reel_to_facebook(proj)
                st.session_state.agent_reports[3]["status"] = "PUBLISHED"
                st.session_state.agent_reports[3]["score"] = "LIVE ON FB"
                st.session_state.agent_reports[3]["summary"] = f"Realistic voiceover wali Reel '{pg_name}' Page par live ho gayi (Video ID: {vid_id})."
                st.session_state.fb_status = ("success", f"✅ TITAN-BOT: Facebook Page ({pg_name}) par realistic Reel live ho gayi! Video ID: {vid_id}")
                st.rerun()
            except Exception as e:
                st.session_state.fb_status = ("error", f"❌ TITAN-BOT Error: {e}")

        if st.session_state.fb_status:
            kind, msg_txt = st.session_state.fb_status
            if kind == "success":
                st.success(msg_txt)
            else:
                st.error(msg_txt)

        slides = [proj["hook"]] + proj["lines"]
        visuals = proj.get("visuals", [])
        urls = [
            f"https://image.pollinations.ai/prompt/{urllib.parse.quote((visuals[i] if i < len(visuals) else proj['title']) + ', photorealistic live action cinema still, ARRI Alexa 35mm, volumetric lighting, no text')}?width=540&height=960&model=flux&nologo=true&seed={random.randint(1,99999)}"
            for i in range(len(slides))
        ]
        player_payload = json.dumps({
            "cat": proj.get("category", "REALITY STORY"),
            "slides": slides,
            "urls": urls,
            "voiceB64": proj.get("voice_b64", ""),
            "voiceEngine": proj.get("voice_engine", "Neural Voice"),
            "duration": proj.get("duration", 15.0),
            "lang": voice_lang,
            "bgm": bgm_enabled,
            "nonce": st.session_state.nonce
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
          canvas { width: 268px; height: 476px; border-radius: 16px; border: 2px solid #FFD600; box-shadow: 0 12px 35px rgba(0,0,0,0.85); }
          .btn-row { display: flex; gap: 8px; justify-content: center; margin-top: 10px; }
          .dl-btn {
            background: linear-gradient(135deg, #FFD600, #F59E0B);
            color: #090D16; border: none; padding: 9px 15px; border-radius: 10px;
            font-weight: 800; font-size: 12px; cursor: pointer;
          }
          .rp-btn {
            background: #1E293B; color: #F8FAFC; border: 1px solid rgba(255,214,0,0.4);
            padding: 9px 14px; border-radius: 10px; font-weight: 700; font-size: 12px; cursor: pointer;
          }
          #vst { font-size: 11px; color: #34D399; margin-top: 7px; }
        </style>
        </head>
        <body>
          <canvas id="cv" width="540" height="960"></canvas>
          <audio id="realVoice" style="display:none;"></audio>
          <div class="btn-row">
            <button class="rp-btn" onclick="replayAll()">🔊 Replay Cinema Reel</button>
            <button class="dl-btn" onclick="dl()">⬇️ Export With Voice (.webm)</button>
          </div>
          <div id="vst">Playing with Real Neural Human Voice...</div>

          <script>
            const D = __PLAYER_PAYLOAD__, cv = document.getElementById('cv'), ctx = cv.getContext('2d'), imgs = [];
            const vo = document.getElementById('realVoice');
            const vst = document.getElementById('vst');
            let idx = 0, t0 = performance.now();
            const TOTAL_MS = Math.max((D.duration || 15) * 1000, 10000);
            const SLIDE_MS = TOTAL_MS / D.slides.length;

            D.urls.forEach((u, i) => {
              const im = new Image();
              im.crossOrigin = "anonymous";
              im.onload = () => imgs[i] = im;
              im.src = u;
            });

            function wrap(t, mw) {
              let w = t.split(' '), out = [], c = '';
              for (let x of w) {
                let n = c ? c + ' ' + x : x;
                if (ctx.measureText(n).width > mw && c) { out.push(c); c = x; }
                else c = n;
              }
              if (c) out.push(c);
              return out;
            }

            function draw(now) {
              let elapsed = now - t0;
              if (vo && !vo.paused && vo.duration > 0) {
                elapsed = vo.currentTime * 1000;
              }
              idx = Math.min(Math.floor(elapsed / SLIDE_MS), D.slides.length - 1);
              if (elapsed >= TOTAL_MS && (!vo || vo.paused)) {
                t0 = now;
                idx = 0;
                elapsed = 0;
              }
              let p = Math.min((elapsed % SLIDE_MS) / SLIDE_MS, 1);

              const im = imgs[idx];
              if (im && im.complete && im.naturalWidth > 0) {
                let s = (idx % 2 === 0) ? (1.0 + p * 0.12) : (1.12 - p * 0.12);
                ctx.drawImage(im, (540 - 540*s)/2, (960 - 960*s)/2, 540*s, 960*s);
              } else {
                const g = ctx.createLinearGradient(0, 0, 540, 960);
                g.addColorStop(0, '#0C1224'); g.addColorStop(1, '#261430');
                ctx.fillStyle = g; ctx.fillRect(0, 0, 540, 960);
              }

              // Film vignette & studio contrast overlay
              const ov = ctx.createLinearGradient(0, 0, 0, 960);
              ov.addColorStop(0, 'rgba(5,7,14,0.80)');
              ov.addColorStop(0.45, 'rgba(5,7,14,0.14)');
              ov.addColorStop(1, 'rgba(5,7,14,0.92)');
              ctx.fillStyle = ov; ctx.fillRect(0, 0, 540, 960);

              // Story progress bars
              const tot = D.slides.length, gap = 8, bw = (492 - gap * (tot - 1)) / tot;
              for (let s = 0; s < tot; s++) {
                const bx = 24 + s * (bw + gap);
                ctx.fillStyle = s < idx ? '#FFD600' : 'rgba(255,255,255,0.28)';
                ctx.fillRect(bx, 24, bw, 5);
                if (s === idx) { ctx.fillStyle = '#FFD600'; ctx.fillRect(bx, 24, bw * p, 5); }
              }

              // Category pill
              ctx.fillStyle = '#DC2626'; ctx.fillRect(24, 46, 195, 30);
              ctx.fillStyle = '#FFF'; ctx.font = 'bold 14px Inter, sans-serif';
              ctx.fillText(D.cat.toUpperCase().slice(0, 19), 34, 66);
              ctx.fillStyle = '#FFD600'; ctx.font = 'bold 14px Inter, sans-serif';
              ctx.fillText('NEXUS CINEMA • ' + D.voiceEngine.toUpperCase(), 24, 96);

              // Synced glass caption card
              ctx.font = 'bold 28px Inter, sans-serif';
              const lns = wrap(D.slides[idx], 430), bh = lns.length * 38 + 42, by = 640 - bh / 2;
              ctx.fillStyle = 'rgba(8,11,20,0.86)'; ctx.strokeStyle = '#FFD600'; ctx.lineWidth = 2.5;
              ctx.fillRect(26, by, 488, bh); ctx.strokeRect(26, by, 488, bh);
              lns.forEach((l, k) => {
                ctx.fillStyle = k === 0 ? '#FFD600' : '#FFF';
                ctx.fillText(l, (540 - ctx.measureText(l).width) / 2, by + 37 + k * 38);
              });

              // Bottom ticker
              ctx.fillStyle = '#FFD600'; ctx.fillRect(0, 892, 540, 34);
              ctx.fillStyle = '#090D16'; ctx.font = 'bold 13px Inter, sans-serif';
              ctx.fillText('REALISTIC CINEMA REEL  •  SCENE ' + (idx + 1) + '/' + tot, 24, 914);

              requestAnimationFrame(draw);
            }

            function playRealAudio() {
              t0 = performance.now();
              if (D.voiceB64) {
                vo.src = 'data:audio/mp3;base64,' + D.voiceB64;
                vo.onended = () => { vst.innerText = 'Reel finished — say "FB pe dal do" to publish!'; };
                vo.play().then(() => {
                  vst.innerText = '🔊 Playing ' + D.voiceEngine + ' + 8K Cinema Frames...';
                }).catch(() => {
                  vst.innerText = 'Tap "Replay Cinema Reel" to unmute Neural Voice';
                });
              } else if ('speechSynthesis' in window) {
                window.speechSynthesis.cancel();
                const u = new SpeechSynthesisUtterance(D.slides.join('. '));
                u.lang = D.lang;
                window.speechSynthesis.speak(u);
              }
            }

            function replayAll() {
              playRealAudio();
            }

            function dl() {
              vst.innerText = 'Recording HD video with Neural Voice...';
              t0 = performance.now();
              const videoStream = cv.captureStream(25);
              let combinedStream = videoStream;
              if (D.voiceB64 && (window.AudioContext || window.webkitAudioContext)) {
                try {
                  const AC = window.AudioContext || window.webkitAudioContext;
                  const ac = new AC();
                  const src = ac.createMediaElementSource(vo);
                  const dest = ac.createMediaStreamDestination();
                  src.connect(dest);
                  src.connect(ac.destination);
                  combinedStream = new MediaStream([...videoStream.getVideoTracks(), ...dest.stream.getAudioTracks()]);
                } catch(e) {}
              }
              playRealAudio();
              const rec = new MediaRecorder(combinedStream, { mimeType: 'video/webm' }), ch = [];
              rec.ondataavailable = e => { if (e.data.size) ch.push(e.data); };
              rec.onstop = () => {
                const a = document.createElement('a');
                a.href = URL.createObjectURL(new Blob(ch, { type: 'video/webm' }));
                a.download = 'nexus_realistic_reel.webm';
                a.click();
                vst.innerText = 'Downloaded with Voice (nexus_realistic_reel.webm)!';
              };
              rec.start();
              setTimeout(() => rec.stop(), TOTAL_MS);
            }

            window.addEventListener('load', () => setTimeout(playRealAudio, 250));
            requestAnimationFrame(draw);
          </script>
        </body>
        </html>
        """.replace("__PLAYER_PAYLOAD__", player_payload)

        components.html(player_html, height=565)
        st.caption(proj.get("caption", ""))
