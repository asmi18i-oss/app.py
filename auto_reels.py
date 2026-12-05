import os
import re
import sys
import math
import json
import random
import shutil
import asyncio
import textwrap
import subprocess
from io import BytesIO
from urllib.parse import quote
import requests
import edge_tts
from PIL import Image, ImageDraw, ImageFont

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
RAW_PAGE_ID = os.environ["FB_PAGE_ID"].strip()
RAW_ACCESS_TOKEN = os.environ["META_ACCESS_TOKEN"].strip()


def resolve_page_credentials():
    acc_res = requests.get(
        "https://graph.facebook.com/v21.0/me/accounts",
        params={"access_token": RAW_ACCESS_TOKEN},
        timeout=30
    ).json()

    if "data" in acc_res:
        pages = acc_res["data"]
        if not pages:
            raise RuntimeError("Token mein koi Facebook Page nahi mila. Page permissions check karein.")
        chosen = None
        for p in pages:
            if p.get("id") == RAW_PAGE_ID or "cockroach" in p.get("name", "").lower():
                chosen = p
                break
        if not chosen:
            chosen = pages[0]
        print(f"Resolved Page: {chosen.get('name')} ({chosen.get('id')})")
        return chosen["id"], chosen["access_token"]

    me_res = requests.get(
        "https://graph.facebook.com/v21.0/me",
        params={"fields": "id,name", "access_token": RAW_ACCESS_TOKEN},
        timeout=30
    ).json()
    if "id" in me_res:
        return me_res["id"], RAW_ACCESS_TOKEN

    raise RuntimeError(f"Invalid Meta Token: {me_res}")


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
        return max(hrs * 3600 + mins * 60 + secs, 8.0)
    return 15.0


