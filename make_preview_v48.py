import os
import subprocess
import numpy as np
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(BASE, 'dist', 'previews')
FACE = os.path.join(BASE, 'face_v48')
os.makedirs(ART, exist_ok=True)
TLEFT = (42, 113, 207, 278)


def dump(mode):
    out = subprocess.check_output(['lua5.3', os.path.join(BASE, 'dump_v48.lua'), mode], text=True)
    recs = []
    for line in out.splitlines():
        p = line.split()
        if len(p) >= 4:
            recs.append((int(p[0]), int(p[1]), int(p[2]), p[3]))
    return recs


def put(im, name, x, y):
    im2 = Image.open(FACE + '/' + name).convert('RGBA')
    w, h = im2.size
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(im.width, x + w), min(im.height, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    crop = im2.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    im.alpha_composite(crop, (x0, y0))


def build(mode, recs):
    im = Image.new('RGBA', (480, 480), (0, 0, 0, 255))
    if mode == 'aod':
        im.alpha_composite(Image.open(FACE + '/bg.png').convert('RGBA'))
        for left, ch in zip(TLEFT, '1938'):
            put(im, 'tma%s.png' % ch, left, 182)
    for _, x, y, name in recs:
        put(im, name, x, y)
    return im.convert('RGB')


def content_radius(mode, recs):
    im = Image.new('RGBA', (480, 480), (0, 0, 0, 0))
    if mode == 'aod':
        for left, ch in zip(TLEFT, '1938'):
            put(im, 'tma%s.png' % ch, left, 182)
    for _, x, y, name in recs:
        if name == 'bg.png' or name.startswith('sec'):
            continue
        put(im, name, x, y)
    a = np.array(im.getchannel('A'))
    ys, xs = np.where(a > 8)
    rr = np.sqrt((xs - 240.0) ** 2 + (ys - 240.0) ** 2)
    idx = int(np.argmax(rr))
    return float(rr.max()), (int(xs.min()), int(ys.min()), int(xs.max() + 1), int(ys.max() + 1)), (int(xs[idx]), int(ys[idx]))


for mode in ('normal', 'aod'):
    recs = dump(mode)
    im = build(mode, recs)
    im.save(ART + '/watchface-v48-actual-%s-480.png' % mode)
    im.resize((960, 960), Image.LANCZOS).save(ART + '/watchface-v48-actual-%s.png' % mode)
    rmax, bbox, arg = content_radius(mode, recs)
    print(mode, 'written; content max r=%.2f bbox=%s argmax=%s' % (rmax, bbox, arg))
