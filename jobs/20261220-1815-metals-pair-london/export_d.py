"""Part D (D_PREREG.md). Research only. usage: python3 export_d.py ZIPDIR OUT.json"""
import sys, os, json, time
from collections import deque
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import realfut_n as R
def bucket(bars, a, b, step):
    bk = {}
    for m, o, h, l, c in bars:
        if a <= m < b:
            k = m - (m - a) % step; x = bk.get(k)
            if x is None: bk[k] = [k, o, h, l, c]
            else: x[2] = max(x[2], h); x[3] = min(x[3], l); x[4] = c
    return [bk[k] for k in sorted(bk)]
def walk(bars, i0, side, px, stop0, trail):
    st = px - side * stop0; best = px
    for k in range(i0, len(bars)):
        m, o, h, l, c = bars[k]
        if k == i0:
            if (side > 0 and c <= st) or (side < 0 and c >= st): return side * (c - px)
            best = max(best, c) if side > 0 else min(best, c)
        else:
            if (side > 0 and l <= st) or (side < 0 and h >= st): return side * (st - px)
            best = max(best, h) if side > 0 else min(best, l)
        ns = best - side * trail
        if (ns - st) * side > 0: st = ns
    return side * (bars[-1][4] - px)
def d1(zdir):
    out = {'D1L': [], 'D1S': [], 'PL': [], 'PS': []}; trq = deque(maxlen=20); pc = None
    for sd_, bars in R.sessions(R.hd_rows(zdir, 'XAUUSD'), 1):
        if sd_.weekday() >= 5: continue
        b15 = bucket(bars, 540, 900, 15)
        if len(b15) < 22 or b15[0][0] != 540: continue
        flat = [b for b in b15]; endpx = None
        d = str(sd_)
        if len(trq) == 20:
            a = sum(trq) / 20; s0 = 1.5 * a; tr = 2.0 * a
            # plain long/short benchmark
            for key, side in (('PL', 1), ('PS', -1)):
                g = walk(b15, 0, side, b15[0][1], s0, tr); out[key].append([d, side, round(g / s0, 4), round(-g / s0, 4), round(s0, 4), round(b15[0][1], 3)])
            for key, side in (('D1L', 1), ('D1S', -1)):
                for t in range(1, len(b15) - 1):
                    if b15[t][0] > 870: break
                    lvl = b15[t][2] + 0.25 * a if side > 0 else b15[t][3] - 0.25 * a
                    n = b15[t + 1]
                    if (side > 0 and n[2] > lvl) or (side < 0 and n[3] < lvl):
                        px = max(n[1], lvl) if side > 0 else min(n[1], lvl)
                        g = walk(b15, t + 1, side, px, s0, tr); go = walk(b15, t + 1, -side, px, s0, tr)
                        out[key].append([d, side, round(g / s0, 4), round(go / s0, 4), round(s0, 4), round(px, 3)]); break
        for i, x in enumerate(b15):
            p = b15[i - 1][4] if i else (pc if pc else x[1])
            trq.append(max(x[2] - x[3], abs(x[2] - p), abs(x[3] - p)))
        pc = b15[-1][4]
    return out
def orb(zdir, pair, start, end):
    rows = []; rng = deque(maxlen=14); pc = None; nbar = (end - start) // 5
    for sd_, bars in R.sessions(R.hd_rows(zdir, pair), 1):
        if sd_.weekday() >= 5: continue
        b5 = bucket(bars, start, end, 5)
        if len(b5) != nbar or b5[0][0] != start: continue
        O = [b[1] for b in b5]; H = [b[2] for b in b5]; L = [b[3] for b in b5]; C = [b[4] for b in b5]
        side = (C[0] > O[0]) - (C[0] < O[0])
        if pc and side and (O[0] - pc) * side >= 0 and len(rng) == 14:
            sd = 0.5 * sum(rng) / 14; lvl = H[0] if side > 0 else L[0]; px = None
            for j in range(1, nbar - 1):
                if (side > 0 and H[j] > lvl) or (side < 0 and L[j] < lvl):
                    px = max(O[j], lvl) if side > 0 else min(O[j], lvl); break
            if px is not None:
                sub = [[0, O[k], H[k], L[k], C[k]] for k in range(j, nbar - 1)] + [[0, O[-1], O[-1], O[-1], O[-1]]]
                g = walk(sub, 0, side, px, sd, sd); go = walk(sub, 0, -side, px, sd, sd)
                rows.append([str(sd_), side, round(g / sd, 4), round(go / sd, 4), round(sd, 4), round(px, 3)])
        rng.append(max(H) - min(L)); pc = C[-1]
    return rows
def main():
    zdir, outp = sys.argv[1], sys.argv[2]; t0 = time.time()
    res = dict(at=time.strftime('%Y-%m-%d %H:%M'), cols=['date', 'side', 'g', 'g_opp', 'sd', 'px'])
    res['D1'] = d1(zdir); print('D1', {k: len(v) for k, v in res['D1'].items()}, flush=True)
    res['D2s'] = orb(zdir, 'XAGUSD', 505, 810); print('D2s', len(res['D2s']), flush=True)
    res['D2g'] = orb(zdir, 'XAUUSD', 500, 810); print('D2g', len(res['D2g']), flush=True)
    res['files'] = getattr(R.hd_rows, 'stats', {})
    json.dump(res, open(outp, 'w'), separators=(',', ':')); print('wrote', outp, os.path.getsize(outp), 'bytes in %.0f s' % (time.time() - t0))
if __name__ == '__main__': main()
