"""Gerador de Reels da @rotina.musical (1080x1920, 30 fps) com trilha instrumental própria.

A trilha é sintetizada aqui mesmo (numpy): nenhuma música ou áudio de terceiros.

Uso:
  python3 reel_engine.py spec.json saida.mp4

spec.json (um dos formatos):
  {"formato": "emojis", "emojis": "🟡🚢🌊", "titulo": "Yellow Submarine", "artista": "The Beatles", "seed": 1}
  {"formato": "batalha", "tema": "Sertanejo", "a": ["Pense em Mim", "Leandro & Leonardo"],
   "b": ["Fio de Cabelo", "Chitãozinho & Xororó"], "seed": 2}
  {"formato": "fato", "titulo": "Você sabia?", "musica": "...", "artista": "...",
   "linhas": ["frase 1", "frase 2", "frase 3"], "seed": 3}   # só com fatos checados em 2 fontes
"""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
GOLD = (226, 178, 72)
GOLD2 = (255, 214, 120)
WHITE = (245, 242, 235)
GRAY = (165, 160, 150)
DARK = (20, 18, 15)
_fc = {}


def font(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(F + w + ".ttf", s)
    return _fc[k]


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def emoji_img(chars, size):
    tiles = []
    for ch in chars:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=EMO, embedded_color=True)
        bb = im.getbbox()
        if not bb:
            continue
        im = im.crop(bb)
        im = im.resize((int(im.width * size / im.height), size), Image.LANCZOS)
        tiles.append(im)
    gap = int(size * 0.22)
    w = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    out = Image.new("RGBA", (max(w, 1), size), (0, 0, 0, 0))
    x = 0
    for t in tiles:
        out.alpha_composite(t, (x, 0))
        x += t.width + gap
    return out


def split_emojis(s):
    """Separa a string em emojis (junta seletores de variação e ZWJ ao anterior)."""
    out = []
    for ch in s:
        if ch in ("️", "‍") or (out and out[-1].endswith("‍")):
            out[-1] += ch
        else:
            out.append(ch)
    return [e for e in out if e.strip()]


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


def fit(d, text, weight, size, maxw, minsize=40):
    while d.textlength(text, font=font(weight, size)) > maxw and size > minsize:
        size -= 3
    return font(weight, size)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


class Bars:
    def __init__(self, seed):
        r = random.Random(seed)
        self.ph = [r.random() * 6.28 for _ in range(26)]
        self.sp = [2 + r.random() * 4 for _ in range(26)]

    def draw(self, d, t, y0, amp):
        n, bw, gap = 26, 24, 14
        x = (W - (n * bw + (n - 1) * gap)) / 2
        for i in range(n):
            h = 30 + amp * (0.5 + 0.5 * math.sin(t * self.sp[i] + self.ph[i])) * (0.6 + 0.4 * math.sin(i / 3 + t))
            d.rounded_rectangle([x, y0 - h, x + bw, y0], 10, fill=GOLD)
            x += bw + gap


def card(img, box, a, radius=40):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle(box, radius, fill=(255, 255, 255, int(16 * a)),
                                         outline=(226, 178, 72, int(160 * a)), width=3)
    return Image.alpha_composite(img, ov)


def countdown(d, t0, t, cy=1000):
    n = 5 - int(t - t0)
    frac = (t - t0) % 1
    r = 150 + 15 * (1 - ease(frac / 0.3))
    cx = W / 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=9)
    d.arc([cx - r - 22, cy - r - 22, cx + r + 22, cy + r + 22], -90, -90 + 360 * (1 - frac), fill=GOLD2, width=7)
    d.text((cx, cy), str(n), font=font("Bold", 170), fill=WHITE, anchor="mm")


# ---------------- formatos ----------------

