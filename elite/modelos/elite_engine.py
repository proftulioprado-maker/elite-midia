"""Gerador de posts da @agenciaelitedigitalpro (identidade da Elite Digital Pro).

Uso:
  python3 elite_engine.py spec.json PASTA_SAIDA

Gera, conforme "formato":
  carrossel -> slide01.jpg ... slideNN.jpg (1080x1350; o último slide "Siga" é automático)
  imagem    -> post.jpg (1080x1350)
  reel      -> reel.mp4 (1080x1920, 30 fps, trilha instrumental própria sintetizada aqui) + capa.jpg

Specs (texto em português; "destaque" sai em laranja):
  {"formato": "carrossel", "tag": "GUIA RÁPIDO", "destaque": "3 ajustes",
   "titulo": "que fazem seu perfil aparecer mais", "subtitulo": "Arraste e aplique hoje.",
   "slides": [{"titulo": "Nome no perfil com palavra-chave", "texto": "...", "dica": "..."}, ...],   # 3 a 8
   "fechamento": "Qual desses você vai aplicar primeiro?"}
  {"formato": "imagem", "tag": "DICA DO DIA", "destaque": "1 frase", "titulo": "...", "texto": "...", "dica": "..."}
  {"formato": "reel", "gancho": "Texto do gancho", "destaque": "parte em laranja",
   "cenas": [{"titulo": "...", "texto": "..."}, ...],   # 3 a 6 cenas
   "fechamento": "Salva pra não esquecer", "seed": 7, "trilha": "opcional: nome do arquivo em elite/trilhas/"}

Trilha do reel: trecho de uma das músicas próprias do dono em elite/trilhas/ (feitas no Suno), escolhida pela
seed ou por "trilha". Só se a pasta estiver vazia usa a trilha sintetizada.

O CTA "Siga @agenciaelitedigitalpro para aprender mais" é colocado automaticamente no fim de todo formato.
"""
import json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
LOGO = os.path.join(ROOT, "marca", "logo-elite-horizontal.png")
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
ORANGE = (247, 97, 10)
WHITE = (245, 246, 248)
GRAY = (165, 170, 180)
BOXBG = (60, 47, 39)
HANDLE = "@agenciaelitedigitalpro"
_fc = {}


