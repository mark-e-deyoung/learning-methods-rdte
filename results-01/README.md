# Which question should the learner ask next?

The [frozen protocol](../preference-lab/protocol.md) passed its synthetic engineering screen on 2026-12-28. Use balanced questions as the reference method for follow-up tests with noisy answers, changing preferences and unfamiliar rules.

[Public run 52393302894](https://github.com/mark-e-deyoung/learning-methods-rdte/actions/runs/52393302894) used revision `8c25e1fc3fce5f2b7d3b2710fcbce3ee8da695d5` on standard Ubuntu 24.04 runners. Two parallel shards ran quantized Qwen2.5-Coder-0.5B-Instruct on CPU. A separate job ran the controls. Every interactive method chose five questions. The learner kept every rule consistent with the responses. It acted only on unanimous predictions.

| Question strategy | Exact rule / 512 | Correct / 16,384 | Referred | Wrong | Model calls |
|---|---:|---:|---:|---:|---:|
| No questions | 0 | 1,028 | 15,356 | 0 | 0 |
| Random | 110 | 9,414 | 6,970 | 0 | 0 |
| Balanced | 382 | 14,439 | 1,945 | 0 | 0 |
| Qwen | 128 | 9,910 | 6,474 | 0 | 2,560 |

Balanced questions split the remaining rules as evenly as possible across possible answers. Against random choice, they won 296 paired blocks, tied 192 and lost 24. The exact identification gain was 53.13 percentage points. The one-sided 95% Hoeffding lower bound was 42.31 points, above the 10-point threshold. The other comparisons are descriptive. Median acquisition time per block was 0.197 ms for balanced and 1,433 ms for Qwen. Timing depends on runner and inference configuration.

All 48 simulated preference types occurred. Correct decisions include ties and correct rejections of empty catalogues. Agreement guarantees correct commitments when feedback is noiseless and the true rule belongs to the candidate set. Zero observed errors provides little evidence about behavior outside those assumptions. The independent units are the 512 simulated blocks. Repeated replay and the individual catalogues within a block add no independent units.

## Check the evidence

The [summary](replay/summary.json), [paired records](replay/blocks.csv) and three acquisition traces are preserved here. A fresh runner executed the verifier twice without network or model access. Both outputs matched byte for byte. Controls included 12,288 binary pair checks, invalid inputs, contradiction detection and ranking invariance.

From this directory run `python3 check.py` with assertions enabled. This separate check verifies trace hashes, regenerates the catalogues, ranks using integer scores, checks every decision digest and recomputes totals and the primary bound. The original verifier additionally checks which rules should have survived each trace. See the [workflow](../.github/workflows/preference-lab.yml) and [replay image](replay/image.txt).

The [free reasoning interviews](../interviews/README.md) are a separate exploratory activity. No remote model contributed to this comparison.
