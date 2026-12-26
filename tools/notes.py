#!/usr/bin/env python3
"""What a writer needs to know of a day's match: notes.py YYYY-MM-DD [BOARD ...]

Each board: the hands, the tricks each side can make double dummy, both auctions with what the calls show (by our bot: the first two calls
of a side by the 2/1 system, later ones as our bot makes them, so for the opponents' later calls it is only a guide), and the play trick by
trick. A card marked with -1 cost its side a trick double dummy, that is, with all four hands in view: not always a mistake at the table."""
import json
import os
import subprocess
import sys

import cards as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def explain(b, t):
    r = subprocess.run([C.BIDDER, 'explain', '--auction', ' '.join(t['auction']), '--dealer', b['dealer'], '--vul', b['vul'].lower()],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return [x for x in r.stdout.split('\n')[1:] if x.strip()][:len(t['auction'])]


def main():
    m = json.load(open(os.path.join(ROOT, 'matches', sys.argv[1], 'match.json')))
    only = [int(x) for x in sys.argv[2:]]
    seats = C.lineup(m['opponent'])
    run = [0, 0]
    for b in m['boards']:
        run[b['imps'] < 0] += abs(b['imps'])
        if only and b['board'] not in only:
            continue
        print('=' * 100)
        print('BOARD %d  dealer %s, vulnerable %s.  Ours %+d IMPs (running %d-%d)' % (b['board'], C.NAMES[b['dealer']], b['vul'], b['imps'], *run))
        for s, h in zip(C.SEATS, b['hands']):
            print('  %-6s %-18s %2d HCP' % (C.NAMES[s], h, C.hcp(h)))
        dd = [int(x) for x in C.ask(['table'], C.line(b).split(' ', 2)[2] + '\n')[0].split()]
        for d in 'NS', 'EW':
            print('  double dummy %s: ' % d + '  '.join('%s %s' % (st, '/'.join(str(dd[4 * i + 'NESW'.index(s)]) for s in d)) for i, st in enumerate(('C', 'D', 'H', 'S', 'NT'))))
        for k, room in (('t1', 'OPEN ROOM'), ('t2', 'CLOSED ROOM')):
            t, con = b[k], C.contract(b[k])
            who = seats[k]
            print('-- %s: N %s, E %s, S %s, W %s. %s, %s tricks, N-S %+d' % (room, who['N'], who['E'], who['S'], who['W'], t['contract'], t.get('tricks', 'no'), b['ns1' if k == 't1' else 'ns2']))
            for x in explain(b, t):
                print('     ' + x)
            if not con:
                continue
            cost = [int(x) for x in C.ask(['ddcost'], C.line(b, t) + '\n')[0].split()]
            i, sides = 0, {0: 0, 1: 0}
            for n, (lead, cs, win) in enumerate(C.tricks(t), 1):
                out = []
                for s, c in cs:
                    out.append('%s %s%s' % (s, c, '(-%d)' % cost[i] if cost[i] else ''))
                    i += 1
                sides[C.SEATS.index(win) % 2] += 1
                print('     %2d. %-52s %s wins   N-S %d, E-W %d' % (n, '  '.join(out), who[win], sides[0], sides[1]))
    print('MATCH: ours %d, theirs %d' % tuple(run))


if __name__ == '__main__':
    main()
