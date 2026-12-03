#!/bin/bash
# Crystal Throne free-revive watcher (Nick, 2026-11-08: free revives whenever available). Every ~1-2 s per account:
# Not defeated: one check every 5 s (CT_IDLE). "Tap anywhere to close" defeat result -> close it; "Severely injured" popup with the
# cooldown running -> close it (X 932,522), back + re-enter CT, wait there; cooldown over -> big Revive (840,1600) reopens it ->
# Free Revive (760,1263; Revive Now = scroll, left button, never tapped) (Nick 2026-11-29); stop at free Times 0/5;
# After a revive: re-run the account's last ct_do order (/tmp/ct_last/<account>). Defeated with the popup closed -> big Revive button (840,1600), then our base (540,1280), then back + re-enter CT (x2, then leave it). Exits when no account is on the battlefield any more (match over) or after $1 min.
HERE="$(cd "$(dirname "$0")" && pwd)"; TAP="$HERE/tap.py"; F=${CT_SERIALS:-/tmp/ct_serials.txt}; GD=$("$HERE/accounts.py" game-day); mkdir -p "$HERE/../logs/$GD"
end=$(( $(date +%s) + ${1:-45} * 60 ))
watch() { local n=$1 s=$2 t last=0 miss=0 reent=0 ready=0 inside=0 cdn
  while [ $(date +%s) -lt $end ]; do
    t=$(D=$s python3 "$TAP" -o /tmp/ctw_$n.png -w 270 --until-text . --timeout 2 2>/dev/null)
    if echo "$t" | grep -q 'Severely injured'; then
      miss=0; reent=0
      # free count = the 2nd "Times:N/M" (1st = Revive Now scrolls); 0 left -> leave it (scrolls only on Nick's order)
      free=$(echo "$t" | grep -oE 'Times: ?[0-9]+/[0-9]+' | sed -n 2p | grep -oE '[0-9]+' | head -1)
      if [ "$free" = 0 ]; then [ $last = 0 ] && echo "$(date +%T) $n no free revives left"; last=1; sleep 5; continue; fi
      # Nick 2026-11-29: cooldown running -> close the popup (X), back + re-enter CT, wait for the revive from there
      cdn=$(echo "$t" | grep -oE '[0-9]+ ?s\b' | head -1 | grep -oE '[0-9]+')
      if [ -n "$cdn" ] && [ "$cdn" -gt 2 ]; then
        ready=$(( $(date +%s) + cdn )); echo "$(date +%T) $n defeated, free revive in ${cdn}s: close popup, back + re-enter"
        D=$s python3 "$TAP" 932,522 -o /tmp/ctw_$n.png >/dev/null 2>&1; sleep 0.5
        D=$s python3 "$HERE/ct_nav.py" --center >/dev/null 2>&1; inside=1   # checked steps, never a blind Enter tap (11-29: it opened Poseidon)
        continue; fi
      D=$s python3 "$TAP" 760,1263 -o /tmp/ctw_$n.png -w 270 >/dev/null 2>&1   # ready (or no timer read): Free Revive
      t2=$(D=$s python3 "$TAP" -o /tmp/ctw_$n.png -w 270 --until-text . --timeout 2 2>/dev/null)
      if echo "$t2" | grep -q 'Severely injured'; then
        cd=$(echo "$t2" | grep -oE '[0-9]{1,2}:[0-9]{2}(:[0-9]{2})?|[0-9]+ ?s\b' | tr '\n' ' ')
        [ "$cd" != "$last" ] && echo "$(date +%T) $n free revive not ready (on screen: ${cd:-no timer read})"; last=$cd
      else echo "$(date +%T) $n revived"; last=0; echo "$(date '+%F %T') [coord] ct_revive: Free Revive -> revived" >> "$HERE/../logs/$GD/$n.log"
        # resume the account's last order (Nick 2026-11-29), saved by ct_do.sh
        if [ -s /tmp/ct_last/$n ]; then args=(); while IFS= read -r l; do args+=("$l"); done < /tmp/ct_last/$n
          # revived = at our main base: view onto it first (Nick 2026-11-29) - back + Enter centres it, camera settles 2.5 s
          [ "$inside" = 1 ] && sleep 2.5 || D=$s python3 "$HERE/ct_nav.py" --center >/dev/null 2>&1; inside=0
          [ -n "${args[2]}" ] && { D=$s python3 "$TAP" ${args[2]},1500 -o /tmp/ctw_$n.png >/dev/null 2>&1; sleep 0.8; }   # the saved drag, then the order's own retry drag
          r=$(D=$s python3 "$HERE/ct_siege.py" "${args[@]}" 2>&1 | tail -1)
          echo "$(date +%T) $n resume ${args[*]} -> ${r:0:120}"; echo "$(date '+%F %T') [coord] ct_revive: resume ${args[*]} -> ${r:0:160}" >> "$HERE/../logs/$GD/$n.log"; fi; fi
      continue
    elif echo "$t" | grep -q 'Tap anywhere to close'; then D=$s python3 "$TAP" 540,1500 -o /tmp/ctw_$n.png -w 270 >/dev/null 2>&1; continue
    elif echo "$t" | grep -qE 'Battle ends|Settlement'; then echo "$(date +%T) $n off battlefield, stop"; return
    elif echo "$t" | grep -q 'Defeated' && echo "$t" | grep -qE '(^|\| )Revive( \||$)'; then
      # popup closed (X / stray tap) but still defeated (11-08 Cris/PuPu/pawn1 sat here). Nick 2026-11-29: big Revive
      # button (840,1600) -> our base (540,1280, the battlefield opens centred on it) -> back + re-enter CT + base;
      # 2 re-entries with no popup -> leave the account (maybe someone else logged in)
      [ $(date +%s) -lt $ready ] && { sleep 1; continue; }   # closed on purpose: wait for the cooldown, then reopen
      miss=$((miss+1))
      case $miss in
        1) D=$s python3 "$TAP" 840,1600 -o /tmp/ctw_$n.png -w 270 >/dev/null 2>&1;;
        2) D=$s python3 "$TAP" 540,1280 -o /tmp/ctw_$n.png -w 270 >/dev/null 2>&1;;
        *) if [ $reent -ge 2 ]; then echo "$(date +%T) $n defeated, no revive popup after 2 re-entries: leaving it"
             echo "$(date '+%F %T') [coord] ct_revive: no revive popup after 2 re-entries -> left" >> "$HERE/../logs/$GD/$n.log"; return; fi
           reent=$((reent+1)); echo "$(date +%T) $n no revive popup: back + re-enter CT ($reent)"
           D=$s python3 "$HERE/ct_nav.py" --center >/dev/null 2>&1
           D=$s python3 "$TAP" 540,1280 -o /tmp/ctw_$n.png -w 270 >/dev/null 2>&1; miss=1;;
      esac; continue; fi
    sleep ${CT_IDLE:-5}   # not defeated: idle poll 5 s (Nick 2026-11-29: CPU; defeated accounts loop at ~1 s above)
  done; }
while read g n s; do watch $n $s & done < "$F"; wait; echo watcher done
