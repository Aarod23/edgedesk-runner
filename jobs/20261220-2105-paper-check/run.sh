# Paper only. Reads the paper tracker folders and runs both trackers on COPIES in $TMPDIR (no writes to ~/EdgeDesk).
E="$EDGEDESK"
for d in paper_n2 paper_night paper_n2_code paper_night_code; do echo "== ls $d"; ls -la "$E/$d" 2>&1; done
for d in paper_n2 paper_night; do
  mkdir -p "$OUT/$d"
  for f in summary.txt state.json trades.csv; do [ -f "$E/$d/$f" ] && cp "$E/$d/$f" "$OUT/$d/$f"; done
  echo "== $d/summary.txt"; cat "$E/$d/summary.txt" 2>&1
  echo "== $d/trades.csv tail"; tail -n 8 "$E/$d/trades.csv" 2>&1
done
echo "== crontab -l"; crontab -l 2>&1 | grep -v '^#' || true
echo "== other logs mentioning paper"; ls -la "$E"/*.log "$E"/logs 2>/dev/null | head -20
echo "== yfinance"; "$PY" -c "import yfinance, pandas; print(yfinance.__version__, pandas.__version__)" 2>&1
echo "== dry run on copies"
for d in paper_n2 paper_night; do cp -R "$E/$d" "$TMPDIR/$d" 2>/dev/null || mkdir -p "$TMPDIR/$d"; done
"$PY" "$E/paper_n2_code/paper_n2.py" --out "$TMPDIR/paper_n2" 2>&1 | tail -n 30
"$PY" "$E/paper_night_code/paper_night.py" --out "$TMPDIR/paper_night" --no-seed 2>&1 | tail -n 20
mkdir -p "$OUT/dry"; cp "$TMPDIR/paper_n2/summary.txt" "$OUT/dry/n2_summary.txt" 2>/dev/null; cp "$TMPDIR/paper_night/summary.txt" "$OUT/dry/night_summary.txt" 2>/dev/null
exit 0
