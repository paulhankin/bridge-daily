#!/usr/bin/env python3
"""Builds the site: every matches/DATE/ (match.json and report.md, the format in FORMAT.md) and site/ -> docs/, which GitHub Pages serves."""
import datetime
import html
import json
import os
import re
import shutil
import sys

import cards as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'docs')
URL = 'https://paulhankin.github.io/bridge-daily/'
NAME = 'Bridge Daily'
SYMBOL = dict(zip('SHDC', '♠♥♦♣'))
WORDS = ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen']
VUL = {'None': 'Neither side vulnerable', 'NS': 'North–South vulnerable', 'EW': 'East–West vulnerable', 'All': 'Both sides vulnerable', 'Both': 'Both sides vulnerable'}


def suits(t):
    """the suit symbols, set in our own font and, for the red ones, in red; never parted from what they belong to"""
    t = re.sub(r'(\d|10|[AKQJx])([♠♥♦♣])', r'\1⁠\2', t)
    return re.sub('[♠♥♦♣]', lambda m: '<span class="suit%s">%s︎</span>' % (' red' if m[0] in '♥♦' else '', m[0]), t)


def text(t):
    """a line of prose: quotes, emphasis, suits"""
    t = html.escape(t, quote=False)
    t = re.sub(r'(^|[\s(\[—–*])"', r'\1“', t).replace('"', '”')
    t = re.sub(r"(^|[\s(\[—–“*])'", r'\1‘', t).replace("'", '’')
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\*(.+?)\*', r'<em>\1</em>', t)
    return suits(t)


def ranks(cs):
    return ' '.join('<span class="ten">10</span>' if c == 'T' else c for c in cs) or '—'


def bid(c):
    if c in ('P', 'X', 'XX'):
        return {'P': 'Pass', 'X': 'Dble', 'XX': 'Rdbl'}[c]
    return suits(c[0] + (SYMBOL.get(c[1]) or 'NT'))


def contract_text(t):
    con = C.contract(t)
    if not con:
        return 'Passed out'
    lv, st, dbl, seat = con
    return suits('%d%s%s' % (lv, SYMBOL.get(st, 'NT'), ('', ' doubled', ' redoubled')[dbl]))


def result(t):
    lv = C.contract(t)[0]
    over = t['tricks'] - 6 - lv
    return 'made' if over == 0 else 'made with %s overtrick%s' % (WORDS[over], 's' * (over > 1)) if over > 0 else '%s down' % WORDS[-over]


def side_score(ns):
    if ns == 0:
        return 'no score'
    return ('N–S +%d' if ns > 0 else 'E–W +%d') % abs(ns)


def hand(h, seat):
    rows = ''.join('<li><span class="suit%s" aria-label="%s">%s︎</span> <span class="ranks">%s</span></li>' % (
        ' red' if s in 'HD' else '', {'S': 'spades', 'H': 'hearts', 'D': 'diamonds', 'C': 'clubs'}[s], SYMBOL[s], ranks(cs)) for s, cs in h.items())
    return '<ul class="hand %s" aria-label="%s">%s</ul>' % (C.NAMES[seat].lower(), C.NAMES[seat], rows)


def compass(vul, dealer):
    return '<div class="compass" aria-hidden="true">%s</div>' % ''.join(
        '<span class="%s%s%s">%s</span>' % (s.lower(), ' vul' if C.vulnerable(vul, s) else '', ' dealer' if s == dealer else '', s) for s in 'NWES')


def diagram(b):
    hs = [C.split(h) for h in b['hands']]
    return ('<div class="diagram"><p class="deal"><b>Board %d</b><br>Dealer %s<br>%s</p>%s%s</div>' % (
        b['board'], C.NAMES[b['dealer']], VUL[b['vul']], ''.join(hand(h, s) for s, h in zip(C.SEATS, hs)), compass(b['vul'], b['dealer'])))


