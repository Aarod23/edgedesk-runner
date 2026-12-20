"""Part C (newedge/C_PREREG.md): night-range and prior-day-range breakouts. Research only. usage: python3 export_c.py ZIPDIR OUT.json"""
import sys, os, json, time
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import realfut_n as R
MK = {'NQ': ('NSXUSD', 570, 925, 955), 'ES': ('SPXUSD', 570, 925, 955), 'GC': ('XAUUSD', 500, 780, 805)}
def trade(bars, start, last, flat, side, px, sd, trail, i0):
    st = px - side * sd; best = px
    for k in range(i0, len(bars)):
        m, o, h, l, c = bars[k]
        if m >= flat: return side * (o - px) / sd
        if k == i0:
            if (side > 0 and c <= st) or (side < 0 and c >= st): return side * (c - px) / sd
            best = max(best, c) if side > 0 else min(best, c)
        else:
            if (side > 0 and l <= st) or (side < 0 and h >= st): return side * (st - px) / sd
            best = max(best, h) if side > 0 else min(best, l)
        if trail:
            ns = best - side * sd
            if (ns - st) * side > 0: st = ns
    return side * (bars[-1][4] - px) / sd
def run(zdir, mk):
    pair, start, last, flat = MK[mk]; out = {k: [] for k in ('C1a', 'C1b', 'C2a', 'C2b')}
    rng = deque(maxlen=14); prev = None
    for sd_, bars in R.sessions(R.hd_rows(zdir, pair), 1):
        if sd_.weekday() >= 5: continue
        day = [b for b in bars if start <= b[0] < flat + 5]
        if not day or day[0][0] != start: prev = None; continue
        night = [b for b in bars if -360 <= b[0] < start]
        dh = max(b[2] for b in day); dl = min(b[3] for b in day)
        if len(rng) == 14:
            atr = sum(rng) / 14; o0 = day[0][1]; d = str(sd_)
            ranges = {}
            if len(night) >= 300: ranges['C1'] = (max(b[2] for b in night), min(b[3] for b in night))
            if prev: ranges['C2'] = prev
            for fam, (hi, lo) in ranges.items():
                if not (lo < o0 < hi): continue
                for i, (m, o, h, l, c) in enumerate(day):
                    if m > last: break
                    up, dn = h > hi, l < lo
                    if up and dn: break
                    if up or dn:
                        side = 1 if up else -1; px = max(o, hi) if up else min(o, lo)
                        for v in 'ab':
                            sd = (px - lo if side > 0 else hi - px) if v == 'a' else 0.5 * atr
                            if sd <= 0: continue
                            g = trade(day, start, last, flat, side, px, sd, v == 'b', i)
                            go = trade(day, start, last, flat, -side, px, sd, v == 'b', i)
                            out[fam + v].append([d, side, round(g, 4), round(go, 4), round(sd, 4), round(px, 3)])
                        break
        rng.append(dh - dl); prev = (dh, dl)
    return out
def main():
    zdir, outp = sys.argv[1], sys.argv[2]; t0 = time.time(); res = dict(at=time.strftime('%Y-%m-%d %H:%M'), cols=['date', 'side', 'g', 'g_opp', 'sd', 'px'])
    for mk in MK:
        res[mk] = run(zdir, mk); res['files_' + mk] = getattr(R.hd_rows, 'stats', {})
        print(mk, {k: len(v) for k, v in res[mk].items()}, flush=True)
    json.dump(res, open(outp, 'w'), separators=(',', ':')); print('wrote', outp, os.path.getsize(outp), 'bytes in %.0f s' % (time.time() - t0))
if __name__ == '__main__': main()
