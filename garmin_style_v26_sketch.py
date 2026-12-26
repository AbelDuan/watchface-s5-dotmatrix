#!/usr/bin/env python3
"""Garmin 风格表盘 · 样式稿 v9（仅出图，不打包、不发布 bin）。

当前状态（v9，2026-12-26）：
- 无蓝色：时间 / 睡眠为略灰白 #E8E8E5；心率图标+数字、冒号、秒针为红 #D2483C；
- 风速图标 = Lucide "wind"（ISC），SVG 按尺寸栅格化，左缘与温度墨迹左缘对齐；
- 温度单位 ℃ 独立按数字的 70% 高度绘制（28℃ / 21℃ / 31℃）；
- 天气详情 2×3：左 低/高、中 UV/空气(数值+评级)、右 日出/日落；等列居中；
- 冒号垂直居中；底部 睡眠 | 心率 | 步数，同字号同图标、等间距；
- 所有内容内收，秒针箭头在刻度内侧不覆盖；AOD 仅隐藏秒针、其余调暗保留。
"""
import io
import math
import os

import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 8
SIZE = 480
W = SIZE * S
CX = CY = 240.0

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'MiSansVF.ttf')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dist', 'sketch')

# ---------- 色板 ----------
BLACK = (0, 0, 0)
SOFT_WHITE = (200, 200, 196)       # 时间 / 睡眠：降亮度后的灰白
SOFT_WHITE_DIM = (128, 128, 126)   # AOD 灰白
DATA_WHITE = (160, 160, 157)
AUX_GRAY = (124, 124, 122)
WIND_TEXT = (142, 142, 140)
CLOUD_COLOR = (158, 158, 156)
BAR_LIT = (148, 148, 144)
BAR_EMPTY = (54, 54, 58)
RING_TICK = (92, 92, 96)
RING_TICK_MAJOR = (140, 140, 144)
MARKER = (200, 200, 197)
RED = (210, 72, 60)
SLEEP_COLOR = (168, 168, 164)
RED_DIM = (118, 52, 46)

SAMPLE = dict(
    time='19:38', sec=42, weekday='SAT', date='12/26',
    temp='28', wind='3 SW', steps='2560', hr=78, sleep='7.2h',
    battery=3, battery_total=5,
    sunrise='07:12', sunset='16:58', tmax='31', tmin='21',
    uv='2', aqi='42',
)

# ---------- 温度单位与顶部天气几何 ----------
TEMP_UNIT_SCALE = 0.70          # ℃ 单位高度 = 数字高度的 70%
CLOUD_CX, CLOUD_CY, CLOUD_W = 174.0, 100.0, 46.0
TEMP_X, TEMP_BASE, TEMP_SIZE = 226.0, 104.0, 36.0
# 风速图标：Lucide "wind"（ISC），按墨迹宽 30 缩放，左缘与温度墨迹左缘对齐（x=226）
WIND_SVG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wind_lucide.svg')
WIND_ICON_X, WIND_ICON_CY, WIND_ICON_W = 226.0, 116.5, 15.5
WIND_TEXT_X, WIND_TEXT_BASE, WIND_TEXT_SIZE = 246.0, 122.3, 16.5

# ---------- 时间 / 次行 / 天气详情 / 底部数据行 ----------
TIME_TARGET_W = 320.0
TIME_BASE = 298.0
SUB_BASE = 337.0
WX_ROW1, WX_ROW2 = 310.0, 342.0
WX_COL_CENTERS = (136.0, 240.0, 344.0)
ROW1_BASE = 358.0
ROW1_CY = 345.5
ROW2_BASE = 389.0
ROW2_CY = 376.5
BOTTOM_GAP = 12.0
BOTTOM_FONT = 27.0


def F(size, weight=500):
    f = ImageFont.truetype(FONT, max(1, int(round(size * S))))
    f.set_variation_by_axes([weight])
    return f


def p(v):
    return int(round(v * S))


def tl(font, s):
    return font.getlength(s) / S


def tracked_width(font, text, tracking=0.0):
    widths = [tl(font, ch) for ch in text]
    return sum(widths) + tracking * max(0, len(text) - 1)


def draw_tracked(layer, x, baseline, text, font, fill, tracking=0.0, align='left'):
    w = tracked_width(font, text, tracking)
    if align == 'center':
        x = x - w / 2.0
    elif align == 'right':
        x = x - w
    d = ImageDraw.Draw(layer)
    cur = x
    for ch in text:
        d.text((p(cur), p(baseline)), ch, font=font, fill=fill, anchor='ls')
        cur += tl(font, ch) + tracking
    return w


# ---------- 温度（数字 + 70% 高度的 ℃）与风速在线图标 ----------
def temp_width(number, size, weight=650):
    f_num = F(size, weight)
    f_unit = F(size * TEMP_UNIT_SCALE, weight)
    return tl(f_num, number) + tl(f_unit, '℃')


def draw_temp(layer, x, baseline, number, size, color, weight=650, align='left'):
    """℃ 用 70% 字号绘制（高度约为数字的 70%），基线对齐；返回总宽。"""
    f_num = F(size, weight)
    f_unit = F(size * TEMP_UNIT_SCALE, weight)
    wn, wu = tl(f_num, number), tl(f_unit, '℃')
    total = wn + wu
    if align == 'center':
        x -= total / 2.0
    elif align == 'right':
        x -= total
    d = ImageDraw.Draw(layer)
    d.text((p(x), p(baseline)), number, font=f_num, fill=color, anchor='ls')
    d.text((p(x + wn), p(baseline)), '℃', font=f_unit, fill=color, anchor='ls')
    return total


_WIND_MASK = None