def frames_emojis(spec, out):
    dur = 11
    bg, bars = background(), Bars(spec.get("seed", 1))
    emo = emoji_img(split_emojis(spec["emojis"]), 150)
    if emo.width > 900:
        emo = emo.resize((900, int(emo.height * 900 / emo.width)), Image.LANCZOS)
    for f in range(FPS * dur):
        t = f / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img)
        d.text((W / 2, 230), "ADIVINHE", font=font("Bold", 100), fill=WHITE, anchor="mm")
        d.text((W / 2, 345), "A MÚSICA", font=font("Bold", 100), fill=GOLD, anchor="mm")
        d.text((W / 2, 450), "só pelos emojis", font=font("Medium", 48), fill=GRAY, anchor="mm")
        bars.draw(d, t, 1560, 140 if t < 6.2 else 80)
        a = ease(t / 0.6)
        if t < 6.0:
            s = 0.85 + 0.15 * a
            e = emo.resize((int(emo.width * s), int(emo.height * s)), Image.LANCZOS)
            img.alpha_composite(e, (int((W - e.width) / 2), int(640 - e.height / 2)))
            d = ImageDraw.Draw(img)
            if t >= 1.0:
                countdown(d, 1.0, t)
            else:
                d.text((W / 2, 1000), "Valendo!", font=font("Bold", 80), fill=WHITE, anchor="mm")
        else:
            img.alpha_composite(emo, (int((W - emo.width) / 2), int(640 - emo.height / 2)))
            a = ease((t - 6.0) / 0.5)
            y = 1020 + 40 * (1 - a)
            img = card(img, [80, y - 190, W - 80, y + 190], a)
            d = ImageDraw.Draw(img)
            d.text((W / 2, y - 95), "É...", font=font("Medium", 52), fill=GRAY + (int(255 * a),), anchor="mm")
            d.text((W / 2, y + 5), spec["titulo"], font=fit(d, spec["titulo"], "Bold", 96, 860),
                   fill=GOLD + (int(255 * a),), anchor="mm")
            d.text((W / 2, y + 110), spec["artista"], font=fit(d, spec["artista"], "Medium", 52, 860),
                   fill=WHITE + (int(255 * a),), anchor="mm")
            if t > 7.5:
                b = ease((t - 7.5) / 0.5)
                d.text((W / 2, 1660), "Acertou? Comenta aqui!", font=font("Bold", 60), fill=WHITE + (int(255 * b),), anchor="mm")
        d.text((W / 2, 1800), "@rotina.musical", font=font("Bold", 40), fill=GOLD, anchor="mm")
        img.convert("RGB").save(f"{out}/f{f:04d}.jpg", quality=90)
    return dur


def frames_batalha(spec, out):
    dur = 10
    bg, bars = background(), Bars(spec.get("seed", 2))
    for f in range(FPS * dur):
        t = f / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img)
        d.text((W / 2, 230), "QUAL É", font=font("Bold", 100), fill=WHITE, anchor="mm")
        d.text((W / 2, 345), "A MELHOR?", font=font("Bold", 100), fill=GOLD, anchor="mm")
        d.text((W / 2, 450), spec.get("tema", ""), font=fit(d, spec.get("tema", ""), "Medium", 48, 900), fill=GRAY, anchor="mm")
        for i, (key, y0, t0) in enumerate((("a", 700, 0.4), ("b", 1240, 1.6))):
            a = ease((t - t0) / 0.6)
            if a <= 0:
                continue
            x_off = (1 - a) * (-120 if i == 0 else 120)
            box = [80 + x_off, y0 - 170, W - 80 + x_off, y0 + 170]
            img = card(img, box, a)
            d = ImageDraw.Draw(img)
            cx = 190 + x_off
            d.ellipse([cx - 60, y0 - 60, cx + 60, y0 + 60], fill=GOLD + (int(255 * a),))
            d.text((cx, y0), key.upper(), font=font("Bold", 70), fill=DARK + (int(255 * a),), anchor="mm")
            title, artist = spec[key]
            d.text((300 + x_off, y0 - 35), title, font=fit(d, title, "Bold", 70, 680), fill=WHITE + (int(255 * a),), anchor="lm")
            d.text((302 + x_off, y0 + 50), artist, font=fit(d, artist, "Regular", 44, 680), fill=GRAY + (int(255 * a),), anchor="lm")
        if t > 2.4:
            a = ease((t - 2.4) / 0.4)
            pulse = 1 + 0.06 * math.sin(t * 6)
            r = int(95 * (0.6 + 0.4 * a) * pulse)
            d.ellipse([W / 2 - r, 970 - r, W / 2 + r, 970 + r], fill=GOLD)
            d.text((W / 2, 970), "VS", font=font("Bold", int(80 * (0.6 + 0.4 * a))), fill=DARK, anchor="mm")
        bars.draw(d, t, 1580, 60)
        if t > 3.4:
            b = ease((t - 3.4) / 0.5)
            d.text((W / 2, 1670), "Vota nos comentários: A ou B", font=font("Bold", 56), fill=WHITE + (int(255 * b),), anchor="mm")
        d.text((W / 2, 1800), "@rotina.musical", font=font("Bold", 40), fill=GOLD, anchor="mm")
        img.convert("RGB").save(f"{out}/f{f:04d}.jpg", quality=90)
    return dur


