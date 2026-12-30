#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""S5 bin packer for the Garmin-style watchface v48 (normal + AOD).

Normal screen adds native button-action records for the seven tap zones.
Action codes are the 6-byte values emitted by EasyFace 4.23
RedmiWatch4ActionPacker (WatchType 562 = Xiaomi Watch S5).
"""
import os
import struct
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'face_v48'
PREVIEW_PNG = ROOT / 'dist' / 'previews' / 'watchface-v48-actual-normal-480.png'
PACKAGE = ROOT / 'dist' / 'watchface-s5-v48-garmin.bin'

PREVIEW_MAGIC = 0x0400
RLE_MARK = bytes.fromhex('e021a55a')

# (route, 6-byte EasyFace action code, x, y, w, h)
ACTIONS = [
    ('weather',  bytes.fromhex('313005001302'), 104,  76, 272, 84),
    ('calendar', bytes.fromhex('343101005304'), 350, 174,  92, 94),
    ('hour',     bytes.fromhex('313201006302'),  36, 176, 150, 102),
    ('minute',   bytes.fromhex('313301000302'), 204, 176, 146, 102),
    ('sleep',    bytes.fromhex('38000100c300'),  98, 330,  76, 76),
    ('heart',    bytes.fromhex('350001005300'), 306, 330,  76, 76),
    # “元气值”是 vitality；活力指标/活动结果由 steps 入口进入。
    ('steps',    bytes.fromhex('310001003301'), 190, 340, 100, 90),
]


def action_payload(code, image_id, w, h):
    """56-byte record consumed by RedmiWatch4ActionPacker / S5 firmware."""
    assert len(code) == 6
    b = bytearray(56)
    b[0:2] = code[:2]
    b[40:44] = code[2:6]
    struct.pack_into('<I', b, 48, image_id)
    struct.pack_into('<HH', b, 52, w, h)
    return bytes(b)


def rle_pixels(pixels):
    """S5 raw BGRA RLE: control count then 4-byte pixel; 0x80 literal run."""
    assert len(pixels) % 4 == 0
    n = len(pixels) // 4
    out = bytearray()
    i = 0
    while i < n:
        p = pixels[i * 4:i * 4 + 4]
        run = 1
        while run < 127 and i + run < n and pixels[(i + run) * 4:(i + run + 1) * 4] == p:
            run += 1
        if run >= 2:
            out.append(run)
            out += p
            i += run
            continue
        j = i + 1
        while j < n and (j - i) < 127:
            if (j + 2 < n and pixels[j * 4:(j + 1) * 4] == pixels[(j + 1) * 4:(j + 2) * 4]
                    == pixels[(j + 2) * 4:(j + 3) * 4]):
                break
            j += 1
        lit = pixels[i * 4:j * 4]
        out.append(0x80 | (j - i))
        out += lit
        i = j
    return bytes(out)


def image_record(im):
    im = im.convert('RGBA')
    w, h = im.size
    bgra = im.tobytes('raw', 'BGRA')
    stream = RLE_MARK + struct.pack('<I', ((w * h * 4) << 4) | 4) + rle_pixels(bgra)
    return struct.pack('<IHHI', PREVIEW_MAGIC, w, h, len(stream)) + stream


def preview_record(im):
    return image_record(im)


def image_stream(im):
    im = im.convert('RGBA')
    w, h = im.size
    bgra = im.tobytes('raw', 'BGRA')
    return RLE_MARK + struct.pack('<I', ((w * h * 4) << 4) | 4) + rle_pixels(bgra)


def image_array(images):
    assert images
    w, h = images[0].size
    streams = []
    for im in images:
        assert im.size == (w, h), (im.size, (w, h))
        streams.append(image_stream(im))
    body_len = sum(len(s) for s in streams)
    sizes = b''.join(struct.pack('<I', len(s)) for s in streams)
    head = bytes([0, len(images), 4, 0]) + struct.pack('<HHI', w, h, body_len)
    return head + sizes + b''.join(streams)


def main():
    files = []
    for name in sorted(os.listdir(OUT)):
        if not (name.endswith('.lua') or name.endswith('.png')):
            continue
        files.append(('_lua/daymatter/' + name, (OUT / name).read_bytes()))
    n = len(files)
    lua_idx = next(i for i, (name, _) in enumerate(files) if name.endswith('/daymatter.lua'))
    aod_lua_idx = next(i for i, (name, _) in enumerate(files) if name.endswith('/aod_overlay.lua'))
    action_count = len(ACTIONS)

    T0 = 344
    layout0_count = 1 + action_count
    T5 = T0 + layout0_count * 16
    layout0_off = T5 + n * 16
    cur = layout0_off + layout0_count * 16

    layout = []
    for name, data in files:
        nb = name.encode('ascii')
        size = 20 + len(nb) + len(data)
        item = len(data).to_bytes(3, 'little') + bytes([len(nb)]) + bytes(16) + nb + data
        layout.append((nb, data, cur, size, item))
        cur = (cur + size + 3) & ~3

    # Screen 0 native resources: transparent hitbox images + action records.
    s0_t2 = cur
    cur += action_count * 16
    s0_t9 = cur
    cur += action_count * 16
    hit_image_offsets = []
    hit_image_records = []
    for name, code, x, y, w, h in ACTIONS:
        rec = image_record(Image.new('RGBA', (w, h), (0, 0, 0, 0)))
        hit_image_offsets.append(cur)
        hit_image_records.append(rec)
        cur = (cur + len(rec) + 3) & ~3
    action_offsets = []
    for _ in ACTIONS:
        action_offsets.append(cur)
        cur += 56

    aod_t0 = cur
    cur += 6 * 16
    aod_t2 = cur
    cur += 1 * 16
    aod_t3 = cur
    cur += 1 * 16
    aod_t7 = cur
    cur += 4 * 16

    # AOD native time digits: 73 px wide cells; x = left + 73/2 (align=center).
    time_x = [78, 149, 243, 314]
    time_y = 182
    layouts = [struct.pack('<IhhII', 0x02000000, 0, 0, 0, 0)]
    for uid, x in zip(range(4), time_x):
        layouts.append(struct.pack('<IhhII', 0x07000000 + uid, x, time_y, 0, 0))
    layouts.append(struct.pack('<IhhII', 0x05000000 + aod_lua_idx, 0, 0, 0, 0))
    aod_layout_off = cur
    cur = (cur + 6 * 16 + 3) & ~3

    # Static AOD background = bg.png (no text; lattice + ticks + circles).
    bg_im = Image.open(OUT / 'bg.png').convert('RGBA')
    bg_block = image_record(bg_im)
    aod_static_off = cur
    cur = (cur + len(bg_block) + 3) & ~3

    # AOD digit image array (equal 73×98 cells).
    digits = []
    for i in range(10):
        im = Image.open(OUT / ('tma%d.png' % i)).convert('RGBA')
        digits.append(im)
    digits.append(digits[0])
    array_block = image_array(digits)
    aod_array_off = cur
    cur = (cur + len(array_block) + 3) & ~3

    # Four native ImageNumber widgets: hour tens/ones, minute tens/ones.
    widget_records = []
    for code in (b'\x0a\x11', b'\x09\x11', b'\x12\x11', b'\x11\x11'):
        widget_records.append(struct.pack('<2sBBIIII', code, 1, 0x16, 0, 0x03000000, 0, 0))
    aod_widget_off = cur
    cur = (cur + 4 * 20 + 3) & ~3
    aod_t5 = cur
    cur = (cur + n * 16 + 3) & ~3
    preview_off = cur

    out = bytearray(344)
    out[0:4] = b'\x5a\xa5\x34\x12'
    out[4] = 1
    struct.pack_into('<I', out, 16, 0x800)
    struct.pack_into('<I', out, 20, 0)
    struct.pack_into('<I', out, 24, 0)
    out[28] = 2
    out[29] = 0
    out[30] = 4
    out[31] = 0
    struct.pack_into('<I', out, 32, preview_off)
    out[40:104] = b'484848000048'.ljust(64, b'\0')
    out[104:120] = b'V48 GARMIN'.ljust(16, b'\0')
    out[120:168] = bytes(48)

    def dir_at(base):
        d = bytearray(88)
        struct.pack_into('<I', d, 0, 0)
        pairs = [(layout0_count, T0), (0, 0), (action_count, s0_t2), (0, 0), (0, 0),
                 (n, T5), (0, 0), (0, 0), (0, 0), (action_count, s0_t9)]
        for i, (count, off) in enumerate(pairs):
            struct.pack_into('<II', d, 8 + 8 * i, count, off)
        return d

    d0 = dir_at(168)
    struct.pack_into('<I', d0, 4, preview_off)
    out[168:256] = d0

    d1 = bytearray(88)
    struct.pack_into('<I', d1, 0, 0)
    struct.pack_into('<I', d1, 4, 0xffffffff)
    pairs1 = [(6, aod_t0), (0, aod_t0), (1, aod_t2), (1, aod_t3), (0, aod_t0),
              (n, aod_t5), (0, aod_t0), (4, aod_t7), (0, aod_t0), (0, aod_t0)]
    for i, (count, off) in enumerate(pairs1):
        struct.pack_into('<II', d1, 8 + 8 * i, count, off)
    out[256:344] = d1

    need = layout0_off + layout0_count * 16
    if len(out) < need:
        out.extend(bytes(need - len(out)))
    for i in range(layout0_count):
        struct.pack_into('<IIII', out, T0 + i * 16, i, 0, layout0_off + i * 16, 16)
    for i, (nb, data, off, size, item) in enumerate(layout):
        struct.pack_into('<IIII', out, T5 + i * 16, 0x05000000 + i, 0, off, size)
    # layout payload: uint32 target, uint16 x, uint16 y, then reserved zeros.
    out[layout0_off:layout0_off + 16] = struct.pack(
        '<IHHII', 0x05000000 + lua_idx, 0, 0, 0, 0)
    for i, (name, code, x, y, w, h) in enumerate(ACTIONS, 1):
        p = layout0_off + i * 16
        out[p:p + 16] = struct.pack('<IHHII', 0x09000000 + i - 1, x, y, 0, 0)

    for (nb, data, off, size, item) in layout:
        pad = off - len(out)
        assert pad >= 0, (off, len(out))
        out += bytes(pad) + item
    assert len(out) <= aod_t0
    out += bytes(aod_t0 - len(out))

    # Screen 0 table 2 (hitbox PNG records) and table 9 (button actions).
    for i, (name, code, x, y, w, h) in enumerate(ACTIONS):
        struct.pack_into('<IIII', out, s0_t2 + i * 16, 0x02000000 + i, 0,
                         hit_image_offsets[i], len(hit_image_records[i]))
        out[hit_image_offsets[i]:hit_image_offsets[i] + len(hit_image_records[i])] = hit_image_records[i]
        struct.pack_into('<IIII', out, s0_t9 + i * 16, 0x09000000 + i, 0,
                         action_offsets[i], 56)
        payload = action_payload(code, 0x02000000 + i, w, h)
        out[action_offsets[i]:action_offsets[i] + 56] = payload

    need = aod_t7 + 64
    if len(out) < need:
        out.extend(bytes(need - len(out)))
    for i, payload in enumerate(layouts):
        struct.pack_into('<IIII', out, aod_t0 + i * 16, i, 0, aod_layout_off + i * 16, 16)
    struct.pack_into('<IIII', out, aod_t2, 0x02000000, 0, aod_static_off, len(bg_block))
    struct.pack_into('<IIII', out, aod_t3, 0x03000000, 0, aod_array_off, len(array_block))
    for i, rec in enumerate(widget_records):
        struct.pack_into('<IIII', out, aod_t7 + i * 16, 0x07000000 + i, 0, aod_widget_off + i * 20, len(rec))

    out += bytes(aod_layout_off - len(out))
    out += b''.join(layouts)
    out += bytes(aod_static_off - len(out))
    out += bg_block
    out += bytes(aod_array_off - len(out))
    out += array_block
    out += bytes(aod_widget_off - len(out))
    out += b''.join(widget_records)
    out += bytes(aod_t5 - len(out))
    if len(out) < aod_t5 + n * 16:
        out.extend(bytes(aod_t5 + n * 16 - len(out)))
    for i, (nb, data, off, size, item) in enumerate(layout):
        struct.pack_into('<IIII', out, aod_t5 + i * 16, 0x05000000 + i, 0, off, size)
    out += bytes(preview_off - len(out))

    preview_im = Image.open(PREVIEW_PNG).convert('RGBA')
    thumb = preview_record(preview_im)
    out += thumb
    out += bytes((-len(out)) % 4)
    out[32:36] = struct.pack('<I', preview_off)
    out[172:176] = struct.pack('<I', preview_off)

    PACKAGE.parent.mkdir(parents=True, exist_ok=True)
    PACKAGE.write_bytes(out)
    print('files', n, 'lua_idx', lua_idx, 'aod_lua_idx', aod_lua_idx)
    print('T0', T0, 'T5', T5, 'layout0_off', layout0_off, 'actions', action_count,
          'preview', preview_off, 'size', len(out))
    print('screen0 t2', s0_t2, 't9', s0_t9, 'hitbox images', hit_image_offsets,
          'action payloads', action_offsets)
    print('AOD', 't0', aod_t0, 't2', aod_t2, 't3', aod_t3, 't7', aod_t7,
          'layout', aod_layout_off, 'static', aod_static_off, 'array', aod_array_off,
          'widgets', aod_widget_off)
    print(PACKAGE)


if __name__ == '__main__':
    main()
