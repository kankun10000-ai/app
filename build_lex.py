"""単語・熟語を 英検レベル × 品詞（熟語は種類）でステージに再編成し、data/words.json・idioms.json・stages.json を作る。
入力: map/lv_out_*.csv（収録語＋レベル）, map/add_words_*.csv（追加語）, map/lv_out_idioms.csv, map/add_idioms.csv
      data/ex_words.json（"word|pos" → 自作の意味・注・例文）, data/ex_idioms.json（熟語 → 同）
並び: レベル → 品詞 → band(A,B,C) → アルファベット順（参考書の掲載順は使わない）"""
import csv, json, os, glob, re
D = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(D, '..', 'map')
LV = ['3', 'p2', '2', 'p1']; LVJ = {'3': '3級', 'p2': '準2級', '2': '2級', 'p1': '準1級'}
norm = lambda l: 'p1' if l in ('1', 'p1') else l
def rd(pattern):
    rows = []
    for f in sorted(glob.glob(os.path.join(M, pattern))):
        rows += list(csv.DictReader(open(f, encoding='utf-8-sig')))
    return rows
slug = lambda s: re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')

# ---- words
WG = [('v', '動詞'), ('n', '名詞'), ('a', '形容詞・副詞')]
grp = lambda pos: 'v' if pos == 'v' else 'n' if pos == 'n' else 'a'
def exload(pat):
    out = {}
    for f in sorted(glob.glob(os.path.join(D, 'data', pat))):
        out.update(json.load(open(f, encoding='utf-8')))
    return out
ex = exload('ex_words*.json')
seen, words = set(), []
for src, rows in [('G', rd('lv_out_[ab].csv')), ('E', rd('add_words_*.csv'))]:
    for r in rows:
        w, pos = r['word'].strip(), r['pos'].strip()
        k = (w.lower(), pos)
        if k in seen: continue
        seen.add(k)
        it = {'id': f'w_{slug(w)}_{pos}', 'w': w, 'pos': pos, 'ja': r['ja'].strip(), 'lv': norm(r['level'].strip()), 'band': r['band'].strip() or 'B', 'src': src}
        it.update(ex.get(f'{w}|{pos}', {}))
        words.append(it)
assert all(x['lv'] in LV for x in words), {x['lv'] for x in words}
words.sort(key=lambda x: (LV.index(x['lv']), [g for g, _ in WG].index(grp(x['pos'])), x['band'], x['w'].lower()))
stages = {'word': [], 'idiom': []}
for x in words:
    key = (x['lv'], grp(x['pos']))
    if not stages['word'] or stages['word'][-1]['key'] != list(key):
        stages['word'].append({'key': list(key), 'lv': LVJ[x['lv']], 'g': dict(WG)[grp(x['pos'])], 'n': 0})
    x['si'] = len(stages['word']) - 1; stages['word'][-1]['n'] += 1
assert len({x['id'] for x in words}) == len(words)

# ---- idioms
IG = [('p', '句動詞'), ('o', '慣用表現')]
igrp = lambda cat: 'p' if cat == '句動詞' else 'o'
exi = exload('ex_idioms*.json')
seen, ids = set(), []
for src, rows in [('G', rd('lv_out_idioms.csv')), ('E', rd('add_idioms.csv'))]:
    for r in rows:
        w = r['idiom'].strip(); k = w.lower()
        if k in seen: continue
        seen.add(k)
        it = {'id': f'i_{slug(w)}', 'w': w, 'ja': r['ja'].strip(), 'cat': r['cat'].strip(), 'lv': norm(r['level'].strip()), 'band': r['band'].strip() or 'B', 'src': src}
        it.update(exi.get(w, {}))
        ids.append(it)
ids.sort(key=lambda x: (LV.index(x['lv']), [g for g, _ in IG].index(igrp(x['cat'])), x['band'], x['w'].lower()))
for x in ids:
    key = (x['lv'], igrp(x['cat']))
    if not stages['idiom'] or stages['idiom'][-1]['key'] != list(key):
        stages['idiom'].append({'key': list(key), 'lv': LVJ[x['lv']], 'g': dict(IG)[igrp(x['cat'])], 'n': 0})
    x['si'] = len(stages['idiom']) - 1; stages['idiom'][-1]['n'] += 1
dup = len(ids) - len({x['id'] for x in ids})
if dup:  # slug collision → suffix
    c = {}
    for x in ids:
        c[x['id']] = c.get(x['id'], 0) + 1
        if c[x['id']] > 1: x['id'] += f'_{c[x["id"]]}'
for x in words + ids: x.pop('band'); x.pop('src')
for name, obj in [('words.json', words), ('idioms.json', ids), ('stages.json', stages)]:
    json.dump(obj, open(os.path.join(D, 'data', name), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(words), 'words', sum('ex' in x for x in words), 'ex |', len(ids), 'idioms', sum('ex' in x for x in ids), 'ex')
for k in stages:
    print(k, ' / '.join(f"{s['lv']}{s['g']}:{s['n']}" for s in stages[k]))
