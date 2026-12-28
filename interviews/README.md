# Free reasoning interviews

This optional, separately scored workflow follows successful preference acquisition or synthetic telemetry runs on main or a manual dispatch from main. It never consumes artifacts from a triggering run. Only generated integer puzzles are sent. It retains only normalized integer answers and bounded diagnostics from replies. Put an optional dedicated zero-spend OpenRouter key in the OPENROUTER_API_KEY Actions secret. Without one it discovers free reasoning models and records NOT_RUN_NO_KEY.

The exporter reads the two archived runs and up to twelve recent successful main runs with available receipts. The queue uses only the current token budget. It prioritizes a model with a prior pass, pauses missed or blind-ready tasks, and samples a second publisher when possible. This rolling view pools the same rubric across harness revisions for exploration only. The configured actor receipts keep exact builds distinct. Each run samples up to two publisher IDs from live reasoning-capable :free models with zero published prices. Only direct named routes are eligible. No paid fallback or retry. At most four requests, five seconds between calls. A service failure, inconsistent model identity or missing/nonzero cost stops the lane. An unavailable service is not evidence against model ability.

One batch per task tests eight synthetic cases. Question selection tests balanced queries. Preference compilation identifies a deterministic signed field rule. Each has a separate exact-match screen requiring all eight valid decisions. Invalid answers, truncated completions and missed decisions cannot pass. Generate the same puzzles from the decimal run ID and the task name using exam() at the workflow revision. Catalog membership may change.

A screen pass is evidence for one task, prompt version and batch only. It never changes production routing. Repeat on new seeds and use independent blind tasks before promotion. Local deterministic checks and the main campaign remain available when this lane cannot run.

## Model Spelunker qualification

Download the `model-spelunker-qualification` artifact for the configured-actor v1 packages. Each attempt has its own directory. Point the importer at `actor-profile.json`, `task/task.json` and `run-receipt.json`. The package also contains the exact generated fixture, standalone verifier, candidate metadata and evidence. The source commit identifies the interview code and runner definition. The package digest binds the generated files. The archive is generated at the export workflow revision. Run IDs use the source batch clock, Actions run ID and attempt ordinal. Elapsed times measure individual API calls.

From a package directory run `python3 task/verify.py --self-test` and, where a candidate exists, `python3 task/verify.py candidate`. The independent verifier scores only normalized integer arrays. The two original runs kept summary scores. Those attempts have no recoverable answer files. The exit codes in the adapter describe the interview outcome, not native subprocess measurements. Missing or interrupted calls carry execution errors so they remain incomplete on import. A completed incorrect answer is a semantic failure. No paid route, whole-agent capability, or production placement is inferred.

The workflow checks all three schemas from SemperSupra/model-spelunker revision `01f044a2c9b010b0295492edaf5906745d2156d5`. It rechecks digests and verifier behavior. Inspect `sources/` for the raw score receipts and `stages.json` for triage. If validation fails, preserve the original interviews artifact and repair the exporter offline. Disabling the workflow stops interviews.

## Token budget trial

After three responses terminated at the 1,600-token ceiling, the next exploratory series uses 4,096 tokens for each completion. Keep the same eight-case rubric and request ceiling. Each run uses fresh puzzles. Compare budgets descriptively only. Report the earlier series in stages-1600.json and the new one in stages.json. Never combine these for promotion.

## Compare runs

Download the interviews artifact from each trusted run into its own directory before 30-day expiry. Run `python3 interviews/report.py run-*/interviews.json` from the repository root. Supply all receipts for the same rubric and model era. The report checks prompt hashes and score consistency and counts distinct prompts per model ID and task. Duplicate prompts add no credit. A provider can change weights behind a name, so begin a fresh series on known model revisions.

Three distinct perfect batches with no observed miss flag a candidate for independent blind testing. This is a workload triage heuristic. Even three passes leave uncertainty about future performance. Incomplete and malformed answers count as misses. Transport, identity and cost issues are recorded separately. No routing changes are made.
