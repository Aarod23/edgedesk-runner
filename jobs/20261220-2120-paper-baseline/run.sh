# Paper only. Reads the paper tracker files and writes a report to $OUT. Also prints the Mac's time zone for the cron timing.
echo "== time zone"; date; date +%Z; ls -l /etc/localtime 2>&1
"$PY" -I compare.py "$EDGEDESK" "$OUT/weekly.txt"
