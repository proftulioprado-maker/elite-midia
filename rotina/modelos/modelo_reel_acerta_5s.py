import math, random, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 11
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
GOLD = (226, 178, 72)
WHITE = (245, 242, 235)
GRAY = (165, 160, 150)
DARK = (20, 18, 15)

import sys
SONG = sys.argv[1] if len(sys.argv) > 1 else "Evidências"
ARTIST = sys.argv[2] if len(sys.argv) > 2 else "Chitãozinho & Xororó"
OUT = sys.argv[3] + "/frames" if len(sys.argv) > 3 else "./saida_reel/frames"
os.makedirs(OUT, exist_ok=True)


def font(w, s):
    return ImageFont.truetype(F + w + ".ttf", s)


def background():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(22 - 12 * t), int(19 - 10 * t), int(15 - 8 * t)))
    img = img.convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-300, -300, 650, 450], fill=(226, 178, 72, 60))
    gd.ellipse([W - 450, H - 500, W + 350, H + 300], fill=(226, 178, 72, 45))
    return Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(170)))


BG = background()
random.seed(3)
PH = [random.random() * 6.28 for _ in range(26)]
SP = [2 + random.random() * 4 for _ in range(26)]


def bars(d, t, y0, amp):
    n = 26
    bw, gap = 24, 14
    x = (W - (n * bw + (n - 1) * gap)) / 2
    for i in range(n):
        h = 30 + amp * (0.5 + 0.5 * math.sin(t * SP[i] + PH[i])) * (0.6 + 0.4 * math.sin(i / 3 + t))
        d.rounded_rectangle([x, y0 - h, x + bw, y0], 10, fill=GOLD)
        x += bw + gap


def ease(x):
    x = max(0, min(1, x))
    return 1 - (1 - x) ** 3


for f in range(FPS * DUR):
    t = f / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    # header always
    d.text((W / 2, 230), "ACERTA EM", font=font("Bold", 92), fill=WHITE, anchor="mm")
    d.text((W / 2, 340), "5 SEGUNDOS?", font=font("Bold", 92), fill=GOLD, anchor="mm")
    d.text((W / 2, 440), "Qual é essa música?", font=font("Medium", 48), fill=GRAY, anchor="mm")
    bars(d, t, 1500, 160 if t < 6.2 else 90)
    if t < 1.0:
        a = ease(t / 0.6)
        d.text((W / 2, 900), "Aumenta o som!", font=font("Bold", int(70 * (0.8 + 0.2 * a))), fill=WHITE, anchor="mm")
    elif t < 6.0:
        n = 5 - int(t - 1.0)
        frac = (t - 1.0) % 1
        r = 210 + 20 * (1 - ease(frac / 0.3))
        cx, cy = W / 2, 930
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=10)
        # progress arc
        d.arc([cx - r - 26, cy - r - 26, cx + r + 26, cy + r + 26], -90, -90 + 360 * (1 - frac), fill=(255, 214, 120), width=8)
        d.text((cx, cy), str(n), font=font("Bold", 230), fill=WHITE, anchor="mm")
    else:
        a = ease((t - 6.0) / 0.5)
        y = 900 + 40 * (1 - a)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([80, y - 190, W - 80, y + 190], 40, fill=(255, 255, 255, int(16 * a)), outline=(226, 178, 72, int(160 * a)), width=3)
        img = Image.alpha_composite(img, ov)
        d = ImageDraw.Draw(img)
        d.text((W / 2, y - 90), "É...", font=font("Medium", 52), fill=GRAY + (int(255 * a),), anchor="mm")
        ts = 104
        while d.textlength(SONG, font=font("Bold", ts)) > 860 and ts > 50:
            ts -= 4
        d.text((W / 2, y + 10), SONG, font=font("Bold", ts), fill=GOLD + (int(255 * a),), anchor="mm")
        d.text((W / 2, y + 115), ARTIST, font=font("Medium", 52), fill=WHITE + (int(255 * a),), anchor="mm")
        if t > 7.5:
            b = ease((t - 7.5) / 0.5)
            d.text((W / 2, 1640), "Acertou? Comenta aqui!", font=font("Bold", 60), fill=WHITE + (int(255 * b),), anchor="mm")
    d.text((W / 2, 1800), "@rotina.musical", font=font("Bold", 40), fill=GOLD, anchor="mm")
    img.convert("RGB").save(f"{OUT}/f{f:04d}.jpg", quality=90)

subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{OUT}/f%04d.jpg",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-movflags", "+faststart", (sys.argv[3] if len(sys.argv) > 3 else "./saida_reel") + "/reel.mp4"], check=True)
print("ok")
