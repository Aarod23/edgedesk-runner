"""Part E (E_PREREG.md). Research only. usage: python3 export_e.py ZIPDIR OUT.json"""
import sys, os, json, time, math
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import realfut_n as R
from export_d import bucket, walk
def sess(zdir, pair): return {str(d): b for d, b in R.sessions(R.hd_rows(zdir, pair), 1) if d.weekday() < 5}
def e1(g, s):
    rows = []; hist = deque(maxlen=60); C2 = 2 * 4 * 0.0002
    for d in sorted(set(g) & set(s)):
        a = {b[0]: b[4] for b in bucket(g[d], 510, 805, 5)}; b_ = {b[0]: b[4] for b in bucket(s[d], 510, 805, 5)}
        ks = [k for k in sorted(a) if k in b_]
        if len(ks) < 50 or ks[0] != 510 or ks[-1] < 800: continue
        lr = {k: math.log(a[k] / b_[k]) for k in ks}; base = lr[510]
        if len(hist) == 60:
            sd = (sum((x - sum(hist) / 60) ** 2 for x in hist) / 59) ** 0.5
            if sd <= 0: hist.append(lr[ks[-1]] - base); continue
            for k in ks:
                if k < 570 or k > 720: continue
                z = (lr[k] - base) / sd
                if abs(z) >= 1.5:
                    side = -1 if z > 0 else 1; ez = z; xz = None
                    for k2 in ks:
                        if k2 <= k: continue
                        z2 = (lr[k2] - base) / sd
                        if k2 >= 800 or z2 * (1 if z > 0 else -1) <= 0 or abs(z2) >= 3: xz = z2; break
                    if xz is None: xz = (lr[ks[-1]] - base) / sd
                    g_ = side * (xz - ez) / 1.5 - C2 / (1.5 * sd)
                    rows.append([d, side, round(g_, 4), round(-side * (xz - ez) / 1.5 - C2 / (1.5 * sd), 4), round(1.5 * sd, 6), round(a[k], 2)]); break
        hist.append(lr[ks[-1]] - base)
    return rows
def e2(g):
    out = {'E2a': [], 'E2b': []}; rng = deque(maxlen=14)
    for d in sorted(g):
        bars = g[d]; night = [b for b in bars if -360 <= b[0] < 180]; day = [b for b in bars if 180 <= b[0] < 500]
        if len(night) >= 400 and day and len(rng) == 14:
            hi = max(b[2] for b in night); lo = min(b[3] for b in night); o0 = day[0][1]
            if lo < o0 < hi:
                for i, (m, o, h, l, c) in enumerate(day):
                    if m > 450: break
                    up, dn = h > hi, l < lo
                    if up and dn: break
                    if up or dn:
                        side = 1 if up else -1; px = max(o, hi) if up else min(o, lo)
                        seg = [b for b in day[i:] if b[0] < 495] + [b for b in day if b[0] >= 495][:1]
                        for v in 'ab':
                            sd = (px - lo if side > 0 else hi - px) if v == 'a' else 0.5 * sum(rng) / 14
                            if sd <= 0: continue
                            tr = sd if v == 'b' else 1e9
                            gg = walk(seg, 0, side, px, sd, tr) / sd; go = walk(seg, 0, -side, px, sd, tr) / sd
                            out['E2' + v].append([d, side, round(gg, 4), round(go, 4), round(sd, 4), round(px, 3)])
                        break
        allb = [b for b in bars if -360 <= b[0] < 495]
        if allb: rng.append(max(b[2] for b in allb) - min(b[3] for b in allb))
    return out
def main():
    zdir, outp = sys.argv[1], sys.argv[2]; t0 = time.time()
    g = sess(zdir, 'XAUUSD'); s = sess(zdir, 'XAGUSD')
    res = dict(at=time.strftime('%Y-%m-%d %H:%M'), cols=['date', 'side', 'g', 'g_opp', 'sd', 'px'], E1=e1(g, s), **e2(g))
    print({k: len(v) for k, v in res.items() if isinstance(v, list)}, flush=True)
    json.dump(res, open(outp, 'w'), separators=(',', ':')); print('wrote', outp, os.path.getsize(outp), 'bytes in %.0f s' % (time.time() - t0))
if __name__ == '__main__': main()
