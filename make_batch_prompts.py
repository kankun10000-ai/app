"""Gemini に30体ずつ1枚（6列×5段）で描いてもらうためのプロンプトを10回分作る。
参考画像（mokeke/参考画像.jpg）を添付し、シルエットはそのまま・デザインだけを変えてもらう。
入力: mokeke/モケケ300_プロンプト.csv（make_mokeke_list.py が作る。「デザイン」列を使う）
出力: mokeke/一括プロンプト/第NN回_mAAA-mBBB.txt と、まとめの 一括プロンプト_全10回.txt"""
import csv, os
D = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.reader(open(os.path.join(D, 'mokeke', 'モケケ300_プロンプト.csv'), encoding='utf-8-sig')))[1:]
OUT = os.path.join(D, 'mokeke', '一括プロンプト'); os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))

HEAD = """The attached photo shows a handmade plush toy. Make 30 recolored variations of THIS EXACT plush. Every character must look like the same plush in the photo with only its fabric color, pattern, belly stitching and mouth changed. Do not redesign it into a cute mascot.

BODY (same as the photo):
- very tall and slender, like a long thin sausage: the body is about 5 times taller than it is wide
- flat and soft, slightly limp, not puffy, not round, not chubby
- the bottom fifth of the body is split by a seam into two long thin legs
- a small flat green felt leaf piece sits on the very top (same shape and size as in the photo)

ARMS (same as the photo):
- very long, very thin, floppy knitted tubes, only about as thick as a finger compared to the body
- attached high at the shoulders, hanging down loosely and slightly outward, reaching down to the level of the legs
- thin two-color horizontal stripes, with a tiny cord loop at each hand end

FACE (same as the photo, keep it plain and a little odd, "kimo-kawaii"):
- two small round shiny black bead eyes with a thin amber rim, set far apart near the top of the body
- a mouth stitched with black thread only (the shape is given for each character below)
- NO blush, NO pink cheeks, NO big cartoon eyes, NO eyebrows, NO open mouths, NO teeth, NO tongue

MATERIAL (same as the photo):
- short fuzzy boa / fleece fabric with visible fur texture, simple homemade sewing, flat colors, slightly uneven
- a real photo of a real plush toy, not a 3D render, not an illustration

CHANGE ONLY (follow the list below exactly):
- fabric color and pattern of the body
- a tiny simple picture chain-stitched in one thread color in the middle of the belly (small, thin lines, a picture only, never letters)
- the stitched mouth shape
- the two stripe colors of the arms
- the leaf on top may change color to match

Do NOT copy from the photo: the white fabric tag, the brand name, the embroidered letters, the strap or string on the head, or the clear bead.
No text anywhere in the image: no numbers, no letters, no names, no tags, no labels, no logos.

Layout:
Create ONE square image (as large as possible, ideally 2048 x 2048 px) showing exactly 30 characters in a neat grid of 6 columns and 5 rows.
Each character stands upright in the center of its own equal-sized cell, front view, full body, all the same height, not overlapping and not touching the edge of the cell.
Pure white background, bright even product-photo lighting. No grid lines, no frames.

The 30 designs, in order from left to right, row by row (1-6 = top row, 25-30 = bottom row):
"""

allt = []
for b in range(0, len(rows), 30):
    part = rows[b:b + 30]; n = b // 30 + 1
    text = HEAD + '\n'.join(f'{k + 1}. {r[5]}' for k, r in enumerate(part)) + '\n'
    open(os.path.join(OUT, f'第{n:02d}回_{part[0][0]}-{part[-1][0]}.txt'), 'w', encoding='utf-8').write(text)
    allt.append(f'===== 第{n:02d}回（{part[0][0]}〜{part[-1][0]}：{part[0][2]} 〜 {part[-1][2]}）=====\n' + text)
GUIDE = ('【使い方】Gemini に app\\mokeke\\参考画像.jpg を添付し、「=====」の行より下の英文（次の「=====」の前まで）を貼りつけて送る。\n'
         'できた画像は app\\mokeke\\sheets\\ に「第01回.png」のように回の番号をつけて保存する。\n\n')
open(os.path.join(D, 'mokeke', '一括プロンプト_全10回.txt'), 'w', encoding='utf-8').write(GUIDE + '\n\n'.join(allt))
print(len(allt), 'batches ->', OUT)
