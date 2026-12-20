# Part M: book N trade management and a gap filter (runner job). Written 2026-12-20 15:45 ET-equivalent (20:45 UTC) before any run.
Same entries as book N rule A (5-min bars, first bar sets side, gap-agreement skip, stop/trail 0.5 x 14-day RTH range) on HistData
NSX 2010-26. Only the exit or the day filter changes. Fixed parameters:
 M0 baseline (N rule A as tested)            M1 target +2R, else trail as N        M2 target +3R, else trail as N
 M3 stop to breakeven once +1R, trail as N    M4 time stop: flat at 12:00 if the trade is below +0.5R then
 M5 trail widens to 1.0 x ATR/2-units (2R distance) once +1R      M6 no trail: fixed stop, flat 15:55
 M7 gap filter: skip days whose |gap| is below the 33rd percentile of the prior 250 days' |gap| (N exits)
Why: the Lucid eval and funded rules are path-dependent (trailing $2,000 floor, 40% consistency), so exits that change the shape
of N's wins may change pass rate and EV even at similar R per trade. M7 follows the lab's slice (big-gap third +0.077R vs small
+0.013R) but is fixed here before testing on this data, so it is only an honest test in 2010-14 and as a pass-rate test.
Pick: highest Lucid Daily (EOD) pass % on fit 2015-21 (boost conventions: $350, 1 MNQ to $700, $1.50/side, keep-alive, news days out).
Adopt only if the pick beats M0 on pass % AND EV in 2022-23, 2024, 2025-26 at Lucid Daily AND Lucid Flex. Also shown: R per trade
at 2x cost 2010-14 (never used in any desk fit) for every rule.