def auction(b, k, who, room):
    t, order = b[k], 'WNES'
    calls = list(t['auction'])
    con = C.contract(t)
    end = con and calls[-3:] == ['P', 'P', 'P']
    if end:
        calls = calls[:-3]
    cells = [''] * order.index(b['dealer']) + [bid(c) for c in calls]
    if end:
        cells.append(None)
    rows = []
    for i in range(0, len(cells), 4):
        r = cells[i:i + 4]
        if r[-1] is None:
            tds = ''.join('<td>%s</td>' % c for c in r[:-1]) + ('<td colspan="%d">All Pass</td>' % (5 - len(r)))
        else:
            tds = ''.join('<td>%s</td>' % c for c in r) + '<td></td>' * (4 - len(r))
        rows.append('<tr>%s</tr>' % tds)
    head = ''.join('<th scope="col">%s<small>%s</small></th>' % (C.NAMES[s], player(who[s])) for s in order)
    ns = b['ns1' if k == 't1' else 'ns2']
    res = ('%s by %s, %s' % (contract_text(t), who[con[3]], result(t))) if con else 'Passed out'
    return '<div class="auction"><table><caption>%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table><p class="result">%s<br>%s</p></div>' % (
        room, head, ''.join(rows), res, side_score(ns))


def playthrough(b, k, who, room):
    t, con = b[k], C.contract(b[k])
    if not con:
        return ''
    rows = ''.join('<tr><th scope="row">%d</th>%s</tr>' % (n, ''.join('<td%s>%s</td>' % (
        ' class="won"' if s == win else ' class="led"' if i == 0 else '', ('%s ' % s if i == 0 else '') + suits(SYMBOL[c[0]] + ('10' if c[1] == 'T' else c[1])))
        for i, (s, c) in enumerate(cs))) for n, (_, cs, win) in enumerate(C.tricks(t), 1))
    return '<table class="play"><caption>%s: %s by %s</caption><tbody>%s</tbody></table>' % (room, contract_text(t), who[con[3]], rows)


def swing(b, us, them):
    if not b['imps']:
        return 'No swing'
    return '%d IMP%s to %s' % (abs(b['imps']), 's' * (abs(b['imps']) > 1), us if b['imps'] > 0 else them)


def board(b, m):
    who, (us, them) = C.lineup(m['opponent']), teams(m)
    return '<figure class="board" id="board-%d">%s%s%s<figcaption%s>%s</figcaption><details><summary>The play, card by card</summary><p class="key">The leader’s seat is given first; the card that won is underlined.</p><div class="plays">%s%s</div></details></figure>' % (
        b['board'], diagram(b), auction(b, 't1', who['t1'], 'Open Room'), auction(b, 't2', who['t2'], 'Closed Room'), ' class="raven"' if b['imps'] > 0 else '', swing(b, us, them),
        playthrough(b, 't1', who['t1'], 'Open Room'), playthrough(b, 't2', who['t2'], 'Closed Room'))


def position(b, room, after):
    k = 't1' if room == 'open' else 't2'
    left = {s: C.split(h) for s, h in zip(C.SEATS, b['hands'])}
    tr = C.tricks(b[k])
    for _, cs, _ in tr[:after]:
        for s, c in cs:
            assert c[1] in left[s][c[0]]
            left[s][c[0]] = left[s][c[0]].replace(c[1], '')
    lead = tr[after][0]
    n = 13 - after
    return '<figure class="position"><div class="diagram">%s%s</div><figcaption>%s cards left in the %s Room. %s to lead.</figcaption></figure>' % (
        ''.join(hand(left[s], s) for s in C.SEATS), compass('None', None), WORDS[n].capitalize(), room.capitalize(), C.NAMES[lead])


def teams(m):
    return 'Team Raven', 'Team ' + C.TEAMS[m['opponent']]


def player(name):
    """a name in a table: Team Raven's in the site's green, so that the reader can see which side is which"""
    return '<span class="raven">%s</span>' % name if name in C.RAVEN.values() else name


def totals(m):
    return sum(max(b['imps'], 0) for b in m['boards']), sum(max(-b['imps'], 0) for b in m['boards'])


