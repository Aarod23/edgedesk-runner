"""Adds paper book N-BE (prop-fut-nbe) to Edge Desk's engine: book N's exact rules, plus one change. Once a trade has gone
0.3 x its starting stop distance in our favour (best price since entry), the stop moves to the entry price. Run on the Mac:
    ~/EdgeDesk/.venv/bin/python apply_breakeven.py            (test, back up, apply)
    ~/EdgeDesk/.venv/bin/python apply_breakeven.py --dry-run  (test and show the change, write nothing)
    ~/EdgeDesk/.venv/bin/python apply_breakeven.py --scripts DIR   (work on copies of trader.py and edgehost.py in DIR instead)
Why: research Part G (edge-desk-work/newedge/G_PREREG.md, RESULTS.md Dec 22): on 2010-26 data this halves the average losing
trade (-0.36R vs -0.63R) but loses more often and failed 2024; not adopted, so it runs as a paper book beside N to watch it live.
Changes two files in ~/EdgeDesk/scripts:
  trader.py   one new block inside fut() (used only when a book has beAtR; no other book does) and the stop label line
              (reads "Breakeven stop hit" for such a stop; identical text for every other book)
  edgehost.py one new FUT_VARIANTS entry, prop-fut-nbe, with prop-fut-n's current args plus "beAtR": 0.3
Before writing it self-tests old vs new fut() on made-up bars (identical output without beAtR; with it, a trade that rallies 0.4R
and falls back exits at breakeven, and one that rallies only 0.2R is untouched), compiles both files and backs them up to
~/EdgeDesk/old/*.pre-breakeven-<time>. Changes nothing if any check fails, or if it was applied before.
The engine restarts itself within a minute when edgehost.py changes. Run outside 9:25 AM-4:05 PM ET on weekdays and outside
the night books' hours (7:55-11:55 PM ET Sunday-Thursday)."""
import os, re, sys, time, shutil, difflib, py_compile, json
HOME = os.path.join(os.path.expanduser("~"), "EdgeDesk"); SCR = os.path.join(HOME, "scripts")
if "--scripts" in sys.argv: SCR = os.path.abspath(sys.argv[sys.argv.index("--scripts") + 1])
TR, EH = os.path.join(SCR, "trader.py"), os.path.join(SCR, "edgehost.py")
DRY = "--dry-run" in sys.argv
def die(msg): sys.exit("NOT APPLIED: " + msg)

TRAIL = '''            tr = a.get("trailAtr", 0.5) * (st["items"].get(k, {}).get("atr") or 0)
'''
BE = '''            if a.get("beAtR") and m.get("stopd") and not m.get("be"):  # paper book N-BE (Dec 22 2026): once the best price since entry is
                _be_sd = 1 if hold[k] > 0 else -1                        # beAtR x the starting stop past entry, move the stop to entry
                m["beBest"] = max(m.get("beBest", m["entry"]), h) if _be_sd > 0 else min(m.get("beBest", m["entry"]), l)
                if (m["beBest"] - m["entry"]) * _be_sd >= a["beAtR"] * m["stopd"] and (m["entry"] - m["stop"]) * _be_sd > 0:
                    m["stop"] = m["entry"]; m["be"] = True
'''
LAB = '''            lab = "Trailing stop hit (%.2f)." if m.get("trailed") else "Stop hit (%.2f)."
'''
LAB2 = '''            lab = "Breakeven stop hit (%.2f)." if m.get("be") and m["stop"] == m["entry"] else ("Trailing stop hit (%.2f)." if m.get("trailed") else "Stop hit (%.2f).")
'''
ANCHOR_EH = "\n]\ndef fut_bots():"
if not os.path.exists(TR) or not os.path.exists(EH): die("trader.py or edgehost.py not found in %s" % SCR)
tr = open(TR, encoding="utf-8").read(); eh = open(EH, encoding="utf-8").read()
if "beAtR" in tr or "prop-fut-nbe" in eh: die("beAtR or prop-fut-nbe is already there (applied before?)")
for name, s, src in (("the trailing-stop line", TRAIL, tr), ("the stop label line", LAB, tr)):
    if src.count(s) != 1: die("found %s in fut() %d times in trader.py (need exactly 1)" % (name, src.count(s)))
