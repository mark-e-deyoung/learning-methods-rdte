# Protocol 04 • failed confirmation stress screen

[Protocol](protocol.md) 4ac93d5956257e011d288721b82a34431a117a7a preceded public run 52410936714 at 49102f9884047ed2196ca9ae308b2118180a264b. The run calculated first prompt distributions, checked probability conservation and separately enumerated both complete-observation conditions. Two runs produced identical tables.

The three-of-four rule prompted unnecessarily in 7.71% of stable cases and detected changes on time in 80.39% of switched cases across the four equally weighted conditions. Both primary thresholds failed. With no missing feedback or persistence the respective rates were 2.25% and 94.54%. With 20% missing feedback and persistence 0.5 they were 11.37% and 69.74%.

Do not promote this heuristic. Related observations overstate independent evidence and missing feedback consumes elapsed time. Preserve explicit settings. Test user-initiated corrections separately. These are exact probabilities in a synthetic binary model. There is no human sample.

Run `python3 -I run.py` with assertions enabled to reproduce [screen.json](screen.json).
