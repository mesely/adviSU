"""Search the course notes. No installation needed (standard library only).

  python rag/search.py "LoRA neden bellek kazandırır" -k 5
  python rag/search.py "normal form BCNF" --course DB --json
Add --all to include fill-in drills and reference lists.
"""
import argparse, collections, glob, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FOLD = str.maketrans('çğıöşüâîûİ', 'cgiosuaiui')
STOP = set('ve ile bir bu su da de mi mu icin ne nedir nasil neden hangi gibi olan olarak the of and is in to a what how why'.split())


def tokens(text):
    """Lower-case, fold Turkish letters, cut to 6 letters: a simple stemmer that suits Turkish suffixes."""
    words = re.findall(r'[a-z0-9]+', text.replace('I', 'ı').replace('İ', 'i').lower().translate(FOLD))
    return [w[:6] for w in words if w not in STOP and (len(w) > 1 or w.isdigit())]


def load(course=None, everything=False):
    rows = []
    for f in sorted(glob.glob(os.path.join(HERE, 'chunks', f'{course or "*"}.jsonl'))):
        rows += [json.loads(l) for l in open(f, encoding='utf-8')]
    return [r for r in rows if everything or r['search']]


def search(query, rows, k=5):
    """BM25; headings count three times because they name the topic."""
    docs = [collections.Counter(tokens(r['text']) + 3 * tokens(' '.join(r['context'].split(' > ')[1:]))) for r in rows]
    size = [sum(d.values()) for d in docs]
    avg = sum(size) / max(1, len(size))
    df = collections.Counter(t for d in docs for t in d)
    score = [0.0] * len(rows)
    for t in set(tokens(query)):
        if t not in df: continue
        idf = math.log(1 + (len(rows) - df[t] + 0.5) / (df[t] + 0.5))
        for i, d in enumerate(docs):
            if t in d: score[i] += idf * d[t] * 2.2 / (d[t] + 1.2 * (0.25 + 0.75 * size[i] / avg))
    best = sorted(range(len(rows)), key=lambda i: -score[i])[:k]
    return [(round(score[i], 2), rows[i]) for i in best if score[i] > 0]


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('query'); p.add_argument('-k', type=int, default=5)
    p.add_argument('--course', choices=['LLM', 'NLP', 'ML', 'DB', 'DL', 'NetSci', 'SE'])
    p.add_argument('--json', action='store_true'); p.add_argument('--all', action='store_true')
    a = p.parse_args()
    for s, r in search(a.query, load(a.course, a.all), a.k):
        if a.json: print(json.dumps({'score': s, **r}, ensure_ascii=False))
        else: print(f"[{r['id']}] {s}  {r['context']}\n  {r['file']}:{r['lines'][0]}-{r['lines'][1]}\n  {r['text'][:280]!r}\n")
