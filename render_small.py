from PIL import Image, ImageDraw, ImageFont
import os

def render(text_path, out_path, font_size=12, padding=12):
    with open(text_path, encoding="utf-8-sig") as f:
        lines = f.read().splitlines()
    font = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", font_size)
    dummy = Image.new("RGB", (1,1)); d = ImageDraw.Draw(dummy)
    max_w = 0
    for line in lines:
        bbox = d.textbbox((0,0), line, font=font)
        max_w = max(max_w, bbox[2]-bbox[0])
    line_h = font_size + 4
    w = max_w + padding*2; h = len(lines)*line_h + padding*2
    img = Image.new("RGB", (w,h), "white")
    draw = ImageDraw.Draw(img)
    y = padding
    for line in lines:
        draw.text((padding,y), line, fill="black", font=font); y += line_h
    img.save(out_path)
    print("saved", out_path)

render(r"D:\PhPLabs\colloquium\docs\audit\route-cache.txt", r"D:\PhPLabs\colloquium\docs\audit\route-cache.png")
render(r"D:\PhPLabs\colloquium\docs\audit\route-clear.txt", r"D:\PhPLabs\colloquium\docs\audit\route-clear.png")