def generate_script():
    themes = [
        {
            "tag": "SHOCKING FACT",
            "topic": "Mind-blowing, lesser-known true fact about science, space, human brain, or ancient history that shocks viewers in the first 3 seconds."
        },
        {
            "tag": "HARD MOTIVATION",
            "topic": "Goosebumps-inducing raw motivation for young people fighting struggles, poverty, and self-doubt to build their own success from zero."
        },
        {
            "tag": "MINDSET & PSYCHOLOGY",
            "topic": "Powerful human psychology and self-improvement rules about staying silent, laser focus, discipline, and mental strength."
        },
        {
            "tag": "LIFE REALITY",
            "topic": "Deep, relatable real-life truth about time, money, fake friends, and self-respect that hits straight to the heart."
        }
    ]
    chosen_theme = random.choice(themes)

    prompt = (
        f"Create a high-retention 16-second viral Facebook Reel script in Roman Hinglish (NO Devanagari script) "
        f"for the page 'Cockroach Janta Party JH01'. Theme: {chosen_theme['topic']} "
        "STRICT RULE: Do NOT include any politics, elections, politicians, or government topics. "
        "Keep sentences crisp, dramatic, and emotional so viewers watch till the end. "
        "Return ONLY valid JSON with keys: "
        "'category' (short 2-3 word uppercase badge like 'SHOCKING FACT', 'HARD MOTIVATION', or 'LIFE REALITY'), "
        "'hook' (explosive 4-6 word opening hook), "
        "'lines' (list of 4 punchy lines, max 9 words each), "
        "'visuals' (list of 5 cinematic 3D dark-gold/crimson dramatic scene prompts in English with NO text in image, matching hook + 4 lines), and "
        "'caption' (engaging Hinglish caption with 5 viral hashtags)."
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
            data = json.loads(text)
            if "hook" in data and isinstance(data.get("lines"), list) and len(data["lines"]) >= 3:
                data.setdefault("category", chosen_theme["tag"])
                print(f"Script generated ({data['category']}) using {model}")
                return data
        except Exception as e:
            print(f"Model {model} skipped:", e)

    fallbacks = [
        {
            "category": "HARD MOTIVATION",
            "hook": "Gareebi Kismat Nahi, Challenge Hai!",
            "lines": [
                "Jab jeb khali hoti hai tabhi asli dimaag chalta hai.",
                "Log tumhari mehnat nahi, sirf tumhara result dekhenge.",
                "Bahane banana chhodo aur khamoshi se apna kaam karo.",
                "Jhukna mana hai! Follow Cockroach Janta Party JH01!"
            ],
            "visuals": [
                "Lone young Indian man standing on a rooftop overlooking glowing city lights at night, dramatic cinematic 3D lighting",
                "Close up of glowing golden chess king standing tall while dark pieces fall, dramatic moody 3D render",
                "Person climbing steep dark mountain stairs toward a bright golden sunrise beam, epic 3D concept art",
                "Futuristic glowing city skyline at night with neon gold and cyan lights, 3D cinematic render",
                "Glowing phoenix rising from dark embers with golden sparks, ultra detailed 3D dark background"
            ],
            "caption": "Aag lagani hai toh khud jalna padega! 💪🔥 #Motivation #Success #Hustle #Mindset #Reels"
        },
        {
            "category": "SHOCKING FACT",
            "hook": "Insaan Ka Dimaag Ek Supercomputer Hai!",
            "lines": [
                "Hamara dimaag har second mein 11 million signals process karta hai.",
                "Sote waqt bhi yeh din bhar ki yaadon ko filter karta hai.",
                "Isliye jo tum roz sochte ho, wahi tumhari asliyat ban jaati hai.",
                "Aise hi amazing facts ke liye follow zaroor karein!"
            ],
            "visuals": [
                "Glowing 3D golden human brain floating in dark space with electric neural networks, ultra detailed render",
                "Futuristic holographic data streams flowing through dark cosmic atmosphere, gold and cyan lighting",
                "Dramatic hourglass filled with glowing golden stardust in dark studio lighting, 3D macro render",
                "Silhouette of a thinker surrounded by glowing galaxies and golden light beams, epic 3D art",
                "Abstract dark gold geometric energy wave with rising sparks, 3D motion graphics background"
            ],
            "caption": "Kya aapko yeh fact pehle pata tha? 🤯✨ #Facts #Science #Knowledge #Mindset #ViralReels"
        }
    ]
    return random.choice(fallbacks)


async def make_voiceover(full_text, out_mp3):
    communicate = edge_tts.Communicate(full_text, voice="hi-IN-MadhurNeural", rate="+5%", pitch="-2Hz")
    await communicate.save(out_mp3)


def get_font(size):
    for fp in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    ]:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def draw_cinematic_fallback(idx):
    palettes = [
        ((14, 16, 32), (55, 18, 38), (255, 200, 0)),
        ((10, 22, 42), (16, 68, 92), (0, 229, 255)),
        ((28, 12, 18), (92, 22, 32), (255, 82, 82)),
        ((16, 24, 20), (24, 76, 54), (105, 240, 174)),
        ((24, 18, 10), (88, 52, 16), (255, 180, 0)),
    ]
    c1, c2, accent = palettes[idx % len(palettes)]
    img = Image.new("RGB", (1080, 1920), c1)
    draw = ImageDraw.Draw(img)

    for y in range(0, 1920, 4):
        ratio = y / 1920.0
        r = int(c1[0] * (1 - ratio) + c2[0] * ratio)
        g = int(c1[1] * (1 - ratio) + c2[1] * ratio)
        b = int(c1[2] * (1 - ratio) + c2[2] * ratio)
        draw.rectangle([0, y, 1080, y + 4], fill=(r, g, b))

    cx, cy = 540, 680
    for angle_deg in range(0, 360, 18):
        a1 = math.radians(angle_deg)
        a2 = math.radians(angle_deg + 8)
        p1 = (cx + 1300 * math.cos(a1), cy + 1300 * math.sin(a1))
        p2 = (cx + 1300 * math.cos(a2), cy + 1300 * math.sin(a2))
        draw.polygon([(cx, cy), p1, p2], fill=(min(c2[0] + 18, 255), min(c2[1] + 18, 255), min(c2[2] + 18, 255)))

    for rad in [180, 290, 410]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=accent, width=4)
    for gx in range(0, 1080, 120):
        draw.line([(gx, 0), (gx, 1920)], fill=(255, 255, 255), width=1)

    return img


