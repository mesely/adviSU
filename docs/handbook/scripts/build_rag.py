"""<COURSE>/*.md -> rag/ : the same notes in a form AI agents and RAG systems read well.

  rag/index.md               map of every chapter: what it covers and where it is (start here)
  rag/md/<COURSE>/*.md       full chapters with YAML metadata and a section -> line table
  rag/chunks/<COURSE>.jsonl  search units: one idea each, with breadcrumb, line range and figures

Standard library only. Usage: python scripts/build_rag.py
"""
import glob, hashlib, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'rag')
SRC = 'out/' if os.path.isdir(os.path.join(ROOT, 'out')) else ''   # the adviSU repo keeps courses at the top level
MAX = 1500          # characters; about 500 tokens in Turkish, so small embedding models do not truncate
COURSES = {'LLM': 'Large Language Models (CS 455/555)', 'NLP': 'Natural Language Processing',
           'ML': 'Machine Learning (CS 412)', 'DB': 'Database Systems (CS 306)', 'DL': 'Deep Learning',
           'NetSci': 'Network Science (CS 414)', 'SE': 'Software Engineering (CS 308)'}
IMG = re.compile(r'!\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\]\(([^)\s]+)\)')     # captions may contain [CLS], [i,j] ...


def blocks(lines, start):
    """Split into (first_line, last_line, text); code, $$ math and tables are never cut in half."""
    out, cur, first, fence, math = [], [], None, None, False
    for no, line in enumerate(lines, start):
        s = line.strip()
        mark = re.match(r'(```+|~~~+)', s)
        if fence:
            if s.startswith(fence) and not s.strip('`~'): fence = None
        elif mark: fence = mark.group(1)
        elif s.count('$$') % 2: math = not math
        if s or fence or math:
            if first is None: first = no
            cur.append(line)
        elif cur:
            out.append([first, no - 1, '\n'.join(cur)]); cur, first = [], None
    if cur: out.append([first, start + len(lines) - 1, '\n'.join(cur)])
    # A "> source" line belongs to the block above; an intro ending in ":" belongs to the block below.
    glued = []
    for b in out:
        if glued and (b[2].lstrip().startswith('>') or glued[-1][2].rstrip().rstrip('*').endswith(':')):
            glued[-1] = [glued[-1][0], b[1], glued[-1][2] + '\n\n' + b[2]]
        else: glued.append(b)
    return glued


def split_long(b):
    """Cut an oversized block at natural seams; tables repeat their header."""
    a, z, text = b
    if len(text) <= MAX: return [b]
    if '\n\n' in text and '```' not in text:
        parts, no = [], a
        for p in text.split('\n\n'):
            parts += split_long([no, z, p])
        return parts
    lines, head = text.split('\n'), []
    if len(lines) > 2 and lines[0].startswith('|') and re.match(r'^\|[\s:|-]+\|?\s*$', lines[1]): head = lines[:2]
    if '```' in text:
        seams = [i for i, l in enumerate(lines) if not l.strip()]     # blank lines inside code
        lang = next((l.strip() for l in lines if l.strip().startswith('```')), '```')
    else:
        seams = [i for i, l in enumerate(lines) if head or re.match(r'(- |\* |\d+[.)] |> )', l)]
    if len(seams) < 2 and not head:
        if '```' in text or '$$' in text: return [b]                   # one indivisible unit
        cut, cur = [], ''
        for sent in re.split(r'(?<=[.!?;])\s+', text):
            if cur and len(cur) + len(sent) > MAX: cut.append(cur); cur = ''
            cur = (cur + ' ' + sent).strip()
        return [[a, z, c] for c in cut + [cur]]
    out, cur = [], []
    for i, l in enumerate(lines):
        if cur and i in seams and sum(len(x) + 1 for x in cur) + len(l) > MAX * 0.8:
            out.append(cur); cur = list(head) if head else []
        cur.append(l)
    out.append(cur)
    texts = ['\n'.join(c) for c in out]
    if '```' in text:                                                 # re-open the fence in every piece
        opened = False
        for i, t in enumerate(texts):
            if opened: t = lang + '\n' + t
            opened = t.count('```') % 2 == 1
            texts[i] = t + '\n```' if opened else t
    return [[a, z, t] for t in texts]


def kind_of(path, text):
    p = ' > '.join(path).lower()
    if 'kaynaklar' in p: return 'references'
    if 'araya pratik' in p: return 'drill'
    if re.search(r'pratik$|quiz|alıştırma', p): return 'exercise'
    if 'sık yapılan hatalar' in p: return 'pitfalls'
    if 'endüstri' in p: return 'industry'
    return 'overview' if len(path) == 1 else 'concept'


def sections(lines):
    """(heading path, heading line, body start, body lines) for every ##/###/#### section."""
    path, out, fence, body, start, hl = [], [], None, [], 1, 1
    for no, line in enumerate(lines, 1):
        s = line.strip()
        m = re.match(r'(```+|~~~+)', s)
        if fence:
            if s.startswith(fence) and not s.strip('`~'): fence = None
        elif m: fence = m.group(1)
        h = None if fence else re.match(r'(#{2,6}) (.+)', line)
        if h:
            if path: out.append((list(path), hl, start, body))
            lvl = len(h.group(1)) - 1
            path = path[:lvl - 1] + [h.group(2).strip()]
            body, start, hl = [], no + 1, no
        else: body.append(line)
    if path: out.append((list(path), hl, start, body))
    return out


