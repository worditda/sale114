#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""미국 세일 알리미 — og.jpg(1200x630) + PWA 아이콘 생성
밝은 실제 쇼핑 사진이 캔버스 전체를 채우고(풀블리드), 아래 86px 남색 밴드에만
흰색 Black Han Sans 제목·부제·날짜를 배치 — 카톡 미리보기에서 사진이 작아지지 않게.
사용법: python3 tools/make_og.py [YYYY-MM-DD]  (생략 시 data.js의 lastUpdated 사용)
매일 갱신 시 날짜만 바꿔 다시 실행하면 og.jpg 날짜가 바뀐다.
"""
import json
import os
import re
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = "/home/hatch/workspace/free-events/fonts"
BHS = os.path.join(FONTS, "BlackHanSans-Regular.ttf")
PB = os.path.join(FONTS, "Pretendard-Bold.ttf")
PR = os.path.join(FONTS, "Pretendard-Regular.ttf")
PHOTO = os.path.join(BASE, "tools", "og-photo.jpg")

COBALT = (0, 71, 171)
NAVY = (10, 30, 80)
GOLD = (198, 158, 74)
GRAY = (86, 96, 112)
PANEL = (252, 251, 247)


def font(p, s):
    return ImageFont.truetype(p, s)


def resolve_date():
    if len(sys.argv) > 1:
        return sys.argv[1]
    try:
        txt = open(os.path.join(BASE, "data.js"), encoding="utf-8").read()
        m = re.search(r'"lastUpdated"\s*:\s*"(\d{4}-\d{2}-\d{2})"', txt)
        if m:
            return m.group(1)
    except OSError:
        pass
    return "2026-12-31"


def korean_date(iso):
    y, m, d = iso.split("-")
    return f"{int(y)}년 {int(m)}월 {int(d)}일"


def make_og(iso):
    W, H = 1200, 630
    src = Image.open(PHOTO).convert("RGB")
    target_ratio = W / H
    sw, sh = src.size
    crop_h = int(sw / target_ratio)
    # Subject (face + shopping bags) sits in the upper-middle; crop there so
    # KakaoTalk's preview box shows the photo itself, not a squeezed panel.
    y0 = int(sh * 0.08)
    y0 = max(0, min(y0, sh - crop_h))
    photo = src.crop((0, y0, sw, y0 + crop_h)).resize((W, H), Image.LANCZOS)
    photo = ImageEnhance.Brightness(photo).enhance(1.06)
    photo = ImageEnhance.Color(photo).enhance(1.05)

    og = photo
    d = ImageDraw.Draw(og, "RGBA")
    # Bottom navy band, thin (86px) so the photo fills ~86% of the frame
    BAND = 86
    d.rectangle([0, H - BAND, W, H], fill=(10, 30, 80, 235))
    d.rectangle([0, H - BAND, W, H - BAND + 5], fill=GOLD)
    tf = font(BHS, 58)
    d.text((48, H - BAND + 12), "미국 세일 알리미", font=tf, fill=(255, 255, 255))
    info_f = font(PB, 30)
    info_txt = "미국 전역 모든 세일·쿠폰 매일 업데이트"
    d.text((430, H - BAND + 26), info_txt, font=info_f, fill=(240, 212, 122))
    date_f = font(PR, 26)
    date_txt = korean_date(iso) + " 확인"
    dw = d.textlength(date_txt, font=date_f)
    d.text((W - 48 - dw, H - BAND + 28), date_txt, font=date_f, fill=(220, 234, 255))

    out = os.path.join(BASE, "og.jpg")
    og.save(out, quality=92)
    print("saved", out, "| date", iso)


def make_icon(size, path, maskable=False):
    S = 1024
    img = Image.new("RGB", (S, S), COBALT)
    d = ImageDraw.Draw(img, "RGBA")
    # vertical cobalt gradient
    for y in range(S):
        t = y / S
        r = int(0 + (0 - 0) * t)
        g = int(71 + (102 - 71) * t)
        b = int(171 + (214 - 171) * t)
        d.line([(0, y), (S, y)], fill=(r, g, b))
    pad = int(S * 0.19) if maskable else int(S * 0.07)
    # gold circle badge
    d.ellipse([pad, pad, S - pad, S - int(S * 0.30)], fill=GOLD)
    pct = font(BHS, int(S * 0.42))
    tw = d.textlength("%", font=pct)
    d.text(((S - tw) / 2, pad + int(S * 0.055)), "%", font=pct, fill=NAVY)
    label = font(BHS, int(S * 0.155))
    tw2 = d.textlength("세일알리미", font=label)
    d.text(((S - tw2) / 2, S - int(S * 0.245)), "세일알리미", font=label, fill=(255, 255, 255))
    img.resize((size, size), Image.LANCZOS).save(path)
    print("saved", path, size)


if __name__ == "__main__":
    make_og(resolve_date())
    make_icon(192, os.path.join(BASE, "icon-192.png"))
    make_icon(512, os.path.join(BASE, "icon-512.png"))
    make_icon(512, os.path.join(BASE, "icon-maskable-512.png"), maskable=True)
    make_icon(180, os.path.join(BASE, "apple-touch-icon.png"))
