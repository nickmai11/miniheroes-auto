# Kong II (S288 on Kong's instance; CLAUDE.md "Kong II"): sourced by the batch scripts.
# with_kong2 <cmd...>: switch Kong's instance ($D) to Kong II and run <cmd> (a function or command). No switch back to Kong
# (Nick 2026-12-05): the next task's boot / stabilize.py switches to whichever account it needs.
# stabilize.py exit 0 = that account's ID read on screen; switch.txt in the current dir keeps the switch output.
with_kong2() {
  if ACCOUNT=kong2 python3 "$HERE/stabilize.py" > switch.txt 2>&1; then "$@"
  else echo "kong2 SKIPPED (switch: $(tail -1 switch.txt))"; fi
}
