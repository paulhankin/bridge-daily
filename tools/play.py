#!/usr/bin/env python3
"""Plays a day's match: eight boards, duplicate, our bot against Ben or WBridge5, each at full strength.

    play.py [YYYY-MM-DD] [--opponent ben|wbridge5]
    play.py --who [YYYY-MM-DD]                          only says who the day's opponent is

The opponent alternates by date and the deals come from the date, so a day's match can be played again. A dull match (see dull(): no
regard to who won it) is dealt again, up to five times. Writes matches/DATE/match.json, and won't replace the match of a day that has a report.
Needs what tools/setup.sh installs, and the environment that it leaves."""
import argparse
import datetime
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BRIDGE = os.path.abspath(os.environ.get('BRIDGE', os.path.join(os.path.dirname(ROOT), 'bridge')))
BID = os.path.join(BRIDGE, 'bid')
BIDDER = os.path.abspath(os.environ.get('BIDDER', os.path.join(BID, 'bidder')))
WORK = os.path.abspath(os.environ.get('DAILY_WORK', '/tmp/bridge-daily'))
BOARDS = 8


def opponent(day):
    return ('ben', 'wbridge5')[day.toordinal() % 2]


def level(contract):
    """0 passed out, 1 a part-score, 2 a game, 3 a slam"""
    if not contract or contract[0] not in '1234567':
        return 0
    n, s = int(contract[0]), contract[1]
    if n >= 6:
        return 3
    return 2 if n * {'N': 100 / 3, 'S': 30, 'H': 30, 'D': 20, 'C': 20}[s] >= 99 or (s == 'N' and n >= 3) else 1


def dull(boards):
    """Why a match isn't worth writing up, or None."""
    swings = [abs(b['imps']) for b in boards]
    if sum(s >= 3 for s in swings) < 3:
        return 'fewer than three swings'
    if max(swings) < 6:
        return 'no swing of six IMPs'
    if sum(max(level(b['t1']['contract']), level(b['t2']['contract'])) >= 2 for b in boards) < 3:
        return 'fewer than three games or slams'
    return None


def procs(opp, seed, out):
    """The match in several processes: (command, environment) each, writing out/*.jsonl"""
    models = os.path.join(BID, 'models')
    env = dict(os.environ, OMP_NUM_THREADS='1', TF_NUM_INTRAOP_THREADS='1', TF_NUM_INTEROP_THREADS='1')
    ours = '--bidnet %s/net --bid-deals 300 --cardnet %s/cards' % (models, models)
    if opp == 'ben':
        env.update(BEN_DIR=os.environ.get('BEN_DIR', '/root/ben'), BEN_ENV=os.environ.get('BEN_ENV', '/root/benenv'))
        for i in range(4):
            yield [env['BEN_ENV'] + '/bin/python', BID + '/tools/ben/match.py', '--seed', str(seed), '--first', str(1 + 2 * i), '--boards', '2',
                   '--no-cache', '--arm', 'n=' + BIDDER, '--arm-args', 'n=' + ours, '--out', '%s/%d.jsonl' % (out, i)], env
        return
    # WBridge5 at its strongest: level 5 of 5, its own system, up to 120 seconds a card
    exe = os.environ.get('WB5_EXE', '/root/wbridge5/app/Wbridge5.exe')
    shutil.copy(BRIDGE + '/results/wbridge5-tm/s11_WBRIDGE5.INI', os.path.join(os.path.dirname(exe), 'WBRIDGE5.INI'))
    env = {'PATH': '/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin', 'HOME': os.environ.get('HOME', '/root'), 'LANG': 'C.UTF-8', 'OMP_NUM_THREADS': '1', 'WB5_EXE': exe}
    for i in range(2):
        prefix = os.path.join(WORK, 'wine%d' % i)
        if not os.path.isdir(prefix + '/drive_c'):
            os.makedirs(WORK, exist_ok=True)
            subprocess.run(['xvfb-run', '-a', 'wineboot', '-i'], env=dict(env, WINEPREFIX=prefix, WINEDEBUG='-all'), timeout=300)
        yield [sys.executable, BID + '/tools/tm/match.py', '--opp', 'wbridge5', '--ours', BIDDER, '--system', '2over1', '--them', '2over1', '--serve-args',
               ours + ':1', '--seed', str(seed), '--first', str(1 + 4 * i), '--boards', '4', '--port', str(24000 + 10 * i), '--prefix', prefix,
               '--out', '%s/%d.jsonl' % (out, i)], env


def play(opp, seed):
    out = os.path.join(WORK, '%s-%d' % (opp, seed))
    os.makedirs(out, exist_ok=True)

    def got():
        rs = [json.loads(l) for f in sorted(glob.glob(out + '/*.jsonl')) for l in open(f)]
        return {r['board']: r for r in rs if 'imps' in r}
    if len(got()) < BOARDS:
        # run in the work directory: the match tools leave copies of the bot where they are started
        ps = [subprocess.Popen(c, env=e, cwd=out, stdout=open('%s/%d.log' % (out, i), 'w'), stderr=subprocess.STDOUT) for i, (c, e) in enumerate(procs(opp, seed, out))]
        for p in ps:
            p.wait()
    b = got()
    if len(b) < BOARDS:
        sys.exit('only boards %s were played: see %s' % (sorted(b), out))
    return [b[k] for k in sorted(b)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('date', nargs='?', default=datetime.datetime.now(datetime.timezone.utc).date().isoformat())
    ap.add_argument('--opponent', choices=['ben', 'wbridge5'])
    ap.add_argument('--who', action='store_true')
    a = ap.parse_args()
    day = datetime.date.fromisoformat(a.date)
    opp = a.opponent or opponent(day)
    if a.who:
        return print(opp)
    if os.path.exists(os.path.join(ROOT, 'matches', a.date, 'report.md')):
        sys.exit('%s already has its report' % a.date)
    passed = []
    for k in range(5):
        seed = int(day.strftime('%Y%m%d')) * 10 + k
        boards = play(opp, seed)
        why = dull(boards)
        print('seed %d against %s: %s' % (seed, opp, why or 'worth writing up'), flush=True)
        if not why:
            break
        passed.append({'seed': seed, 'why': why})
    keep = ('board', 'dealer', 'vul', 'hands', 't1', 't2', 'ns1', 'ns2', 'imps')
    d = os.path.join(ROOT, 'matches', a.date)
    os.makedirs(d, exist_ok=True)
    m = {'date': a.date, 'opponent': opp, 'seed': seed, 'redealt': passed, 'boards': [{x: b[x] for x in keep} for b in boards]}
    with open(d + '/match.json', 'w') as f:
        json.dump(m, f, indent=1)
    print(d + '/match.json: %+d IMPs' % sum(b['imps'] for b in boards))


if __name__ == '__main__':
    main()