def wind_icon_mask():
    """把 Lucide wind.svg 栅格化为 alpha 蒙版（去掉空白边距）。"""
    global _WIND_MASK
    if _WIND_MASK is None:
        png = cairosvg.svg2png(url=WIND_SVG, output_width=512, output_height=512,
                               background_color=None)
        im = Image.open(io.BytesIO(png)).convert('RGBA')
        a = im.getchannel('A')
        bbox = a.getbbox()
        _WIND_MASK = a.crop(bbox)
    return _WIND_MASK


def paste_wind_icon(layer, x_left, cy, target_w, color):
    mask = wind_icon_mask()
    w = p(target_w)
    h = max(1, int(round(w * mask.height / mask.width)))
    m = mask.resize((w, h), Image.LANCZOS)
    icon = Image.new('RGBA', (w, h), color + (255,))
    icon.putalpha(m)
    layer.alpha_composite(icon, (p(x_left), p(cy) - h // 2))


def palette(aod):
    if aod:
        return dict(
            cloud=(120, 120, 118, 255), time=SOFT_WHITE_DIM + (255,),
            sleep=SOFT_WHITE_DIM + (255,), hr=RED_DIM + (255,),
            red=RED_DIM + (255,), data=(124, 124, 122, 255),
            aux=(98, 98, 97, 255), wind=(110, 110, 108, 255),
            bar_lit=(126, 126, 124, 255), bar_empty=(44, 44, 48, 255),
        )
    return dict(
        cloud=CLOUD_COLOR + (255,), time=SOFT_WHITE + (255,),
        sleep=SLEEP_COLOR + (255,), hr=RED + (255,), red=RED + (255,),
        data=DATA_WHITE + (255,), aux=AUX_GRAY + (255,), wind=WIND_TEXT + (255,),
        bar_lit=BAR_LIT + (255,), bar_empty=BAR_EMPTY + (255,),
    )


# ---------- 通用几何 ----------
def _cubic(p0, p1, p2, p3, n=20):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
                    u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]))
    return out


def _quad(p0, p1, p2, n=18):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return out


def stroke_line(layer, pts, width, color, cap=True):
    d = ImageDraw.Draw(layer)
    c = color + (255,)
    d.line([(p(x), p(y)) for x, y in pts], fill=c, width=p(width), joint='curve')
    if cap:
        rr = width / 2.0
        for x, y in pts:
            d.ellipse((p(x - rr), p(y - rr), p(x + rr), p(y + rr)), fill=c)


# ---------- 背景 ----------
def add_lattice(img, alpha_scale=1.0, dense_inner=True):
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if dense_inner:
        step = 3.4
        x = 4.0
        while x < SIZE - 4:
            y = 4.0
            while y < SIZE - 4:
                r = math.hypot(x - CX, y - CY)
                if 40 < r < 226:
                    a = int(16 * min(1.0, max(0.0, (r - 90) / 110.0)) * alpha_scale)
                    if a > 1:
                        d.ellipse((p(x - 0.42), p(y - 0.42), p(x + 0.42), p(y + 0.42)),
                                  fill=(60, 60, 64, a))
                y += step
            x += step
    step = 5.0
    x = 2.5
    while x < SIZE:
        y = 2.5
        while y < SIZE:
            r = math.hypot(x - CX, y - CY)
            if 168 < r < 238:
                t = min(1.0, max(0.0, (r - 168) / 46.0))
                a = int(78 * t * t * alpha_scale)
                if a > 2:
                    rr = 0.62 + 0.22 * t
                    d.ellipse((p(x - rr), p(y - rr), p(x + rr), p(y + rr)),
                              fill=(70, 70, 74, a))
            y += step
        x += step
    return Image.alpha_composite(img, layer)


# ---------- 外圈刻度 + 秒针 ----------
def polar(deg_from_up, r):
    a = math.radians(deg_from_up)
    return CX + r * math.sin(a), CY - r * math.cos(a)


def draw_second_marker(layer, sec_angle, color=RED):
    """秒针：外圈箭头（折线，朝外）+ 内侧圆点；整体内收不压刻度。
    箭头外缘 r≈213.1（刻度/三角最内 217.5）；圆点 r≈188.6–194.4，贴近箭头。"""
    d = ImageDraw.Draw(layer)
    c = color + (255,)
    arm_deg = 2.25
    stroke = 4.2
    r_arm, r_apex = 199.5, 212.0
    p1 = polar(sec_angle - arm_deg, r_arm)
    apex = polar(sec_angle, r_apex)
    p2 = polar(sec_angle + arm_deg, r_arm)
    d.line([(p(p1[0]), p(p1[1])), (p(apex[0]), p(apex[1])), (p(p2[0]), p(p2[1]))],
           fill=c, width=p(stroke), joint='curve')
    for x, y in (p1, apex, p2):
        rr = stroke / 2.0
        d.ellipse((p(x - rr), p(y - rr), p(x + rr), p(y + rr)), fill=c)
    dx, dy = polar(sec_angle, 192.5)
    rr = 2.9
    d.ellipse((p(dx - rr), p(dy - rr), p(dx + rr), p(dy + rr)), fill=c)


