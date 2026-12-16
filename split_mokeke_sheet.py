"""Gemini が描いた「30体が6列×5段に並んだ1枚の画像」を30体に切り分けて取り込む。

使い方：
  1. Gemini の画像を app\\mokeke\\sheets\\ に保存し、名前に回の番号を入れる（例：第01回.png、3.png、sheet_10.jpg）。
  2. このファイルを実行する。番号の回のモケケ（第1回＝m001〜m030、第2回＝m031〜m060 …）として切り分け、
     app\\mokeke\\raw\\mNNN.png に保存したあと、import_mokeke.py を続けて実行する（確認シートもできる）。
  - 背景の白いすき間を探して区切る。すき間が見つからないときは画像を6×5に等分する。
  - 30体に分けられなかった画像は、そのことを表示して飛ばす。
"""
import os, re, subprocess, sys
from PIL import Image, ImageChops
D = os.path.dirname(os.path.abspath(__file__))
SHEETS, RAW = os.path.join(D, 'mokeke', 'sheets'), os.path.join(D, 'mokeke', 'raw')
os.makedirs(SHEETS, exist_ok=True); os.makedirs(RAW, exist_ok=True)
COLS, ROWS = 6, 5

def mask(im):  # 白以外＝キャラの部分
    return ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 24 else 0)

def runs(profile, need, total):
    """白いすき間で区切られた「中身のある範囲」を探す。数が合わなければ等分。"""
    th = max(profile) * 0.01 if max(profile) else 0
    seg, start = [], None
    for i, v in enumerate(profile + [0]):
        if v > th and start is None: start = i
        if v <= th and start is not None:
            if i - start > total * 0.02: seg.append([start, i])
            start = None
    while len(seg) > need:  # 近すぎる範囲（1体が割れたもの）をくっつける
        k = min(range(len(seg) - 1), key=lambda j: seg[j + 1][0] - seg[j][1])
        seg[k:k + 2] = [[seg[k][0], seg[k + 1][1]]]
    if len(seg) != need:
        step = total / need
        return [(round(i * step), round((i + 1) * step)) for i in range(need)], False
    # すき間のまん中で区切る
    cuts = [0] + [(seg[i][1] + seg[i + 1][0]) // 2 for i in range(need - 1)] + [total]
    return [(cuts[i], cuts[i + 1]) for i in range(need)], True

def split(path, batch):
    im = Image.open(path).convert('RGB'); m = mask(im); W, H = im.size
    px = m.load()
    rowp = [sum(1 for x in range(0, W, 2) if px[x, y]) for y in range(H)]
    rows, okr = runs(rowp, ROWS, H)
    n = 0
    for r, (y0, y1) in enumerate(rows):
        colp = [sum(1 for y in range(y0, y1, 2) if px[x, y]) for x in range(W)]
        cols, okc = runs(colp, COLS, W)
        for c, (x0, x1) in enumerate(cols):
            idx = (batch - 1) * 30 + r * COLS + c + 1
            im.crop((x0, y0, x1, y1)).save(os.path.join(RAW, f'm{idx:03d}.png')); n += 1
        if not okc: print(f'  {r + 1}段目：すき間が見つからず等分で切りました')
    if not okr: print('  段のすき間が見つからず等分で切りました')
    return n

done = 0
for f in sorted(os.listdir(SHEETS)):
    if not f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')): continue
    num = re.search(r'\d+', f)
    if not num or not 1 <= int(num.group()) <= 10:
        print(f'{f}：名前に回の番号（1〜10）がないので飛ばします'); continue
    b = int(num.group())
    print(f'{f} → 第{b}回（m{(b - 1) * 30 + 1:03d}〜m{b * 30:03d}）')
    done += split(os.path.join(SHEETS, f), b)
print(f'{done} 体を切り分けました')
if done:
    subprocess.run([sys.executable, '-I', os.path.join(D, 'import_mokeke.py')])