def scorecard(m):
    us, them = teams(m)
    rows, run = [], [0, 0]

    def table(b, k):
        t, con = b[k], C.contract(b[k])
        ns = b['ns1' if k == 't1' else 'ns2']
        if not con:
            return '<td>Passed out</td><td></td><td class="n">0</td>'
        over = t['tricks'] - 6 - con[0]
        return '<td>%s</td><td>%s %s</td><td class="n">%s</td>' % (contract_text(t).replace(' doubled', 'x').replace(' redoubled', 'xx'), con[3],
                                                                  '=' if over == 0 else ('+%d' % over if over > 0 else '−%d' % -over), ('+%d' % ns if ns > 0 else '−%d' % -ns))
    for b in m['boards']:
        run[b['imps'] < 0] += abs(b['imps'])
        rows.append('<tr><th scope="row"><a href="#board-%d">%d</a></th>%s%s<td class="n i">%s</td><td class="n i">%s</td><td class="n run">%d–%d</td></tr>' % (
            b['board'], b['board'], table(b, 't1'), table(b, 't2'), b['imps'] if b['imps'] > 0 else '', -b['imps'] if b['imps'] < 0 else '', *run))
    return ('<div class="wide"><table class="scorecard"><caption>The scorecard</caption><thead><tr><th scope="col" rowspan="2">Board</th><th colspan="3" scope="colgroup">Open Room</th>'
            '<th colspan="3" scope="colgroup">Closed Room</th><th colspan="2" scope="colgroup">IMPs</th><th rowspan="2" scope="col" class="n">Score</th></tr><tr><th scope="col">Contract</th><th scope="col">Result</th>'
            '<th scope="col" class="n">N–S</th><th scope="col">Contract</th><th scope="col">Result</th><th scope="col" class="n">N–S</th><th scope="col" class="n">%s</th><th scope="col" class="n">%s</th></tr></thead>'
            '<tbody>%s</tbody></table></div>' % (us[5:], them[5:], ''.join(rows)))


def lineups(m):
    who, (us, them), (a, b) = C.lineup(m['opponent']), teams(m), totals(m)
    pair = lambda k, a, b: '%s and %s' % (player(who[k][a]), player(who[k][b]))
    room = lambda k, n: '<div><h3>%s</h3><p>North–South: %s<br>East–West: %s</p></div>' % (n, pair(k, 'N', 'S'), pair(k, 'E', 'W'))
    return ('<section class="match" aria-label="The match"><p class="final"><span class="team">%s</span> <span class="raven">%d</span> <span class="dash">–</span> <span>%d</span> <span class="team">%s</span></p>'
            '<p class="units">IMPs over %s boards</p><div class="rooms">%s%s</div></section>' % (us, a, b, them, WORDS[len(m['boards'])], room('t1', 'Open Room'), room('t2', 'Closed Room')))


class Mistake(Exception):
    pass


def parse(src):
    """A report's text -> ({title, deck}, [(line number, kind, value)]): kind is 'mark' (value a list of words), 'h2', 'aside' or 'p'"""
    src = re.sub('!([SHDC])(?![A-Za-z])', lambda m: SYMBOL[m[1]], src)
    lines = src.split('\n')
    if '---' not in lines:
        raise Mistake('line 1: no line "---" after the title and deck')
    cut, meta, blocks, para = lines.index('---'), {}, [], []
    for n, l in enumerate(lines[:cut], 1):
        k, colon, v = l.partition(':')
        if l.strip():
            if not colon or k.strip() not in ('title', 'deck'):
                raise Mistake('line %d: expected "title: ..." or "deck: ...", not %r' % (n, l))
            meta[k.strip()] = v.strip()
    for k in 'title', 'deck':
        if not meta.get(k):
            raise Mistake('line 1: no %s' % k)
    for n, l in enumerate(lines[cut + 1:] + [''], cut + 2):
        if l.strip():
            para.append((n, l.strip()))
            continue
        if para:
            at, t = para[0][0], ' '.join(x for _, x in para)
            if re.fullmatch(r'\{[^{}]*\}', t):
                blocks.append((at, 'mark', t[1:-1].split()))
            elif '{' in t or '}' in t:
                raise Mistake('line %d: a mark must be a paragraph of its own' % next(i for i, x in para if '{' in x or '}' in x))
            elif t.startswith('#'):
                if not t.startswith('## ') or len(para) > 1:
                    raise Mistake('line %d: a heading is one line starting "## "' % at)
                blocks.append((at, 'h2', t[3:]))
            elif t.startswith('>'):
                blocks.append((at, 'aside', ' '.join(x.lstrip('> ') for _, x in para)))
            else:
                blocks.append((at, 'p', t))
        para = []
    return meta, blocks