def add_ring(img, sec_angle=None, second=True, dim=False):
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tick_c = (54, 54, 58) if dim else RING_TICK
    major_c = (78, 78, 82) if dim else RING_TICK_MAJOR
    marker_c = (88, 88, 90) if dim else MARKER

    for i in range(60):
        ang = i * 6.0
        major = (i % 5 == 0)
        r0, r1 = (221.0, 232.0) if major else (226.5, 232.0)
        x0, y0 = polar(ang, r0)
        x1, y1 = polar(ang, r1)
        d.line((p(x0), p(y0), p(x1), p(y1)),
               fill=major_c if major else tick_c,
               width=p(2.1 if major else 1.25))
    for ang in (0, 90, 180, 270):
        tip = polar(ang, 217.5)
        b1 = polar(ang - 1.7, 235.5)
        b2 = polar(ang + 1.7, 235.5)
        d.polygon([(p(tip[0]), p(tip[1])), (p(b1[0]), p(b1[1])), (p(b2[0]), p(b2[1]))],
                  fill=tuple(int(c * 0.9) for c in marker_c) + (235,))
    for ang in (45, 135, 225, 315):
        cx, cy = polar(ang, 228.5)
        a = math.radians(ang)
        ux, uy = math.sin(a), -math.cos(a)
        tx, ty = math.cos(a), math.sin(a)
        h = 4.5
        pts = []
        for dr, dt in ((-h, -h), (-h, h), (h, h), (h, -h)):
            pts.append((p(cx + ux * dr + tx * dt), p(cy + uy * dr + ty * dt)))
        d.polygon(pts, fill=(38, 38, 42, 235), outline=(104, 104, 108, 220))
        for k in (-0.55, 0.0, 0.55):
            x0 = cx + tx * (k * h) - ux * h
            y0 = cy + ty * (k * h) - uy * h
            x1 = cx + tx * (k * h) + ux * h
            y1 = cy + ty * (k * h) + uy * h
            d.line((p(x0), p(y0), p(x1), p(y1)), fill=(112, 112, 116, 200), width=p(1.1))

    img = Image.alpha_composite(img, layer)
    if second and sec_angle is not None:
        sl = Image.new('RGBA', (W, W), (0, 0, 0, 0))
        draw_second_marker(sl, sec_angle)
        img = Image.alpha_composite(img, sl)
    return img


# ---------- 图标 ----------
def draw_cloud(layer, cx, cy, w, color):
    d = ImageDraw.Draw(layer)
    c = color + (255,)
    d.rounded_rectangle((p(cx - w * 0.50), p(cy + w * 0.02), p(cx + w * 0.50), p(cy + w * 0.34)),
                        radius=p(w * 0.16), fill=c)
    d.ellipse((p(cx - w * 0.40), p(cy - w * 0.12), p(cx - w * 0.02), p(cy + w * 0.22)), fill=c)
    d.ellipse((p(cx - w * 0.20), p(cy - w * 0.42), p(cx + w * 0.18), p(cy + w * 0.06)), fill=c)
    d.ellipse((p(cx + w * 0.06), p(cy - w * 0.18), p(cx + w * 0.38), p(cy + w * 0.14)), fill=c)


def draw_wind(layer, left, cy, width, color):
    """风速/风级图标：下两条横线只到顶线的弯折点；顶线右端以圆弧向上回卷，
    卷成接近半圆的圆润钩，末端再向左下微收。"""
    d = ImageDraw.Draw(layer)
    c = color + (255,)
    lw = 2.2
    r = 4.2
    x0 = left
    x1 = left + width            # 右侧最外中心线
    xb = x1 - r                  # 弯折点（顶线开始弯的位置）
    ytop = cy - 7.4
    # 下两条：与弯折点 xb 对齐
    for yy in (cy, cy + 7.4):
        d.line((p(x0), p(yy), p(xb), p(yy)), fill=c, width=p(lw))
        d.ellipse((p(x0 - lw / 2), p(yy - lw / 2), p(x0 + lw / 2), p(yy + lw / 2)), fill=c)
        d.ellipse((p(xb - lw / 2), p(yy - lw / 2), p(xb + lw / 2), p(yy + lw / 2)), fill=c)
    # 顶线：横线到弯折点，然后一条连续圆弧从 195° 经 270°(顶) / 0°(右) 回到 90°(下) 接回横线
    d.line((p(x0), p(ytop), p(xb), p(ytop)), fill=c, width=p(lw))
    d.ellipse((p(x0 - lw / 2), p(ytop - lw / 2), p(x0 + lw / 2), p(ytop + lw / 2)), fill=c)
    box = (p(xb - r), p(ytop - 2 * r), p(xb + r), p(ytop))
    d.arc(box, start=195, end=450, fill=c, width=p(lw))
    # 圆弧自由端（195°）圆头
    ang = math.radians(195)
    ex, ey = xb + math.cos(ang) * r, ytop - r + math.sin(ang) * r
    d.ellipse((p(ex - lw / 2), p(ey - lw / 2), p(ex + lw / 2), p(ey + lw / 2)), fill=c)


def draw_heart(layer, cx, cy, size, color):
    """平滑心形（四段三次贝塞尔），不再用双圆 + 三角拼接。"""
    s = size
    curves = [
        ((0.50, 0.92), (0.10, 0.62), (0.02, 0.36), (0.14, 0.20)),
        ((0.14, 0.20), (0.28, 0.05), (0.44, 0.08), (0.50, 0.27)),
        ((0.50, 0.27), (0.56, 0.08), (0.72, 0.05), (0.86, 0.20)),
        ((0.86, 0.20), (0.98, 0.36), (0.90, 0.62), (0.50, 0.92)),
    ]
    pts = []
    for c in curves:
        seg = _cubic(c[0], c[1], c[2], c[3], 18)
        pts.extend(seg if not pts else seg[1:])
    poly = [(p(cx - s * 0.5 + s * x), p(cy - s * 0.46 + s * y)) for x, y in pts]
    ImageDraw.Draw(layer).polygon(poly, fill=color + (255,))


def draw_moon(layer, cx, cy, size, color):
    """月牙：开口朝左上（挖掉左上方的一块）。"""
    tile = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    r = size * 0.5
    td.ellipse((p(cx - r), p(cy - r), p(cx + r), p(cy + r)), fill=color + (255,))
    cr = size * 0.41
    ccx, ccy = cx - size * 0.19, cy - size * 0.19
    td.ellipse((p(ccx - cr), p(ccy - cr), p(ccx + cr), p(ccy + cr)), fill=(0, 0, 0, 0))
    layer.alpha_composite(tile)


