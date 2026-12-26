#!/usr/bin/env python3
"""Checks a claim about the play: whatif.py YYYY-MM-DD BOARD open|closed [play:N] [CARD ...]

Takes the first N cards of the play as it went (none without play:N), then the cards given (S8 HA D10 ...), whoever holds the turn. Prints what
each card cost its side, how many tricks declarer then makes with best play by all, and the same for every card the next player could play.
Everything is double dummy: with all four hands in view.

    whatif.py 2026-12-26 6 closed              every opening lead
    whatif.py 2026-12-26 6 closed S8 S2 SA     a spade to the ace: and now?
    whatif.py 2026-12-26 4 closed play:36      each choice at the tenth trick"""
import json
import os
import random
import sys

import cards as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def turn(b, con, play):
    """Whose turn it is after these cards, and what they may play. A card that breaks the rules is an error."""
    left = {s: [k + r for k, v in C.split(h).items() for r in v] for s, h in zip(C.SEATS, b['hands'])}
    seat, cur = C.SEATS[(C.SEATS.index(con[3]) + 1) % 4], []
    for c in play + [None]:
        ok = [x for x in left[seat] if x[0] == cur[0][1][0]] or left[seat] if cur else left[seat]
        if c is None:
            return seat, ok
        if c not in ok:
            sys.exit('%s cannot play %s here: %s' % (C.NAMES[seat], c, ' '.join(ok)))
        left[seat].remove(c)
        cur.append((seat, c))
        if len(cur) < 4:
            seat = C.SEATS[(C.SEATS.index(seat) + 1) % 4]
        else:
            tr = con[1] if con[1] != 'N' else None
            seat = max(cur, key=lambda x: (x[1][0] == tr, x[1][0] == cur[0][1][0], -C.RANKS.index(x[1][1])))[0]
            cur = []


def costs(b, t, con, play):
    """What each of these cards costs its side. The solver wants all 52, so the rest are filled in anyhow."""
    r, full = random.Random(0), list(play)
    while len(full) < 52:
        full.append(r.choice(turn(b, con, full)[1]))
    return [int(x) for x in C.ask(['ddcost'], C.line(b, dict(t, play=full)) + '\n')[0].split()][:len(play)]


def makes(b, con):
    dd = [int(x) for x in C.ask(['table'], C.line(b).split(' ', 2)[2] + '\n')[0].split()]
    return dd[4 * 'CDHSN'.index(con[1]) + 'NESW'.index(con[3])]


def main():
    if len(sys.argv) < 4 or sys.argv[3] not in ('open', 'closed'):
        sys.exit(__doc__)
    m = json.load(open(os.path.join(ROOT, 'matches', sys.argv[1], 'match.json')))
    b = {b['board']: b for b in m['boards']}[int(sys.argv[2])]
    t = b['t1' if sys.argv[3] == 'open' else 't2']
    con = C.contract(t)
    if not con:
        sys.exit('passed out')
    play = []
    for x in sys.argv[4:]:
        play += t['play'][:int(x[5:])] if x.startswith('play:') else [x.upper().replace('10', 'T')]
    side = lambda s: s in ('NS' if con[3] in 'NS' else 'EW')
    base = makes(b, con)

    def value(line):
        n, cs = base, costs(b, t, con, line)
        for i, c in enumerate(cs):
            n += -c if side(turn(b, con, line[:i])[0]) else c
        return n, cs
    n, cs = value(play)
    print('%s: %d tricks double dummy, %d made at the table' % (t['contract'], base, t['tricks']))
    if play:
        print('after ' + ' '.join(c + ('(-%d)' % x if x else '') for c, x in zip(play, cs)) + ': %d tricks' % n)
    if len(play) < 52:
        seat, ok = turn(b, con, play)
        print('%s to play:' % C.NAMES[seat])
        by = {}
        for c in ok:
            by.setdefault(value(play + [c])[0], []).append(c)
        for k in sorted(by, reverse=side(seat)):
            print('  %2d tricks to declarer: %s' % (k, ' '.join(by[k])))


if __name__ == '__main__':
    main()
