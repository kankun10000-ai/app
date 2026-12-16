"""モケケ300体の一覧（data/mokeke.json）と Gemini 用プロンプト（mokeke/モケケ300_プロンプト.csv）を作る。
★1 200体（モチーフ100 × 表情2）、★2 70体（音楽・勉強の小物つき）、★3 30体（特別な姿）。"""
import csv, json, os
D = os.path.dirname(os.path.abspath(__file__))

# モチーフ：日本語名, 英語, 布の色（仮の絵にも使う）
MOTIF = [
 ("なす","eggplant","#8e5fb8"),("にんじん","carrot","#f28c28"),("だいこん","daikon radish","#f3f1ea"),("かぶ","turnip","#f4f0f4"),
 ("ごぼう","burdock root","#8a6a4a"),("ピーマン","green bell pepper","#3f9b3f"),("パプリカ","red bell pepper","#d93a2b"),("トマト","tomato","#e8412e"),
 ("きゅうり","cucumber","#3c8d40"),("かぼちゃ","pumpkin","#e9892a"),("さつまいも","sweet potato","#a0466e"),("じゃがいも","potato","#c9a36b"),
 ("たまねぎ","onion","#d9a35a"),("ねぎ","green onion","#7fbf5a"),("ブロッコリー","broccoli","#4c9a3c"),("カリフラワー","cauliflower","#f2ecd8"),
 ("キャベツ","cabbage","#a9d47a"),("はくさい","napa cabbage","#cfe6a5"),("レタス","lettuce","#9ccc65"),("ほうれんそう","spinach","#3f8f3a"),
 ("とうもろこし","corn","#f6cf3d"),("えだまめ","edamame pod","#7cb342"),("そらまめ","fava bean pod","#8bc34a"),("オクラ","okra","#558b2f"),
 ("ゴーヤ","bitter melon","#5a9e3a"),("しいたけ","shiitake mushroom","#7b5232"),("えのき","enoki mushroom","#f5f0e1"),("エリンギ","king oyster mushroom","#e8dcc4"),
 ("れんこん","lotus root","#e6d3b3"),("たけのこ","bamboo shoot","#b8864b"),("しょうが","ginger root","#d8b26e"),("にんにく","garlic bulb","#f1ece2"),
 ("アスパラ","asparagus","#6aa84f"),("セロリ","celery","#a5d26f"),("ズッキーニ","zucchini","#2e7d32"),("みょうが","myoga ginger bud","#d98ca0"),
 ("さといも","taro","#8d6e5a"),("やまいも","yam","#c8b08a"),("ラディッシュ","radish","#e0446a"),("とうがらし","red chili pepper","#d32f2f"),
 ("りんご","apple","#e53935"),("みかん","mandarin orange","#fb8c00"),("バナナ","banana","#fdd835"),("いちご","strawberry","#e53950"),
 ("ぶどう","grape bunch","#7b3fa0"),("もも","peach","#f8a5b5"),("なし","japanese pear","#e3c86a"),("かき","persimmon","#f57c00"),
 ("メロン","melon","#a5d36a"),("すいか","watermelon","#2e8b3d"),("レモン","lemon","#f9e04b"),("パイナップル","pineapple","#f2b632"),
 ("キウイ","kiwi fruit","#8d6e3f"),("さくらんぼ","cherry","#c62844"),("ブルーベリー","blueberry","#3f51b5"),("マンゴー","mango","#ffa726"),
 ("アボカド","avocado","#558b2f"),("ライチ","lychee","#d65a6a"),("ゆず","yuzu citrus","#f6c945"),("グレープフルーツ","grapefruit","#f4a261"),
 ("ざくろ","pomegranate","#b71c3c"),("いちじく","fig","#7e4a6e"),("びわ","loquat","#f2a33a"),("ドラゴンフルーツ","dragon fruit","#e8467c"),
 ("おにぎり","rice ball","#ffffff"),("おもち","rice cake mochi","#fbf8f0"),("だんご","dango dumplings","#f7c6d0"),("たいやき","taiyaki fish cake","#c98a3e"),
 ("どらやき","dorayaki pancake","#b5743a"),("プリン","custard pudding","#f6d16a"),("ドーナツ","donut","#e9a76b"),("マカロン","macaron","#f5b6c8"),
 ("クッキー","cookie","#d9a066"),("ショートケーキ","strawberry shortcake","#fff3f3"),("しょくパン","loaf of bread","#f1d39a"),("クロワッサン","croissant","#d99a44"),
 ("ソフトクリーム","soft serve ice cream","#fdf6e8"),("わたあめ","cotton candy","#f8c6dc"),("ぎょうざ","gyoza dumpling","#f2e3c6"),("えびフライ","fried shrimp","#e0a24a"),
 ("ひまわり","sunflower","#f9c80e"),("チューリップ","tulip","#ef5b7a"),("さくら","cherry blossom","#f9c5d5"),("たんぽぽ","dandelion","#f9d71c"),
 ("あさがお","morning glory","#5c6bc0"),("バラ","rose","#d81b60"),("すずらん","lily of the valley","#ffffff"),("クローバー","four-leaf clover","#43a047"),
 ("どんぐり","acorn","#9c6b3c"),("まつぼっくり","pine cone","#8d5a32"),("あかきのこ","red spotted mushroom","#e53935"),("サボテン","cactus","#4caf50"),
 ("くも","cloud","#eef6fb"),("ほし","star","#fdd835"),("つき","crescent moon","#fff176"),("しずく","raindrop","#64b5f6"),
 ("ゆきだるま","snowman","#fafafa"),("もみじ","maple leaf","#e64a19"),("いちょう","ginkgo leaf","#fbc02d"),("つくし","horsetail sprout","#b08a5a"),
]
MOTIF += [
 ("もやし","bean sprout","#f3efe0"),("こまつな","komatsuna greens","#3d8b3d"),("チンゲンサイ","bok choy","#8cc26a"),("みずな","mizuna greens","#7fb85a"),
 ("しそ","shiso leaf","#4a8a3a"),("パセリ","parsley","#3e8e41"),("ししとう","shishito pepper","#5aa040"),("グリーンピース","green pea pod","#7cb342"),
 ("いんげん","green bean","#66a844"),("ビーツ","beet","#8b1e3f"),("むらさきキャベツ","red cabbage","#7b3b8c"),("きくらげ","wood ear mushroom","#4a3428"),
 ("なめこ","nameko mushroom","#c7863a"),("まいたけ","maitake mushroom","#9a7b5a"),("こんにゃく","konjac jelly","#8a8a86"),("とうふ","tofu","#f7f4ea"),
 ("なっとう","natto beans","#b9894a"),("うめぼし","umeboshi pickled plum","#c0304a"),("たくあん","yellow pickled radish","#f2d34a"),("のり","nori seaweed","#2e3b2a"),
 ("ラズベリー","raspberry","#d6345a"),("クランベリー","cranberry","#b3203c"),("ココナッツ","coconut","#8a6040"),("パパイヤ","papaya","#f39a3a"),
 ("ライム","lime","#8cc63f"),("すもも","plum fruit","#8e2b4f"),("あんず","apricot","#f5a54a"),("ブラックベリー","blackberry","#3a2a4a"),
 ("マスカット","green muscat grape","#b6d96a"),("はっさく","hassaku citrus","#f6b73c"),("デコポン","dekopon citrus","#f59a2c"),("くり","chestnut","#8a5a32"),
 ("くるみ","walnut","#a8804e"),("ピーナッツ","peanut","#d8b07a"),("アーモンド","almond","#b98552"),("オリーブ","olive","#6b7a2a"),
 ("スターフルーツ","star fruit","#e8d84a"),("パッションフルーツ","passion fruit","#6a3a5a"),("グアバ","guava","#e88a8a"),("カシス","blackcurrant","#4a2050"),
 ("カステラ","castella sponge cake","#e8b84a"),("ようかん","yokan bean jelly","#5a2a2a"),("さくらもち","sakura mochi","#f6c0cc"),("かしわもち","kashiwa mochi","#e8efd8"),
 ("おはぎ","ohagi rice cake","#5a3030"),("せんべい","rice cracker","#c88a3e"),("ワッフル","waffle","#dba65a"),("パンケーキ","pancake","#e9b46a"),
 ("チョコレート","chocolate bar","#5a3420"),("キャラメル","caramel","#c8803a"),("ゼリー","fruit jelly","#e85a8a"),("マシュマロ","marshmallow","#fbf3f3"),
 ("キャンディ","wrapped candy","#f26aa0"),("シュークリーム","cream puff","#e6b770"),("モンブラン","mont blanc cake","#b08050"),("ロールケーキ","roll cake","#f2dcb0"),
 ("メロンパン","melon bread","#e8d070"),("あんパン","sweet bean bun","#c9883e"),("カレーパン","curry bread","#c4782e"),("ハンバーガー","hamburger","#c9883e"),
 ("ピザ","pizza slice","#e8a040"),("オムライス","omelet rice","#f6d040"),("すし","sushi","#f2f0e8"),("ラーメン","ramen bowl","#e8c070"),
 ("たこやき","takoyaki","#c88a40"),("コスモス","cosmos flower","#e889b0"),("アジサイ","hydrangea","#7a8ad8"),("ラベンダー","lavender","#9a80c8"),
 ("パンジー","pansy","#6a4aa0"),("カーネーション","carnation","#e8506a"),("マーガレット","white daisy","#fafafa"),("ツバキ","camellia","#c8203a"),
 ("ウメ","plum blossom","#f0a0b0"),("ハス","lotus flower","#f4b6c8"),("スイートピー","sweet pea flower","#f3b0d0"),("ガーベラ","gerbera","#f57040"),
 ("シロツメクサ","white clover flower","#f4f4ec"),("ねこじゃらし","foxtail grass","#b8c070"),("アロエ","aloe","#6aa07a"),("ササ","bamboo leaf","#5a9a40"),
 ("たいよう","sun","#f8c030"),("かみなり","lightning bolt","#f2d040"),("ゆきのけっしょう","snowflake","#e8f2fa"),("こおり","ice cube","#cfe8f2"),
 ("なみ","ocean wave","#3a8ad0"),("やま","mountain","#6a8a5a"),("オーロラ","aurora","#6ad0b0"),("ほたる","firefly","#d8e050"),
 ("ながれぼし","shooting star","#f8e060"),("ゆうやけ","sunset","#f0804a"),("きり","fog","#dde2e6"),("かぜ","wind swirl","#a8d8e0"),
 ("おちば","fallen leaf","#c8783a"),("つらら","icicle","#d8eef8"),("たけ","bamboo stalk","#6aa850"),("こけ","moss","#6a8a3a"),
 ("たね","seed","#a07a50"),("ふたば","sprout","#8ccc5a"),("まつ","pine tree","#3a6a3a"),("いし","pebble","#9a9a98"),
]
assert len(MOTIF) == 200 and len({m[0] for m in MOTIF}) == 200
# 表情：名前の頭, 英語の表情, 説明
MOOD = [
 ("むっつり","a zigzag mouth stitched in black thread, exactly like the photo","いつもむっつりしているけど、心はやさしい。"),
 ("にこにこ","a thin black stitched mouth line that curves up slightly","いつもにこにこ。まわりを明るくする。"),
 ("ねむねむ","bead eyes half covered by a stitched eyelid line, a short straight stitched mouth","のんびり屋。でも起きたらがんばる。"),
 ("もぐもぐ","a wavy stitched mouth line","食べるのが大好き。単語ももぐもぐ覚える。"),
 ("びっくり","a tiny stitched circle mouth","新しい英単語を見ると、いつもびっくりする。"),
 ("てれてれ","a short slanted stitched mouth line","はずかしがり屋だけど、発表はちゃんとやる。"),
 ("しょんぼり","a thin stitched mouth line that curves down","まちがえるとしょんぼり。でもすぐ立ちなおる。"),
 ("わくわく","a wide stitched zigzag mouth with more points","つぎの問題がたのしみでしかたない。"),
]
# ★2：音楽・勉強の「柄」（形は変えない。持ち物は付けない）：名前の頭, 英語のデザイン, 説明
ACC2 = [
 ("けんばん","a black-and-white piano keyboard pattern band printed across the belly","おなかにけんばん。さわると音が出そう。"),
 ("がくふ","music staff lines and notes printed all over the fabric","楽譜もようの服がおきにいり。"),
 ("おんぷ","small colorful music-note appliques sewn flat all over the body","歩くと音符がぽろぽろこぼれる。"),
 ("トおんきごう","a large treble clef embroidered on the belly","ト音記号がトレードマーク。"),
 ("みずたま","a polka-dot pattern","発表会の日はみずたまでおしゃれ。"),
 ("チェック","a tartan check pattern","チェックもようできちんと者。"),
 ("リボン","a flat satin ribbon sash around the waist (the bow lies flat on the body)","発表会の日だけおしゃれをする。"),
 ("つみき","patchwork of colorful square patches like toy blocks","つみきもようがたからもの。"),
 ("ほしがら","small embroidered stars scattered over the body","がんばった日は星がふえる。"),
 ("ノート","a notebook ruled-line pattern on the fabric","ノートもよう。こつこつ書いて覚える。"),
]
# ★3：特別なデザイン（形は変えない）
SP3 = [
 ("きんぴか","shiny golden glitter fabric","がんばった人の前にだけあらわれる、きんぴかの姿。"),
 ("にじいろ","rainbow striped fabric (horizontal rainbow bands)","雨上がりにだけ会える、にじいろの姿。"),
 ("ほしぞら","deep navy fabric covered with tiny embroidered stars and a crescent moon","夜おそくまでがんばる人を見守っている。"),
 ("ドレス","deep red velvet fabric with a white lace trim along the bottom edge, like a concert dress","発表会の主役。拍手が大好き。"),
 ("グランド","glossy black fabric with a white piano keyboard band across the belly, like a grand piano","グランドピアノをひきこなす名人。"),
 ("まんかい","pale pink fabric with many flat embroidered cherry blossoms","春になると花がいっぱい咲く。"),
]
STRIPE = ["green and yellow","pink and white","blue and white","orange and brown","purple and mint","red and cream","navy and yellow","lavender and white"]
STYLE = ("Use the attached photo as the reference. Keep EXACTLY the same silhouette as the plush in the photo: "
         "the same tall rounded body outline, the same small felt leaf on top of the head (same shape and size), "
         "the same two short legs split at the bottom, the same long thin floppy knitted arms in the same position with small loops at the hands, "
         "the same proportions and the same size. Do not change the outline in any way and do not add anything that sticks out. "
         "Change ONLY the design: {design}; the arms have {stripe} stripes; the leaf on top may change color to match. "
         "Same soft fuzzy fleece fabric texture and the same handmade plush look as the photo. "
         "Do not copy the fabric tag, brand name, embroidered letters, strap or bead from the photo. "
         "Front view, full body, standing upright, centered, plain white background, bright product-photo lighting. "
         "No text, no letters, no tags, no labels, no logos. Square image.")