def fetch_scene_image(prompt_text, idx):
    try:
        clean_prompt = (
            f"{prompt_text}, ultra detailed 3d render, dark moody dramatic lighting, "
            "gold and crimson rim light, photorealistic cinema still, no text, no watermark"
        )
        seed = random.randint(1000, 999999)
        url = f"https://image.pollinations.ai/prompt/{quote(clean_prompt)}?width=720&height=1280&model=flux&nologo=true&seed={seed}"
        resp = requests.get(url, timeout=18)
        if resp.status_code == 200 and len(resp.content) > 6000:
            im = Image.open(BytesIO(resp.content)).convert("RGB")
            return im.resize((1080, 1920), Image.Resampling.LANCZOS)
    except Exception as e:
        print(f"Scene {idx} image fallback used:", e)
    return draw_cinematic_fallback(idx)


def compose_slide(base_img, line_text, category_tag, idx, total_slides):
    img = base_img.copy().convert("RGBA")
    overlay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    draw_ov = ImageDraw.Draw(overlay)

    for y in range(0, 450):
        alpha = int(225 * (1 - y / 450))
        draw_ov.rectangle([0, y, 1080, y + 1], fill=(8, 10, 18, alpha))
    for y in range(980, 1920):
        alpha = int(245 * ((y - 980) / 940))
        draw_ov.rectangle([0, y, 1080, y + 1], fill=(6, 8, 16, alpha))

    img = Image.alpha_composite(img, overlay).convert("RGB")
    draw = ImageDraw.Draw(img)

    # 1. Segmented Reels Progress Bar
    bar_margin = 48
    gap = 14
    total_w = 1080 - 2 * bar_margin - gap * (total_slides - 1)
    seg_w = total_w / total_slides
    for s in range(total_slides):
        x1 = bar_margin + s * (seg_w + gap)
        x2 = x1 + seg_w
        fill_col = (255, 214, 0) if s <= idx else (90, 95, 115)
        draw.rounded_rectangle([x1, 72, x2, 84], radius=6, fill=fill_col)

    # 2. Category Pill & Channel Name
    badge_font = get_font(30)
    brand_font = get_font(34)
    tag_clean = str(category_tag).upper()[:24]
    tag_bbox = draw.textbbox((0, 0), tag_clean, font=badge_font)
    pill_w = (tag_bbox[2] - tag_bbox[0]) + 56
    draw.rounded_rectangle([50, 115, 50 + pill_w, 178], radius=18, fill=(215, 24, 58))
    draw.text((78, 130), tag_clean, fill=(255, 255, 255), font=badge_font)
    draw.text((52, 196), "COCKROACH JANTA PARTY • JH01", fill=(255, 214, 0), font=brand_font)

    # 3. High-Contrast Subtitle Card with Highlighted First Line
    sub_font = get_font(64)
    wrapped_lines = textwrap.wrap(line_text, width=20)
    line_heights = []
    max_w = 0
    for wl in wrapped_lines:
        bb = draw.textbbox((0, 0), wl, font=sub_font)
        max_w = max(max_w, bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    spacing = 24
    total_th = sum(line_heights) + spacing * max(0, len(wrapped_lines) - 1)
    center_y = 1260

    box_pad_x, box_pad_y = 50, 40
    bx1 = max(46, (1080 - max_w) / 2 - box_pad_x)
    bx2 = min(1034, (1080 + max_w) / 2 + box_pad_x)
    by1 = center_y - total_th / 2 - box_pad_y
    by2 = center_y + total_th / 2 + box_pad_y

    draw.rounded_rectangle([bx1, by1, bx2, by2], radius=32, fill=(12, 14, 26), outline=(255, 214, 0), width=5)

    curr_y = center_y - total_th / 2
    for l_idx, wl in enumerate(wrapped_lines):
        bb = draw.textbbox((0, 0), wl, font=sub_font)
        lw = bb[2] - bb[0]
        lx = (1080 - lw) / 2
        text_color = (255, 214, 0) if l_idx == 0 else (255, 255, 255)
        draw.text((lx + 4, curr_y + 4), wl, fill=(0, 0, 0), font=sub_font)
        draw.text((lx, curr_y), wl, fill=text_color, font=sub_font)
        curr_y += line_heights[l_idx] + spacing

    # 4. Bottom Ticker
    ticker_font = get_font(28)
    draw.rectangle([0, 1705, 1080, 1775], fill=(255, 200, 0))
    draw.text(
        (52, 1723),
        f"JH01 SPECIAL  •  WATCH TILL END  •  PART {idx + 1}/{total_slides}",
        fill=(12, 14, 20),
        font=ticker_font
    )
    return img


def build_animated_video(script_data, audio_path, out_mp4):
    ffmpeg_bin = get_ffmpeg()
    total_dur = get_audio_duration(ffmpeg_bin, audio_path)

    slides = [script_data["hook"]] + script_data["lines"]
    visuals = script_data.get("visuals", [])
    category_tag = script_data.get("category", "SHOCKING FACT")
    os.makedirs("frames", exist_ok=True)
    os.makedirs("clips", exist_ok=True)

    slide_dur = total_dur / len(slides)
    clip_list = []

    for idx, line in enumerate(slides):
        vis_prompt = visuals[idx] if idx < len(visuals) else "Dramatic dark gold cinematic cosmic light beams 3D render"
        bg_img = fetch_scene_image(vis_prompt, idx)
        final_slide = compose_slide(bg_img, line, category_tag, idx, len(slides))
        slide_png = f"frames/slide_{idx}.png"
        final_slide.save(slide_png)

        clip_mp4 = f"clips/clip_{idx}.mp4"
        num_frames = max(int(slide_dur * 25) + 5, 30)
        mode = idx % 3
        if mode == 0:
            zp = f"zoompan=z='min(zoom+0.0022,1.18)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={num_frames}:s=1080x1920:fps=25"
        elif mode == 1:
            zp = f"zoompan=z='if(lte(zoom,1.0),1.18,max(1.001,zoom-0.0022))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={num_frames}:s=1080x1920:fps=25"
        else:
            zp = f"zoompan=z='1.12':x='min(iw-(iw/zoom),x+1.6)':y='ih/2-(ih/zoom/2)':d={num_frames}:s=1080x1920:fps=25"

        fade_out_st = max(slide_dur - 0.25, 0.1)
        subprocess.run([
            ffmpeg_bin, "-y", "-i", slide_png,
            "-vf", f"{zp},fade=t=in:st=0:d=0.25,fade=t=out:st={fade_out_st:.2f}:d=0.25,format=yuv420p",
            "-t", f"{slide_dur:.2f}", "-c:v", "libx264", "-r", "25", clip_mp4
        ], check=True)
        clip_list.append(f"file '{clip_mp4}'")

    with open("clips.txt", "w") as f:
        f.write("\n".join(clip_list))

    # Deep cinematic bass + pulse BGM
    bgm_wav = "bgm.wav"
    beat_expr = (
        "0.08*sin(2*PI*65*t) + "
        "0.06*sin(2*PI*130*t)*lt(mod(t,0.75),0.18) + "
        "0.04*sin(2*PI*195*t)*lt(mod(t+0.375,0.75),0.12)"
    )
    subprocess.run([
        ffmpeg_bin, "-y", "-f", "lavfi",
        "-i", f"aevalsrc='{beat_expr}':s=44100:d={total_dur + 1:.2f}",
        bgm_wav
    ], check=True)

    subprocess.run([
        ffmpeg_bin, "-y", "-f", "concat", "-safe", "0", "-i", "clips.txt",
        "-i", audio_path, "-i", bgm_wav,
        "-filter_complex", "[1:a]volume=1.40[v];[2:a]volume=0.25[b];[v][b]amix=inputs=2:duration=first:dropout_transition=2[aout]",
        "-map", "0:v", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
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
    build_animated_video(data, "voice.mp3", "reel.mp4")
    publish_facebook_reel("reel.mp4", data["caption"])
    print("Non-political upgraded Reel published successfully!")
