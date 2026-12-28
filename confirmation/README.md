# Confirmation 03 • failed primary screen

[Protocol](protocol.md) 454943034b7e2c34aaeb7fbb42d843f2d1e2753f preceded public run 52408918506 at 0e0e8a2a714a8ca675389732b1c92d684d4b8d31. The enumerator and separate state transition calculation agree on each first-prompt distribution. The runner generated the [table](table.csv) twice and compared exact bytes.

At 10% independent observation error the registered two-in-a-row rule prompted unnecessarily in 9.704% of stable sequences. That exceeds the 5% ceiling. Timely detection after the switch was 94.631%, meeting the 90% floor. Both criteria were required. One conflicting observation alone could never trigger this rule. This still leaves too many false prompts over twelve decisions.

The three-of-four rule (code 4) was exploratory. Its false prompt and timely detection probabilities were 2.247% and 94.763%. Test that policy separately under clustered errors, intermittent feedback, multiple scopes and unknown change times. No inferred preference may overwrite an explicit setting. No live users were measured.

Run `python3 -I run.py` from this directory. Rule 0 never asks, rules 1–3 count consecutive contradictions. Timely denotes the first prompt on observations 5 through 8. The stable and switched populations are separate. All threshold decisions use exact integer counts with denominator 100^12 before decimal display.
