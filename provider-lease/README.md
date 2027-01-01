# Hosted Git lease contention
Public synthetic GitHub transport test. Two independent hosted jobs each build
one candidate commit on the same frozen parent and attempt exactly one leased
push to a dedicated experiment ref. A separate read-only verifier downloads
both receipts and cold-clones the target. It requires one successful write,
one refused write, exact parent and exactly one witness effect. Job tokens are
separately issued but share the GitHub Actions app identity; this does not
qualify independent protected principals, revocation or production branches.
Test refs retained, no retry and no repository policy edits.

The trigger commit establishes the same initial object on both isolated refs before the trial runs.
