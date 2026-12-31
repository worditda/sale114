#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""미국 세일 알리미 — og.jpg(1200x630) + PWA 아이콘 생성
무료나눔 밝은 스타일: 위 밝은 실제 쇼핑 사진(어두운 오버레이 없음) + 금색 헤어라인,
아래 흰 패널 + 진한 남색 Black Han Sans 제목 + 날짜/한 줄 문구 + 남색 알약.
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
    PHOTO_H = 336
    src = Image.open(PHOTO).convert("RGB")
    target_ratio = W / PHOTO_H
    sw, sh = src.size
    crop_h = int(sw / target_ratio)
    y0 = int(sh * 0.10)
    y0 = max(0, min(y0, sh - crop_h))
    photo = src.crop((0, y0, sw, y0 + crop_h)).resize((W, PHOTO_H), Image.LANCZOS)
    photo = ImageEnhance.Brightness(photo).enhance(1.06)
    photo = ImageEnhance.Color(photo).enhance(1.05)

    og = Image.new("RGB", (W, H), PANEL)
    og.paste(photo, (0, 0))
    d = ImageDraw.Draw(og, "RGBA")
    d.rectangle([0, PHOTO_H, W, PHOTO_H + 5], fill=GOLD)

    X = 58
    t1 = "미국 세일 알리미"
    tsize = 92
    tf = font(BHS, tsize)
    while d.textlength(t1, font=tf) > W - 2 * X and tsize > 40:
        tsize -= 2
        tf = font(BHS, tsize)
    d.text((X, PHOTO_H + 26), t1, font=tf, fill=NAVY)

    info_txt = "미국 전역 모든 세일·쿠폰 매일 업데이트"
    d.text((X + 2, PHOTO_H + 26 + int(tsize * 1.28)), info_txt, font=font(PB, 36), fill=COBALT)
    d.text((X + 2, 556), korean_date(iso) + " 확인", font=font(PR, 29), fill=GRAY)

    pill_txt = "worditda.github.io/sale114"
    pf = font(PB, 27)
    ptw = d.textlength(pill_txt, font=pf)
    pw, ph = int(ptw) + 52, 58
    px1, py1 = W - 58 - pw, 522
    d.rounded_rectangle([px1, py1, px1 + pw, py1 + ph], radius=ph // 2,
                        fill=NAVY, outline=GOLD, width=2)
    d.text((px1 + 26, py1 + (ph - 27) // 2 - 3), pill_txt, font=pf, fill=(255, 255, 255))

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
