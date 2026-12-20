# New edges round 3, part D (runner job). Written 2026-12-20 18:00 ET before the job was built or run. Fixed parameters, no grid.
D1 Gold day-session volatility breakout (idea: algotr.substack "robust gold strategy", GC 15-min, long-only, since 2002; its exact
   parameters are paywalled, so the desk sets its own here). 15-min bars 09:00-15:00 ET on HistData XAU. ATR15 = mean true range of
   the last 20 day-session 15-min bars. After each bar from 09:15 to 14:30: buy stop at its high + 0.25 x ATR15 for the next bar
   (D1L) / sell stop at its low - 0.25 x ATR15 (D1S). One trade a day. Stop 1.5 x ATR15, trailing 2 x ATR15 from the best price,
   flat at 15:00. R unit = 1.5 x ATR15.
   Extra bar for D1L: must beat a plain long (09:00 open, same stop/trail, flat 15:00, every day) in fit and every held-out period;
   D1S must beat a plain short the same way.
D2 Silver opening-range breakout: book N's exact rule (first 5-min bar sets the side, skip if the gap points the other way,
   enter on a break of that bar, stop = trail = 0.5 x 14-day session range, flat 5 minutes before the end) on HistData XAG at the
   COMEX open 08:25-13:30 (D2s). Gold at 08:20 (D2g) is run only as a reference (gold ORB is already in the graveyard).
Pick: D1 = better of D1L/D1S on 2010-21 mean R at 2x; D2 = D2s. Bar as parts B/C (positive every held-out period at 2x,
null >= 90% where defined, N + pick beats N on pass % and EV in every held-out period at Lucid Daily and Flex).
Costs 0.02%/side (gold, silver). Silver micro (SIL, 1,000 oz) $1,000 per $1 move; gold micro (MGC) $10 per $1.
