"""data/*_cards.json と data/*_questions.json を template.html に埋め込み dist/index.html を作る。"""
import json, glob, os, datetime
D = os.path.dirname(os.path.abspath(__file__))
cards, questions = [], []
for f in sorted(glob.glob(os.path.join(D, 'data', '*_cards.json'))):
    cards += json.load(open(f, encoding='utf-8'))
for f in sorted(glob.glob(os.path.join(D, 'data', '*_questions.json'))):
    unit = os.path.basename(f).split('_')[0]
    for q in json.load(open(f, encoding='utf-8')):
        q.setdefault('unit', {'bunkei': '文型'}.get(unit, unit))
        questions.append(q)
ids = {c['id'] for c in cards}
ok, bad = [], []
for q in questions:
    good = q['answer'] in q['choices'] and q['card'] in ids and len(set(q['choices'])) == len(q['choices'])
    if 'stem' in q:
        good = good and q['stem'].count('( )') == 1 and len(q['choices']) == 4 and all(c in q.get('wrong', {}) for c in q['choices'] if c != q['answer'])
    (ok if good else bad).append(q)
if bad: print('skipped (invalid or card missing):', len(bad), [q['id'] for q in bad][:15])
seen = set(); questions = [q for q in ok if not (q['id'] in seen or seen.add(q['id']))]
questions.sort(key=lambda q: (q['unit'], q['level'], q.get('set', 0), q['id']))
vocab = json.load(open(os.path.join(D, 'data', 'vocab.json'), encoding='utf-8'))
def opt(name):
    p = os.path.join(D, 'data', name)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
words, idioms = opt('words.json'), opt('idioms.json')
stages = opt('stages.json') or {'word': [], 'idiom': []}
for it in words + idioms:
    ex = it.get('ex')
    if ex:
        assert ex['ans'] in ex['ch'] and len(ex['ch']) == 4 and '( )' in ex['en'], it['id']
print(len(words), 'words', len(idioms), 'idioms')
# モケケガチャ：data/mokeke.json の一覧。画像は app/mokeke/ に置き、dist/mokeke/ にコピーする
import shutil
mokeke = opt('mokeke.json')
# 名前と性格は data/mokeke_names.json（1体ずつ書き下ろし）で上書きする
nm = {x['id']: x for x in opt('mokeke_names.json')}
for m in mokeke:
    if m['id'] in nm: m['name'], m['desc'] = nm[m['id']]['name'], nm[m['id']]['desc']
src_img = os.path.join(D, 'mokeke'); dst_img = os.path.join(D, 'dist', 'mokeke')
if os.path.isdir(dst_img): shutil.rmtree(dst_img)
for m in mokeke:
    assert m['r'] in (1, 2, 3), m['id']
    f = os.path.join(src_img, 'img', m['id'] + '.webp')   # import_mokeke.py が作る画像
    if os.path.exists(f):
        os.makedirs(dst_img, exist_ok=True); shutil.copy(f, dst_img); m['img'] = 'mokeke/' + m['id'] + '.webp'
    else:
        m.pop('img', None)
print(len(mokeke), 'mokeke', sum(1 for m in mokeke if m.get('img')), 'with images')
# メールボックス：data/mails.json（id は配布ごとに新しくする。from〜to の間だけ受けとれる）
mails = opt('mails.json')
assert len({m['id'] for m in mails}) == len(mails), 'mail id が重複'
for m in mails:
    assert datetime.date.fromisoformat(m['from']) <= datetime.date.fromisoformat(m['to']), m['id']
data = json.dumps({'cards': cards, 'questions': questions, 'vocab': vocab, 'words': words, 'idioms': idioms, 'stages': stages, 'mokeke': mokeke, 'mails': mails}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
# バージョン：VERSION ファイルの番号（更新のたびに上げる）とビルドした日付をタイトル画面・設定に出す
import datetime
ver = open(os.path.join(D, 'VERSION'), encoding='utf-8').read().strip()
vdate = datetime.date.today().strftime('%Y/%m/%d').replace('/0', '/')
html = open(os.path.join(D, 'src', 'template.html'), encoding='utf-8').read().replace('/*DATA*/', data).replace('__APPVER__', ver).replace('__APPDATE__', vdate)
print('version', ver, vdate)
os.makedirs(os.path.join(D, 'dist'), exist_ok=True)
open(os.path.join(D, 'dist', 'index.html'), 'w', encoding='utf-8').write(html)
# ホーム画面に置くためのファイル（manifest・sw.js・アイコン）
for f in glob.glob(os.path.join(D, 'src', 'pwa', '*')):
    shutil.copy(f, os.path.join(D, 'dist'))
# アプリが新しい版に気づくための番号
json.dump({'v': ver}, open(os.path.join(D, 'dist', 'version.json'), 'w', encoding='utf-8'))
# sw.js の保存箱の名前にバージョンを入れ、更新したら古い保存分を入れかえる
swp = os.path.join(D, 'dist', 'sw.js')
sw = open(swp, encoding='utf-8').read().replace('"suzu-mokeke-v1"', '"suzu-mokeke-v' + ver + '"')
open(swp, 'w', encoding='utf-8').write(sw)
print(len(cards), 'cards', len(questions), 'questions ->', os.path.join(D, 'dist', 'index.html'))
# GitHub Pages 用：dist/ を docs/ にそのまま写す（main ブランチの /docs を公開している）
docs = os.path.join(D, 'docs')
if os.path.isdir(docs): shutil.rmtree(docs)
shutil.copytree(os.path.join(D, 'dist'), docs)
open(os.path.join(docs, '.nojekyll'), 'w').close()
print('copied ->', docs)
