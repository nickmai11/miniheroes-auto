#!/bin/bash
# Crystal Throne order with positioning (Nick 2026-11-29: an account's view may not be where it stands): per account in parallel,
# ct_nav.py --center (checked steps; re-entry centres the view on the account), then ct_siege.py; "NO label" -> next drag (x0,y0,x1,y1, 1.5 s) and retry.
# usage: scripts/ct_order.sh <all|ct1|name,name> <node> <Siege|Attack|March|Station> [drag ...]   (saves /tmp/ct_last for the revive resume)
HERE="$(cd "$(dirname "$0")" && pwd)"; TAP="$HERE/tap.py"; F=${CT_SERIALS:-/tmp/ct_serials.txt}; GD=$("$HERE/accounts.py" game-day); mkdir -p "$HERE/../logs/$GD"
who=$1 tgt=$2 act=$3; shift 3
case "$who" in all) sel=$(cat "$F");; ct[0-9]) sel=$(awk -v g="$who" '$1==g' "$F");; *) sel=$(awk -v l=",$who," 'index(l,","$2",")' "$F");; esac
one() { local n=$1 s=$2 r d; shift 2; export D=$s
  r=$(python3 "$HERE/ct_nav.py" --center 2>&1 | tail -1); case "$r" in OK*) ;; *) echo "$n: NO nav ${r:0:120}"; return;; esac
  for d in none "$@"; do
    [ "$d" != none ] && { python3 "$TAP" $d,1500 -o /tmp/cto_$n.png >/dev/null 2>&1; sleep 0.8; }
    r=$(python3 "$HERE/ct_siege.py" "$tgt" "$act" 2>&1 | tail -1)
    case "$r" in NO\ label*) continue;; NO\ screen*) python3 "$HERE/ct_nav.py" >/dev/null 2>&1; r=$(python3 "$HERE/ct_siege.py" "$tgt" "$act" 2>&1 | tail -1);;
      NO\ popup*) sleep 1; r=$(python3 "$HERE/ct_siege.py" "$tgt" "$act" 2>&1 | tail -1);; esac; break
  done
  echo "$n: ${r:0:150}"; echo "$(date '+%F %T') [coord] ct_order $who $tgt $act: ${r:0:160}" >> "$HERE/../logs/$GD/$n.log"; }
mkdir -p /tmp/ct_last
echo "$sel" | { while read g n s; do printf '%s\n' "$tgt" "$act" "$1" > /tmp/ct_last/$n; one $n $s "$@" & done; wait; }
