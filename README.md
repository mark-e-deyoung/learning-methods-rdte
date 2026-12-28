# Learning methods lab

[Preference acquisition results](results-01/README.md) · [Frozen protocol](preference-lab/protocol.md) · [Optional free model interviews](interviews/README.md)

## Synthetic telemetry experiment

Can observations teach a reusable check? A small controlled exercise compares classification methods. The lab runs without access to any production services. All examples are generated locally from bits.

## Task

Round 3 wraps the same model input in Qwen chat delimiters and requests a single digit. The corpus and scoring from round 2 are unchanged. This measures sensitivity to prompt presentation. Round 2 holds back one single-fault class per seed. The new offline variant uses an unseen pair of context values and forbids model calls. The model-only methods refer all cases in this phase. This is a fallback score, not a model score.

Six binary flags mark inconsistencies in count, format, order, labels, digest and age. Two irrelevant bits test whether a learner relies on context. Clean observations are accepted. A single flag calls for a corresponding diagnostic. Multiple flags require referral. Each seed has 28 training rows and 21 evaluation rows including seven unseen pairs, one triple and six instances of the withheld singleton. Familiar patterns can overlap training. Repeat uses the same rows. Only verified exact matches survive in arm 12. The three seeds are 17, 47 and 83.

## Read the scorecard

The public workflow runs three standard Linux jobs in parallel and retains CSV artifacts for seven days. The fit cost is recorded once per arm and seed. Per-row timings cover classification only. Model startup, runner scheduling and downloads are excluded. Compare correctness, false acceptance, inappropriate actions, referrals and calls before latency. Aggregate rows by phase and arm. Each should have 63 decisions. Repeated observations are correlated. Never interpret the repeat as a separate holdout.

| Arm | Operation |
|---|---|
| 0 | Always accept, negative control |
| 1 | Fixed partial checklist with referral |
| 2 | Nearest observed example by Hamming distance |
| 3 | Partial checklist then nearest example |
| 4 | Smoothed Bernoulli naive Bayes |
| 5 | One local model with explicit decision instructions |
| 6 | Same model with additional labeled examples |
| 7 | Exact observation lookup |
| 8 | Exhaustive search for a minimal consistent projection |
| 9 | Agreement between projection and Bayes or referral |
| 10 | Eliminate projections contradicted by observed examples |
| 11 | Mutate feature masks and retain accurate short masks |
| 12 | Projection with model escalation on referral and verified exact caching |
| 13 | Explicit complete contract encoded as a dispatch table, a reference ceiling |

These are mechanism comparisons. The learned projections retain decisions for observed keys and refer on unseen keys. This favors them on the unseen compound faults where referral is correct. The model sees the classification policy explicitly. The search arms receive labeled examples. Compare within method families and account for different information access. This exercise cannot establish autonomous debugging or repair ability.

The model job uses Qwen2.5-Coder-0.5B-Instruct Q4_K_M via llama.cpp and constrains outputs to one digit. It never executes generated text. Only the hybrid may reuse verified decisions during the repeat. A recurring model call on that pass represents incomplete conversion. There is no model training.

## Reproduce

Run `python3 compare.py classic` or `python3 compare.py induction` in this directory with Python 3.11 or later. Each run replaces results.csv in its own scratch directory. The model job includes the runtime download and startup steps in the workflow. Upstream files are verified by SHA-256 before use. The task is a synthetic screening exercise, with no external user data.