def chunk_chapter(course, stem, lines):
    num, chunks, cur = stem.split('_')[0], [], None
    def flush():
        nonlocal cur
        if cur and cur['text'].strip(): chunks.append(cur)
        cur = None
    for path, hl, start, body in sections(lines):
        kind = kind_of(path, body)
        pieces = [p for b in blocks(body, start) for p in split_long(b)]
        first = True
        for a, z, text in pieces:
            sub = f'#### {path[-1]}\n' if first and len(path) > 2 else ''
            same = cur and cur['kind'] == kind and cur['top'] == path[:2] and len(cur['text']) + len(sub) + len(text) + 2 <= MAX
            # Continue the open chunk inside a section, or absorb a short sub-section of the same topic.
            if same and (not first or len(cur['text']) < MAX * 0.5):
                cur['text'] += '\n\n' + sub + text; cur['lines'][1] = max(cur['lines'][1], z)
                if path != cur['path'] and len(cur['path']) > 2:       # breadcrumb widens: keep the first sub-heading in the text
                    cur['text'], cur['path'] = f"#### {cur['path'][-1]}\n" + cur['text'], path[:2]
            else:
                flush()
                cur = {'kind': kind, 'top': path[:2], 'path': list(path), 'text': text, 'lines': [hl if first else a, z]}
            first = False
    flush()
    out = []
    for i, c in enumerate(chunks, 1):
        figs = [{'path': f'{SRC}{course}/{p}', 'caption': alt} for alt, p in IMG.findall(c['text'])]
        text = IMG.sub(lambda m: f'[Görsel: {m.group(1)}]' if m.group(1).strip() else '', c['text']).strip()
        out.append({'id': f'{course}-{num}-{i:03d}', 'course': course, 'chapter': c['path'][0],
                    'context': ' > '.join([COURSES[course]] + c['path']), 'kind': c['kind'],
                    # Fill-in-the-blank drills and bibliographies add noise to search; keep them, but off by default.
                    'search': c['kind'] not in ('drill', 'references'), 'text': text,
                    'file': f'rag/md/{course}/{stem}.md', 'lines': c['lines'], 'figures': figs,
                    'links': sorted(set(re.findall(r'\]\((https?://[^)\s]+)\)', c['text']))),
                    'sha': hashlib.sha1(text.encode()).hexdigest()[:12]})
    for i, c in enumerate(out):
        c['prev'], c['next'] = (out[i - 1]['id'] if i else None), (out[i + 1]['id'] if i + 1 < len(out) else None)
    return out


def q(s): return json.dumps(s, ensure_ascii=False)


def main():
    os.makedirs(OUT, exist_ok=True)
    index = ['# Ders notları: agent haritası', '',
             'Türkçe anlatım, İngilizce terimler. Önce buradan bölümü seç, sonra dosyayı aç ya da '
             '`python rag/search.py "soru"` ile ara. Kullanım: `rag/README.md`.', '']
    total = 0
    for course, title in COURSES.items():
        for d in ('md', 'chunks'): os.makedirs(os.path.join(OUT, d, course if d == 'md' else ''), exist_ok=True)
        rows, keep = [], set()
        index += [f'## {course}: {title}', '']
        for f in sorted(glob.glob(os.path.join(ROOT, SRC, course, '[0-9][0-9]_*.md'))):
            stem = os.path.basename(f)[:-3]; keep.add(stem + '.md')
            src = open(f, encoding='utf-8').read().replace('\r\n', '\n').strip('\n').split('\n')
            secs = sections(src)
            chap = secs[0][0][0]
            topics = [re.sub(r'^[-*]\s+', '', l) for l in secs[0][3] if re.match(r'[-*]\s', l)][:8] if any('Bu bölümde' in l for l in secs[0][3]) else []
            subs = [(p[-1], hl) for p, hl, _, _ in secs if len(p) == 2]
            head = ['---', f'course: {course}', f'course_title: {q(title)}', f'title: {q(chap)}', 'language: tr',
                    f'source: {SRC}{course}/{stem}.md', 'covers:'] + [f'  - {q(t)}' for t in topics] + ['sections:']
            offset = len(head) + len(subs) + 2                         # metadata lines above the text
            head += [f'  - {{line: {hl + offset}, title: {q(t)}}}' for t, hl in subs] + ['---', '']
            body = [IMG.sub(lambda m: f'![{m.group(1)}](../../../{SRC}{course}/{m.group(2)})', l) for l in src]
            with open(os.path.join(OUT, 'md', course, stem + '.md'), 'w', encoding='utf-8', newline='\n') as h:
                h.write('\n'.join(head + body) + '\n')
            cs = chunk_chapter(course, stem, src)
            for c in cs: c['lines'] = [x + offset for x in c['lines']]
            rows += cs
            brief = ''
            for t in topics:                                           # keep the map short enough to read in one go
                if brief and len(brief) + len(t) > 230: break
                brief += ('; ' if brief else '') + t.rstrip('.')
            index.append(f'- [{chap}](md/{course}/{stem}.md)' + (f': {brief}' if brief else ''))
        index.append('')
        with open(os.path.join(OUT, 'chunks', course + '.jsonl'), 'w', encoding='utf-8', newline='\n') as h:
            h.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
        total += len(rows)
        size = sorted(len(r['text']) for r in rows)
        print(f'{course:7}{len(keep):3} chapters {len(rows):5} chunks  median {size[len(size) // 2]} chars, max {size[-1]}, over limit {sum(s > MAX * 1.2 for s in size)}')
    with open(os.path.join(OUT, 'index.md'), 'w', encoding='utf-8', newline='\n') as h: h.write('\n'.join(index))
    print('total', total)


if __name__ == '__main__':
    main()
