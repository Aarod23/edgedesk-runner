grep -n "restarting\|engine started\|Traceback" "$EDGEDESK/host.log" | tail -6 | cut -c1-160
grep -c '"prop-fut-nbe"' "$EDGEDESK/strategies.json" 2>/dev/null || ls "$EDGEDESK" | head -30
ls -la "$EDGEDESK/old" | grep breakeven | cut -c30-
