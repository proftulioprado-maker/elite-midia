import importlib.util, sys
spec = importlib.util.spec_from_file_location("m", "rotina/modelos/modelo_post_adivinhe.py")
src = open("rotina/modelos/modelo_post_adivinhe.py").read().split("# background")[0]
exec(src)
W, H = 1080, 1920
img = Image.new("RGB", (W, H), (12, 11, 10))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(22 - 12 * t), int(19 - 10 * t), int(15 - 8 * t)))
img = img.convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([-300, -300, 650, 450], fill=(226, 178, 72, 60))
gd.ellipse([W - 450, H - 500, W + 350, H + 300], fill=(226, 178, 72, 45))
img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(170)))
d = ImageDraw.Draw(img)
d.text((W / 2, 300), "RESPOSTAS", font=font("Bold", 110), fill=GOLD, anchor="mm")
d.text((W / 2, 410), "do desafio de hoje", font=font("Medium", 48), fill=WHITE, anchor="mm")
items = [("🪽⚪", "Asa Branca", "Luiz Gonzaga"), ("🎨💧", "Aquarela", "Toquinho"), ("🔥❤️", "Fogo e Paixão", "Wando"), ("🌙💎", "Lua de Cristal", "Xuxa")]
y = 540
for i, (emo, song, artist) in enumerate(items, 1):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([70, y, W - 70, y + 210], 34, fill=(255, 255, 255, 14), outline=(226, 178, 72, 90), width=2)
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.ellipse([100, y + 65, 180, y + 145], fill=GOLD)
    d.text((140, y + 105), str(i), font=font("Bold", 46), fill=(20, 18, 15), anchor="mm")
    e = emoji_img(list(emo.replace("️", "")), 70)
    img.alpha_composite(e, (215, y + 70))
    d = ImageDraw.Draw(img)
    d.text((420, y + 72), song, font=font("Bold", 56), fill=WHITE, anchor="lm")
    d.text((420, y + 140), artist, font=font("Regular", 40), fill=GRAY, anchor="lm")
    y += 245
d.text((W / 2, 1560), "Quantas você acertou?", font=font("Bold", 58), fill=WHITE, anchor="mm")
d.text((W / 2, 1640), "Me conta aqui no Direct!", font=font("Medium", 44), fill=GOLD, anchor="mm")
d.text((W / 2, 1780), "@rotina.musical", font=font("Bold", 36), fill=GOLD, anchor="mm")
img.convert("RGB").save("./story-respostas.jpg", "JPEG", quality=92)
print("ok")
