grep -c '"prop-fut-nbe"' "$EDGEDESK/scripts/edgehost.py" || true
grep -c 'beAtR' "$EDGEDESK/scripts/trader.py" || true
tail -3 "$EDGEDESK/host.log" | cut -c1-160
