# Part E (runner job). Written 2026-12-20 18:10 ET before the job was built or run. Fixed parameters.
E1 Gold-silver ratio fade, COMEX day (market-neutral, 1 MGC vs 1 SIL, roughly dollar-neutral): 5-min bars 08:30-13:25 ET.
   z = (ln(XAU/XAG) now - ln at 08:30) / s, s = std of the daily 08:30->13:25 change of ln ratio over the prior 60 sessions.
   First time |z| >= 1.5 between 09:30 and 12:00: sell the rich metal, buy the cheap one. Exit when z crosses 0, at |z| >= 3
   (stop, R = 1.5 s), or at 13:20. Cost: 4 legs x 0.02% (2x). Idea: metals pairs revert intraday (pairs-trading literature);
   the desk's Nasdaq/S&P spread fade failed, gold/silver is a different pair.
E2 Gold London-open breakout: range = 18:00-02:59 ET (>= 400 minutes of quotes); first 1-min break 03:00-07:30 -> trade
   (both sides in one bar: none), stop a = other side of the range / b = 0.5 x 14-day 18:00-08:15 range trailing, flat 08:15.
   F4 tested the euro London breakout (failed); gold at the London open was never run. Pick a/b on fit.
Bar as parts B-D (positive at 2x cost in 2022-23, 2024, 2025-26; null >= 90% for E2; N + pick beats N on pass % and EV every
held-out period at Lucid Daily and Flex). Fit 2010-21.
