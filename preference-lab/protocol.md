# Preference acquisition and disconnected replay • protocol 01

Exploratory engineering qualification of a finite synthetic family. Freeze this document and its commit before the first run. No selection of a winner for external applications. Do not tune against these results. Any changed scientific rule requires a new protocol and new sample.

## TRIZ design and alternatives

We want behavior to adapt to a new user's priorities while runtime decisions remain reproducible and cheap. Separate acquisition in time from use. Only declarative choices of two fields and their directions may survive. Use a candidate set instead of committing prematurely to one preference. Split the experiment generator, learner and evaluator. Challenge the assumption that an inference model adds value by comparing random and explicit decision rules on the same menus.

## Target and experimental unit

A user ranks eligible records by two distinct fields selected from four, in a fixed order. Higher or lower can be preferred independently. Equal scores go to the lower unique record ID. If nothing is eligible, return no selection. There are 48 possible preferences, drawn uniformly with replacement. These are synthetic stable and noiseless preferences. The learner knows the hypothesis class. It never receives the selected policy.

Draw 512 paired independent simulation blocks with distinct pseudorandom streams derived from the protocol commit, index and purpose. Each block has a policy, five menus of four distinct pair comparisons per menu, and a separate evaluation corpus. The 20 comparisons per block are sampled without replacement from 40 unique nonzero four-field difference patterns in {-1,0,1}, ignoring sign reversals. Training responds left, right or equal without using ID. Shuffle menu order. All interactive arms see identical ordered menus and receive the same oracle interface. Each chooses one item per menu, even after identification. Filter out inconsistent policies after each observation. No cross-block learning.

## Arms

- Cold. No feedback. All policies remain possible.
- Random. Uniform choice among the four options at each step.
- Balanced. Minimize the sum of squared counts of candidate policies predicting each outcome. Ties go to the first menu option.
- Model. A quantized Qwen2.5-Coder-0.5B-Instruct local CPU model chooses a menu option from the same outcome counts. One constrained digit at temperature zero. No generated code, retries, or substitution by another method. Model inference sees counts and the selection goal only. This is a query-selection test.

Compile each resulting candidate set into a data-only decision policy. At execution return a record only when all remaining policies agree. Otherwise refer. Runners must never execute model-generated code.

## Measurement and controls

On fresh jobs run a clean network-disabled Python container with only evaluation code, protocol identifier and data files. No model or learner available. Independently reconstruct observations and verify retained sets. Use a second implementation for reference ranking. For each block test 32 new catalogues of eight records, four ordinal fields in 0..9 and eligibility, including one all-ineligible and one all-tied catalogue. Re-evaluate reversed order and a strictly increasing per-field encoding. Count only the original 32 in performance estimates. Include a separate contradiction probe for singleton policies by reversing a learned strict preference. Detect rejection of the old policy on inconsistent feedback. This is a control for invalidation, not a drift recovery demonstration.

Log per-block identification, correct decisions, wrong commitments, referrals, action traces, model calls, acquisition cost and a digest over deterministic outcomes. Validate malformed policies and wrong decisions using negative controls. Check all 48 policies against an independent ranking implementation over every binary pair. Execute disconnected replay twice. Require identical scored results. Missing, duplicate, inconsistent or invalid records invalidate a run. A wrong automatic commitment blocks promotion even if other metrics pass.

## Analysis frozen before execution

Primary outcome is exact identification of the hidden policy after five comparisons. Primary contrast is balanced minus random on the same blocks. Compute a one-sided 95% distribution-free Hoeffding lower bound for the mean paired difference in [-1,1]. Subtract sqrt(2 ln(20)/512) from the sample mean. The engineering screen requires the lower bound to exceed 0.10 and zero observed incorrect commitments for balanced, with all controls passing. Under independent simulator draws the conservative power bound exceeds 80% for a true difference of 0.29 or greater. This deliberately does not resolve small differences. The threshold is an engineering choice for this pilot. No sequential looks or stopping on significance.

Report remaining comparisons descriptively. Show mean correct fraction, referral fraction, wrong commitments, number of blocks with any wrong commitment and model calls. No row-level independence assumption. Zero-event bounds, if shown, use 512 blocks for the prespecified balanced arm. Repeated replays are reproducibility checks. No extra sample credit. The model comparison is conditional on the one runtime and prompt. No claim of model-family superiority or live reliability.

## Execution and rollback

Use only standard ubuntu-24.04 public runners, at most three parallel acquisition jobs, 18 minutes per job. Pin actions, model and engine by identity. Record runner and replay image identities. Keep all data synthetic. Manual triggers may reproduce this protocol. Preserve failed receipts. Repair harness failures in a separate commit and label reruns. Never replace the primary result with a more favorable run. Disable triggers or revert the campaign commits to retire. No software or policy auto-promotion.
