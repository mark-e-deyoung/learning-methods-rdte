# Public builder provenance trial
Build and execute a new synthetic Go binary on the native public ARM64 runner.
Produce a GitHub build provenance attestation, transfer exact binary bytes by
workflow artifact, and independently verify on a separate standard public
AMD64 runner. Restrict signing workflow, repository, source commit, source ref
and hosted runner identity. Refuse changed artifact bytes and wrong source
commit/ref; reverify the original after negatives. No private source, real
credential values, registry publication, product release or private execution
authority. This qualifies the public attestation path only.
