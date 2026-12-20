# -*- coding: utf-8 -*-
import os
from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, "assets")
os.makedirs(OUT_DIR, exist_ok=True)


def remove_green(im):
    rgba = im.convert("RGBA")
    px = rgba.getdata()
    new_px = []
    for r, g, b, a in px:
        if a > 0 and g > 165 and r < 130 and b < 130:
            new_px.append((r, g, b, 0))
        else:
            new_px.append((r, g, b, a))
    rgba.putdata(new_px)
    return rgba


def save_grid_crops(src_name, cols, rows, names, clean_green=False, pad_ratio=0.04):
    src_path = os.path.join(BASE_DIR, src_name)
    if not os.path.exists(src_path):
        print("파일 없음:", src_path)
        return
    im = Image.open(src_path).convert("RGBA")
    if clean_green:
        im = remove_green(im)
    w, h = im.size
    cw, ch = w / cols, h / rows
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(names):
                break
            x0 = int(c * cw + cw * pad_ratio)
            y0 = int(r * ch + ch * pad_ratio)
            x1 = int((c + 1) * cw - cw * pad_ratio)
            y1 = int((r + 1) * ch - ch * pad_ratio)
            crop = im.crop((x0, y0, x1, y1))
            out_name = names[idx]
            if out_name:
                crop.save(os.path.join(OUT_DIR, out_name))
                print("저장됨:", out_name)
            idx += 1


if __name__ == "__main__":
    green_names = [
        "stand_open.png",
        "stand_closed.png",
        "",
        "",
        "aegyo.png",
        "",
    ]
    save_grid_crops("초록 배경의 사랑스러운 고양이 스티커 시트.png", 2, 3, green_names, clean_green=True, pad_ratio=0.03)

    orange_names = [
        "", "", "walk.png", "", "",
        "sleep.png", "", "", "eat.png", "",
        "annoyed.png", "", "", "groom.png", "drag.png",
        "", "", "scratch.png", "", "",
    ]
    save_grid_crops("귀여운 오렌지 고양이 스티커 모음.png", 5, 4, orange_names, clean_green=False, pad_ratio=0.04)