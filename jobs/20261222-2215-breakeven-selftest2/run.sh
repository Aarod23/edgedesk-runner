# Tests apply_breakeven.py against copies of the engine scripts. Never touches ~/EdgeDesk (the sandbox blocks that anyway).
set -e
S="$TMPDIR/s"; mkdir -p "$S"
cp "$EDGEDESK"/scripts/*.py "$S"/
grep -n '"id": "prop-fut' "$S/edgehost.py" | cut -c1-200
"$PY" -I apply_breakeven.py --scripts "$S" --dry-run
"$PY" -I apply_breakeven.py --scripts "$S"
"$PY" -I apply_breakeven.py --scripts "$S" || echo "(second run refused, as it should)"
"$PY" -I -c "import ast,sys; ast.parse(open(sys.argv[1]).read()); ast.parse(open(sys.argv[2]).read()); print('both files parse')" "$S/trader.py" "$S/edgehost.py"