def frames_fato(spec, out):
    linhas = spec["linhas"]
    dur = 4 + 4 * len(linhas)
    bg, bars = background(), Bars(spec.get("seed", 3))
    for f in range(FPS * dur):
        t = f / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img)
        d.text((W / 2, 230), spec.get("titulo", "VOCÊ SABIA?").upper(), font=font("Bold", 96), fill=GOLD, anchor="mm")
        d.text((W / 2, 340), spec["musica"], font=fit(d, spec["musica"], "Bold", 64, 920), fill=WHITE, anchor="mm")
        d.text((W / 2, 420), spec["artista"], font=fit(d, spec["artista"], "Medium", 44, 920), fill=GRAY, anchor="mm")
        idx = min(len(linhas) - 1, int(max(0, t - 1.0) // 4))
        a = ease((t - 1.0 - 4 * idx) / 0.5) if t >= 1.0 else 0
        if a > 0:
            img = card(img, [80, 620, W - 80, 1320], a)
            d = ImageDraw.Draw(img)
            d.text((W / 2, 700), f"{idx + 1}/{len(linhas)}", font=font("Bold", 44), fill=GOLD + (int(255 * a),), anchor="mm")
            fl = font("Medium", 60)
            ls = wrap(d, linhas[idx], fl, 820)
            y = 970 - (len(ls) - 1) * 42
            for ln in ls:
                d.text((W / 2, y), ln, font=fl, fill=WHITE + (int(255 * a),), anchor="mm")
                y += 84
        bars.draw(d, t, 1560, 60)
        if t > dur - 3:
            b = ease((t - dur + 3) / 0.5)
            d.text((W / 2, 1670), "Salva e manda pra alguém!", font=font("Bold", 56), fill=WHITE + (int(255 * b),), anchor="mm")
        d.text((W / 2, 1800), "@rotina.musical", font=font("Bold", 40), fill=GOLD, anchor="mm")
        img.convert("RGB").save(f"{out}/f{f:04d}.jpg", quality=90)
    return dur


# ---------------- trilha própria ----------------

SR = 44100
PROGS = [[0, 7, 9, 5], [9, 5, 0, 7], [0, 9, 5, 7], [0, 5, 9, 7], [2, 7, 0, 9]]


def nfreq(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def tone(freq, n, harm=(1, .5, .25), decay=None):
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * freq * (k + 1) * t) for k, a in enumerate(harm))
    env = np.minimum(1, t / 0.01) * (np.exp(-t * decay) if decay else 1)
    return s * env


def music(dur, seed):
    r = random.Random(seed)
    bpm = r.choice([96, 104, 110, 116, 120, 124])
    root = 48 + r.choice([0, 2, 3, 5, 7, 9])
    prog = r.choice(PROGS)
    beat = 60 / bpm
    n = int(SR * (dur + 0.5))
    mix = np.zeros(n)
    bar = 4 * beat
    nb = int(math.ceil(dur / bar)) + 1
    arp_pat = r.choice([[0, 4, 7, 12], [0, 7, 4, 7], [0, 4, 7, 4], [12, 7, 4, 0]])
    for b in range(nb):
        deg = prog[b % 4]
        minor = deg in (9, 2, 4)
        third = 3 if minor else 4
        chord = [root + 12 + deg, root + 12 + deg + third, root + 12 + deg + 7]
        st = int(b * bar * SR)
        ln = int(bar * SR)
        if st >= n:
            break
        ln = min(ln, n - st)
        # pad
        pad = sum(tone(nfreq(m), ln, harm=(1, .3, .1)) for m in chord) * 0.05
        fade = np.minimum(1, np.minimum(np.arange(ln) / (0.08 * SR), (ln - np.arange(ln)) / (0.08 * SR)))
        mix[st:st + ln] += pad * fade
        # baixo e bateria por tempo
        for q in range(4):
            s2 = st + int(q * beat * SR)
            if s2 >= n:
                break
            l2 = min(int(beat * SR), n - s2)
            bassn = root + deg - 12 if q % 2 == 0 else root + deg
            mix[s2:s2 + l2] += tone(nfreq(bassn), l2, harm=(1, .4), decay=4) * 0.18
            # kick
            tk = np.arange(min(int(0.25 * SR), l2)) / SR
            kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 12)
            mix[s2:s2 + len(kick)] += kick * 0.45
            # chimbal no contratempo
            s3 = s2 + int(beat * SR / 2)
            if s3 < n:
                lh = min(int(0.06 * SR), n - s3)
                th = np.arange(lh) / SR
                mix[s3:s3 + lh] += np.random.default_rng(seed * 100 + b * 4 + q).standard_normal(lh) * np.exp(-th * 60) * 0.05
            # palma no 2 e 4
            if q in (1, 3):
                lc = min(int(0.12 * SR), l2)
                tc = np.arange(lc) / SR
                mix[s2:s2 + lc] += np.random.default_rng(seed + b * 7 + q).standard_normal(lc) * np.exp(-tc * 25) * 0.08
        # arpejo em colcheias
        for e in range(8):
            s4 = st + int(e * beat / 2 * SR)
            if s4 >= n:
                break
            l4 = min(int(beat / 2 * SR), n - s4)
            m = chord[0] + 12 + arp_pat[e % 4] - (0 if arp_pat[e % 4] != 4 else (4 - third))
            mix[s4:s4 + l4] += tone(nfreq(m), l4, harm=(1, .2), decay=7) * 0.06
    mix = mix[:int(SR * dur)]
    fi, fo = int(0.3 * SR), int(1.2 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.8
    return (mix * 32767).astype(np.int16)


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    dst = sys.argv[2]
    tmp = tempfile.mkdtemp()
    fr = os.path.join(tmp, "frames")
    os.makedirs(fr)
    dur = {"emojis": frames_emojis, "batalha": frames_batalha, "fato": frames_fato}[spec["formato"]](spec, fr)
    wav = os.path.join(tmp, "trilha.wav")
    pcm = music(dur, spec.get("seed", 1))
    with wave.open(wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{fr}/f%04d.jpg", "-i", wav,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-shortest", "-movflags", "+faststart", dst], check=True)
    # capa ao lado do vídeo (no quiz, um frame ANTES da resposta, para não entregar)
    cover = dst.rsplit(".", 1)[0] + "-capa.jpg"
    tcap = {"emojis": 2.0, "batalha": 8.5, "fato": 2.0}[spec["formato"]]
    last = sorted(os.listdir(fr))[int(FPS * tcap)]
    Image.open(os.path.join(fr, last)).save(cover, quality=92)
    subprocess.run(["rm", "-rf", tmp])
    print("ok", dst, dur, "s")


if __name__ == "__main__":
    main()
