import os
import re
import sys
import json
import shutil
import asyncio
import textwrap
import subprocess
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
RAW_PAGE_ID = os.environ["FB_PAGE_ID"].strip()
RAW_ACCESS_TOKEN = os.environ["META_ACCESS_TOKEN"].strip()


def resolve_page_credentials():
    # Case 1: User Access Token -> fetch Page ID & Page Token from /me/accounts
    acc_res = requests.get(
        "https://graph.facebook.com/v21.0/me/accounts",
        params={"access_token": RAW_ACCESS_TOKEN},
        timeout=30
    ).json()

    if "data" in acc_res:
        pages = acc_res["data"]
        if not pages:
            raise RuntimeError(
                "Token mein koi Facebook Page nahi mila! Graph API Explorer mein "
                "'pages_show_list', 'pages_read_engagement', aur 'pages_manage_posts' "
                "permissions add karke dubara token generate karein."
            )
        chosen = None
        for p in pages:
            if p.get("id") == RAW_PAGE_ID or "cockroach" in p.get("name", "").lower():
                chosen = p
                break
        if not chosen:
            chosen = pages[0]
        print(f"Resolved Page via /me/accounts: {chosen.get('name')} ({chosen.get('id')})")
        return chosen["id"], chosen["access_token"]

    # Case 2: Already a Page Access Token -> fetch exact Page ID from /me
    me_res = requests.get(
        "https://graph.facebook.com/v21.0/me",
        params={"fields": "id,name", "access_token": RAW_ACCESS_TOKEN},
        timeout=30
    ).json()

    if "id" in me_res:
        print(f"Resolved Page via /me: {me_res.get('name')} ({me_res.get('id')})")
        return me_res["id"], RAW_ACCESS_TOKEN

    raise RuntimeError(f"Invalid Meta Token or Permissions: {me_res}")


def get_ffmpeg():
    path = shutil.which("ffmpeg")
    if path:
        return path
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "imageio-ffmpeg"], check=True)
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def get_audio_duration(ffmpeg_bin, audio_path):
    res = subprocess.run([ffmpeg_bin, "-i", audio_path], capture_output=True, text=True)
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
    if match:
        hrs, mins, secs = int(match.group(1)), int(match.group(2)), float(match.group(3))
        return max(hrs * 3600 + mins * 60 + secs, 6.0)
    return 12.0


def generate_script():
    prompt = (
        "Write a funny, relatable 15-second Hinglish comedy/satire reel script in Roman English letters "
        "(no Devanagari script) for a Facebook comedy page named 'Cockroach Janta Party JH01'. "
        "Return ONLY valid JSON with keys: "
        "'hook' (max 6 words), "
        "'lines' (list of 4 short punchy lines, max 10 words each), and "
        "'caption' (engaging caption with 4 viral hashtags)."
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    models = ["gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"]
    for model in models:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            res = requests.post(url, json=payload, timeout=60)
            res.raise_for_status()
            text = res.json()["candidates"][0]["content"]["parts"][0]["text"]
            print(f"Script generated using {model}")
            return json.loads(text)
        except Exception as e:
            print(f"Model {model} skipped:", e)

    return {
        "hook": "Jharkhand Ke Ladkon Ka Swag!",
        "lines": [
            "Subah uthte hi pehla kaam chai aur gyaan.",
            "Budget zero hai par confidence Ambani level.",
            "Dost bole bhai plan kya hai, hum bole bas chal.",
            "Follow karo Cockroach Janta Party JH01!"
        ],
        "caption": "Relatable hai toh share karo! 😂🔥 #Reels #Comedy #Ranchi #Trending"
    }


async def make_voiceover(full_text, out_mp3):
    communicate = edge_tts.Communicate(full_text, voice="hi-IN-MadhurNeural", rate="+5%")
    await communicate.save(out_mp3)


def get_font(size):
    try:
        return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size)
    except Exception:
        return ImageFont.load_default()


def build_video(script_data, audio_path, out_mp4):
    ffmpeg_bin = get_ffmpeg()
    total_dur = get_audio_duration(ffmpeg_bin, audio_path)

    slides = [script_data["hook"]] + script_data["lines"]
    colors = [(15, 18, 38), (28, 14, 48), (12, 34, 46), (42, 16, 32), (18, 28, 22)]
    accents = [(0, 229, 255), (255, 64, 129), (255, 214, 0), (105, 240, 174), (255, 110, 64)]

    title_font = get_font(68)
    tag_font = get_font(36)
    os.makedirs("frames", exist_ok=True)

    for idx, line in enumerate(slides):
        img = Image.new("RGB", (1080, 1920), colors[idx % len(colors)])
        draw = ImageDraw.Draw(img)
        accent = accents[idx % len(accents)]

        draw.rectangle([60, 140, 1020, 1780], outline=accent, width=6)
        draw.text((110, 200), "COCKROACH JANTA PARTY JH01", fill=accent, font=tag_font)

        wrapped = textwrap.fill(line, width=20)
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=title_font, spacing=24)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.multiline_text(
            ((1080 - w) / 2, (1920 - h) / 2),
            wrapped, fill=(255, 255, 255), font=title_font, align="center", spacing=24
        )
        img.save(f"frames/slide_{idx}.png")

    slide_dur = total_dur / len(slides)
    concat_lines = []
    for idx in range(len(slides)):
        concat_lines.append(f"file 'frames/slide_{idx}.png'")
        concat_lines.append(f"duration {slide_dur:.2f}")
    concat_lines.append(f"file 'frames/slide_{len(slides)-1}.png'")

    with open("slides.txt", "w") as f:
        f.write("\n".join(concat_lines))

    subprocess.run([
        ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", "slides.txt",
        "-i", audio_path, "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-shortest", out_mp4
    ], check=True)


def publish_facebook_reel(video_path, caption):
    page_id, page_token = resolve_page_credentials()
    base_url = f"https://graph.facebook.com/v21.0/{page_id}/video_reels"

    start_res = requests.post(base_url, data={
        "upload_phase": "start",
        "access_token": page_token
    }, timeout=30).json()

    if "video_id" not in start_res:
        raise RuntimeError(f"Start upload failed: {start_res}")

    video_id = start_res["video_id"]
    upload_url = start_res["upload_url"]

    file_size = os.path.getsize(video_path)
    with open(video_path, "rb") as vf:
        video_bytes = vf.read()

    up_res = requests.post(
        upload_url,
        headers={
            "Authorization": f"OAuth {page_token}",
            "offset": "0",
            "file_size": str(file_size)
        },
        data=video_bytes,
        timeout=120
    ).json()
    print("Upload response:", up_res)

    fin_res = requests.post(base_url, data={
        "upload_phase": "finish",
        "video_id": video_id,
        "video_state": "PUBLISHED",
        "description": caption,
        "access_token": page_token
    }, timeout=60).json()
    print("Publish response:", fin_res)

    if not fin_res.get("success") and "id" not in fin_res:
        raise RuntimeError(f"Publish failed: {fin_res}")


if __name__ == "__main__":
    data = generate_script()
    full_narration = data["hook"] + ". " + " ".join(data["lines"])
    asyncio.run(make_voiceover(full_narration, "voice.mp3"))
    build_video(data, "voice.mp3", "reel.mp4")
    publish_facebook_reel("reel.mp4", data["caption"])
    print("Reel published successfully!")