def draw_steps(layer, cx, cy, size, color):
    d = ImageDraw.Draw(layer)
    c = color + (255,)
    for ox, oy, ang, sc in ((-0.15, 0.13, -20, 1.0), (0.15, -0.13, -20, 1.0)):
        ux, uy = math.sin(math.radians(ang)), -math.cos(math.radians(ang))
        tx, ty = -uy, ux
        px, py = cx + ox * size, cy + oy * size
        a, b = 0.130 * size * sc, 0.245 * size * sc
        cxp, cyp = px + ux * 0.08 * size, py + uy * 0.08 * size
        pts = []
        for k in range(16):
            th = 2 * math.pi * k / 16
            ex, ey = math.cos(th) * a, math.sin(th) * b
            pts.append((p(cxp + tx * ex + ux * ey), p(cyp + ty * ex + uy * ey)))
        d.polygon(pts, fill=c)
        hx, hy = px - ux * 0.26 * size, py - uy * 0.26 * size
        hr = 0.105 * size * sc
        d.ellipse((p(hx - hr), p(hy - hr), p(hx + hr), p(hy + hr)), fill=c)


def draw_battery(layer, right_x, baseline, filled, total=5, bar_w=6.0, bar_h=16.0,
                 gap=4.2, lit=BAR_LIT, empty=BAR_EMPTY):
    d = ImageDraw.Draw(layer)
    total_w = total * bar_w + (total - 1) * gap
    x0 = right_x - total_w
    for i in range(total):
        x = x0 + i * (bar_w + gap)
        c = lit if i < filled else empty
        d.rounded_rectangle((p(x), p(baseline - bar_h), p(x + bar_w), p(baseline)),
                            radius=p(1.8), fill=c[:3] + (255,))


# ---------- 天气详情图标 ----------
def icon_sunrise_sunset(layer, cx, cy, size, color, rising=True):
    s = size
    c = color + (255,)
    d = ImageDraw.Draw(layer)
    sw = 2.0
    stroke_line(layer, [(cx - 0.50 * s, cy + 0.32 * s), (cx + 0.50 * s, cy + 0.32 * s)], sw, color)
    r = 0.24 * s
    d.pieslice((p(cx - r), p(cy + 0.32 * s - r), p(cx + r), p(cy + 0.32 * s + r)),
               start=180, end=360, fill=c)
    if rising:
        stroke_line(layer, [(cx, cy - 0.02 * s), (cx, cy - 0.52 * s)], sw, color)
        stroke_line(layer, [(cx - 0.19 * s, cy - 0.33 * s), (cx, cy - 0.52 * s),
                            (cx + 0.19 * s, cy - 0.33 * s)], sw, color)
    else:
        stroke_line(layer, [(cx, cy - 0.52 * s), (cx, cy - 0.02 * s)], sw, color)
        stroke_line(layer, [(cx - 0.19 * s, cy - 0.21 * s), (cx, cy - 0.02 * s),
                            (cx + 0.19 * s, cy - 0.21 * s)], sw, color)


def icon_arrow(layer, cx, cy, size, color, up=True):
    s = size
    if up:
        stroke_line(layer, [(cx, cy + 0.42 * s), (cx, cy - 0.42 * s)], 2.2, color)
        stroke_line(layer, [(cx - 0.26 * s, cy - 0.15 * s), (cx, cy - 0.42 * s),
                            (cx + 0.26 * s, cy - 0.15 * s)], 2.2, color)
    else:
        stroke_line(layer, [(cx, cy - 0.42 * s), (cx, cy + 0.42 * s)], 2.2, color)
        stroke_line(layer, [(cx - 0.26 * s, cy + 0.15 * s), (cx, cy + 0.42 * s),
                            (cx + 0.26 * s, cy + 0.15 * s)], 2.2, color)


def icon_sun(layer, cx, cy, size, color):
    s = size
    d = ImageDraw.Draw(layer)
    r = 0.17 * s
    d.ellipse((p(cx - r), p(cy - r), p(cx + r), p(cy + r)), fill=color + (255,))
    for k in range(8):
        a = math.radians(k * 45)
        stroke_line(layer, [(cx + math.cos(a) * 0.30 * s, cy + math.sin(a) * 0.30 * s),
                            (cx + math.cos(a) * 0.47 * s, cy + math.sin(a) * 0.47 * s)], 1.9, color)


def icon_leaf(layer, cx, cy, size, color):
    """空气：一片斜向叶子，叶脉镂空。"""
    s = size
    p0 = (cx - 0.34 * s, cy + 0.34 * s)
    p2 = (cx + 0.32 * s, cy - 0.32 * s)
    mx, my = (p0[0] + p2[0]) / 2, (p0[1] + p2[1]) / 2
    px, py = 0.70, 0.714
    c1 = (mx + px * 0.55 * s, my + py * 0.55 * s)
    c2 = (mx - px * 0.55 * s, my - py * 0.55 * s)
    pts1 = _quad(p0, c1, p2, 20)
    pts2 = _quad(p0, c2, p2, 20)
    tile = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.polygon([(p(x), p(y)) for x, y in pts1 + pts2[::-1]], fill=color + (255,))
    td.line([(p(p0[0]), p(p0[1])), (p(p2[0]), p(p2[1]))], fill=(0, 0, 0, 0), width=p(1.5))
    sx, sy = p0[0] - 0.16 * s * 0.70, p0[1] + 0.16 * s * 0.714
    td.line([(p(sx), p(sy)), (p(p0[0]), p(p0[1]))], fill=color + (255,), width=p(2.0))
    layer.alpha_composite(tile)


# ---------- 主体 ----------
def base_canvas():
    return Image.new('RGBA', (W, W), BLACK + (255,))


