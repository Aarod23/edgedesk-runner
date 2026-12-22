"""Part G robustness: M0 vs G1 on 1-minute bars after entry. Research only. usage: python3 export_g1m.py ZIPDIR OUT.json"""
import sys, os, json, time
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import realfut_n as R
def walk(mins, side, px, sd, mode):
    st = px - side * sd; best = px
    for k, (m, o, h, l, c) in enumerate(mins):
        if m >= 955: return side * (o - px) / sd
        if k == 0:
            if (side > 0 and c <= st) or (side < 0 and c >= st): return side * (c - px) / sd
            best = max(best, c) if side > 0 else min(best, c)
        else:
            if (side > 0 and l <= st) or (side < 0 and h >= st): return side * (st - px) / sd
            best = max(best, h) if side > 0 else min(best, l)
        gain = side * (best - px)
        if mode == 'G1' and gain >= 0.3 * sd and (px - st) * side > 0: st = px
        ns = best - side * sd
        if (ns - st) * side > 0: st = ns
    return side * (mins[-1][4] - px) / sd
def main():
    zdir, outp = sys.argv[1], sys.argv[2]; out = {'M0': [], 'G1': []}; rth = deque(maxlen=14); pc = None
    for sd_, bars in R.sessions(R.hd_rows(zdir, 'NSXUSD'), 1):
        if sd_.weekday() >= 5: continue
        r5 = R.rth5(bars, 1)
        if r5 is None: continue
        O, H, L, C = r5; side = (C[0] > O[0]) - (C[0] < O[0])
        if pc and side and (O[0] - pc) * side >= 0 and len(rth) == 14:
            sd = 0.5 * sum(rth) / 14; lvl = H[0] if side > 0 else L[0]
            mins = [b for b in bars if 575 <= b[0] < 960]
            for i, (m, o, h, l, c) in enumerate(mins):
                if m >= 955: break
                if (side > 0 and h > lvl) or (side < 0 and l < lvl):
                    px = max(o, lvl) if side > 0 else min(o, lvl)
                    for mode in out: out[mode].append([str(sd_), side, round(walk(mins[i:], side, px, sd, mode), 4), round(sd, 3), round(px, 2)])
                    break
        rth.append(max(H) - min(L)); pc = C[-1]
    json.dump(dict(cols=['date', 'side', 'g', 'sd', 'px'], **out), open(outp, 'w'), separators=(',', ':')); print({k: len(v) for k, v in out.items()})
if __name__ == '__main__': main()
