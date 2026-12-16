"""Gemini で作ったモケケ画像をアプリ用に取り込む。

使い方：画像を app\\mokeke\\raw\\ に入れてから実行する。
  - ファイル名が m001.png のように番号なら、その番号のモケケになる。
  - Gemini から保存したままの名前（番号でない名前）の画像は、保存した順（古い順）に、
    まだ画像のない番号へ自動で割り当て、m○○○.拡張子 に名前を変える。
  - 取り込んだ画像は白い余白を切りつめて正方形 320px の webp にし、app\\mokeke\\img\\ に保存する。
  - 確認用に app\\mokeke\\確認シート_NN.jpg（番号と名前つきの一覧）を作る。
  --dry をつけると、名前を変えずに割り当て予定だけを表示する。
"""
import json, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
RAW, OUT = os.path.join(D, 'mokeke', 'raw'), os.path.join(D, 'mokeke', 'img')
os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True)
MK = json.load(open(os.path.join(D, 'data', 'mokeke.json'), encoding='utf-8'))
IDS = [m['id'] for m in MK]; NAME = {m['id']: m['name'] for m in MK}
EXT = ('.png', '.jpg', '.jpeg', '.webp')
dry = '--dry' in sys.argv

files = [f for f in os.listdir(RAW) if f.lower().endswith(EXT)]
named = {os.path.splitext(f)[0].lower(): f for f in files if re.fullmatch(r'm\d{3}', os.path.splitext(f)[0].lower())}
others = sorted((f for f in files if os.path.splitext(f)[0].lower() not in named), key=lambda f: os.path.getmtime(os.path.join(RAW, f)))
free = [i for i in IDS if i not in named]
if len(others) > len(free): print(f'注意: 画像が多すぎます（あと {len(free)} 枚分しか空きがありません）')
for f, i in zip(others, free):
    new = i + os.path.splitext(f)[1].lower()
    print(f'{f} → {new}（{NAME[i]}）')
    if not dry:
        os.rename(os.path.join(RAW, f), os.path.join(RAW, new)); named[i] = new
if dry: sys.exit()

def square(im):
    """白い背景を透明にして（外側からつながる白だけ）、余白を切りつめ正方形 320px にする。"""
    im = im.convert('RGB')
    diff = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L')
    m = diff.point(lambda v: 255 if v > 18 else 0)
    w, h = m.size; m = m.crop((0, 0, w, h)); pad = Image.new('L', (w + 2, h + 2), 0); pad.paste(m, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)                  # 外側の背景だけ 128 に
    alpha = pad.crop((1, 1, w + 1, h + 1)).point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
    rgba = im.convert('RGBA'); rgba.putalpha(alpha)
    box = alpha.point(lambda v: 255 if v > 40 else 0).getbbox() or (0, 0, w, h)
    rgba = rgba.crop(box); s = int(max(rgba.size) * 1.08)
    bg = Image.new('RGBA', (s, s), (255, 255, 255, 0)); bg.paste(rgba, ((s - rgba.width) // 2, (s - rgba.height) // 2))
    return bg.resize((320, 320), Image.LANCZOS)

done = []
for i in IDS:
    if i not in named: continue
    src, dst = os.path.join(RAW, named[i]), os.path.join(OUT, i + '.webp')
    if '--all' in sys.argv or not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        square(Image.open(src)).save(dst, 'WEBP', quality=82)
    done.append(i)
print(f'取り込み済み {len(done)} / {len(IDS)} 体')

# 確認シート（1枚に 6×5＝30体）
try: font = ImageFont.truetype('C:/Windows/Fonts/meiryo.ttc', 14)
except OSError: font = ImageFont.load_default()
for old in os.listdir(os.path.join(D, 'mokeke')):
    if old.startswith('確認シート_'): os.remove(os.path.join(D, 'mokeke', old))
for p in range(0, len(done), 30):
    sheet = Image.new('RGB', (6 * 200, 5 * 230), 'white'); dr = ImageDraw.Draw(sheet)
    for k, i in enumerate(done[p:p + 30]):
        x, y = k % 6 * 200, k // 6 * 230
        c = Image.open(os.path.join(OUT, i + '.webp')).resize((190, 190)); sheet.paste(c, (x + 5, y + 5), c)
        dr.text((x + 8, y + 198), f'{i} {NAME[i]}', fill='black', font=font)
    sheet.save(os.path.join(D, 'mokeke', f'確認シート_{p // 30 + 1:02d}.jpg'), quality=85)
print('確認シートを app\\mokeke\\ に作りました')
