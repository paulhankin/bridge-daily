"""The facts of a match file: hands, tricks, scores, and what double dummy (the solver in our bot) says of them."""
import os
import subprocess

SEATS = 'NESW'
SUITS = 'SHDC'
RANKS = 'AKQJT98765432'
NAMES = {'N': 'North', 'E': 'East', 'S': 'South', 'W': 'West'}
BRIDGE = os.environ.get('BRIDGE', os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'bridge'))
os.environ.setdefault('BIDDER_MODELS', os.path.join(BRIDGE, 'bid', 'models'))
BIDDER = os.environ.get('BIDDER', os.path.join(BRIDGE, 'bid', 'bidder'))

# The teams. No two players in a match share an initial. Team Raven is North-South in the Open Room (t1) and East-West in the Closed Room (t2).
RAVEN = {'N': 'Alice', 'S': 'George', 'W': 'Harriet', 'E': 'Oliver'}
VISITORS = {'ben': {'N': 'Zofia', 'S': 'Tomasz', 'W': 'Pavel', 'E': 'Milena'}, 'wbridge5': {'N': 'Camille', 'S': 'Bastien', 'W': 'Laurent', 'E': 'Juliette'}}
TEAMS = {'ben': 'Ben', 'wbridge5': 'WBridge5'}


def lineup(opp):
    """{table: {seat: name}}"""
    v = VISITORS[opp]
    return {'t1': {'N': RAVEN['N'], 'S': RAVEN['S'], 'W': v['W'], 'E': v['E']}, 't2': {'N': v['N'], 'S': v['S'], 'W': RAVEN['W'], 'E': RAVEN['E']}}


def vulnerable(vul, seat):
    return vul in ('All', 'Both') or (vul in ('NS', 'EW') and seat in vul)


def split(hand):
    return dict(zip(SUITS, hand.split('.')))


def hcp(hand):
    return sum(4 - 'AKQJ'.index(c) for c in hand if c in 'AKQJ')


def contract(t):
    """(level, strain, doubled 0-2, declarer) or None"""
    c = t['contract']
    if not c or c[0] not in '1234567':
        return None
    head, seat = c.split()
    return int(head[0]), head[1], head.count('X'), seat


def tricks(t):
    """[(leader, [(seat, card) x4], winner)] of a table's play"""
    con = contract(t)
    if not con or not t.get('play'):
        return []
    trump, seat = con[1], SEATS[(SEATS.index(con[3]) + 1) % 4]
    out, play = [], t['play']
    for i in range(0, len(play), 4):
        cs = [(SEATS[(SEATS.index(seat) + k) % 4], c) for k, c in enumerate(play[i:i + 4])]
        led = cs[0][1][0]
        win = max(cs, key=lambda x: (x[1][0] == trump, x[1][0] == led, -RANKS.index(x[1][1])))[0]
        out.append((seat, cs, win))
        seat = win
    return out


def score(con, made, vul):
    """for declarer's side; made: tricks taken"""
    lv, st, dbl, seat = con
    v, over = vulnerable(vul, seat), made - 6 - lv
    if over < 0:
        n = -over
        if not dbl:
            return -(100 if v else 50) * n
        s = sum((200 if i == 0 else 300) if v else (100 if i == 0 else 200 if i < 3 else 300) for i in range(n))
        return -s * dbl
    each = 20 if st in 'CD' else 30
    base = (each * lv + (10 if st == 'N' else 0)) * (1, 2, 4)[dbl]
    s = base + ((500 if v else 300) if base >= 100 else 50) + {6: 750 if v else 500, 7: 1500 if v else 1000}.get(lv, 0) + 50 * dbl
    return s + over * (each if not dbl else (200 if v else 100) * dbl)


def ask(args, text):
    r = subprocess.run([BIDDER] + args, input=text, stdout=subprocess.PIPE, text=True, check=True)
    return r.stdout.rstrip('\n').split('\n')


def line(b, t=None):
    s = '%s %s N:%s' % (b['dealer'], b['vul'], ' '.join(b['hands']))
    return s if t is None else s + ' | %s | %s' % (' '.join(t['auction']), ' '.join(t['play']))
