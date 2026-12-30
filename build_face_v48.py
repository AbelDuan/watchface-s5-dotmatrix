#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Garmin-style S5 watchface v48 — 顶部天气按真实可见墨迹左右居中。
生成 face_v48/*.png、daymatter.lua、aod_overlay.lua。
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import garmin_style_v21_sketch as gs
import garmin_style_v26_sketch as sk

OUT = os.path.join(ROOT, 'face_v48')
os.makedirs(OUT, exist_ok=True)
FONT_PATH = os.environ.get('WATCHFACE_FONT') or os.path.join(ROOT, 'assets', 'MiSansVF.ttf')
if not os.path.exists(FONT_PATH):
    FONT_PATH = '/system/fonts/MiSansVF.ttf'
SS = 8
SIZE = 480
S = gs.S

# ---------- 颜色（v21） ----------
CLOUD_COLOR = gs.CLOUD_COLOR
SOFT_WHITE = gs.SOFT_WHITE
DATA_WHITE = gs.DATA_WHITE
AUX_GRAY = gs.AUX_GRAY
WIND_TEXT = gs.WIND_TEXT
HEART_RED = (216, 64, 4)       # 参考照片里心率爱心图标的红
CIRCLE_RED = (248, 117, 10)     # 参考照片里心率圆的橙红底色
RED = HEART_RED
BAR_LIT = gs.BAR_LIT
BAR_EMPTY = gs.BAR_EMPTY
SLEEP_COLOR = gs.SLEEP_COLOR
# 睡眠圆/心率圆内的数值与月亮：柔化暖灰，不再用近黑，保留可读性。
CIRCLE_INK = (96, 96, 94)

# ---------- 几何（与 garmin_style_v21_sketch.py 同步） ----------
TOP_LABEL_X = 86.0
TOP_CLOUD_W = 56.0
TOP_ICON_HALF = 32.0
TOP_ICON_CY = 118.0
TOP_TEMP_BASE = 122.0
TOP_TEMP_SIZE = 44.0
TOP_TEMP_H, TOP_TEMP_B = 48, 40
TOP_TEMP_Y = TOP_TEMP_BASE - TOP_TEMP_B
WIND_ICON_CY = 143.0
WIND_ICON_W = 18.0
WIND_TEXT_SIZE = 20.0
WIND_TEXT_X_DX = 22.0
WIND_TEXT_BASE = 149.0
WIND_TEXT_H, WIND_TEXT_B = 28, 22
WIND_TEXT_Y = WIND_TEXT_BASE - WIND_TEXT_B

TIME_SIZE = 100.0
TIME_CELL = 71.0
TIME_CGAP = 8.0
TIME_COLON_W = 7.0
TIME_GROUP_GAP = 5.0
TIME_TILE_H, TIME_TILE_B = 88, 81.5
TIME_TILE_Y = 226.2 - TIME_TILE_H / 2.0
BLOCK_W = 83.6
TIME_GRID_W = 4 * TIME_CELL + 2 * TIME_CGAP + TIME_COLON_W
TIME_GROUP_W = TIME_GRID_W + TIME_GROUP_GAP + BLOCK_W
TIME_LEFT = 240.0 - TIME_GROUP_W / 2.0
TIME_CELL_LEFTS = [TIME_LEFT, TIME_LEFT + TIME_CELL,
                   TIME_LEFT + 2 * TIME_CELL + 2 * TIME_CGAP + TIME_COLON_W,
                   TIME_LEFT + 3 * TIME_CELL + 2 * TIME_CGAP + TIME_COLON_W]
TIME_COLON_X = TIME_LEFT + 2 * TIME_CELL + TIME_CGAP + TIME_COLON_W / 2.0
BLOCK_LEFT = TIME_LEFT + TIME_GRID_W + TIME_GROUP_GAP
# 日期/星期/农历 20px：基线与图像顶（H=26, B=21）
WEEKDAY_Y, DATE_Y, LUNAR_Y = 188, 211, 236

WX_ROW1, WX_ROW2 = 310.0, 342.0
WX_COLS = (136.0, 240.0, 344.0)
WX_ICON, WX_GAP, WX_TILE = 17.5, 5.0, 12.0
WX_ICON_DY = 5.8
WX_FONT = 18.5
WX_H, WX_B = 27, 21
WX_TY1, WX_TY2 = int(WX_ROW1) - WX_B, int(WX_ROW2) - WX_B
WX_SEP_X, WX_SEP_Y, WX_SEP_W = 100, 325, 280

CIRCLE_R = 35.0
CIRCLE_CY = 368.0
CIRCLE_LEFT_X, CIRCLE_RIGHT_X = 136.0, 344.0
CIRCLE_VALUE_BASE = 371.0
CIRCLE_VALUE_Y = 347
CIRCLE_ICON_CY = 384.5
CIRCLE_ICON_TILE_Y = 373
CIRCLE_VALUE_SIZE, CIRCLE_VALUE_WEIGHT = 23.0, 400
CIRCLE_VALUE_H, CIRCLE_VALUE_B = 28, 24
STAT_ICON, STAT_GAP, STAT_TILE = 17.5, 5.0, 12.0
STAT_BASELINES = (366.0, 393.0, 421.0)
STAT_IMG_Y = (345.0, 372.0, 400.0)
STAT_ICON_CY = (359.4, 386.4, 414.4)

BAT_X0 = 240.0 - (4 * 10.2 + 6.0) / 2.0
# 顶部系统通知/音乐图标会占用 y≈40，电量条下移留出空隙。
BAT_Y = 50

SAFE = {'-': 'm', ':': 'c', '/': 's', '.': 'd', ' ': '_', 'h': 'h', 'k': 'k', '+': 'p'}

STYLES = [
    ('th', 'top', TOP_TEMP_SIZE, 650, DATA_WHITE, TOP_TEMP_H, TOP_TEMP_B, '0123456789-'),
    ('w', 'wind', WIND_TEXT_SIZE, 500, DATA_WHITE, WIND_TEXT_H, WIND_TEXT_B, '0123456789-SWNE '),
    ('v', 'small', WX_FONT, 500, DATA_WHITE, WX_H, WX_B, '0123456789-:SWNE '),
    ('d', 'date', 20.0, 650, DATA_WHITE, 26, 21, '0123456789/'),
    ('c', 'circle', CIRCLE_VALUE_SIZE, CIRCLE_VALUE_WEIGHT, CIRCLE_INK,
     CIRCLE_VALUE_H, CIRCLE_VALUE_B, '0123456789.-'),
]


def adv(ch, size, weight):
    f = ImageFont.truetype(FONT_PATH, max(1, int(round(size * SS))))
    f.set_variation_by_axes([weight])
    return f.getlength(ch) / SS


def text_width(s, size, weight, track=0.0):
    return sum(adv(ch, size, weight) for ch in s) + track * max(0, len(s) - 1)


def glyph_name(prefix, ch):
    return prefix + SAFE.get(ch, ch) + '.png'


def save_glyph(fname, ch, size, weight, color, H, B, pad=1.0):
    aw = adv(ch, size, weight)
    wpx = max(1, int(round(aw + 2 * pad)))
    im = Image.new('RGBA', (wpx * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_PATH, max(1, int(round(size * SS))))
    f.set_variation_by_axes([weight])
    d.text((pad * SS, B * SS), ch, font=f, fill=color + (255,), anchor='ls')
    im.resize((wpx, H), Image.LANCZOS).save(os.path.join(OUT, fname), optimize=True)
    return aw


def save_text_asset(fname, text, size, weight, color, track, H, B, pad=2.0):
    w = text_width(text, size, weight, track)
    wpx = max(1, int(round(w + 2 * pad)))
    im = Image.new('RGBA', (wpx * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_PATH, max(1, int(round(size * SS))))
    f.set_variation_by_axes([weight])
    pen = pad
    for ch in text:
        d.text((pen * SS, B * SS), ch, font=f, fill=color + (255,), anchor='ls')
        pen += adv(ch, size, weight) + track
    im.resize((wpx, H), Image.LANCZOS).save(os.path.join(OUT, fname), optimize=True)
    return wpx


def lua_glyph_table(prefix, glyphs, size, weight):
    parts = []
    for ch in glyphs:
        if ch == ' ':
            parts.append('[" "]={%.3f,""}' % adv(ch, size, weight))
        else:
            parts.append('["%s"]={%.3f,"%s"}' % (ch, adv(ch, size, weight), glyph_name(prefix, ch)))
    return '{' + ';'.join(parts) + '}'


# ---------- 图标 / 背景 ----------
def fresh_layer():
    return Image.new('RGBA', (gs.W, gs.W), (0, 0, 0, 0))


def tile_from_layer(layer, name, tile, cx=240.0, cy=240.0):
    half = tile / 2.0
    x0 = int(round((cx - half) * SS))
    y0 = int(round((cy - half) * SS))
    side = int(round(tile * SS))
    crop = layer.crop((x0, y0, x0 + side, y0 + side))
    crop.resize((int(tile), int(tile)), Image.LANCZOS).save(os.path.join(OUT, name), optimize=True)


def make_icon_tile(name, draw_fn, tile=24.0):
    layer = fresh_layer()
    draw_fn(layer)
    tile_from_layer(layer, name, tile)


def make_wind_png():
    m = gs.wind_icon_mask()
    w = int(WIND_ICON_W)
    h = max(1, int(round(w * m.height / float(m.width))))
    mm = m.resize((w, h), Image.LANCZOS)
    im = Image.new('RGBA', (w, h), AUX_GRAY + (255,))
    im.putalpha(mm)
    im.save(os.path.join(OUT, 'wind.png'), optimize=True)
    return h


def bgpolar(deg, r):
    a = math.radians(deg)
    return ((gs.CX + r * math.sin(a)) * S, (gs.CY - r * math.cos(a)) * S)


def make_bg():
    bg = Image.new('RGBA', (gs.W, gs.W), (0, 0, 0, 255))
    bg = gs.add_lattice(bg, alpha_scale=0.85)
    d = ImageDraw.Draw(bg)
    # 60 个刻度；主刻度每 5 格，最长 7.0（梯形长度 10.0）
    for i in range(60):
        ang = i * 6.0
        major = (i % 5 == 0)
        r0, r1 = (230.5, 237.5) if major else (233.7, 237.5)
        x0, y0 = bgpolar(ang, r0)
        x1, y1 = bgpolar(ang, r1)
        # 环刻度取顶部大温度同色 DATA_WHITE，保持主/次刻度仅粗细差异。
        d.line((x0, y0, x1, y1),
               fill=DATA_WHITE + (255,),
               width=int(round((1.7 if major else 1.0) * S)))
    # 四个梯形，外缘扩到 238.0，盖住主刻度末端
    for ang in (0, 90, 180, 270):
        pts = [bgpolar(ang - 1.7, 238.0), bgpolar(ang + 1.7, 238.0),
               bgpolar(ang + 0.992, 228.0), bgpolar(ang - 0.992, 228.0)]
        d.polygon(pts, fill=DATA_WHITE + (255,))
    # 底部两个圆的底色：左睡眠灰白（与天气图标同灰度），右心率红
    for cx, fill in ((CIRCLE_LEFT_X, CLOUD_COLOR + (255,)),
                     (CIRCLE_RIGHT_X, CIRCLE_RED + (255,))):
        d.ellipse(((cx - CIRCLE_R) * S, (CIRCLE_CY - CIRCLE_R) * S,
                   (cx + CIRCLE_R) * S, (CIRCLE_CY + CIRCLE_R) * S), fill=fill)
    bg.resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, 'bg.png'), optimize=True)


def make_weather_icons():
    layer = fresh_layer()
    gs.draw_cloud(layer, 240, 240, TOP_CLOUD_W, CLOUD_COLOR)
    tile_from_layer(layer, 'wx_cloudy.png', 64)

    layer = fresh_layer()
    gs.icon_sun(layer, 240, 240, 46, CLOUD_COLOR)
    tile_from_layer(layer, 'wx_sunny.png', 64)

    layer = fresh_layer()
    gs.icon_sun(layer, 230, 230, 34, CLOUD_COLOR)
    gs.draw_cloud(layer, 250, 250, 40, CLOUD_COLOR)
    tile_from_layer(layer, 'wx_partly.png', 64)

    layer = fresh_layer()
    gs.draw_cloud(layer, 240, 232, 44, CLOUD_COLOR)
    for x in (228, 240, 252):
        gs.stroke_line(layer, [(x, 258), (x - 3, 270)], 2.2, CLOUD_COLOR)
    tile_from_layer(layer, 'wx_rain.png', 64)

    layer = fresh_layer()
    gs.draw_cloud(layer, 240, 232, 44, CLOUD_COLOR)
    for x, y in ((230, 263), (240, 267), (250, 263)):
        gs.stroke_line(layer, [(x - 2.2, y - 2.2), (x + 2.2, y + 2.2)], 2.0, CLOUD_COLOR)
        gs.stroke_line(layer, [(x - 2.2, y + 2.2), (x + 2.2, y - 2.2)], 2.0, CLOUD_COLOR)
    tile_from_layer(layer, 'wx_snow.png', 64)


def draw_marker_letter(layer, ch, cx=240.0, cy=240.0):
    d = ImageDraw.Draw(layer)
    f = ImageFont.truetype(FONT_PATH, int(round(18.5 * SS)))
    f.set_variation_by_axes([650])
    d.text((cx * SS, cy * SS), ch, font=f, fill=AUX_GRAY + (255,), anchor='mm')


def make_panel_icons():
    col = AUX_GRAY
    make_icon_tile('ic_low.png', lambda l: draw_marker_letter(l, 'L'))
    make_icon_tile('ic_high.png', lambda l: draw_marker_letter(l, 'H'))
    # 紫外线 / 空气质量：沿用 v40、v41 已定稿的太阳与叶子图标。
    make_icon_tile('ic_sun.png', lambda l: gs.icon_sun(l, 240, 240, WX_ICON, col))
    make_icon_tile('ic_leaf.png', lambda l: gs.icon_leaf(l, 240, 240, WX_ICON + 0.5, col))
    make_icon_tile('ic_rise.png', lambda l: gs.icon_sunrise_sunset(l, 240, 240, WX_ICON, col, True))
    make_icon_tile('ic_set.png', lambda l: gs.icon_sunrise_sunset(l, 240, 240, WX_ICON, col, False))
    # 中心三项统计图标：统一 17.5，空心线稿
    make_icon_tile('ic_alt.png', lambda l: sk.draw_altitude_icon(l, 240, 240, STAT_ICON, col))
    make_icon_tile('ic_flame.png', lambda l: sk.draw_flame_icon(l, 240, 240, STAT_ICON, col))
    make_icon_tile('ic_steps_small.png', lambda l: gs.draw_steps(l, 240, 240, STAT_ICON, col))
    # 圆内图标：暗色
    make_icon_tile('circle_moon.png', lambda l: gs.draw_moon(l, 240, 240, 13.0, CIRCLE_INK))
    make_icon_tile('circle_heart.png', lambda l: gs.draw_heart(l, 240, 240, 12.5, HEART_RED))


def rounded_bar(name, color):
    sc = 8
    w, h = 6, 8
    im = Image.new('RGBA', (w * sc, h * sc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * sc, h * sc), radius=1.4 * sc, fill=color + (255,))
    im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, name), optimize=True)


def make_small_assets():
    # colon：与 v21 同比例，画布 10×56，中心 28
    scale = TIME_SIZE / 105.5
    sc = 8
    im = Image.new('RGBA', (10 * sc, 56 * sc), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y0, y1 in ((-26.0 * scale, -8.0 * scale), (8.0 * scale, 26.0 * scale)):
        d.rounded_rectangle(((5.0 - 3.5 * scale) * sc, (28.0 + y0) * sc,
                             (5.0 + 3.5 * scale) * sc, (28.0 + y1) * sc),
                            radius=1.2 * scale * sc, fill=RED + (255,))
    im.resize((10, 56), Image.LANCZOS).save(os.path.join(OUT, 'colon.png'), optimize=True)

    rounded_bar('bar_lit.png', BAR_LIT)
    rounded_bar('bar_empty.png', BAR_EMPTY)
    rounded_bar('bar_red.png', HEART_RED)


def make_seconds():
    # 60 帧 64×64；帧中心半径 214；直角箭头两边各加长 50%（原 6/6 → 9/9）
    tile, sc = 64, 8
    r_center = 214.0
    stroke = 4.6
    r_apex = 222.7
    leg = 9.0                   # 从 apex 往内/往两侧各 9；两边长度 8.49 → 12.73
    r_e, tang = r_apex - leg, leg
    dot_r, r_dot = 3.2, 210.2
    arm_deg = math.degrees(math.atan2(tang, r_e))
    r_end = math.hypot(r_e, tang)

    def polar(deg, r):
        a = math.radians(deg)
        return gs.CX + r * math.sin(a), gs.CY - r * math.cos(a)

    for sec in range(60):
        ang = sec * 6.0
        gx, gy = polar(ang, r_center)
        im = Image.new('RGBA', (tile * sc, tile * sc), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)

        def loc(deg, r):
            x, y = polar(deg, r)
            return ((x - gx + tile / 2.0) * sc, (y - gy + tile / 2.0) * sc)

        pts = [loc(ang - arm_deg, r_end), loc(ang, r_apex), loc(ang + arm_deg, r_end)]
        d.line(pts, fill=RED + (255,), width=int(round(stroke * sc)), joint='curve')
        for x, y in pts:
            rr = stroke * 0.5 * sc
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=RED + (255,))
        dx, dy = loc(ang, r_dot)
        rr = dot_r * sc
        d.ellipse((dx - rr, dy - rr, dx + rr, dy + rr), fill=RED + (255,))
        im.resize((tile, tile), Image.LANCZOS).save(
            os.path.join(OUT, 'sec%02d.png' % sec), optimize=True)


def make_aod_digits():
    # 71×88，固定格；字形垂直居中，基线 81.5，image top 186
    w, h, B = int(TIME_CELL), TIME_TILE_H, TIME_TILE_B
    for i in range(10):
        im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT_PATH, int(round(TIME_SIZE * SS)))
        f.set_variation_by_axes([700])
        d.text((w * 0.5 * SS, B * SS), str(i), font=f, fill=SOFT_WHITE + (255,), anchor='ms')
        im.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, 'tma%d.png' % i), optimize=True)


# ---------- 字形 ----------
def make_glyphs():
    tables = {}
    for key, _name, size, weight, color, H, B, glyphs in STYLES:
        for ch in glyphs:
            if ch == ' ':
                continue
            save_glyph(glyph_name(key, ch), ch, size, weight, color, H, B, pad=1.0)
        tables[key] = lua_glyph_table(key, glyphs, size, weight)

    tu_w = save_glyph('tu.png', '℃', TOP_TEMP_SIZE * 0.70, 650, DATA_WHITE,
                      TOP_TEMP_H, TOP_TEMP_B, 1.0)
    vu_w = save_glyph('vu.png', '℃', WX_FONT * 0.70, 500, DATA_WHITE,
                      WX_H, WX_B, 1.0)
    return tables, tu_w, vu_w


def make_weekdays():
    names = ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']
    widths = []
    for i, s in enumerate(names, 1):
        widths.append(text_width(s, 20.0, 650, 2.6))
        save_text_asset('weekday_%d.png' % i, s, 20.0, 650, DATA_WHITE, 2.6, 26, 21, pad=1.0)
    return widths


def lua_ordinal(y, m, d):
    if m <= 2:
        y -= 1
        m += 12
    return 365 * y + y // 4 - y // 100 + y // 400 + (153 * (m - 3) + 2) // 5 + d


def make_lunar_data():
    """农历月/日图片（20px，H=26,B=21）。"""
    from datetime import date, timedelta
    from lunardate import LunarDate
    rows = []
    dt = date(2023, 11, 1)
    end = date(2036, 12, 31)
    while dt <= end:
        ld = LunarDate.from_solar_date(dt.year, dt.month, dt.day)
        if ld.day == 1:
            rows.append((lua_ordinal(dt.year, dt.month, dt.day),
                         ld.month, 1 if ld.is_leap_month else 0))
        dt += timedelta(days=1)

    month_short = ['正', '二', '三', '四', '五', '六', '七', '八', '九', '十', '冬', '腊']
    mnames = [m + '月' for m in month_short]
    lnames = ['闰' + m for m in month_short]
    days = []
    for d in range(1, 31):
        if d <= 10:
            days.append('初' + '一二三四五六七八九十'[d - 1])
        elif d < 20:
            days.append('十' + '一二三四五六七八九'[d - 11])
        elif d == 20:
            days.append('二十')
        elif d < 30:
            days.append('廿' + '一二三四五六七八九'[d - 21])
        else:
            days.append('三十')

    def build(prefix, names):
        parts = []
        for i, s in enumerate(names):
            w = text_width(s, 20.0, 650, 1.2)
            save_text_asset('%s_%d.png' % (prefix, i), s, 20.0, 650, DATA_WHITE,
                            1.2, 26, 21, pad=1.0)
            parts.append('{%.3f,"%s_%d.png"}' % (w, prefix, i))
        return '{' + ','.join(parts) + '}'

    lunar = '{' + ','.join('{%d,%d,%d}' % r for r in rows) + '}'
    return lunar, build('lm', mnames), build('ll', lnames), build('ld', days)


# ---------- Lua ----------
def make_lua(aod):
    tables, tu_w, vu_w = BUILD_INFO['tables'], BUILD_INFO['tu_w'], BUILD_INFO['vu_w']
    s = open(os.path.join(ROOT, 'lua_v48_template.lua'), encoding='utf-8').read()
    repl = {
        '@@AOD@@': 'true' if aod else 'false',
        '@@ROOT_OPA@@': '0' if aod else '100',
        '@@TH_GL@@': tables['th'], '@@W_GL@@': tables['w'], '@@V_GL@@': tables['v'],
        '@@D_GL@@': tables['d'], '@@C_GL@@': tables['c'],
        '@@TU_W@@': '%.3f' % tu_w, '@@VU_W@@': '%.3f' % vu_w,
        '@@WIND_PNG_Y@@': str(BUILD_INFO['wind_y']),
        '@@LUNAR@@': BUILD_INFO['lunar'], '@@LMON@@': BUILD_INFO['lmon'],
        '@@LLEAP@@': BUILD_INFO['lleap'], '@@LDAY@@': BUILD_INFO['lday'],
    }
    for k, v in repl.items():
        s = s.replace(k, v)
    assert '@@' not in s, [l for l in s.splitlines() if '@@' in l]
    return s


BUILD_INFO = {}


def clean_output():
    for f in os.listdir(OUT):
        if f.endswith('.png') or f.endswith('.lua'):
            os.remove(os.path.join(OUT, f))


def make_assets():
    clean_output()
    make_bg()
    make_weather_icons()
    make_panel_icons()
    make_small_assets()
    make_seconds()
    make_aod_digits()
    tables, tu_w, vu_w = make_glyphs()
    wd_widths = make_weekdays()
    lunar, lmon, lleap, lday = make_lunar_data()
    wind_h = make_wind_png()
    BUILD_INFO.update(
        tables=tables, tu_w=tu_w, vu_w=vu_w,
        wind_h=wind_h, wind_y=int(round(WIND_ICON_CY - wind_h / 2.0)),
        wd='{' + ','.join('%.3f' % w for w in wd_widths) + '}',
        lunar=lunar, lmon=lmon, lleap=lleap, lday=lday,
    )
    with open(os.path.join(OUT, 'daymatter.lua'), 'w', encoding='utf-8') as f:
        f.write(make_lua(False))
    with open(os.path.join(OUT, 'aod_overlay.lua'), 'w', encoding='utf-8') as f:
        f.write(make_lua(True))
    print('assets:', len(os.listdir(OUT)), 'wind_y', BUILD_INFO['wind_y'],
          'time_left', TIME_LEFT, 'cell_lefts', [round(x, 2) for x in TIME_CELL_LEFTS])


if __name__ == '__main__':
    make_assets()
