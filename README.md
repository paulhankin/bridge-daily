# Bridge Daily

A static site with one bridge match a day: eight boards of teams-of-four between our bot and a visiting program, written up as a bridge journal would.

- `docs/` is the site, built and checked in. GitHub Pages serves it: Settings > Pages > Deploy from a branch > `main`, `/docs`.
- `matches/DATE/match.json` is the record of a match, `matches/DATE/report.md` its report.
- `FORMAT.md` is the format of a report. Reports say nothing about looks, so one change to `site/style.css` or `tools/build.py` restyles them all.
- `site/` holds the stylesheet, the fonts and the About page. `tools/` holds the scripts (Python, standard library only).

## A day's report

    tools/setup.sh ben                                # or wbridge5: a bare machine to a ready one, about three minutes
    . ~/bridge-daily-work/env
    python3 tools/play.py 2026-12-26                  # plays the match: about a quarter of an hour on four cores
    python3 tools/notes.py 2026-12-26                 # everything a writer needs: hands, auctions explained, play, double-dummy costs
    python3 tools/whatif.py 2026-12-26 6 closed S8    # checks a claim: what if a spade is led?
    $EDITOR matches/2026-12-26/report.md              # how to write one: WRITING.md, the format: FORMAT.md
    python3 tools/test.py && python3 tools/build.py   # checks everything, rebuilds docs/

`python3 tools/play.py --who 2026-12-26` says who the opponent is that day.

`play.py` takes the opponent from the date, Ben one day and WBridge5 the next, and the deals from the date too. A dull match is dealt again (`dull()` in `play.py`: at least three swings of 3 IMPs or more, one of 6 or more, and three boards with a game or slam). The test takes no account of who won, and `match.json` lists what was passed over.

Both opponents play at full strength: Ben with its own full configuration (200 sampled hands a decision, not the fast one), WBridge5 at level 5 of 5 with up to 120 seconds a card.

## What it needs

Our bot's repository and its compiler's, `bridge` and `axiom`, cloned beside this one (or at `$BRIDGE` and `$AXIOM`; shallow clones will do). `tools/setup.sh` builds the bot and installs the day's opponent: Ben from its repository, or WBridge5 under Wine from its author's site.

## Fonts

EB Garamond and Libre Caslon Display are under the SIL Open Font License; the suit symbols are four glyphs of DejaVu Sans. The licences are in `site/fonts/`.
