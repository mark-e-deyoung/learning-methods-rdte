# Protocol 02 • changing preferences

Freeze before execution. This is a simulator experiment. No real user, model, provider or delivery claims. No external inference. No tuning after the primary run. Archive failed trials and distinguish harness repairs.

## Contradiction and design

Remembering improves sample efficiency but stale answers can lock in mistakes. Separate memory by time and test discarding older evidence at a known boundary. Improving identification can increase incorrect commitments. Require unanimous predictions from minimum-error rules and charge for mistakes. A fully informed oracle and abstention are reference controls.

## Paired factorial

Use 8,192 independently seeded pseudorandom blocks derived from this protocol commit and the block number. Cross question selection (uniform or balanced), memory (all or reset after four answers), noise (0 or 10% independent sign flips), and drift (stable or uniformly different rule after four answers). All 16 cells share the same exogenous draws in a block. Randomize cell order. Eight independent menus each offer four distinct binary four-attribute differences in {-1,+1}^4. A hidden preference selects one field and direction from eight equally likely rules. The learner knows that family. Each step selects a question using only the menu and past responses. Balanced minimizes absolute vote margin among current minimum-error rules, first option breaks ties. Random uses a common uniform option. Record the observed sign and update per-rule mismatch counts.

Evaluate on all 16 possible differences under the final rule. Return a sign only if all minimum-error rules agree. Score +1 correct, 0 referral, -1 wrong. The exhaustive evaluation tests policy recovery, including possible repeat questions. Only blocks are independent. Compare all cells against known answers. Assert decision conservation, optimal oracle utility 1, all-rule abstention utility 0, and invariance to a common additive shift of mismatch counts. Repeat from scratch and require identical per-block outputs. Missing or duplicate cells invalidate the run.

## Primary inference

Within each block average balanced minus uniform utility over the eight equally weighted memory, noise and drift scenarios. This paired contrast lies in [-2,2]. The sole confirmatory screen requires the mean minus sqrt(8 ln(20)/8192) to exceed 0.05. This one-sided 95% Hoeffding rule has at least 80% power at true advantage 0.15 under independent simulation draws (0.05 + sqrt(8 ln(20)/8192) + sqrt(8 ln(5)/8192) < 0.15). All cell rates and interaction contrasts are descriptive. No early stopping or deletion of misses. Any incorrect commitments exclude autonomous deployment regardless of the statistical result.

## Execution

Run four disjoint equal shards on standard public Ubuntu runners. Retain the block scores and exact source revision. Verify aggregation from the block rows. Re-running the same revision is a repeatability check, never additional sample size. Manual dispatch only. A new run creates a separate artifact and consumes compute that cannot be undone. No persistent policy changes. Retire by disabling the workflow or reverting the experiment. Blind human evaluation and independent replication remain separate gates.
