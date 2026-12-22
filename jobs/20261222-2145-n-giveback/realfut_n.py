"""Book N (book A's opening-range breakout, MNQ) three ways, on 24-hour Nasdaq-100 quotes 2015-26 and on real NQ/MNQ futures bars.
Research only: reads files, writes one JSON; no orders, no change to the paper engine.

Rule sets (same entry/exit logic, different stop size or bar size):
  A  backtest rules (quantlab export_series / macexport/export_books.orb_h): 5-min bars, stop = trail = 0.5 x 14-day average of the
     REGULAR-SESSION high-low range, entry max(open, level), stop filled at the stop, flat at the 15:55 bar's open.
  B  as A but stop = trail = 0.5 x 14-day average TRUE RANGE of the FULL 24-HOUR session (what the live engine uses:
     trader.py fut() takes Yahoo NQ=F daily bars, which cover 18:00-17:00 ET).
  C  live engine (trader.py fut(), exit1219): stop as B, walked on 1-MINUTE bars: direction and range from 9:30-9:34,
     entry at max(open, range high + 1 tick) + 1 tick, last entry 15:25, stop filled at min(open, stop) - 1 tick, trail 0.5 ATR
     from the best high/low after entry, flat at the 15:55 minute's open - 1 tick. (Fees are added later, in dollars.)
All: first 5-min bar sets the side (doji skipped), skip when the gap from the prior 4 PM close points the other way.
News days are NOT removed here (the analysis side removes them with the same list as evalsim.py).
Sources: HistData NSXUSD 1-min (index CFD, quotes ~23h/day), real futures 5-min (yf5m_NQ/MNQ, fut5m_MNQ, bars/NQF_5m, NQF_1m),
QQQ 5-min (rule A only, = the desk's proxy for 2024-26).
Row format: [date, side, g (R before costs), stop distance in points, entry price, gap %]. A/B g has no slippage; C g includes
the engine's two ticks.
usage: python3 realfut_n.py ZIPDIR OUT.json DATADIR [DATADIR ...]"""
import sys, os, glob, io, csv, json, zipfile, time, datetime as dt
from zoneinfo import ZoneInfo
from collections import deque

NY = ZoneInfo('America/New_York'); BER = ZoneInfo('Europe/Berlin'); UTC = dt.timezone.utc
TICK = 0.25

# ---------- time conversion with an hourly cache (HistData stamps = Europe/Berlin time minus 6h, the desk's checked rule) ----------
_hd_cache = {}
def hd_to_ny(y, mo, d, H, M):
    k = (y, mo, d, H)
    off = _hd_cache.get(k)
    if off is None:
        naive = dt.datetime(y, mo, d, H) + dt.timedelta(hours=6)
        ny = naive.replace(tzinfo=BER).astimezone(NY).replace(tzinfo=None)
        off = ny - dt.datetime(y, mo, d, H); _hd_cache[k] = off
    return dt.datetime(y, mo, d, H, M) + off

_utc_cache = {}
def utc_to_ny(t):  # t naive UTC
    k = (t.year, t.month, t.day, t.hour)
    off = _utc_cache.get(k)
    if off is None:
        base = dt.datetime(*k); off = base.replace(tzinfo=UTC).astimezone(NY).replace(tzinfo=None) - base; _utc_cache[k] = off
    return t + off

def hd_rows(zdir, pair='NSXUSD'):
    """Yield (ny_naive_datetime, o, h, l, c) from HistData M1 zips in date order; overlapping stamps keep the first file's row."""
    files = sorted(glob.glob(os.path.join(zdir, pair + '_*.zip')), key=lambda f: os.path.basename(f).split('_')[1].split('.')[0].ljust(6, '0'))
    last = None; stats = {}
    for z in files:
        if os.path.getsize(z) < 1000: stats[os.path.basename(z)] = 'empty'; continue
        n = 0
        try:
            zf = zipfile.ZipFile(z)
        except zipfile.BadZipFile:
            stats[os.path.basename(z)] = 'not a zip'; continue
        for name in zf.namelist():
            if not name.lower().endswith('.csv'): continue
            for line in io.TextIOWrapper(zf.open(name), encoding='utf-8', errors='replace'):
                p = line.split(';')
                if len(p) < 5 or len(p[0]) < 15: continue
                s = p[0]
                try:
                    t = hd_to_ny(int(s[0:4]), int(s[4:6]), int(s[6:8]), int(s[9:11]), int(s[11:13]))
                    o, h, l, c = float(p[1]), float(p[2]), float(p[3]), float(p[4])
                except ValueError:
                    continue
                if last is not None and t <= last: continue
                last = t; n += 1
                yield t, o, h, l, c
        stats[os.path.basename(z)] = n
    hd_rows.stats = stats