def one_hand(b, seat):
    return '<p class="onehand">%s</p>' % ' '.join('<span>%s%s</span>' % (suits(SYMBOL[s]), '<span class="ranks">%s</span>' % ranks(cs)) for s, cs in C.split(b['hands'][C.SEATS.index(seat)]).items())


def mark(words, by, m):
    """the HTML of a mark"""
    kind, args = (words or [''])[0], words[1:]
    shapes = {'board': ['board'], 'hand': ['board', 'seat'], 'auction': ['board', 'room'], 'position': ['board', 'room', 'tricks'], 'scorecard': []}
    if kind not in shapes:
        raise Mistake('no such mark as {%s}' % ' '.join(words))
    if len(args) != len(shapes[kind]):
        raise Mistake('it is {%s}' % ' '.join([kind] + [x.upper() for x in shapes[kind]]))
    a = {}
    for what, x in zip(shapes[kind], args):
        ok = {'board': x.isdigit() and int(x) in by, 'seat': x in ('north', 'east', 'south', 'west'), 'room': x in ('open', 'closed'), 'tricks': x.isdigit() and 0 < int(x) < 13}[what]
        if not ok:
            raise Mistake('%r is no %s' % (x, what))
        a[what] = x
    if kind == 'scorecard':
        return scorecard(m)
    b, k = by[int(a['board'])], 't2' if a.get('room') == 'closed' else 't1'
    if kind == 'board':
        return board(b, m)
    if kind == 'hand':
        return one_hand(b, a['seat'][0].upper())
    if kind == 'auction':
        return '<figure class="alone">%s</figure>' % auction(b, k, C.lineup(m['opponent'])[k], '%s Room' % a['room'].capitalize())
    if not C.tricks(b[k]):
        raise Mistake('board %s was passed out there' % a['board'])
    return position(b, a['room'], int(a['tricks']))


def report(d):
    m = json.load(open(os.path.join(d, 'match.json')))
    by, count, out, path = {b['board']: b for b in m['boards']}, {}, [], os.path.relpath(os.path.join(d, 'report.md'), ROOT)
    try:
        m['meta'], blocks = parse(open(os.path.join(d, 'report.md'), encoding='utf-8').read())
        for n, kind, v in blocks:
            if kind == 'mark':
                try:
                    out.append(mark(v, by, m))
                except Mistake as e:
                    raise Mistake('line %d: %s' % (n, e))
                count[' '.join(v)] = count.get(' '.join(v), 0) + 1
            else:
                out.append({'h2': '<h2>%s</h2>', 'aside': '<blockquote><p>%s</p></blockquote>', 'p': '<p>%s</p>'}[kind] % text(v))
        for k in ['board %d' % i for i in by] + ['scorecard']:
            if count.get(k) != 1:
                raise Mistake('{%s} appears %d times, not once' % (k, count.get(k, 0)))
    except Mistake as e:
        sys.exit('%s: %s' % (path, e))
    m['body'] = '\n'.join(out)
    return m


def nice(date):
    d = datetime.date.fromisoformat(date)
    return '%s %d %s %d' % (d.strftime('%A'), d.day, d.strftime('%B'), d.year)