def font(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(F + w + ".ttf", s)
    return _fc[k]


def wrap(d, text, f, maxw):
    lines = []
    for para in str(text).split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def fit(d, text, weight, size, maxw, maxlines, minsize=34):
    while size > minsize:
        f = font(weight, size)
        ls = wrap(d, text, f, maxw)
        if len(ls) <= maxlines and all(d.textlength(l, font=f) <= maxw for l in ls):
            return f, ls
        size -= 2
    f = font(weight, minsize)
    return f, wrap(d, text, f, maxw)


def background(w, h):
    y = np.linspace(0, 1, h)[:, None]
    top, bot = np.array([34, 41, 49]), np.array([17, 20, 25])
    arr = (top * (1 - y) + bot * y)[:, None, :].repeat(w, 1).reshape(h, w, 3)
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt((xx - w * 1.02) ** 2 + (yy + h * 0.02) ** 2) / (w * 0.75)
    glow = np.clip(1 - dist, 0, 1) ** 1.6
    arr = arr * (1 - glow[..., None] * 0.55) + np.array([110, 62, 35]) * glow[..., None] * 0.55
    img = Image.fromarray(arr.astype(np.uint8))
    d = ImageDraw.Draw(img)
    for x in range(0, w, 90):
        d.line([(x, 0), (x, h)], fill=(40, 46, 54), width=1)
    for yv in range(0, h, 90):
        d.line([(0, yv), (w, yv)], fill=(40, 46, 54), width=1)
    return img


_logo = None


def logo(width=250):
    global _logo
    if _logo is None:
        _logo = Image.open(LOGO).convert("RGBA")
    return _logo.resize((width, int(_logo.height * width / _logo.width)), Image.LANCZOS)


def pill(d, x, y, text, size=24, fill=ORANGE, color=WHITE):
    f = font("Bold", size)
    tw = d.textlength(text, font=f)
    h = size + 34
    d.rounded_rectangle([x, y, x + tw + 34, y + h], radius=h // 2, fill=fill)
    d.text((x + 17, y + h / 2), text, font=f, fill=color, anchor="lm")
    return y + h


def box(d, x0, y0, x1, label, text, f):
    lines = wrap(d, text, f, x1 - x0 - 60)
    lh = int(f.size * 1.45)
    h = 30 + 34 + 14 + lh * len(lines) + 30
    d.rounded_rectangle([x0, y0, x1, y0 + h], radius=28, fill=BOXBG, outline=ORANGE, width=3)
    d.text((x0 + 30, y0 + 30), label, font=font("Bold", 26), fill=ORANGE)
    yy = y0 + 30 + 34 + 14
    for l in lines:
        d.text((x0 + 30, yy), l, font=f, fill=WHITE)
        yy += lh
    return y0 + h


def footer(img, page=None, arrow=False):
    d = ImageDraw.Draw(img)
    lg = logo(250)
    img.paste(lg, (80, img.height - 80 - lg.height), lg)
    if page:
        d.text((1000, img.height - 110), page, font=font("Regular", 30), fill=GRAY, anchor="rm")
    if arrow:
        y = img.height - 68
        d.text((940, y), "arraste", font=font("Medium", 30), fill=ORANGE, anchor="rm")
        d.line([(958, y), (998, y)], fill=ORANGE, width=4)
        d.polygon([(1000, y), (986, y - 10), (986, y + 10)], fill=ORANGE)


def text_block(d, x, y, lines, f, color, gap=1.18):
    lh = int(f.size * gap)
    for l in lines:
        d.text((x, y), l, font=f, fill=color)
        y += lh
    return y


# ---------------- carrossel / imagem ----------------

def cover_slide(spec, n, total):
    img = background(1080, 1350)
    d = ImageDraw.Draw(img)
    y = pill(d, 80, 170, spec.get("tag", "DICA").upper()) + 70
    f, ls = fit(d, spec["destaque"], "Bold", 150, 920, 2, 90)
    y = text_block(d, 80, y, ls, f, ORANGE, 1.05) + 34
    f, ls = fit(d, spec["titulo"], "Bold", 84, 900, 4, 54)
    y = text_block(d, 80, y, ls, f, WHITE, 1.15) + 40
    if spec.get("subtitulo"):
        f, ls = fit(d, spec["subtitulo"], "Regular", 38, 880, 3, 30)
        text_block(d, 80, y, ls, f, GRAY, 1.4)
    footer(img, f"1/{total}", arrow=True)
    return img


def content_slide(s, i, n, total):
    img = background(1080, 1350)
    d = ImageDraw.Draw(img)
    d.text((80, 230), f"{i:02d}", font=font("Bold", 190), fill=ORANGE)
    y = 520
    f, ls = fit(d, s["titulo"], "Bold", 64, 920, 3, 44)
    y = text_block(d, 80, y, ls, f, WHITE, 1.15) + 30
    f, ls = fit(d, s["texto"], "Regular", 40, 920, 6, 30)
    y = text_block(d, 80, y, ls, f, GRAY, 1.42) + 40
    if s.get("dica"):
        fb = font("Medium", 34 if len(s["dica"]) < 120 else 30)
        y = box(d, 80, y, 1000, s.get("rotulo", "DICA DE OURO").upper(), s["dica"], fb)
    if y > 1150:
        raise SystemExit(f"slide {n} passou do limite (texto longo demais): {s['titulo']}")
    footer(img, f"{n}/{total}", arrow=n < total)
    return img


def follow_slide(fechamento, n, total, page=True):
    img = background(1080, 1350)
    d = ImageDraw.Draw(img)
    y = 250
    f, ls = fit(d, fechamento or "Gostou da dica?", "Bold", 86, 900, 3, 56)
    y = text_block(d, 80, y, ls, f, WHITE, 1.15) + 40
    f, ls = fit(d, "Toda semana a gente ensina marketing digital na prática, do jeito simples.", "Regular", 40, 900, 3, 30)
    y = text_block(d, 80, y, ls, f, GRAY, 1.42) + 60
    d.rounded_rectangle([80, y, 1000, y + 120], radius=60, fill=ORANGE)
    d.text((540, y + 60), "Siga para aprender mais", font=font("Bold", 48), fill=WHITE, anchor="mm")
    d.text((540, y + 190), HANDLE, font=font("Medium", 40), fill=WHITE, anchor="mm")
    d.text((540, y + 250), "Salve este post e mande para quem precisa", font=font("Regular", 32), fill=GRAY, anchor="mm")
    footer(img, f"{n}/{total}" if page else None)
    return img


def make_carrossel(spec, out):
    slides = spec["slides"]
    if not 3 <= len(slides) <= 8:
        raise SystemExit("carrossel: use de 3 a 8 slides de conteúdo")
    total = len(slides) + 2
    imgs = [cover_slide(spec, 1, total)]
    for i, s in enumerate(slides, 1):
        imgs.append(content_slide(s, i, i + 1, total))
    imgs.append(follow_slide(spec.get("fechamento"), total, total))
    paths = []
    for k, im in enumerate(imgs, 1):
        p = os.path.join(out, f"slide{k:02d}.jpg")
        im.save(p, quality=92)
        paths.append(p)
    return paths


def make_imagem(spec, out):
    img = background(1080, 1350)
    d = ImageDraw.Draw(img)
    y = pill(d, 80, 120, spec.get("tag", "DICA DO DIA").upper()) + 50
    f, ls = fit(d, spec["destaque"], "Bold", 120, 920, 2, 70)
    y = text_block(d, 80, y, ls, f, ORANGE, 1.05) + 26
    f, ls = fit(d, spec["titulo"], "Bold", 68, 920, 3, 46)
    y = text_block(d, 80, y, ls, f, WHITE, 1.15) + 26
    if spec.get("texto"):
        f, ls = fit(d, spec["texto"], "Regular", 36, 920, 4, 28)
        y = text_block(d, 80, y, ls, f, GRAY, 1.4) + 30
    if spec.get("dica"):
        y = box(d, 80, y, 1000, spec.get("rotulo", "DICA DE OURO").upper(), spec["dica"], font("Medium", 32)) + 30
    d.rounded_rectangle([80, y, 1000, y + 90], radius=45, fill=ORANGE)
    d.text((540, y + 45), f"Siga {HANDLE} para aprender mais", font=font("Bold", 34), fill=WHITE, anchor="mm")
    if y + 90 > 1180:
        raise SystemExit("imagem: texto longo demais, encurte")
    footer(img)
    p = os.path.join(out, "post.jpg")
    img.save(p, quality=92)
    return [p]


# ---------------- reel ----------------

W, H, FPS = 1080, 1920, 30


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def layer_text(blocks, width=920):
    """blocks: lista de (texto, peso, tamanho, cor, maxlinhas, espaço_depois). Devolve RGBA."""
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    rendered, hgt = [], 0
    for text, wgt, size, color, ml, after in blocks:
        f, ls = fit(tmp, text, wgt, size, width, ml, 34)
        lh = int(f.size * (1.12 if wgt == "Bold" else 1.38))
        rendered.append((f, ls, color, lh, after))
        hgt += lh * len(ls) + after
    im = Image.new("RGBA", (width + 20, hgt + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y = 0
    for f, ls, color, lh, after in rendered:
        for l in ls:
            d.text((0, y), l, font=f, fill=color)
            y += lh
        y += after
    return im


def card_layer(text, label):
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = font("Medium", 44)
    lines = wrap(tmp, text, f, 840)
    h = 30 + 36 + 16 + int(44 * 1.45) * len(lines) + 34
    im = Image.new("RGBA", (921, h + 4), (0, 0, 0, 0))
    box(ImageDraw.Draw(im), 0, 0, 920, label, text, f)
    return im


def make_reel(spec, out):
    bg = background(W, H).convert("RGBA")
    lg = logo(300)
    bg.alpha_composite(lg, (80, H - 120 - lg.height))
    dd = ImageDraw.Draw(bg)
    dd.text((1000, H - 120 - lg.height // 2), HANDLE, font=font("Medium", 30), fill=GRAY, anchor="rm")
    scenes = []
    hook = layer_text([(spec["gancho"], "Bold", 96, WHITE, 5, 24), (spec.get("destaque", ""), "Bold", 104, ORANGE, 3, 0)])
    scenes.append(("hook", 3.8, [hook]))
    cenas = spec["cenas"]
    if not 3 <= len(cenas) <= 6:
        raise SystemExit("reel: use de 3 a 6 cenas")
    for i, c in enumerate(cenas, 1):
        num = layer_text([(f"{i:02d}", "Bold", 170, ORANGE, 1, 0)])
        tit = layer_text([(c["titulo"], "Bold", 84, WHITE, 4, 0)])
        layers = [num, tit]
        if c.get("texto"):
            layers.append(card_layer(c["texto"], c.get("rotulo", "COMO FAZER").upper()))
        dur = 4.2 + min(2.6, len(c.get("texto", "")) / 60)
        scenes.append(("tip", dur, layers))
    end = layer_text([(spec.get("fechamento", "Salva pra não esquecer"), "Bold", 84, WHITE, 3, 40),
                      ("Siga para aprender mais", "Bold", 92, ORANGE, 2, 30), (HANDLE, "Medium", 52, WHITE, 1, 0)])
    scenes.append(("end", 3.8, [end]))
    total = sum(s[1] for s in scenes)
    tmp = tempfile.mkdtemp()
    fr = os.path.join(tmp, "f")
    os.makedirs(fr)
    k, t0 = 0, 0.0
    cover_saved = False
    for kind, dur, layers in scenes:
        n = int(round(dur * FPS))
        heights = [l.height for l in layers]
        gap = 40
        block = sum(heights) + gap * (len(layers) - 1)
        ystart = max(260, (H - block) // 2 - 60)
        for j in range(n):
            t = j / FPS
            img = bg.copy()
            d = ImageDraw.Draw(img)
            prog = (t0 + t) / total
            d.rounded_rectangle([80, 120, 1000, 132], radius=6, fill=(50, 56, 64))
            d.rounded_rectangle([80, 120, 80 + max(12, int(920 * prog)), 132], radius=6, fill=ORANGE)
            y = ystart
            for li, l in enumerate(layers):
                a = ease((t - 0.18 * li) / 0.45)
                if j > n - 8:
                    a *= (n - j) / 8
                if a > 0:
                    lay = l.copy()
                    if a < 1:
                        lay.putalpha(lay.getchannel("A").point(lambda v, a=a: int(v * a)))
                    img.alpha_composite(lay, (80, int(y + 50 * (1 - a))))
                y += l.height + gap
            img.convert("RGB").save(os.path.join(fr, f"f{k:05d}.jpg"), quality=90)
            if kind == "hook" and j == int(1.5 * FPS) and not cover_saved:
                img.convert("RGB").save(os.path.join(out, "capa.jpg"), quality=92)
                cover_saved = True
            k += 1
        t0 += dur
    wav = os.path.join(tmp, "trilha.wav")
    pcm, ch = track_audio(k / FPS, spec.get("seed", 1), spec.get("trilha"))
    with wave.open(wav, "wb") as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    dst = os.path.join(out, "reel.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{fr}/f%05d.jpg", "-i", wav,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-shortest", "-movflags", "+faststart", dst], check=True)
    subprocess.run(["rm", "-rf", tmp])
    return [dst, os.path.join(out, "capa.jpg")]


# ---------------- trilha própria (sintetizada, sem áudio de terceiros) ----------------

SR = 44100
PROGS = [[0, 7, 9, 5], [9, 5, 0, 7], [0, 9, 5, 7], [0, 5, 9, 7], [2, 7, 0, 9]]


def nfreq(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tone(freq, n, harm=(1, .5, .25), decay=None):
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * freq * (k + 1) * t) for k, a in enumerate(harm))
    return s * np.minimum(1, t / 0.01) * (np.exp(-t * decay) if decay else 1)


def music(dur, seed):
    r = random.Random(seed)
    bpm = r.choice([92, 98, 104, 110, 116])
    root = 48 + r.choice([0, 2, 3, 5, 7, 9])
    prog = r.choice(PROGS)
    beat = 60 / bpm
    n = int(SR * (dur + 0.5))
    mix = np.zeros(n)
    bar = 4 * beat
    arp = r.choice([[0, 4, 7, 12], [0, 7, 4, 7], [12, 7, 4, 0]])
    for b in range(int(math.ceil(dur / bar)) + 1):
        deg = prog[b % 4]
        third = 3 if deg in (9, 2, 4) else 4
        chord = [root + 12 + deg, root + 12 + deg + third, root + 12 + deg + 7]
        st = int(b * bar * SR)
        if st >= n:
            break
        ln = min(int(bar * SR), n - st)
        fade = np.minimum(1, np.minimum(np.arange(ln) / (0.08 * SR), (ln - np.arange(ln)) / (0.08 * SR)))
        mix[st:st + ln] += sum(tone(nfreq(m), ln, harm=(1, .3, .1)) for m in chord) * 0.05 * fade
        for q in range(4):
            s2 = st + int(q * beat * SR)
            if s2 >= n:
                break
            l2 = min(int(beat * SR), n - s2)
            mix[s2:s2 + l2] += tone(nfreq(root + deg - 12 if q % 2 == 0 else root + deg), l2, harm=(1, .4), decay=4) * 0.16
            tk = np.arange(min(int(0.25 * SR), l2)) / SR
            kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 12)
            mix[s2:s2 + len(kick)] += kick * 0.4
            s3 = s2 + int(beat * SR / 2)
            if s3 < n:
                lh = min(int(0.06 * SR), n - s3)
                mix[s3:s3 + lh] += np.random.default_rng(seed * 100 + b * 4 + q).standard_normal(lh) * np.exp(-np.arange(lh) / SR * 60) * 0.04
        for e in range(8):
            s4 = st + int(e * beat / 2 * SR)
            if s4 >= n:
                break
            l4 = min(int(beat / 2 * SR), n - s4)
            mix[s4:s4 + l4] += tone(nfreq(chord[0] + 12 + arp[e % 4]), l4, harm=(1, .2), decay=7) * 0.05
    mix = mix[:int(SR * dur)]
    fi, fo = int(0.3 * SR), int(1.2 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.7
    return (mix * 32767).astype(np.int16)


TRILHAS = os.path.join(ROOT, "elite", "trilhas")


def track_audio(dur, seed, nome=None):
    """Trecho de uma das músicas próprias do dono em elite/trilhas/ (criadas no Suno).
    Escolhe a faixa pelo nome (spec "trilha") ou pela seed, e o trecho mais animado que caiba no vídeo.
    Sem faixas na pasta, usa a trilha sintetizada."""
    exts = (".mp3", ".wav", ".m4a", ".aac", ".ogg", ".flac")
    files = sorted(f for f in os.listdir(TRILHAS) if f.lower().endswith(exts)) if os.path.isdir(TRILHAS) else []
    if not files:
        return music(dur, seed), 1
    r = random.Random(seed)
    f = nome if nome in files else r.choice(files)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(TRILHAS, f), "-f", "s16le", "-ac", "2",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float64) / 32768
    need = int(dur * SR)
    if len(a) <= need + SR:
        reps = need // max(1, len(a)) + 2
        a = np.tile(a, (reps, 1))
        start = 0
    else:
        sec = len(a) // SR
        rms = np.array([np.sqrt(np.mean(a[i * SR:(i + 1) * SR] ** 2)) for i in range(sec)])
        win = max(1, int(dur))
        lo = min(int(sec * 0.12), max(0, sec - win - 1))
        hi = max(lo + 1, sec - win - 1)
        cands = [(np.mean(rms[i:i + win]), i) for i in range(lo, hi)]
        cands.sort(reverse=True)
        top = cands[:max(1, len(cands) // 4)]
        start = r.choice(top)[1] * SR
    seg = a[start:start + need].copy()
    fi, fo = int(0.25 * SR), int(1.5 * SR)
    seg[:fi] *= np.linspace(0, 1, fi)[:, None]
    seg[-fo:] *= np.linspace(1, 0, fo)[:, None]
    rms = np.sqrt(np.mean(seg ** 2)) + 1e-9
    seg = seg * min(0.16 / rms, 0.95 / (np.max(np.abs(seg)) + 1e-9))
    print(f"trilha: {f} a partir de {start // SR}s")
    return (np.clip(seg, -1, 1) * 32767).astype(np.int16).reshape(-1), 2


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    fn = {"carrossel": make_carrossel, "imagem": make_imagem, "reel": make_reel}[spec["formato"]]
    for p in fn(spec, out):
        print("ok", p)


if __name__ == "__main__":
    main()