def csv_rows(paths):
    """Yield (ny_naive_datetime, o, h, l, c) from desk CSVs (Datetime in UTC with +00:00), merged, sorted, de-duplicated."""
    rows = {}
    for p in paths:
        with open(p, newline='') as f:
            for r in csv.reader(f):
                try:
                    t = dt.datetime.fromisoformat(r[0].strip().replace('Z', '+00:00'))
                    o, h, l, c = (float(x) for x in r[1:5])
                except (ValueError, IndexError):
                    continue
                if t.tzinfo is not None: t = t.astimezone(UTC).replace(tzinfo=None)
                if o != o or c != c: continue
                rows.setdefault(t, (o, h, l, c))   # first file wins on a duplicate stamp
    for t in sorted(rows):
        yield (utc_to_ny(t),) + rows[t]

# ---------- sessions ----------
def sessions(rows, step):
    """Group bars into futures sessions (18:00 ET opens the next day's session). Yields dicts per session date."""
    cur = None; bars = []
    for t, o, h, l, c in rows:
        m = t.hour * 60 + t.minute
        sd = (t + dt.timedelta(days=1)).date() if m >= 1080 else t.date()
        if sd != cur:
            if cur is not None and bars: yield cur, bars
            cur, bars = sd, []
        bars.append((m if m < 1080 else m - 1440, o, h, l, c))   # minutes relative to midnight of the session date (evening < 0)
    if cur is not None and bars: yield cur, bars

def rth5(bars, step):
    """78 regular-session 5-min bars (9:30-15:55 starts) or None. From 1-min (step 1) or 5-min (step 5) bars."""
    if step == 5:
        x = [b for b in bars if 570 <= b[0] < 960]
        if len(x) != 78 or x[0][0] != 570: return None
        return [b[1] for b in x], [b[2] for b in x], [b[3] for b in x], [b[4] for b in x]
    buck = {}
    for m, o, h, l, c in bars:
        if 570 <= m < 960:
            k = m - m % 5; b = buck.get(k)
            if b is None: buck[k] = [o, h, l, c]
            else: b[1] = max(b[1], h); b[2] = min(b[2], l); b[3] = c
    if len(buck) != 78: return None
    ks = sorted(buck)
    return [buck[k][0] for k in ks], [buck[k][1] for k in ks], [buck[k][2] for k in ks], [buck[k][3] for k in ks]

def sim5(O, H, L, C, side, sd):
    """macexport/export_books.orb_h trade loop (book A backtest), stop = trail = sd. Returns (g, entry) or None."""
    lvl = H[0] if side > 0 else L[0]; px = None
    for j in range(1, 77):
        if px is None:
            if (side > 0 and H[j] > lvl) or (side < 0 and L[j] < lvl):
                px = max(O[j], lvl) if side > 0 else min(O[j], lvl); st = px - side * sd; best = px
            else: continue
        if (side > 0 and L[j] <= st) or (side < 0 and H[j] >= st): ex = st; break
        best = max(best, H[j]) if side > 0 else min(best, L[j]); ns = best - side * sd
        if (ns - st) * side > 0: st = ns
    else:
        if px is None: return None
        ex = O[77]
    return side * (ex - px) / sd, px

def sim1(bars, side, orh, orl, sd):
    """trader.py fut() on 1-minute bars (live engine). Returns (g incl. 2 ticks, entry) or None."""
    pos = False; px = st = best = ex = None; lastc = None
    for m, o, h, l, c in bars:
        if m < 575 or m >= 960: continue
        lastc = c
        if pos:
            if m >= 955: ex = o - side * TICK; break
            if side > 0 and l <= st: ex = min(o, st) - TICK; break
            if side < 0 and h >= st: ex = max(o, st) + TICK; break
            best = max(best, h) if side > 0 else min(best, l); ns = best - side * sd
            if (ns - st) * side > 0: st = ns
            continue
        if m >= 925: continue
        if side > 0 and h > orh: px = max(o, orh + TICK) + TICK
        elif side < 0 and l < orl: px = min(o, orl - TICK) - TICK
        else: continue
        pos = True; st = px - side * sd; best = px
    if not pos: return None
    if ex is None: ex = lastc - side * TICK
    return side * (ex - px) / sd, px

