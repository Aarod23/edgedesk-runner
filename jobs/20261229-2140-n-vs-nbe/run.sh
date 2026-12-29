"$PY" -I - "$EDGEDESK/strategies.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
bots = d if isinstance(d, list) else (d.get("bots") or d.get("strategies") or list(d.values()))
for b in bots:
    if not isinstance(b, dict) or b.get("id") not in ("prop-fut-n", "prop-fut-nbe"): continue
    print("==", b["id"], "keys:", sorted(b.keys())[:25])
    for t in (b.get("trades") or [])[-6:]:
        print({k: t.get(k) for k in ("date", "time", "ticker", "action", "shares", "price", "pnl", "reason")})
    led = b.get("ledger") or []
    if led: print("last ledger:", {k: led[-1].get(k) for k in ("date", "cash")})
PY
