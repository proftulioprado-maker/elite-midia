"""Reel 1080x1920 em tela dividida (estilo "foto em cima, faixa com gancho, vídeo embaixo").

  ┌──────────────┐  0
  │  FOTO        │  foto (recorte central, preenche a área)
  ├──────────────┤  ALTURA_FOTO
  │  GANCHO      │  faixa branca com texto escuro (Poppins Bold, até 3 linhas)
  ├──────────────┤
  │  VÍDEO       │  vídeo (recorte central), com @rotina.musical por cima
  └──────────────┘  1920

Uso:
  python3 modelo_reel_tela_dividida.py --foto foto.jpg --video video.mp4 \
      --gancho "Não é qualquer artista que consegue cantar essa." \
      --saida reel.mp4 [--inicio 12] [--duracao 45] [--mudo]

- A foto e o vídeo são fornecidos pelo dono (material que ele tem direito de usar).
  O script não busca imagens nem vídeos na internet.
- --inicio/--duracao cortam o trecho do vídeo (padrão: do 0 até o fim, máx. 90 s).
- --foco escolhe que parte do vídeo horizontal aparece (0 esquerda, 0.5 centro, 1 direita);
  aceita trechos: "0.95,0.5@26" = 0.95 no começo e 0.5 a partir de 26 s do Reel.
- --foco-foto escolhe o recorte vertical da foto (0 topo, 0.5 centro, 1 base).
- No --gancho, use "|" para forçar a quebra de linha.
- --mudo tira o áudio do vídeo: útil para acrescentar a música pela biblioteca
  do Instagram no app, que é licenciada e evita o Reel ser silenciado.
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
ALTURA_FOTO = 700
ALTURA_FAIXA = 230
TOPO_VIDEO = ALTURA_FOTO + ALTURA_FAIXA          # 930
ALTURA_VIDEO = H - TOPO_VIDEO                     # 990
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
DARK = (28, 26, 24)
GOLD = (226, 178, 72)


def font(w, s):
    return ImageFont.truetype(F + w + ".ttf", s)


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def faixa(texto, caminho):
    im = Image.new("RGB", (W, ALTURA_FAIXA), (255, 255, 255))
    d = ImageDraw.Draw(im)
    # prefere 2 linhas (fica como no estilo viral); só aceita 3 se não couber em 2
    escolha = None
    for max_linhas in (2, 3):
        for tam in range(64, 34, -2):
            f = font("Bold", tam)
            lines = [l for parte in texto.split("|") for l in wrap(d, parte.strip(), f, W - 120)]
            alt = len(lines) * int(tam * 1.22)
            if len(lines) <= max_linhas and alt <= ALTURA_FAIXA - 40 and all(d.textlength(l, font=f) <= W - 120 for l in lines):
                escolha = (tam, f, lines, alt)
                break
        if escolha:
            break
    if not escolha:
        raise SystemExit("Gancho longo demais: encurte o texto.")
    tam, f, lines, alt = escolha
    y = (ALTURA_FAIXA - alt) / 2
    for l in lines:
        d.text((W / 2, y + tam * 0.61), l, font=f, fill=DARK, anchor="mm")
        y += int(tam * 1.22)
    im.save(caminho)


def marca(caminho):
    im = Image.new("RGBA", (W, ALTURA_VIDEO), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W / 2 + 2, 92), "@rotina.musical", font=font("Bold", 40), fill=(0, 0, 0, 120), anchor="mm")
    d.text((W / 2, 90), "@rotina.musical", font=font("Bold", 40), fill=GOLD + (235,), anchor="mm")
    im.save(caminho)


def expr_foco(foco):
    """Expressão de recorte horizontal: "0.5" ou por trechos "0.95,0.5@26"
    (0.95 do início e 0.5 a partir de 26 s do Reel)."""
    vals = []
    for p in str(foco).split(","):
        if p.strip():
            v, _, t = p.strip().partition("@")
            vals.append((float(t) if t else 0.0, float(v)))
    vals.sort()
    expr = f"(iw-ow)*{vals[-1][1]}"
    for i in range(len(vals) - 2, -1, -1):
        expr = f"if(lt(t\\,{vals[i + 1][0]})\\,(iw-ow)*{vals[i][1]}\\,{expr})"
    return f"'{expr}'"


def duracao_video(v):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", v],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


def tem_audio(v):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", v], capture_output=True, text=True).stdout
    return bool(out.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--foto", required=True)
    ap.add_argument("--video", required=True)
    ap.add_argument("--gancho", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--inicio", type=float, default=0.0)
    ap.add_argument("--duracao", type=float, default=None)
    ap.add_argument("--mudo", action="store_true")
    ap.add_argument("--foco-foto", type=float, default=0.5, help="recorte vertical da foto: 0 = topo, 0.5 = centro, 1 = base (use perto de 0 em fotos verticais para não cortar o rosto)")
    ap.add_argument("--foco", default="0.5", help="0 = esquerda, 0.5 = centro, 1 = direita (recorte horizontal do vídeo)")
    a = ap.parse_args()

    total = duracao_video(a.video) - a.inicio
    dur = min(a.duracao or total, total, 90.0)
    tmp = tempfile.mkdtemp()
    fx, mk = os.path.join(tmp, "faixa.png"), os.path.join(tmp, "marca.png")
    faixa(a.gancho, fx)
    marca(mk)

    filtro = (
        f"color=c=black:s={W}x{H}:r=30:d={dur}[bg];"
        f"[0:v]scale={W}:{ALTURA_FOTO}:force_original_aspect_ratio=increase,crop={W}:{ALTURA_FOTO}:(iw-{W})/2:(ih-{ALTURA_FOTO})*{a.foco_foto},setsar=1[foto];"
        f"[1:v]scale={W}:{ALTURA_VIDEO}:force_original_aspect_ratio=increase,crop={W}:{ALTURA_VIDEO}:{expr_foco(a.foco)}:0,"
        f"setsar=1,fps=30[vid];"
        f"[vid][3:v]overlay=0:0[vidm];"
        f"[bg][foto]overlay=0:0[a];"
        f"[a][2:v]overlay=0:{ALTURA_FOTO}[b];"
        f"[b][vidm]overlay=0:{TOPO_VIDEO}:shortest=1[v]"
    )
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-loop", "1", "-i", a.foto,
           "-ss", str(a.inicio), "-t", str(dur), "-i", a.video,
           "-loop", "1", "-i", fx,
           "-loop", "1", "-i", mk,
           "-filter_complex", filtro, "-map", "[v]"]
    if not a.mudo and tem_audio(a.video):
        cmd += ["-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-t", str(dur), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", a.saida]
    subprocess.run(cmd, check=True)
    print(f"ok: {a.saida} ({dur:.1f}s)")


if __name__ == "__main__":
    main()
