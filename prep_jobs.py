"""例文がまだない単語・熟語を作問バッチに分ける（map/exjobs/）。参考書由来の語には照合用の参考書ページ番号を付ける。"""
import csv, json, os
D = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(D, '..', 'map'); J = os.path.join(M, 'exjobs')
os.makedirs(J, exist_ok=True)
LVJ = {'3': '3級', 'p2': '準2級', '2': '2級', 'p1': '準1級'}
book = {}
for f in ['vocab_heads_001_110.csv', 'vocab_heads_111_220.csv']:
    for r in csv.DictReader(open(os.path.join(M, f), encoding='utf-8-sig')):
        book.setdefault((r['word'].strip().lower(), r['pos']), r['test'])
ibook = {}
for r in csv.DictReader(open(os.path.join(M, 'idiom_targets.csv'), encoding='utf-8-sig')):
    ibook.setdefault(r['idiom'].strip().lower(), r['test'])
words = [x for x in json.load(open(os.path.join(D, 'data', 'words.json'), encoding='utf-8')) if 'ex' not in x]
idioms = [x for x in json.load(open(os.path.join(D, 'data', 'idioms.json'), encoding='utf-8')) if 'ex' not in x]
def split(items, n):
    k = -(-len(items) // n); return [items[i*k:(i+1)*k] for i in range(n)]
for i, part in enumerate(split(words, 10), 1):
    with open(os.path.join(J, f'words_{i:02d}.csv'), 'w', encoding='utf-8', newline='') as f:
        c = csv.writer(f); c.writerow(['w', 'pos', 'ja', 'level', 'book_page'])
        for x in part: c.writerow([x['w'], x['pos'], x['ja'], LVJ[x['lv']], book.get((x['w'].lower(), x['pos']), '')])
for i, part in enumerate(split(idioms, 7), 1):
    with open(os.path.join(J, f'idioms_{i:02d}.csv'), 'w', encoding='utf-8', newline='') as f:
        c = csv.writer(f); c.writerow(['w', 'ja', 'cat', 'level', 'book_page'])
        for x in part: c.writerow([x['w'], x['ja'], x['cat'], LVJ[x['lv']], ibook.get(x['w'].lower(), '')])
print(len(words), 'words ->10 batches;', len(idioms), 'idioms ->7 batches')
