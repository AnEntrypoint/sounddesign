#!/usr/bin/env python3
"""Builds the static pages from data/*.json. Run: python3 tools/build.py ; the output is committed."""
import html, json, os, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
MAP = json.loads((DATA / '_map.json').read_text())
FILMS = json.loads((DATA / '_films.json').read_text())
BASIS = {'several': 'taught in several lessons', 'once': 'taught once', 'ours': 'the setting used in our own instruments', 'estimate': 'our estimate'}
WHERE = {s: sec for sec, slugs in MAP['pages'].items() for s in slugs}
MUST = ['slug', 'title', 'section', 'summary', 'choose', 'why', 'steps', 'settings', 'right', 'faults', 'related', 'terms']
WORDS = os.environ.get('SOUNDDESIGN_WORDS', '')
BANNED = re.compile(pathlib.Path(WORDS).read_text().strip(), re.I) if WORDS and pathlib.Path(WORDS).is_file() else re.compile(r'https?://')
e = lambda s: html.escape(str(s), quote=True)
TITLES = {}
SLUG = re.compile(r'(?<![\w-])(' + '|'.join(sorted((s for s in WHERE if '-' in s), key=len, reverse=True)) + r')(?![\w-])')
def t(s):
    """Prose: a slug named in it becomes a link with the page's title."""
    def link(m):
        name = TITLES.get(m.group(1))
        return f'<a href="../{WHERE[m.group(1)]}/{m.group(1)}.html">{e(name)}</a>' if name else m.group(1).replace('-', ' ')
    return SLUG.sub(link, e(s))

def load():
    pages, bad = {}, []
    for f in sorted(DATA.glob('[!_]*.json')):
        if f.name == 'index.json': continue
        try: p = json.loads(f.read_text())
        except Exception as x: bad.append(f'{f.name}: {x}'); continue
        say = lambda t: bad.append(f'{f.name}: {t}')
        for k in MUST:
            if not p.get(k): say(f'{k} is missing or empty')
        if p.get('slug') != f.stem: say('slug is not the file name')
        if WHERE.get(f.stem) != p.get('section'): say('not in _map.json under its section')
        for s in p.get('settings', []):
            for k in ('name', 'sweet', 'range', 'below', 'above', 'basis'):
                if not s.get(k): say(f'setting {s.get("name")}: {k} is missing')
            if s.get('basis') not in BASIS: say(f'setting {s.get("name")}: basis {s.get("basis")}')
        for r in p.get('related', []):
            if r not in WHERE: say(f'related {r} is no page')
        for m in BANNED.finditer(json.dumps(p, ensure_ascii=False)): say(f'word not wanted: {m.group(0)}')
        pages[f.stem] = p
    return pages, bad

