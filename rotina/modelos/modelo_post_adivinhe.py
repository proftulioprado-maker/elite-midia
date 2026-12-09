from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
F = "/usr/share/fonts/truetype/google-fonts/Poppins-"
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
GOLD = (226, 178, 72)
GOLD2 = (255, 214, 120)
WHITE = (245, 242, 235)
GRAY = (165, 160, 150)


def font(w, s):
    return ImageFont.truetype(F + w + ".ttf", s)


def emoji_img(chars, size):
    tiles = []
    for ch in chars:
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=EMO, embedded_color=True)
        bbox = im.getbbox()
        im = im.crop(bbox)
        im = im.resize((int(im.width * size / im.height), size), Image.LANCZOS)
        tiles.append(im)
    gap = int(size * 0.25)
    w = sum(t.width for t in tiles) + gap * (len(tiles) - 1)
    out = Image.new("RGBA", (w, size), (0, 0, 0, 0))
    x = 0
    for t in tiles:
        out.alpha_composite(t, (x, 0))
        x += t.width + gap
    return out


# background
img = Image.new("RGB", (W, H), (12, 11, 10))
d = ImageDraw.Draw(img)
for y in range(H):
    t = y / H
    c = (int(22 - 12 * t), int(19 - 10 * t), int(15 - 8 * t))
    d.line([(0, y), (W, y)], fill=c)
img = img.convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([-300, -350, 600, 350], fill=(226, 178, 72, 60))
gd.ellipse([W - 450, H - 420, W + 350, H + 300], fill=(226, 178, 72, 45))
img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(160)))
d = ImageDraw.Draw(img)

# equalizer bars decoration
import random
random.seed(7)
bx = 80
for i in range(34):
    h = random.randint(14, 70)
    d.rounded_rectangle([bx, 205 - h, bx + 12, 205], 6, fill=(226, 178, 72, 255) if i % 3 else (140, 110, 45, 255))
    bx += 27

d.text((80, 250), "ADIVINHE", font=font("Bold", 104), fill=WHITE)
d.text((80, 360), "A MÚSICA", font=font("Bold", 104), fill=GOLD)
d.text((80, 485), "pelos emojis", font=font("Medium", 44), fill=GRAY)

items = [("1", "🪽⚪"), ("2", "🎨💧"), ("3", "🔥❤️"), ("4", "🌙💎")]
y = 590
for num, emo in items:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle([80, y, W - 80, y + 128], 30, fill=(255, 255, 255, 14), outline=(226, 178, 72, 90), width=2)
    img = Image.alpha_composite(img, ov)
    d = ImageDraw.Draw(img)
    d.ellipse([110, y + 24, 190, y + 104], fill=GOLD)
    d.text((150, y + 64), num, font=font("Bold", 46), fill=(20, 18, 15), anchor="mm")
    e = emoji_img(list(emo.replace("️", "")), 80)
    img.alpha_composite(e, (240, y + 24))
    d = ImageDraw.Draw(img)
    y += 150

d.text((W / 2, 1220), "Comenta seus palpites! Quem acerta as 4?", font=font("SemiBold", 40) if False else font("Medium", 40), fill=WHITE, anchor="mm")
d.text((W / 2, 1285), "@rotina.musical", font=font("Bold", 34), fill=GOLD, anchor="mm")
img.convert("RGB").save("/home/claude/rm1/post.jpg", "JPEG", quality=92)
print("ok")
