"""Reel "Sabe essa?" da @rotina.musical (1080x1920, 11 s, áudio mudo).

Para usar com música da biblioteca do Instagram: como o app mostra o nome da música
embaixo da conta, a pergunta NÃO pode ser "qual é a música". Pergunte algo que o nome
não entrega (ano, de onde é a banda, quem canta, sobre o que fala...).

Uso:
  python3 modelo_reel_pergunta.py "PERGUNTA" "RESPOSTA" "DETALHE" pasta_saida
Ex.: python3 modelo_reel_pergunta.py "Em que ano essa música foi lançada?" "2017" "Shape of You – Ed Sheeran" /tmp/r1
Fatos: só use respostas checadas em fonte confiável.
"""
import math, random, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 11
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
GOLD = (226, 178, 72)
WHITE = (245, 242, 235)
GRAY = (165, 160, 150)

Q, ANS, DET, DST = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
OUT = DST + "/frames"
os.makedirs(OUT, exist_ok=True)
_fc = {}


def font(w, s):
    if (w, s) not in _fc:
        _fc[(w, s)] = ImageFont.truetype(F + w + ".ttf", s)
    return _fc[(w, s)]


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


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def fit_lines(d, text, weight, size, maxw, maxlines, minsize=44):
    while size > minsize:
        ls = wrap(d, text, font(weight, size), maxw)
        if len(ls) <= maxlines:
            return font(weight, size), ls
        size -= 4
    return font(weight, size), wrap(d, text, font(weight, size), maxw)


BG = background()
random.seed(3)
PH = [random.random() * 6.28 for _ in range(26)]
SP = [2 + random.random() * 4 for _ in range(26)]


def bars(d, t, y0, amp):
    n, bw, gap = 26, 24, 14
    x = (W - (n * bw + (n - 1) * gap)) / 2
    for i in range(n):
        h = 30 + amp * (0.5 + 0.5 * math.sin(t * SP[i] + PH[i])) * (0.6 + 0.4 * math.sin(i / 3 + t))
        d.rounded_rectangle([x, y0 - h, x + bw, y0], 10, fill=GOLD)
        x += bw + gap


def ease(x):
    x = max(0, min(1, x))
    return 1 - (1 - x) ** 3


def draw_lines(d, lines, f, cy, fill, lh):
    y = cy - lh * (len(lines) - 1) / 2
    for l in lines:
        d.text((W / 2, y), l, font=f, fill=fill, anchor="mm")
        y += lh


for fno in range(FPS * DUR):
    t = fno / FPS
    img = BG.copy()
    d = ImageDraw.Draw(img)
    d.text((W / 2, 250), "SABE ESSA?", font=font("Bold", 104), fill=GOLD, anchor="mm")
    d.text((W / 2, 355), "Ouve a introdução e responde", font=font("Medium", 46), fill=GRAY, anchor="mm")
    bars(d, t, 1580, 120 if t < 6.2 else 70)
    # pergunta sempre visível
    qf, ql = fit_lines(d, Q, "Bold", 76, 880, 3)
    draw_lines(d, ql, qf, 610, WHITE, qf.size * 1.2)
    if t < 1.0:
        a = ease(t / 0.6)
        d.text((W / 2, 1080), "Valendo!", font=font("Bold", int(80 * (0.8 + 0.2 * a))), fill=GOLD, anchor="mm")
    elif t < 6.0:
        n = 5 - int(t - 1.0)
        frac = (t - 1.0) % 1
        r = 170 + 18 * (1 - ease(frac / 0.3))
        cx, cy = W / 2, 1090
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=10)
        d.arc([cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24], -90, -90 + 360 * (1 - frac), fill=(255, 214, 120), width=8)
        d.text((cx, cy), str(n), font=font("Bold", 200), fill=WHITE, anchor="mm")
    else:
        a = ease((t - 6.0) / 0.5)
        y = 1080 + 40 * (1 - a)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle([80, y - 200, W - 80, y + 200], 40, fill=(255, 255, 255, int(16 * a)),
                                             outline=(226, 178, 72, int(160 * a)), width=3)
        img = Image.alpha_composite(img, ov)
        d = ImageDraw.Draw(img)
        d.text((W / 2, y - 120), "Resposta:", font=font("Medium", 50), fill=GRAY + (int(255 * a),), anchor="mm")
        af, al = fit_lines(d, ANS, "Bold", 100, 860, 2)
        draw_lines(d, al, af, y - 5, GOLD + (int(255 * a),), af.size * 1.1)
        df, dl = fit_lines(d, DET, "Medium", 46, 860, 2, 34)
        draw_lines(d, dl, df, y + 125, WHITE + (int(255 * a),), df.size * 1.2)
        if t > 7.5:
            b = ease((t - 7.5) / 0.5)
            d.text((W / 2, 1680), "Acertou? Comenta aqui!", font=font("Bold", 60), fill=WHITE + (int(255 * b),), anchor="mm")
    d.text((W / 2, 1800), "@rotina.musical", font=font("Bold", 40), fill=GOLD, anchor="mm")
    img.convert("RGB").save(f"{OUT}/f{fno:04d}.jpg", quality=90)

subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{OUT}/f%04d.jpg",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-movflags", "+faststart", DST + "/reel.mp4"], check=True)
print("ok")
