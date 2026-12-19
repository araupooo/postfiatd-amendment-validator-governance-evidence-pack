# Postfiatd amendment and validator governance evidence pack

Amendment activation and validator-list governance audit of postfiatd at a
pinned public commit: amendment thresholds, validator-list manifest trust
and expiry, duplicate handling, quorum-intersection rules, and failure
modes (stalled activation, split validator lists, expired manifests,
minority veto), with a deterministic offline model.

Latest evidence: `evidence/2026-12-19-amendment-validator-governance/`
(report, index, harness, logs, SHA-256 manifest, clean-clone transcript).

CI runs the harness, verifies the manifest, proves one-byte tamper
detection, and re-runs everything from a public clean clone at the exact
commit.
