# New edges round 3, part C (runner job). Written 2026-12-20 17:45 ET before the job was built or run.
Source (practitioner): cemarketsolutions.com "Overnight high/low breakout" NQ 2024-26: 467 trades in 2 years, +12.5 NQ points per
trade gross (long side +22.5, short +1.4), no costs, no out-of-sample. Same site lists a prior-day-high breakout. Neither is in
the desk graveyard (F3 traded breakouts during the night; this trades the day-session break of the night range).
Data: HistData 1-min NSX (NQ), SPX (ES), XAU (GC) 2010-26. Costs 0.02%/side (2x, decisions).

Rules (day session NQ/ES 09:30-16:00, entries until 15:25, flat 15:55; gold COMEX 08:20-13:30, entries until 13:00, flat 13:25):
 C1 night-range break: range = 18:00 to session open (>= 300 minutes of quotes). Day must open strictly inside the range.
    First 1-min bar that trades above the high -> long at max(open, high); below the low -> short; both in one bar -> no trade.
 C2 prior-day-range break: range = prior day session high/low, same entry logic.
 Stop a: the other side of the range, no trail, flat at the end. Stop b: 0.5 x 14-day session range, trailing (book N style).
 On the entry bar only its close can stop. 12 rules: {C1,C2} x {NQ,ES,GC} x {a,b}.
Pick per family: highest mean R at 2x cost on 2010-21, n >= 200.
Bar (same as part B): positive mean R at 2x in 2022-23, 2024, 2025-26; random-direction null >= 90% over 2022-26;
N + pick beats N alone on pass % AND EV in each held-out period at Lucid Daily and Lucid Flex (rule A N from the part B batch).
No retuning after results.
