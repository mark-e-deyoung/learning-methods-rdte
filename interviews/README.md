# Free reasoning interviews

This optional, separately scored workflow follows successful preference acquisition runs on main or a manual dispatch from main. It never consumes artifacts from a triggering run. Only generated integer puzzles are sent. It stores no model messages. Put an optional dedicated zero-spend OpenRouter key in the OPENROUTER_API_KEY Actions secret. Without one it discovers free reasoning models and records NOT_RUN_NO_KEY.

Each run samples up to two publisher IDs from live reasoning-capable :free models with zero published prices. Only direct named routes are eligible. No paid fallback or retry. At most four requests, five seconds between calls. A service failure, inconsistent model identity or missing/nonzero cost stops the lane. An unavailable service is not evidence against model ability.

One batch per task tests eight synthetic cases. Question selection tests balanced queries. Preference compilation identifies a deterministic signed field rule. Each has a separate exact-match screen requiring all eight valid decisions. Invalid answers, truncated completions and missed decisions cannot pass. Generate the same puzzles from the decimal run ID and the task name using exam() at the workflow revision. Catalog membership may change.

A screen pass is evidence for one task, prompt version and batch only. It never changes production routing. Repeat on new seeds and use independent blind tasks before promotion. Local deterministic checks and the main campaign remain available when this lane cannot run.
