# Part G: smaller red days for book N, give-back exits (runner job). Written 2026-12-22 21:40 UTC before any run.
Ask (adrian 12-22): fewer and smaller red days. Today's MES short reached +0.34R and closed -0.16R.
Same entries as book N rule A on HistData NSX 2010-26 (as part M). Fixed rules:
 M0 baseline | G1 stop to entry once +0.3R | G2 stop to entry once +0.5R
 G3 once best >= +0.5R, stop at entry + half the best gain (if tighter than N's trail)
 G4 trail distance shrinks from 1R (0.5 ATR) to 0.5R once best >= +0.3R
Report: share of losing trades, mean loss, mean R at 2x cost by period, Lucid Daily / Flex pass % and EV.
Pick: highest Lucid Daily pass % on fit 2015-21. Adopt only if it beats M0 on pass % AND EV in 2022-23, 2024, 2025-26 at both firms.
Not retested (already killed): chop/quiet-day skip filters (regime/), 2R/3R targets, breakeven at +1R (= N's trail), 12:00 time stop (part M).

Robustness check, added 2026-12-22 21:50 UTC after the 5-min result (G1 fit pick, failed 2024 and 2025-26 EV): the 5-min sim lets
the entry bar's high set the breakeven, which can come before the entry. Rerun M0 and G1 walking 1-minute bars after entry
(same entry day/side/level/stop as rule A; on the entry minute only its close counts). This checks the 5-min result; it is not a new pick.
