#!/bin/bash
# The desk's datasync/histdata/hd_get.sh (used 2026-12-12 and 2026-12-20): free HistData.com M1 ASCII file, no account.
# usage: hd_get.sh PAIR YEAR [MONTH] outdir   (MONTH only for the current year, which HistData publishes month by month)
pair=$1; y=$2; m=$3; out=$4
lp=$(echo $pair | tr A-Z a-z)
if [ -n "$m" ]; then page="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$lp/$y/$m"; dm=$(printf "%s%02d" $y $m); else page="https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/$lp/$y"; dm=$y; fi
html=$(curl -s "$page")
tk=$(echo "$html" | grep -o 'name="tk" id="tk" value="[^"]*' | head -1 | sed 's/.*value="//')
d=$(echo "$html" | grep -o 'name="date" id="date" value="[^"]*' | head -1 | sed 's/.*value="//')
dmm=$(echo "$html" | grep -o 'name="datemonth" id="datemonth" value="[^"]*' | head -1 | sed 's/.*value="//')
curl -s -o "$out/${pair}_${dm}.zip" -w "$pair $dm %{http_code} %{size_download}\n" -e "$page" --data-urlencode "tk=$tk" -d "date=$d&datemonth=$dmm&platform=ASCII&timeframe=M1&fxpair=$pair" https://www.histdata.com/get.php
