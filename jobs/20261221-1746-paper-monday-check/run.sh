# Paper only, read only. Checks that the 17:30 ET cron run updated the paper trackers.
E="$EDGEDESK"
for d in paper_n2 paper_night; do echo "== ls $d"; ls -la "$E/$d" 2>&1; done
echo "== cron.log tail"; tail -n 60 "$E/paper_night/cron.log" 2>&1
for d in paper_n2 paper_night; do echo "== $d/summary.txt"; cat "$E/$d/summary.txt" 2>&1; echo "== $d/trades.csv tail"; tail -n 4 "$E/$d/trades.csv" 2>&1; done
echo "== state updated"; grep -h '"updated"' "$E/paper_n2/state.json" "$E/paper_night/state.json" 2>&1
"$PY" -I compare.py "$E" "$OUT/weekly.txt"
