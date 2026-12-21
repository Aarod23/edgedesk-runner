"""Weekly read of the paper trackers against the backtest (paper only, reads files, writes one report).
usage: python compare.py EDGEDESK_DIR OUT_FILE
Reads EDGEDESK/paper_n2/{trades.csv,state.json,summary.txt} and EDGEDESK/paper_night/trades.csv. Stdlib only.
Backtest references (RESULTS.md, 2026-12-20):
  book N R per trade on real NQ (QC, book A rules): 2025-26 +0.077 at 0.0075%/side, +0.057 at 0.015%/side; whole 2010-26 ~+0.08 / ~+0.06.
  r2x in trades.csv is R at double cost, so compare r2x with ~+0.06 (and r_gross with ~+0.08).
  N2 vs N $250 at Lucid Daily 2022-26: pass 50.9% vs 56.6%, median days to pass 87 vs 184 (speed_daily.txt).
  F1d overnight 2x: +0.034 fit, +0.065 / +0.003 / +0.026 in 2022-23 / 2024 / 2025-26; F1a -0.012 in 2022-26. Re-test after ~70 F1d nights.
"""
import csv, json, math, os, sys, datetime as dt
E, OUT = sys.argv[1], sys.argv[2]
L = []
def rows(p):
    try: return list(csv.DictReader(open(p)))
    except FileNotFoundError: return []
def stat(xs):
    n = len(xs)
    if not n: return 'n 0'
    m = sum(xs) / n; sd = math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1)) if n > 1 else float('nan')
    se = sd / math.sqrt(n) if n > 1 else float('nan')
    return f'n {n}, mean {m:+.3f}R (+/- {2*se:.2f} at 2 SE), wins {100*sum(x>0 for x in xs)/n:.0f}%'
today = dt.date.today(); wk = today - dt.timedelta(days=7)
last_wd = today - dt.timedelta(days=1)
while last_wd.weekday() > 4: last_wd -= dt.timedelta(days=1)
n2 = rows(os.path.join(E, 'paper_n2', 'trades.csv'))
try: st = json.load(open(os.path.join(E, 'paper_n2', 'state.json')))
except Exception as e: st = {'updated': f'unreadable ({e})', 'results': {}}
L.append(f'Paper trackers weekly read, {today} (paper only, no orders).')
L.append(f"N2 tracker last updated {st.get('updated','?')[:16]}; last weekday before today {last_wd}.")
upd = str(st.get('updated', ''))[:10]
if upd and upd < str(last_wd): L.append('WARNING: N2 tracker has not run since the last weekday close.')
r2 = [float(r['r2x']) for r in n2]; rg = [float(r['r_gross']) for r in n2]
r2w = [float(r['r2x']) for r in n2 if r['date'] >= str(wk)]
L.append(f'Book N signals, R at 2x cost, to date: {stat(r2)}   (backtest ~+0.06)')
L.append(f'Book N signals, gross R, to date: {stat(rg)}   (backtest ~+0.08)')
L.append(f'Book N signals, R at 2x cost, last 7 days: {stat(r2w)}')
s = [float(r['r2x']) for r in n2 if r['strong'] == 'True']
L.append(f'Strong-open days (N2 doubles these): {stat(s)}')
for k, v in st.get('results', {}).items():
    L.append(f"{k}: {v.get('stage')}, balance {v.get('balance'):+}, bought {v.get('accounts_bought')}, paid to you ${v.get('paid_to_you')}, net ${v.get('net')}")
nt = rows(os.path.join(E, 'paper_night', 'trades.csv'))
for rule, ref in (('F1d', '+0.03'), ('F1a', '-0.01')):
    x = [float(r['r2x']) for r in nt if r['rule'] == rule]
    L.append(f'Overnight {rule}, R at 2x: {stat(x)}   (backtest {ref}; F1d needs ~70 nights)')
L.append('Reading: with R spread about 1 per trade, the 2 SE band is wide until ~100 trades; a mean inside it is in line with the backtest.')
open(OUT, 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
