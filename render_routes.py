from PIL import Image, ImageDraw, ImageFont
import os

def render_text_to_png(text_path, out_path, font_size=7, padding=8):
    with open(text_path, encoding="utf-8-sig") as f:
        lines = f.read().splitlines()
    font_path = "C:/Windows/Fonts/consola.ttf"
    if not os.path.exists(font_path):
        font_path = "C:/Windows/Fonts/cour.ttf"
    font = ImageFont.truetype(font_path, font_size)
    dummy = Image.new("RGB", (1,1))
    d = ImageDraw.Draw(dummy)
    max_w = 0
    for line in lines:
        bbox = d.textbbox((0,0), line, font=font)
        max_w = max(max_w, bbox[2]-bbox[0])
    line_h = font_size + 3
    w = max_w + padding*2
    h = len(lines)*line_h + padding*2
    img = Image.new("RGB", (w, h), "white")
    draw = ImageDraw.Draw(img)
    y = padding
    for line in lines:
        draw.text((padding, y), line, fill="black", font=font)
        y += line_h
    img.save(out_path)
    print("saved", out_path, w, h)

render_text_to_png(r"D:\PhPLabs\colloquium\docs\audit\route-list.txt", r"D:\PhPLabs\colloquium\docs\audit\route-list.png")