def shell(title, body, up, desc=''):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{up}icon.svg">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<header><a class="home" href="{up}index.html">sounddesign</a><nav>{''.join(f'<a href="{up}index.html#{s}">{e(t)}</a>' for s, t, _ in MAP['sections'] if any((DATA / f'{x}.json').exists() for x in MAP['pages'][s]))}<a href="{up}videos.html">Videos</a></nav></header>
<main>
{body}
</main>
<footer>A working reference for building sounds. Values are what we expect to hold; each one is marked with what it rests on.</footer>
</body>
</html>
'''

def listed(items, tag='ul'): return f'<{tag}>' + ''.join(f'<li>{t(i)}</li>' for i in items) + f'</{tag}>'

def page(p, pages):
    b = [f'<p class="crumb"><a href="../index.html#{p["section"]}">{e(dict((x, y) for x, y, _ in MAP["sections"])[p["section"]])}</a></p>', f'<h1>{e(p["title"])}</h1>', f'<p class="lead">{e(p["summary"])}</p>']
    b.append(f'<h2 id="choose">When to choose it</h2><p>{t(p["choose"])}</p>')
    b.append('<h2 id="settings">Sweet spots and ranges</h2><div class="wide"><table><thead><tr><th>Setting</th><th>Sweet spot</th><th>Furthest usable</th><th>Too low</th><th>Too high</th><th>Moves with</th><th>Basis</th></tr></thead><tbody>')
    for s in p['settings']:
        b.append(f'<tr><th scope="row">{e(s["name"])}</th><td class="sweet">{e(s["sweet"])}</td><td>{e(s["range"])}</td><td>{t(s["below"])}</td><td>{t(s["above"])}</td><td>{t(s.get("moves") or "")}</td><td><span class="b {s["basis"]}" title="{BASIS[s["basis"]]}">{s["basis"]}</span></td></tr>')
    b.append('</tbody></table></div>')
    b.append(f'<h2 id="steps">Build it</h2>{listed(p["steps"], "ol")}<h2 id="why">Why it works</h2><p>{t(p["why"])}</p><h2 id="right">How to tell it is right</h2>{listed(p["right"])}')
    b.append('<h2 id="faults">Faults and fixes</h2><div class="wide"><table><thead><tr><th>You hear</th><th>Cause</th><th>Fix</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(f["hear"])}</td><td>{t(f["cause"])}</td><td>{t(f["fix"])}</td></tr>' for f in p['faults']) + '</tbody></table></div>')
    if p.get('variants'): b.append('<h2 id="variants">Variants</h2><dl>' + ''.join(f'<dt>{e(v["name"])}</dt><dd>{t(v["change"])}</dd>' for v in p['variants']) + '</dl>')
    if p.get('notes'): b.append(f'<h2 id="notes">Further notes</h2>{listed(p["notes"])}')
    rel = [r for r in p['related'] if r in pages]
    if rel: b.append('<h2 id="related">Related</h2><p class="rel">' + ' '.join(f'<a href="../{WHERE[r]}/{r}.html">{e(pages[r]["title"])}</a>' for r in rel) + '</p>')
    b.append(f'<p class="raw"><a href="../data/{p["slug"]}.json">This page as JSON</a></p>')
    return shell(p['title'] + ' | sounddesign', '\n'.join(b), '../', p['summary'])

def films():
    out = []
    for i, f in enumerate(FILMS, 1):
        for end in ('mp4', 'vtt', 'webp'):
            if not (ROOT / 'films' / f'{f["file"]}.{end}').is_file(): print('FAIL films/' + f'{f["file"]}.{end}', 'is missing'); sys.exit(1)
        out.append(f'<li class="film" id="lesson-{i}"><h2>{i}. {e(f["title"])}</h2><p>{e(f["says"])} {f["seconds"] // 60}:{f["seconds"] % 60:02d}</p><video controls preload="none" width="1920" height="1080" poster="films/{f["file"]}.webp" src="films/{f["file"]}.mp4" aria-label="{e(f["title"])}"><track kind="captions" srclang="en" label="English" src="films/{f["file"]}.vtt"></video></li>')
    return '<h1>Videos</h1><p class="lead">Twelve short lessons, in order. Each one changes one thing at a time, so that you hear what it does.</p><p class="key">The words are in the picture too. For small text, use the full-screen button.</p><ol class="films">' + ''.join(out) + '</ol><script src="films.js" defer></script>'

def main():
    pages, bad = load()
    TITLES.update({k: p['title'] for k, p in pages.items()})
    for b in bad: print('FAIL', b)
    if bad and '--draft' not in sys.argv: sys.exit(1)
    for sec in MAP['pages']:
        d = ROOT / sec
        for old in d.glob('*.html'): old.unlink()
        if any(x in pages for x in MAP['pages'][sec]): d.mkdir(exist_ok=True)
    for s, p in pages.items(): (ROOT / p['section'] / f'{s}.html').write_text(page(p, pages))
    body = ['<h1>sounddesign</h1><p class="lead">How to build sounds on any synth: steps, the sweet spot of each setting, how far it can go, and what breaks past the ends.</p><p>New to this? <a href="videos.html">Twelve short videos</a> let you hear the basics first.</p>',
            '<p><label for="q">Find a sound, technique or fault</label><input id="q" type="search" autocomplete="off" placeholder="squelch, 80 ms, harsh, kick tail"></p>',
            '<p class="key">Each value says what it rests on: ' + ' '.join(f'<span class="b {k}">{k}</span> {v}.' for k, v in BASIS.items()) + ' It counts for the sweet spot. The furthest usable ends are our estimate, unless the value is marked ours.</p>']
    index = []
    for sec, title, what in MAP['sections']:
        have = [s for s in MAP['pages'][sec] if s in pages]
        if not have: continue
        body.append(f'<section id="{sec}"><h2>{e(title)}</h2><p>{e(what)}</p><ul class="list">')
        for s in have:
            p = pages[s]
            words = ' '.join([p['title'], p['summary'], ' '.join(p['terms']), ' '.join(x['name'] + ' ' + x['sweet'] for x in p['settings']), ' '.join(f['hear'] for f in p['faults'])]).lower()
            body.append(f'<li data-w="{e(words)}"><a href="{sec}/{s}.html">{e(p["title"])}</a> <span>{e(p["summary"])}</span></li>')
            index.append({'slug': s, 'title': p['title'], 'section': sec, 'page': f'{sec}/{s}.html', 'data': f'data/{s}.json', 'summary': p['summary'], 'terms': p['terms']})
        body.append('</ul></section>')
    body.append('<p id="none" hidden>Nothing here holds all of these words. Try one word.</p><h2>For programs</h2><p><a href="data/index.json">data/index.json</a> lists every page with its search words, <a href="llms.txt">llms.txt</a> says how to read them, and each page has a JSON file of the same content.</p>')
    body.append('''<script>
const q=document.getElementById('q'),li=[...document.querySelectorAll('.list li')],se=[...document.querySelectorAll('section')],no=document.getElementById('none');
function f(){const w=q.value.toLowerCase().split(/\\s+/).filter(Boolean);let n=0;for(const l of li){const ok=w.every(x=>l.dataset.w.includes(x));l.hidden=!ok;n+=ok}for(const s of se)s.hidden=!s.querySelector('li:not([hidden])');no.hidden=n>0}
q.addEventListener('input',f);if(q.value)f();
</script>''')
    (ROOT / 'index.html').write_text(shell('sounddesign', '\n'.join(body), '', 'How to build sounds on any synth: steps, sweet spots, ranges and faults.'))
    (ROOT / 'videos.html').write_text(shell('Videos | sounddesign', films(), '', 'Twelve short lessons, in order. Each one changes one thing at a time, so that you hear what it does.'))
    (DATA / 'index.json').write_text(json.dumps({'basis': BASIS, 'pages': index}, ensure_ascii=False, indent=1) + '\n')
    (ROOT / 'llms.txt').write_text('# sounddesign\n\nReference for building sounds on any synth. Fetch data/index.json, pick pages by title and terms, then read data/<slug>.json.\nIn `settings`, `sweet` is the value to start from, `range` the furthest usable ends, `below` and `above` what goes wrong past them, `basis` what the sweet spot rests on (the ends of the range are our estimate unless the basis is ours) (' + ', '.join(f'{k}: {v}' for k, v in BASIS.items()) + ').\n\n' + '\n'.join(f'- [{i["title"]}]({i["page"]}): {i["summary"]}' for i in index) + '\n')
    todo = [s for s in WHERE if s not in pages]
    print(len(pages), 'pages,', len(todo), 'still to write:', ' '.join(todo))

main()
