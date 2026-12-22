"""Part G (G_PREREG.md), built on part M. Research only. usage: python3 export_m.py ZIPDIR OUT.json"""
import sys, os, json, time
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import realfut_n as R
def sim(O, H, L, C, side, sd, mode):
    lvl = H[0] if side > 0 else L[0]; px = None
    for j in range(1, 77):
        if px is None:
            if (side > 0 and H[j] > lvl) or (side < 0 and L[j] < lvl):
                px = max(O[j], lvl) if side > 0 else min(O[j], lvl); st = px - side * sd; best = px; tr = sd; be = False
            else: continue
        if mode == 'M4' and j == 30 and side * (O[j] - px) < 0.5 * sd: return side * (O[j] - px) / sd, px   # 12:00 bar open
        if (side > 0 and L[j] <= st) or (side < 0 and H[j] >= st): return side * (st - px) / sd, px
        tgt = {'M1': 2, 'M2': 3}.get(mode)
        if tgt and side * ((H[j] if side > 0 else L[j]) - px) >= tgt * sd: return float(tgt), px
        best = max(best, H[j]) if side > 0 else min(best, L[j]); gain = side * (best - px)
        if mode == 'M3' and gain >= sd and not be: be = True; st = px if (px - st) * side > 0 else st
        if mode == 'M5' and gain >= sd: tr = 2 * sd
        if mode in ('G1', 'G2') and gain >= (0.3 if mode == 'G1' else 0.5) * sd and (px - st) * side > 0: st = px
        if mode == 'G3' and gain >= 0.5 * sd:
            lk = px + side * 0.5 * gain
            if (lk - st) * side > 0: st = lk
        if mode == 'G4' and gain >= 0.3 * sd: tr = 0.5 * sd
        if mode != 'M6':
            ns = best - side * tr
            if (ns - st) * side > 0: st = ns
    if px is None: return None
    return side * (O[77] - px) / sd, px
def main():
    zdir, outp = sys.argv[1], sys.argv[2]; t0 = time.time(); out = {m: [] for m in ('M0', 'G1', 'G2', 'G3', 'G4')}
    rth = deque(maxlen=14); pc = None; gaps = deque(maxlen=250)
    for sd_, bars in R.sessions(R.hd_rows(zdir, 'NSXUSD'), 1):
        if sd_.weekday() >= 5: continue
        r5 = R.rth5(bars, 1)
        if r5 is None: continue
        O, H, L, C = r5; side = (C[0] > O[0]) - (C[0] < O[0]); d = str(sd_)
        gap = abs(O[0] - pc) / pc if pc else None
        if pc and side and (O[0] - pc) * side >= 0 and len(rth) == 14:
            sd = 0.5 * sum(rth) / 14
            for m in ('M0', 'G1', 'G2', 'G3', 'G4'):
                r = sim(O, H, L, C, side, sd, m)
                if r: out[m].append([d, side, round(r[0], 4), round(sd, 3), round(r[1], 2)])
        if gap is not None: gaps.append(gap)
        rth.append(max(H) - min(L)); pc = C[-1]
    res = dict(at=time.strftime('%Y-%m-%d %H:%M'), cols=['date', 'side', 'g', 'sd', 'px'], files=getattr(R.hd_rows, 'stats', {}), **out)
    print({k: len(v) for k, v in out.items()}); json.dump(res, open(outp, 'w'), separators=(',', ':')); print('wrote', outp, 'in %.0f s' % (time.time() - t0))
if __name__ == '__main__': main()
