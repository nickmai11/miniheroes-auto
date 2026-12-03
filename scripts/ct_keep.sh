#!/bin/bash
# Crystal Throne corrector (Nick 2026-11-29: "if one account is misbehaving, correct it" - accounts sat on the full map,
# wandered to Poseidon, idled at base). Every ~4 s per account: off the battlefield or on a stray screen (full map,
# popup, chat, Tribe, an event) -> ct_nav.py puts it back; "Staying" at our base (revived / idle) -> ct_nav.py --center +
# the current order (/tmp/ct_order: target, action, drag x0,y0,x1,y1); defeat screens are ct_revive.sh's. $1 minutes (10).
HERE="$(cd "$(dirname "$0")" && pwd)"; TAP="$HERE/tap.py"; F=${CT_SERIALS:-/tmp/ct_serials.txt}; GD=$("$HERE/accounts.py" game-day); mkdir -p "$HERE/../logs/$GD"
end=$(( $(date +%s) + ${1:-10} * 60 ))
log() { echo "$(date +%T) $1 $2"; echo "$(date '+%F %T') [coord] ct_keep: $2" >> "$HERE/../logs/$GD/$1.log"; }
keep() { local n=$1 s=$2 t scr r tgt act drag; export D=$s
  while [ $(date +%s) -lt $end ]; do
    b=/tmp/ct_busy_${s##*:}; [ -f $b ] && [ $(( $(date +%s) - $(stat -f %m $b) )) -lt 15 ] && { sleep 2; continue; }   # an order / revive is driving it
    t=$(python3 "$TAP" -o /tmp/ctk_$n.png -w 270 --until-text . --timeout 2 2>/dev/null)
    scr=$(python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); from ct_nav import classify; print(classify(sys.argv[2]))' "$HERE" "$t")
    case $scr in
      revive|result|defeated) ;;                                        # ct_revive.sh's
      ended) log $n "match ended, stop"; return;;
      battlefield)
        if echo "$t" | grep -q 'Staying' && echo "$t" | grep -q 'Main Base 6' && [ -s /tmp/ct_order ] && [ "$(head -1 /tmp/ct_order)" != H ]; then
          { read -r tgt; read -r act; read -r drag; } < /tmp/ct_order
          python3 "$HERE/ct_nav.py" --center >/dev/null 2>&1
          [ -n "$drag" ] && { python3 "$TAP" $drag,1500 -o /tmp/ctk_$n.png >/dev/null 2>&1; sleep 0.8; }
          for i in 1 2 3; do r=$(python3 "$HERE/ct_siege.py" "$tgt" "$act" 2>&1 | tail -1); case "$r" in NO*) sleep 0.7; continue;; esac; break; done
          log $n "idle at base -> $tgt $act: ${r:0:120}"
        fi;;
      *) r=$(python3 "$HERE/ct_nav.py" 2>&1 | tail -1); log $n "was on '$scr' -> ${r:0:120}";;
    esac
    sleep 4
  done; }
while read g n s; do keep $n $s & done < "$F"; wait; echo keeper done