def run(src, rows, step, want_c):
    """One pass over a source. Returns {'A': [...], 'B': [...], 'C': [...]} plus per-day stop-size info."""
    out = {'A': [], 'B': [], 'C': []}; info = []
    rth_rng = deque(maxlen=14); fs_tr = deque(maxlen=14); rth_close = None; fs_close = None; prev_rth_close = None
    nsess = 0; mins = []
    for sd_, bars in sessions(rows, step):
        if sd_.weekday() >= 5: continue
        nsess += 1; mins.append(len(bars))
        hi = max(b[2] for b in bars); lo = min(b[3] for b in bars); cl = None
        for b in bars:
            if b[0] < 1020: cl = b[4]                       # last price before 17:00
        full_ok = len(bars) >= (600 if step == 1 else 120)
        r5 = rth5(bars, step)
        if r5 is not None:
            O, H, L, C = r5; pc = prev_rth_close
            atr_r = sum(rth_rng) / 14 if len(rth_rng) == 14 else None
            atr_f = sum(fs_tr) / 14 if len(fs_tr) == 14 else None
            side = (C[0] > O[0]) - (C[0] < O[0])
            if pc and side and (O[0] - pc) * side >= 0:
                gap = round((O[0] - pc) / pc * 100, 3); d = str(sd_)
                if atr_r:
                    r = sim5(O, H, L, C, side, 0.5 * atr_r)
                    if r: out['A'].append([d, side, round(r[0], 4), round(0.5 * atr_r, 3), round(r[1], 2), gap])
                if atr_f:
                    r = sim5(O, H, L, C, side, 0.5 * atr_f)
                    if r: out['B'].append([d, side, round(r[0], 4), round(0.5 * atr_f, 3), round(r[1], 2), gap])
                    if want_c and step == 1:
                        f5 = [b for b in bars if 570 <= b[0] < 575]
                        if len(f5) >= 3:
                            s1 = (f5[-1][4] > f5[0][1]) - (f5[-1][4] < f5[0][1])
                            if s1 == side:   # the engine's 1-min direction equals the 5-min bar's (same open and close)
                                orh = max(b[2] for b in f5); orl = min(b[3] for b in f5)
                                r = sim1(bars, side, orh, orl, max(0.5 * atr_f, 4 * TICK))
                                if r: out['C'].append([d, side, round(r[0], 4), round(max(0.5 * atr_f, 4 * TICK), 3), round(r[1], 2), gap])
                if atr_r and atr_f: info.append([str(sd_), round(atr_f / atr_r, 3), round(atr_f / O[0] * 100, 3), round(atr_r / O[0] * 100, 3)])
            rth_rng.append(max(H) - min(L)); prev_rth_close = C[-1]
        if full_ok and cl is not None:
            if fs_close is not None: fs_tr.append(max(hi - lo, abs(hi - fs_close), abs(lo - fs_close)))
            fs_close = cl
    mins.sort()
    return out, info, dict(sessions=nsess, median_bars_per_session=mins[len(mins) // 2] if mins else 0)

def summarize(name, out, info):
    print('== %s' % name)
    for v in ('A', 'B', 'C'):
        rows = out[v]
        if not rows: continue
        by = {}
        for r in rows: by.setdefault(r[0][:4], []).append(r[2])
        print('  rule %s: %d trades, %s .. %s | mean g by year: %s' % (v, len(rows), rows[0][0], rows[-1][0],
              ' '.join('%s %+.3f(%d)' % (y, sum(g) / len(g), len(g)) for y, g in sorted(by.items()))))
    if info:
        by = {}
        for d, ratio, fpct, rpct in info: by.setdefault(d[:4], []).append((ratio, fpct, rpct))
        print('  stop-size ratio 24h-true-range / day-session range (median by year): ' +
              ' '.join('%s %.2f' % (y, sorted(x[0] for x in v)[len(v) // 2]) for y, v in sorted(by.items())))

def main():
    zdir, outp = sys.argv[1], sys.argv[2]; dirs = sys.argv[3:]
    t0 = time.time(); res = dict(at=time.strftime('%Y-%m-%d %H:%M'), note=__doc__.split('\n')[0], sources={})
    def find(name):
        for d in dirs:
            p = os.path.join(os.path.expanduser(d), name)
            if os.path.exists(p): return p
        return None
    # 1) HistData NSX 1-min, 24h
    if glob.glob(os.path.join(zdir, 'NSXUSD_*.zip')):
        out, info, meta = run('NSX', hd_rows(zdir), 1, True)
        meta['files'] = getattr(hd_rows, 'stats', {})
        res['sources']['NSX'] = dict(meta=meta, info=info, **out); summarize('NSX (HistData 1-min, 24h)', out, info); print('  ', meta)
    # 2) real futures, 5-min (24h)
    for name, files in (('NQ', ['yf5m_NQ.csv', 'NQF_5m.csv']), ('MNQ', ['yf5m_MNQ.csv', 'fut5m_MNQ.csv', 'MNQF_5m.csv'])):
        paths = [p for p in (find(f) for f in files) if p]
        if not paths: print('== %s: no files found' % name); continue
        out, info, meta = run(name, csv_rows(paths), 5, False); meta['files'] = paths
        res['sources'][name] = dict(meta=meta, info=info, **out); summarize('%s real futures 5-min %s' % (name, [os.path.basename(p) for p in paths]), out, info); print('  ', meta)
    # 3) real futures 1-min for rule C (live engine), stop from the 5-min file's 24h sessions
    p1, p5 = find('NQF_1m.csv'), [p for p in (find('yf5m_NQ.csv'), find('NQF_5m.csv')) if p]
    if p1 and p5:
        # build the 24h ATR by session date from 5-min bars, then walk the 1-min days with that ATR
        fs = {}; trq = deque(maxlen=14); fcl = None
        for sd_, bars in sessions(csv_rows(p5), 5):
            if sd_.weekday() >= 5 or len(bars) < 120: continue
            fs[sd_] = sum(trq) / 14 if len(trq) == 14 else None
            hi = max(b[2] for b in bars); lo = min(b[3] for b in bars); cl = [b[4] for b in bars if b[0] < 1020][-1]
            if fcl is not None: trq.append(max(hi - lo, abs(hi - fcl), abs(lo - fcl)))
            fcl = cl
        rowsC = []; prc = None
        for sd_, bars in sessions(csv_rows([p1]), 1):
            r5 = rth5(bars, 1)
            if r5 is None or sd_.weekday() >= 5: continue
            O, H, L, C = r5; side = (C[0] > O[0]) - (C[0] < O[0]); a = fs.get(sd_)
            if prc and a and side and (O[0] - prc) * side >= 0:
                f5 = [b for b in bars if 570 <= b[0] < 575]
                r = sim1(bars, side, max(b[2] for b in f5), min(b[3] for b in f5), max(0.5 * a, 4 * TICK))
                if r: rowsC.append([str(sd_), side, round(r[0], 4), round(0.5 * a, 3), round(r[1], 2), round((O[0] - prc) / prc * 100, 3)])
            prc = C[-1]
        res['sources']['NQ_1m'] = dict(meta=dict(files=[p1] + p5), C=rowsC)
        print('== NQ real futures 1-min, rule C (live engine): %d trades %s' % (len(rowsC), [r[:3] for r in rowsC]))
    # 4) QQQ 5-min (rule A only: the desk's proxy for 2024-26)
    q = find('QQQ.csv')
    if q:
        out, info, meta = run('QQQ', csv_rows([q]), 5, False); out['B'] = []; meta['files'] = [q]
        res['sources']['QQQ'] = dict(meta=meta, A=out['A']); summarize('QQQ 5-min (rule A)', out, [])
    # 5) overlap table: the real-futures window, every source side by side
    src = res['sources']; keys = [(s, v) for s in ('QQQ', 'NSX', 'NQ', 'MNQ', 'NQ_1m') for v in ('A', 'B', 'C') if s in src and src[s].get(v)]
    days = sorted({r[0] for s, v in keys if s in ('NQ', 'MNQ') for r in src[s][v]})
    if days:
        print('== Overlap, real-futures window (g = R before costs; - = no trade that day)')
        print('date       ' + ' '.join('%9s' % ('%s/%s' % kv) for kv in keys))
        idx = {kv: {r[0]: r for r in src[kv[0]][kv[1]]} for kv in keys}
        for d in days:
            print(d + ' ' + ' '.join('%9s' % (('%+d %+.2f' % (idx[kv][d][1], idx[kv][d][2])) if d in idx[kv] else '-') for kv in keys))
    res['run_seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(outp, 'w'), separators=(',', ':'))
    print('wrote %s in %.0f s' % (outp, time.time() - t0))

if __name__ == '__main__':
    main()