rows = []
def art(w): return ('an ' if w[0] in 'aeiou' else 'a ') + w
def add(name, r, col, design, desc, k):
    i = len(rows) + 1; stripe = STRIPE[k % len(STRIPE)]
    rows.append({"id": f"m{i:03d}", "name": name, "r": r, "col": col, "desc": desc,
                 "design": f"{design}; {stripe} striped arms",
                 "prompt": STYLE.format(design=design, stripe=stripe)})

for i, (ja, en, col) in enumerate(MOTIF):                       # ★1：200モチーフ × 1体（表情は順番に）
    mj, me, md = MOOD[(i * 3) % 8]
    add(f"{mj}{ja}", 1, col, f"{en} design: fabric in the colors of {art(en)}, a tiny {en} chain-stitched on the belly, mouth: {me}", md, i + i // 8)
for i in range(70):                                              # ★2：音楽・勉強の柄
    ja, en, col = MOTIF[(i * 7 + 3) % 200]; aj, ae, ad = ACC2[i % len(ACC2)]
    add(f"{aj}{ja}", 2, col, f"{en} colors, {ae}, a tiny {en} chain-stitched on the belly, mouth: a zigzag stitched mouth", ad, i)
for i in range(30):                                              # ★3：特別なデザイン
    ja, en, col = MOTIF[(i * 13 + 5) % 200]; sj, se, sd = SP3[i % len(SP3)]
    add(f"{sj}{ja}", 3, col, f"{se}, a tiny {en} chain-stitched on the belly, mouth: a wide stitched zigzag mouth", sd, i + 3)
assert len(rows) == 300 and len({r["name"] for r in rows}) == 300, len({r["name"] for r in rows})

json.dump([{k: r[k] for k in ("id", "name", "r", "col", "desc")} for r in rows],
          open(os.path.join(D, "data", "mokeke.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
os.makedirs(os.path.join(D, "mokeke", "raw"), exist_ok=True)
with open(os.path.join(D, "mokeke", "モケケ300_プロンプト.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["番号", "保存するファイル名", "名前", "レア度", "Geminiに送る文", "デザイン"])
    for r in rows: w.writerow([r["id"], r["id"] + ".png", r["name"], "★" * r["r"], r["prompt"], r["design"]])
print("300 mokeke:", sum(r["r"] == 1 for r in rows), sum(r["r"] == 2 for r in rows), sum(r["r"] == 3 for r in rows))
