#!/usr/bin/env python3
"""Tests of the report format, and of the scoring against the matches here: python3 tools/test.py"""
import glob
import json
import os
import unittest

import build as B
import cards as C


class Format(unittest.TestCase):
    head = 'title: T\ndeck: D\n---\n'

    def test_blocks(self):
        meta, bs = B.parse(self.head + 'One\ntwo.\n\n## H\n\n> said\n> so\n\n{hand 3 north}\n')
        self.assertEqual(meta, {'title': 'T', 'deck': 'D'})
        self.assertEqual(bs, [(4, 'p', 'One two.'), (7, 'h2', 'H'), (9, 'aside', 'said so'), (12, 'mark', ['hand', '3', 'north'])])

    def test_mistakes_name_the_line(self):
        for src, want in ((self.head + 'a\n\nb {board 1}\n', 'line 6'), ('title: T\n---\nx', 'no deck'), ('title: T\ndeck: D\n', '---'), ('titel: T\n---\n', 'line 1'), (self.head + '\n# H\n', 'line 5')):
            with self.assertRaises(B.Mistake) as e:
                B.parse(src)
            self.assertIn(want, str(e.exception))

    def test_marks(self):
        b = {'board': 1, 'dealer': 'N', 'vul': 'None', 'hands': ['AK.T.-.-', '...', '...', '...']}
        self.assertIn('>10<', B.mark(['hand', '1', 'north'], {1: b}, {}))
        for w in (['hand', '1'], ['hand', '2', 'north'], ['hand', '1', 'up'], ['bord', '1'], [], ['position', '1', 'open', '13']):
            with self.assertRaises(B.Mistake):
                B.mark(w, {1: b}, {})

    def test_text(self):
        self.assertEqual(B.text('<b> "a" it\'s *so*'), '&lt;b&gt; “a” it’s <em>so</em>')
        self.assertIn('class="suit red">♥', B.text('4♥'))
        self.assertIn('class="suit">♠', B.text(B.parse(self.head + '4!S')[1][0][2]))


class Scores(unittest.TestCase):
    def test_table(self):
        for con, made, vul, want in (((4, 'S', 0, 'N'), 10, 'NS', 620), ((3, 'N', 0, 'E'), 9, 'None', 400), ((2, 'H', 1, 'S'), 8, 'None', 470), ((1, 'N', 0, 'W'), 6, 'EW', -100),
                                     ((6, 'S', 0, 'N'), 13, 'None', 1010), ((4, 'H', 1, 'E'), 7, 'EW', -800), ((5, 'C', 2, 'S'), 9, 'None', -600), ((2, 'D', 1, 'N'), 9, 'All', 380), ((7, 'N', 0, 'N'), 13, 'NS', 2220)):
            self.assertEqual(C.score(con, made, vul), want, con)

    def test_matches(self):
        for f in glob.glob(os.path.join(B.ROOT, 'matches', '*', 'match.json')):
            for b in json.load(open(f))['boards']:
                self.assertEqual(sorted(c for h in b['hands'] for s, x in C.split(h).items() for c in (s + r for r in x)), sorted(s + r for s in C.SUITS for r in C.RANKS))
                for t, ns in (b['t1'], b['ns1']), (b['t2'], b['ns2']):
                    con = C.contract(t)
                    if con:
                        won = sum(w in ('NS' if con[3] in 'NS' else 'EW') for _, _, w in C.tricks(t))
                        self.assertEqual(won, t['tricks'])
                    self.assertEqual(ns, 0 if not con else C.score(con, won, b['vul']) * (1 if con[3] in 'NS' else -1))


if __name__ == '__main__':
    unittest.main()