if eh.count(ANCHOR_EH) != 1: die("could not find the end of FUT_VARIANTS exactly once in edgehost.py")
m = list(re.finditer(r'\{"id": "prop-fut-n",.*?"args": (\{[^{}]*\})', eh, re.S))
if len(m) != 1: die("found prop-fut-n %d times in edgehost.py (need exactly 1)" % len(m))
nargs = m[0].group(1); beargs = nargs[:-1].rstrip() + ', "beAtR": 0.3}'
ENTRY = '''    {"id": "prop-fut-nbe", "name": "Futures N-BE: N plus breakeven at +0.3R", "args": %s,
     "note": "Book N's exact rules, plus one change: once a trade has gone 0.3 x its starting stop distance in our favour, the stop moves to the entry price (then trails as usual). Research Part G, Dec 22 (edge-desk-work/RESULTS.md): on 2010-26 data the average losing trade shrinks from -0.63R to -0.36R, but more trades lose and the 2024 test year was worse, so it did not pass the desk's bar. Paper only, to watch beside N on live prices. Not counted in book N."},
''' % beargs
tr2 = tr.replace(TRAIL, BE + TRAIL, 1).replace(LAB, LAB2, 1)
eh2 = eh.replace(ANCHOR_EH, "\n" + ENTRY.rstrip("\n") + ANCHOR_EH, 1)

# ---------- self-test on made-up bars: old fut() vs new fut() ----------
def load_fut(src, tag):
    if not src.rstrip().endswith("guard(main)"): die("trader.py does not end with guard(main); self-test can't load it")
    if SCR not in sys.path: sys.path.insert(0, SCR)
    try: import yfinance  # noqa: F401  (fut() imports it; the test feeds made-up bars, so a stand-in is enough where it can't load)
    except Exception:
        import types; sys.modules["yfinance"] = types.ModuleType("yfinance")
    ns = {"__name__": "trader_" + tag, "__file__": TR}
    exec(compile(src.rstrip()[:-len("guard(main)")], TR, "exec"), ns)
    return ns
def fake_data(ns, peak):
    """Today: green 9:30-9:35 range (20000 -> 20010), break at 9:35 (fill 20011.00, stop 20 points), climb to 20011 + peak by 9:44,
    fall to 20003 by 9:59, then flat at 20003 to 15:59. ATR 40 (stop 20 points, trail 20 points), prior close 19990 (gap with us)."""
    import numpy as np, pandas as pd
    NY = "America/New_York"; now = pd.Timestamp.now(tz=NY); today = now.normalize(); prev = today - pd.Timedelta(days=1)
    def mk(d, path):
        idx = pd.date_range(d + pd.Timedelta(hours=9, minutes=30), periods=len(path), freq="1min", tz=NY)
        c = np.array(path, float); o = np.r_[c[0], c[:-1]]
        return pd.DataFrame({"Open": o, "High": np.maximum(o, c) + 0.5, "Low": np.minimum(o, c) - 0.5, "Close": c}, index=idx)
    p = list(np.linspace(20002, 20010, 5)) + [20012] + list(np.linspace(20012, 20011 + peak, 9)) + list(np.linspace(20011 + peak, 20003, 15))
    p += [20003.0] * (390 - len(p))
    one = pd.concat([mk(prev, [19990.0] * 390), mk(today, p)])
    one.iloc[390, one.columns.get_loc("Open")] = 20000.0
    cols = {}
    for yf_, s in (("NQ=F", 1.0), ("ES=F", 0.25)):
        for f in ("Open", "High", "Low", "Close"): cols[(yf_, f)] = one[f] * s
    d1 = pd.DataFrame(cols)
    di = pd.date_range(today - pd.Timedelta(days=40), prev, freq="D"); dcols = {}
    for yf_, s in (("NQ=F", 1.0), ("ES=F", 0.25)):
        for f, v in (("Open", 20000.0), ("Close", 20000.0), ("High", 20020.0), ("Low", 19980.0)): dcols[(yf_, f)] = pd.Series(v * s, index=di)
    dd = pd.DataFrame(dcols)
    ns["_futdl"] = lambda: (d1, dd)
