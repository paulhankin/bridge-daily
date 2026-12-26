#!/bin/sh
# setup.sh ben|wbridge5: makes a bare Ubuntu machine ready for a day's match. Needs our bot's repository, bridge, and its compiler's,
# axiom, cloned beside this one. Leaves the environment for the other tools in $DAILY_WORK/env. Safe to run again.
set -eu
OPP=${1:?setup.sh ben|wbridge5}
ROOT=$(cd "$(dirname "$0")/.." && pwd); UP=$(dirname "$ROOT")
BRIDGE=${BRIDGE:-$UP/bridge}; AXIOM=${AXIOM:-$UP/axiom}; DAILY_WORK=${DAILY_WORK:-$HOME/bridge-daily-work}
BEN_DIR=${BEN_DIR:-$HOME/ben}; BEN_ENV=${BEN_ENV:-$HOME/benenv}; WB5_EXE=${WB5_EXE:-$HOME/wbridge5/app/Wbridge5.exe}
WB5_SHA=7ba8ce9c04ec3d92be54d0514735271fa799c24e24f0c1e42d3f9727678cccc0
mkdir -p "$DAILY_WORK"; LOG=$DAILY_WORK/setup.log; : > "$LOG"
say() { echo "$(date -u +%T) $*"; }
for d in "$BRIDGE/bid" "$AXIOM/cmd/axiom"; do [ -d "$d" ] || { echo "missing: $d (clone the repository there)"; exit 1; }; done
# the compiler that our bot is written for: the bot's repository names it
AXIOM_COMMIT=$(cat "$BRIDGE/bid/tools/ben/AXIOM_COMMIT")
apt_get() { DEBIAN_FRONTEND=noninteractive apt-get "$@" >> "$LOG" 2>&1; }

BIDDER=$DAILY_WORK/bidder; WANT="$(git -C "$BRIDGE" rev-parse HEAD) $AXIOM_COMMIT"
if [ ! -x "$BIDDER" ] || [ "$(cat "$DAILY_WORK/built" 2>/dev/null)" != "$WANT" ]; then
  say "building our bot"
  # in a worktree of its own, so that the checkout is left as it is
  git -C "$AXIOM" cat-file -e "$AXIOM_COMMIT^{commit}" 2>/dev/null || git -C "$AXIOM" fetch -q --depth 1 origin "$AXIOM_COMMIT"
  T=$DAILY_WORK/axiom; [ -d "$T" ] || git -C "$AXIOM" worktree add -q --detach "$T" "$AXIOM_COMMIT"
  [ "$(git -C "$T" rev-parse HEAD)" = "$AXIOM_COMMIT" ] || { git -C "$T" checkout -q "$AXIOM_COMMIT"; rm -f "$T/cmd/axiom/build/axiom"; }
  [ -x "$T/cmd/axiom/build/axiom" ] || (cd "$T" && cmd/axiom/bootstrap.sh) >> "$LOG" 2>&1
  grep -q avx512f /proc/cpuinfo && CPU=x86-64-v4 || CPU=x86-64-v3
  (cd "$BRIDGE/bid" && "$T/cmd/axiom/build/axiom" build . --target=x86_64 --cpu=$CPU -O2 -o "$BIDDER") >> "$LOG" 2>&1
  echo "$WANT" > "$DAILY_WORK/built"
fi

case $OPP in
ben)
  say "installing Ben"
  command -v uv >/dev/null || { curl -LsSf https://astral.sh/uv/install.sh | sh >> "$LOG" 2>&1; PATH=$HOME/.local/bin:$PATH; }
  C=$(cat "$BRIDGE/bid/tools/ben/BEN_COMMIT")
  [ -d "$BEN_DIR/.git" ] || git clone -q --depth 1 https://github.com/lorserker/ben.git "$BEN_DIR"
  [ "$(git -C "$BEN_DIR" rev-parse HEAD)" = "$C" ] || { git -C "$BEN_DIR" fetch -q --depth 1 origin "$C"; git -C "$BEN_DIR" checkout -q "$C"; }
  [ -x "$BEN_ENV/bin/python" ] || { uv python install 3.12 >> "$LOG" 2>&1; uv venv -q -p 3.12 "$BEN_ENV"; uv pip install -q -p "$BEN_ENV/bin/python" -r "$BRIDGE/bid/tools/ben/ben-requirements.txt" >> "$LOG" 2>&1; }
  echo '{"op":"bid","seat":"N","hand":"AKQ2.T98.765.432","dealer":"N","vul":"None","auction":[]}' | BEN_DIR=$BEN_DIR "$BEN_ENV/bin/python" "$BRIDGE/bid/tools/ben/ben_query.py" 2>> "$LOG" | head -1 | grep -q '"' || { echo "Ben does not answer: see $LOG"; exit 1; };;
wbridge5)
  say "installing WBridge5"
  command -v wine >/dev/null && command -v xvfb-run >/dev/null && command -v innoextract >/dev/null || {
    dpkg --add-architecture i386; apt_get update; apt_get install -y wine64 wine wine32:i386 xvfb innoextract; }
  [ -s "$WB5_EXE" ] || {
    D=$DAILY_WORK/wb5dl; mkdir -p "$D" "$(dirname "$(dirname "$WB5_EXE")")"
    curl -sfL -o "$D/Wbridge5_setup.exe" http://www.wbridge5.com/Wbridge5_setup.exe
    echo "$WB5_SHA  $D/Wbridge5_setup.exe" | sha256sum -c --quiet || { echo "the WBridge5 installer is not the one we know"; exit 1; }
    innoextract -s -d "$(dirname "$(dirname "$WB5_EXE")")" "$D/Wbridge5_setup.exe" >> "$LOG" 2>&1; }
  [ -s "$WB5_EXE" ];;
*) echo "no such opponent: $OPP"; exit 1;;
esac
for v in BRIDGE BIDDER DAILY_WORK BEN_DIR BEN_ENV WB5_EXE; do eval "echo \"export $v='\$$v'\""; done > "$DAILY_WORK/env"
say "ready: . $DAILY_WORK/env"