def draw_weather(layer, pal):
    """天气组：云、当前温度、右侧上下两行最低/最高温、下方风速；整组以 x=240 居中。
    最低/最高温块的中心对齐天气图标的中心线（y=118）。"""
    d = ImageDraw.Draw(layer)
    cloud_cy, temp_base = 118.0, 122.0
    wind_cy, wind_base = 143.0, 149.0
    f_wind = F(20.0, 500)
    temp_w = temp_width(SAMPLE['temp'], 44.0, 650)
    wind_w = 22.0 + tracked_width(f_wind, SAMPLE['wind'], 0.2)
    lh_font = F(18.5, 500)
    lh_w = max(17.5 + 5.0 + temp_width(SAMPLE['tmin'], 18.5, 500),
               17.5 + 5.0 + temp_width(SAMPLE['tmax'], 18.5, 500))
    lh_gap = 12.0
    group_w = max(86.0 + temp_w + lh_gap + lh_w, 86.0 + wind_w)
    left = 240.0 - group_w / 2.0

    draw_cloud(layer, left + 28.0, cloud_cy, 56.0, pal['cloud'][:3])
    draw_temp(layer, left + 86.0, temp_base, SAMPLE['temp'], 44.0, pal['data'], 650)
    paste_wind_icon(layer, left + 86.0, wind_cy, 18.0, pal['aux'][:3])
    draw_tracked(layer, left + 86.0 + 22.0, wind_base, SAMPLE['wind'],
                 f_wind, pal['data'], tracking=0.2)

    # 最低/最高温：在 28℃ 右侧，两行，块中心 = 天气图标中心 y=118
    lh_left = left + 86.0 + temp_w + lh_gap
    b = lh_font.getbbox('21', anchor='ls')
    ink_center_off = (b[1] + b[3]) / (2.0 * S)   # 相对 baseline，负值
    for kind, val, row_cy in (('L', SAMPLE['tmin'], 118.0 - 10.75),
                              ('H', SAMPLE['tmax'], 118.0 + 10.75)):
        icx = lh_left + 17.5 / 2.0
        d.text((p(icx), p(row_cy)), kind, font=F(18.5, 650),
               fill=pal['aux'], anchor='mm')
        baseline = row_cy - ink_center_off
        draw_temp(layer, lh_left + 17.5 + 5.0, baseline, val, 18.5, pal['data'], 500)


def draw_weather_panel(layer, pal):
    """只剩日出/日落：同一排，居中排列；月/雷/紫外线/空气质量/分隔线都移除。"""
    f_val = F(18.5, 500)
    icon_sz = 17.5
    gap = 5.0
    pair_gap = 28.0
    y = WX_ROW1
    vals = [('sunrise', SAMPLE['sunrise'], True), ('sunset', SAMPLE['sunset'], False)]
    widths = [icon_sz + gap + tl(f_val, v) for _, v, _ in vals]
    total = sum(widths) + pair_gap
    x = 240.0 - total / 2.0
    for (kind, val, rise), w in zip(vals, widths):
        icx, icy = x + icon_sz / 2.0, y - 5.8
        icon_sunrise_sunset(layer, icx, icy, icon_sz, pal['aux'][:3], rise)
        draw_tracked(layer, x + icon_sz + gap, y, val, f_val, pal['data'], tracking=0.2)
        x += w + pair_gap


def draw_time(d, x0, base_y, w19, w38, f, colon_w, gap, color, colon_color):
    d.text((p(x0), p(base_y)), '19', font=f, fill=color, anchor='ls')
    d.text((p(x0 + w19 + gap + colon_w + gap), p(base_y)), '38', font=f, fill=color, anchor='ls')
    cx_col = x0 + w19 + gap + colon_w / 2
    # 冒号在时分数字的垂直中心：两点各高 18、间距 16，整体垂直居中
    center = base_y - 40.5
    for top in (center - 26.0, center + 8.0):
        d.rounded_rectangle((p(cx_col - 3.5), p(top), p(cx_col + 3.5), p(top + 18.0)),
                            radius=p(1.2), fill=colon_color)


INK_DARK = (30, 30, 30)
CIRCLE_R = 32.0
CIRCLE_CY = 368.0
CIRCLE_LEFT_X, CIRCLE_RIGHT_X = 144.0, 336.0


def draw_altitude_icon(layer, cx, cy, size, color):
    d = ImageDraw.Draw(layer)
    w = size
    pts = [(cx - 0.50 * w, cy + 0.32 * w),
           (cx - 0.14 * w, cy - 0.28 * w),
           (cx + 0.04 * w, cy + 0.02 * w),
           (cx + 0.22 * w, cy - 0.40 * w),
           (cx + 0.52 * w, cy + 0.32 * w)]
    d.line([(p(x), p(y)) for x, y in pts], fill=color + (255,),
           width=p(1.7), joint='curve')
    d.line([(p(pts[0][0]), p(pts[0][1])), (p(pts[-1][0]), p(pts[-1][1]))],
           fill=color + (255,), width=p(1.7))


def draw_flame_icon(layer, cx, cy, size, color):
    """空心火焰外圈：Lucide flame 路径，只描边、不填充。"""
    hx = '#%02x%02x%02x' % tuple(color[:3])
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
        'fill="none" stroke="' + hx + '" stroke-width="1.9" '
        'stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 '
        '.5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/>'
        '</svg>'
    )
    px = int(round(size * S))
    png = cairosvg.svg2png(bytestring=svg.encode('ascii'), output_width=px, output_height=px)
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    layer.alpha_composite(im, (int(round(cx * S - im.width / 2.0)),
                               int(round(cy * S - im.height / 2.0))))


def draw_center_stat(layer, icon_fn, icon_size, text, font, baseline,
                     icon_color, text_color, icon_dy, tracking=0.2):
    gap = 5.0
    tw = tl(font, text) + tracking * max(0, len(text) - 1)
    total = icon_size + gap + tw
    x = 240.0 - total / 2.0
    icon_fn(layer, x + icon_size / 2.0, baseline - icon_dy, icon_size, icon_color)
    draw_tracked(layer, x + icon_size + gap, baseline, text, font, text_color, tracking=tracking)