def page(title, desc, body, up, cls=''):
    return ('<!doctype html>\n<html lang="en-GB">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>%s</title>\n'
            '<meta name="description" content="%s">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:type" content="article">\n'
            '<link rel="icon" href="%sicon.svg" type="image/svg+xml">\n<link rel="alternate" type="application/atom+xml" title="%s" href="%sfeed.xml">\n<link rel="preload" href="%sfonts/garamond-400.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="%sstyle.css">\n</head>\n'
            '<body class="%s">\n<header class="masthead"><p class="name"><a href="%s">%s</a></p><nav><a href="%s">Latest</a><a href="%s#archive">All matches</a><a href="%sabout/">About</a></nav></header>\n%s\n'
            '<footer><p>The cards were really dealt and really played, by computer programs. The people are invented. <a href="%sabout/">How it is made</a>.</p></footer>\n</body>\n</html>\n') % (
        html.escape(title), html.escape(desc), html.escape(title), html.escape(desc), up, NAME, up, up, up, cls, up or './', NAME, up or './', up or './', up, body, up)


def write(path, s):
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, 'site'), OUT, ignore=shutil.ignore_patterns('*.html'))
    open(os.path.join(OUT, '.nojekyll'), 'w').close()
    days = sorted((d for d in os.listdir(os.path.join(ROOT, 'matches')) if os.path.exists(os.path.join(ROOT, 'matches', d, 'report.md'))), reverse=True)
    ms = [report(os.path.join(ROOT, 'matches', d)) for d in days]
    for i, m in enumerate(ms):
        near = ''.join('<a rel="%s" href="../%s/"><small>%s</small>%s</a>' % (rel, ms[j]['date'], lab, text(ms[j]['meta']['title']))
                       for j, rel, lab in ((i + 1, 'prev', 'The match before'), (i - 1, 'next', 'The next match')) if 0 <= j < len(ms))
        write(m['date'] + '/index.html', page('%s · %s' % (m['meta']['title'], NAME), m['meta']['deck'],
              '<main><article><header class="title"><p class="date"><time datetime="%s">%s</time></p><h1>%s</h1><p class="deck">%s</p></header>\n%s\n%s</article>%s</main>' % (
                  m['date'], nice(m['date']), text(m['meta']['title']), text(m['meta']['deck']), lineups(m), m['body'], '<nav class="near">%s</nav>' % near if near else ''), '../', 'report'))
    if not ms:
        sys.exit('no reports')
    m = ms[0]
    us, them = teams(m)
    items = ''.join('<li><a href="%s/"><time datetime="%s">%s</time><span class="t">%s</span><span class="r">%s %d, %s %d</span></a></li>' % (
        x['date'], x['date'], nice(x['date']), text(x['meta']['title']), teams(x)[0], totals(x)[0], teams(x)[1], totals(x)[1]) for x in ms)
    first = m['body'].split('<h2>')[0]
    write('index.html', page(NAME, 'A team-of-four bridge match, played and written up every day.',
          '<main><article class="lead"><p class="date"><time datetime="%s">%s</time></p><h1><a href="%s/">%s</a></h1><p class="deck">%s</p>%s%s<p class="more"><a href="%s/">Read the match report</a></p></article>'
          '<section id="archive"><h2>All matches</h2><ol class="archive">%s</ol></section></main>' % (
              m['date'], nice(m['date']), m['date'], text(m['meta']['title']), text(m['meta']['deck']), lineups(m), first, m['date'], items), '', 'home'))
    about = open(os.path.join(ROOT, 'site', 'about.html'), encoding='utf-8').read()
    write('about/index.html', page('About · ' + NAME, 'How Bridge Daily is made.', '<main><article class="about">%s</article></main>' % suits(about), '../', 'about'))
    write('feed.xml', '<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom"><title>%s</title><id>%s</id><link href="%s"/><link rel="self" href="%sfeed.xml"/><updated>%sT12:00:00Z</updated><author><name>%s</name></author>%s</feed>\n' % (
        NAME, URL, URL, URL, m['date'], NAME, ''.join('<entry><title>%s</title><id>%s%s/</id><link href="%s%s/"/><updated>%sT12:00:00Z</updated><summary>%s</summary></entry>' % (
            html.escape(x['meta']['title']), URL, x['date'], URL, x['date'], x['date'], html.escape(x['meta']['deck'])) for x in ms[:20])))
    print('%d report%s -> %s' % (len(ms), 's' * (len(ms) > 1), OUT))


if __name__ == '__main__':
    main()