def run(ns, peak, be):
    fake_data(ns, peak); got = []
    ns["out"] = lambda d: got.append(d)
    bot = {"id": "prop-fut-nbe" if be else "prop-fut-n", "paper": 50000, "ledger": [], "trades": [], "added": "2026-12-01"}
    a = {"bot": bot, "state": None, "since": None, "riskUsd": 350, "oneMaxUsd": 700, "stopAtr": 0.5, "dayLossUsd": 1000, "maxContracts": 10,
         "noEntries": False, "only": ["MNQ"], "skipNews": False}
    if be: a["beAtR"] = 0.3
    ns["fut"](a)
    r = dict(got[-1]); r.pop("at", None); return r
same = lambda x, y: json.dumps(x, sort_keys=True, default=str) == json.dumps(y, sort_keys=True, default=str)
try:
    O, N = load_fut(tr, "old"), load_fut(tr2, "new"); checks = []
    for peak in (8, 3):
        checks.append(("no beAtR, %d-point rally: same output as before" % peak, same(run(O, peak, False), run(N, peak, False))))
    r0 = run(O, 8, False); r = run(N, 8, True)
    buys = [t for t in r["trades"] if t["action"] == "Buy"]; be = [t for t in r["trades"] if "Breakeven" in t.get("reason", "")]
    checks.append(("old code takes the 9:35 breakout (fill %s) and is not stopped by 10:00" % [t["price"] for t in r0["trades"] if t["action"] == "Buy"],
                   any(t["action"] == "Buy" and t["time"] == "09:35" for t in r0["trades"]) and not any(t.get("pnl") is not None and t["time"] < "10:00" for t in r0["trades"])))
    checks.append(("beAtR 0.3, 8-point rally (0.4R) then fall: exits at breakeven (%s)" % [(t["time"], t["price"], t.get("pnl")) for t in be],
                   len(buys) == 1 and len(be) == 1 and abs(be[0]["price"] - buys[0]["price"]) <= 0.5 and "09:44" < be[0]["time"] < "10:00"))
    checks.append(("breakeven exit costs only fees and a tick (pnl %s)" % [t.get("pnl") for t in be], len(be) == 1 and -40 < be[0]["pnl"] < 0))
    checks.append(("breakeven exit leaves no position open", not r.get("positions")))
    checks.append(("beAtR 0.3, 3-point rally (0.15R): same trades as book N", same(run(N, 3, True)["trades"], run(O, 3, False)["trades"])))
except SystemExit: raise
except Exception as e:
    import traceback; traceback.print_exc(); die("self-test could not run: %s" % e)
for name, ok in checks: print("%-4s %s" % ("OK" if ok else "FAIL", name))
if not all(ok for _, ok in checks): die("a self-test failed; nothing changed")

# ---------- show the change, compile, back up, write ----------
print("\n--- change in trader.py ---"); sys.stdout.writelines(difflib.unified_diff(tr.splitlines(True), tr2.splitlines(True), "trader.py (now)", "trader.py (new)", n=1))
print("\n--- new entry in edgehost.py ---\n" + ENTRY)
for path, src in ((TR, tr2), (EH, eh2)):
    open(path + ".new", "w", encoding="utf-8").write(src)
    try: py_compile.compile(path + ".new", doraise=True)
    except Exception as e:
        for p in (TR, EH):
            if os.path.exists(p + ".new"): os.remove(p + ".new")
        die("%s does not compile after the change: %s" % (os.path.basename(path), e))
if DRY:
    for p in (TR, EH): os.remove(p + ".new")
    print("Dry run: all checks passed, nothing written."); sys.exit(0)
bk = os.path.join(HOME if "--scripts" not in sys.argv else SCR, "old"); os.makedirs(bk, exist_ok=True); stamp = time.strftime("%Y%m%d-%H%M%S"); saved = []
for p in (TR, EH):
    dst = os.path.join(bk, os.path.basename(p) + ".pre-breakeven-" + stamp); shutil.copy2(p, dst); saved.append(dst)
os.replace(TR + ".new", TR); os.replace(EH + ".new", EH)
print("APPLIED. Backups: %s and %s" % tuple(saved))
print("The engine restarts itself within a minute (edgehost.py changed). Check: tail -5 ~/EdgeDesk/host.log shows 'engine updated; restarting'")
print("and then 'Edge Desk host engine started', with no Traceback. The new book shows as 'Futures N-BE' on the dashboard.")
print("Undo: cp '%s' '%s'; cp '%s' '%s'" % (saved[0], TR, saved[1], EH))