def draw_bottom_row(layer, pal):
    """底部参考照片：左睡眠圆、右心率圆；中间偏下海拔，下面卡路里、步数。"""
    # 两个背景小圆
    d = ImageDraw.Draw(layer)
    for cx, fill in ((CIRCLE_LEFT_X, CLOUD_COLOR + (255,)),
                     (CIRCLE_RIGHT_X, RED + (255,))):
        d.ellipse((p(cx - CIRCLE_R), p(CIRCLE_CY - CIRCLE_R),
                   p(cx + CIRCLE_R), p(CIRCLE_CY + CIRCLE_R)), fill=fill)

    # 圆内：睡眠/心率数值 + 小图标（暗色，参照照片）
    f_big = F(23.0, 600)
    value_base = CIRCLE_CY + 3.0
    d.text((p(CIRCLE_LEFT_X), p(value_base)), SAMPLE['sleep'].rstrip('hH'),
           font=f_big, fill=INK_DARK + (255,), anchor='ms')
    draw_moon(layer, CIRCLE_LEFT_X, CIRCLE_CY + 16.5, 13.0, INK_DARK)
    d.text((p(CIRCLE_RIGHT_X), p(value_base)), '78',
           font=f_big, fill=INK_DARK + (255,), anchor='ms')
    draw_heart(layer, CIRCLE_RIGHT_X, CIRCLE_CY + 16.5, 12.5, INK_DARK)

    # 中心：海拔 -> 卡路里 -> 步数
    # 与日出/日落时间同字号、同粗细（18.5 / 500）
    f_stat = F(18.5, 500)
    draw_center_stat(layer, draw_altitude_icon, 17.5, '55', f_stat, 366.0,
                     pal['aux'][:3], pal['data'], 6.6)
    draw_center_stat(layer, draw_flame_icon, 17.5, '842', f_stat, 393.0,
                     pal['aux'][:3], pal['data'], 6.6)
    draw_center_stat(layer, draw_steps, 17.5, SAMPLE['steps'], f_stat, 421.0,
                     pal['aux'][:3], pal['data'], 6.6)


def add_scale_and_second(img, sec_angle=None):
    """去掉全部 60 个表圈刻度线，只保留四个削尖后的梯形标记；
    秒针两臂加长到 1.5 倍，整体向圆心退 3px，圆点再退半个半径。"""
    layer = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 外圈 60 个刻度：细刻度短；每 5 格粗一点、长一点（最长 7.0 <= 梯形 7.5）
    tick_c = (62, 62, 66, 255)
    major_c = (94, 94, 98, 255)
    for i in range(60):
        ang = i * 6.0
        major = (i % 5 == 0)
        r0, r1 = (230.5, 237.5) if major else (233.7, 237.5)
        wpx = 1.7 if major else 1.0
        x0, y0 = polar(ang, r0)
        x1, y1 = polar(ang, r1)
        d.line((p(x0), p(y0), p(x1), p(y1)),
               fill=major_c if major else tick_c, width=p(wpx))
    for ang in (0, 90, 180, 270):
        outer_l = polar(ang - 1.7, 238.0)
        outer_r = polar(ang + 1.7, 238.0)
        inner_r = polar(ang + 0.992, 228.0)
        inner_l = polar(ang - 0.992, 228.0)
        d.polygon([(p(outer_l[0]), p(outer_l[1])), (p(outer_r[0]), p(outer_r[1])),
                   (p(inner_r[0]), p(inner_r[1])), (p(inner_l[0]), p(inner_l[1]))],
                  fill=(72, 72, 76, 255))
    img = Image.alpha_composite(img, layer)
    if sec_angle is not None:
        sl = Image.new('RGBA', (W, W), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sl)
        c = RED + (255,)
        stroke = 4.6
        r_apex = 222.7                 # 外沿到 225，梯形内缘 228，留 3px
        tang = 6.0                     # 直角边长 1.5 倍（L=T=6）
        r_e = r_apex - tang
        r_end = math.hypot(r_e, tang)
        arm_deg = math.degrees(math.atan2(tang, r_e))
        p1 = polar(sec_angle - arm_deg, r_end)
        apex = polar(sec_angle, r_apex)
        p2 = polar(sec_angle + arm_deg, r_end)
        ds.line([(p(p1[0]), p(p1[1])), (p(apex[0]), p(apex[1])),
                 (p(p2[0]), p(p2[1]))], fill=c, width=p(stroke), joint='curve')
        for x, y in (p1, apex, p2):
            rr = stroke / 2.0
            ds.ellipse((p(x - rr), p(y - rr), p(x + rr), p(y + rr)), fill=c)
        dx, dy = polar(sec_angle, 210.2)   # 随箭头整体再退 9.8px，内部间隙不变
        rr = 3.2
        ds.ellipse((p(dx - rr), p(dy - rr), p(dx + rr), p(dy + rr)), fill=c)
        img = Image.alpha_composite(img, sl)
    return img


def draw_face(aod=False):
    img = base_canvas()
    img = add_lattice(img, alpha_scale=(0.55 if aod else 0.85))
    sec_angle = None if aod else SAMPLE['sec'] / 60.0 * 360.0
    img = add_scale_and_second(img, sec_angle)

    pal = palette(aod)
    text = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(text)

    draw_weather(text, pal)
    draw_weather_panel(text, pal)

    # ---- 时间 + 日期/星期两行：整体在表盘中心 (240,240) ----
    f_time = F(100.0, 700)
    C = 71.0
    cgap = 8.0
    colonW = 7.0
    f_date, f_wd, f_lun = F(20.0, 650), F(20.0, 650), F(20.0, 650)
    date_s, wd_s, lun_s = SAMPLE['date'], SAMPLE['weekday'], '冬月十八'
    date_w = tracked_width(f_date, date_s, 1.2)
    wd_w = tracked_width(f_wd, wd_s, 2.6)
    lun_w = tracked_width(f_lun, lun_s, 1.2)
    block_w = max(date_w, wd_w, lun_w)
    grid_w = 4 * C + 2 * cgap + colonW
    group_gap = 5.0
    group_w = grid_w + group_gap + block_w
    left = 240.0 - group_w / 2.0

    CLOCK_CY = 226.2
    tb = f_time.getbbox('88', anchor='ls')
    top_off, bot_off = tb[1] / S, tb[3] / S
    base_time = CLOCK_CY - (top_off + bot_off) / 2.0
    centers = [left + C / 2.0,
               left + C + C / 2.0,
               left + 2 * C + 2 * cgap + colonW + C / 2.0,
               left + 3 * C + 2 * cgap + colonW + C / 2.0]
    for ch, cx in zip('1938', centers):
        d.text((p(cx), p(base_time)), ch, font=f_time, fill=pal['time'], anchor='ms')
    colon_cx = left + 2 * C + cgap + colonW / 2.0
    scale = 100.0 / 105.5
    bar_w = 7.0 * scale
    for y0, y1 in ((-26.0 * scale, -8.0 * scale), (8.0 * scale, 26.0 * scale)):
        d.rounded_rectangle((p(colon_cx - bar_w / 2.0), p(CLOCK_CY + y0),
                             p(colon_cx + bar_w / 2.0), p(CLOCK_CY + y1)),
                            radius=p(1.2 * scale), fill=pal['red'])

    # 右侧块：星期、日期两行（已对换）；农历缩成第三行小字保留
    b_top = f_wd.getbbox(wd_s, anchor='ls')
    b_mid = f_date.getbbox(date_s, anchor='ls')
    b_lun = f_lun.getbbox(lun_s, anchor='ls')
    h_top = (b_top[3] - b_top[1]) / S
    h_mid = (b_mid[3] - b_mid[1]) / S
    h_lun = (b_lun[3] - b_lun[1]) / S
    line_gap = 7.0
    block_h = h_top + line_gap + h_mid + line_gap + h_lun
    block_top = CLOCK_CY - block_h / 2.0
    block_left = left + grid_w + group_gap
    y1 = block_top - b_top[1] / S
    y2 = block_top + h_top + line_gap - b_mid[1] / S
    y3 = block_top + h_top + line_gap + h_mid + line_gap - b_lun[1] / S
    draw_tracked(text, block_left, y1, wd_s, f_wd, pal['data'], tracking=2.6)
    draw_tracked(text, block_left, y2, date_s, f_date, pal['data'], tracking=1.2)
    draw_tracked(text, block_left, y3, lun_s, f_lun, pal['data'], tracking=1.2)

    draw_bottom_row(text, pal)

    # 电量：5 个小条柱，位于运动行（心率）下方，水平居中
    bar_w, bar_h, pitch = 6.0, 8.0, 10.2
    bars_w = 4 * pitch + bar_w
    bx0 = 240.0 - bars_w / 2.0
    by = 42.0
    for bi in range(5):
        fill = pal['bar_lit'] if bi < SAMPLE['battery'] else pal['bar_empty']
        d.rounded_rectangle((p(bx0 + bi * pitch), p(by),
                             p(bx0 + bi * pitch + bar_w), p(by + bar_h)),
                            radius=p(1.4), fill=fill)

    if os.environ.get('MOCK_RADIUS'):
        import numpy as np
        a = np.array(text.getchannel('A'))
        ys, xs = np.where(a > 8)
        rr = np.sqrt((xs / S - CX) ** 2 + (ys / S - CY) ** 2)
        print('content max r = %.2f  bbox(x0,y0,x1,y1) = (%.1f, %.1f, %.1f, %.1f)  aod=%s' % (
            rr.max(), xs.min() / S, ys.min() / S, (xs.max() + 1) / S, (ys.max() + 1) / S, aod))

    if aod:
        out = Image.alpha_composite(img, text)
    else:
        glow = text.filter(ImageFilter.GaussianBlur(p(2.2)))
        a = glow.getchannel('A').point(lambda v: int(v * 0.14))
        glow.putalpha(a)
        out = Image.alpha_composite(Image.alpha_composite(img, glow), text)
    return out.resize((960, 960), Image.LANCZOS)


# ---------- 说明看板 ----------
def make_board(normal, aod):
    BW, BH = 1600, 1000
    bg = Image.new('RGB', (BW, BH), (7, 7, 8))
    d = ImageDraw.Draw(bg)

    def tf(size, weight):
        f = ImageFont.truetype(FONT, size)
        f.set_variation_by_axes([weight])
        return f

    d.text((44, 26), '复刻 · GARMIN 风格表盘 v11', font=tf(38, 650), fill=(240, 240, 236))
    d.text((44, 80), '风速/风速图标缩到紫外线同尺寸；天气与底部数据整体下移；指向内圈向外带让出安全边',
           font=tf(20, 420), fill=(150, 150, 148))
    d.line((44, 118, 1556, 118), fill=(40, 40, 42), width=2)

    nbig = normal.resize((560, 560), Image.LANCZOS)
    bg.paste(nbig.convert('RGB'), (44, 146))
    d.text((44, 722), '样式稿 v11（正常屏）  19:38:42 · 12/26 SAT · 电量 3/5（60%）',
           font=tf(21, 600), fill=(228, 228, 224))
    lines = [
        '天气详情与底部行沿用 v7 位置：详情基线 315/344，健康行 y≈389；最外墨迹 r≈181。',
        '冒号垂直居中；底部同字号 22，心形/脚印 17 框，月亮缩到 15 绘制，相邻间隙 11px 相等。',
        '温度数字字号 36 / 16.5；单位 ℃ 统一按数字的 70% 高度绘制（28℃ / 21℃ / 31℃）。',
        '风速图标用 Lucide wind（ISC）在线图标：按墨迹宽 30 缩放，左缘对齐温度左缘。',
        '风向字母 SW 取 weatherCurrentWindDirection；风级 3 取 weatherCurrentWindLevel。',
    ]
    yy = 756
    for ln in lines:
        d.text((44, yy), ln, font=tf(15, 400), fill=(150, 150, 148))
        yy += 24

    ax, ay = 720, 146
    aod_img = aod.resize((240, 240), Image.LANCZOS)
    bg.paste(aod_img.convert('RGB'), (ax, ay))
    d.text((ax, ay + 252), 'AOD 样式（仅隐藏秒针）', font=tf(20, 600), fill=(228, 228, 224))
    d.text((ax, ay + 282), '其余模块全部保留，整体调暗；\n不含秒针箭头与圆点。',
           font=tf(14, 400), fill=(150, 150, 148), spacing=5)

    lx, ly = 1140, 150
    d.text((lx, ly), '颜色 / 灰度层级', font=tf(22, 600), fill=(228, 228, 224))
    sw = [
        ('时间 / 睡眠（灰白）', SOFT_WHITE, '#E8E8E5'),
        ('心率 / 冒号 / 秒针（红）', RED, '#D2483C'),
        ('数值 / 温度 / 日期 / 步数', DATA_WHITE, '#CCCCC9'),
        ('图标 / 风力文字 / 辅助', AUX_GRAY, '#9E9E9C'),
        ('电量空位条', BAR_EMPTY, '#48484D'),
        ('外圈细刻度', RING_TICK, '#5C5C60'),
        ('背景', BLACK, '#000000'),
    ]
    yy = ly + 40
    for name, c, hx in sw:
        d.rounded_rectangle((lx, yy, lx + 42, yy + 22), radius=5, fill=c, outline=(70, 70, 72))
        d.text((lx + 56, yy), name, font=tf(15, 450), fill=(206, 206, 202))
        d.text((lx + 380, yy + 1), hx, font=tf(14, 400), fill=(128, 128, 126))
        yy += 31
    d.text((lx, yy + 8), '无蓝色。红只给心率、冒号、秒针；\n其余全部黑白灰按重要度分级。',
           font=tf(14, 400), fill=(140, 140, 138), spacing=5)

    dy = 486
    d.text((720, dy), '数据映射', font=tf(22, 600), fill=(228, 228, 224))
    rows = [
        ('时间', '19:38', '灰白字形；冒号红、与数字垂直居中'),
        ('星期', 'SAT', 'os.date wday → MON…SUN 三字母'),
        ('日期', '12/26', 'os.date → mm/dd'),
        ('天气', '28℃ / 3 SW', '℃=70% 高度；3=风级，SW=西南风'),
        ('天气详情', '6 项 · 图标+数值', '左低/高·中UV/空气·右日出/日落；空气含评级'),
        ('电量', '3 / 5', '5 条常驻，空位暗灰条'),
        ('睡眠', '7.2h', 'healthSleepDuration ÷256；字号 22'),
        ('心率', '78', '红色数字 + 红色平滑心形；字号 22'),
        ('步数', '2560', 'healthStepCount；字号 22'),
        ('秒针', '箭头 + 内点', '红色；内收不压刻度，60 秒一圈'),
    ]
    yy = dy + 38
    for a, b, c in rows:
        d.text((720, yy), a, font=tf(16, 550), fill=(206, 206, 202))
        d.text((806, yy), b, font=tf(15, 500), fill=(240, 240, 236))
        d.text((956, yy), c, font=tf(14, 400), fill=(140, 140, 138))
        yy += 22

    by = 742
    d.text((720, by), '电量条状态（5 格常驻，空位不消失）', font=tf(20, 600), fill=(228, 228, 224))
    states = [('100%', 5), ('60%', 3), ('20%', 1), ('0%', 0)]
    gx = 720
    for label, filled in states:
        d.text((gx, by + 54), label, font=tf(15, 500), fill=(190, 190, 186))
        bw, bh, bgap = 12, 24, 7
        total_w = 5 * bw + 4 * bgap
        bx0 = gx + 148 - total_w
        for i in range(5):
            bx = bx0 + i * (bw + bgap)
            c = BAR_LIT if i < filled else BAR_EMPTY
            d.rounded_rectangle((bx, by + 70 - bh, bx + bw, by + 70), radius=4, fill=c)
        gx += 204
    d.text((720, by + 82), '亮 = 有电；灰 = 空位；条数与位置保持不变。',
           font=tf(14, 400), fill=(140, 140, 138))

    d.text((720, 868), '本版：月亮图标由 17 缩到 15（视觉上与心形、脚印一致）；其余沿用 v9。',
           font=tf(14, 400), fill=(150, 150, 148))
    d.text((720, 894), '示例时间 19:38:42；数值为样式稿占位（含空气评级 优）。',
           font=tf(14, 400), fill=(120, 120, 118))

    out = os.path.join(OUT, 'garmin-replica-v11-board.png')
    bg.save(out)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    normal = draw_face()
    aod = draw_face(aod=True)
    normal.save(os.path.join(OUT, 'garmin-replica-v11-normal.png'))
    aod.save(os.path.join(OUT, 'garmin-replica-v11-aod.png'))
    normal.resize((480, 480), Image.LANCZOS).save(
        os.path.join(OUT, 'garmin-replica-v11-normal-480.png'))
    aod.resize((480, 480), Image.LANCZOS).save(
        os.path.join(OUT, 'garmin-replica-v11-aod-480.png'))
    make_board(normal, aod)
    print('done ->', OUT)


if __name__ == '__main__':
    main()
