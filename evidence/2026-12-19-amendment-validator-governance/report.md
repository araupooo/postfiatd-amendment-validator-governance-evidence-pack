# Postfiatd amendment and validator governance evidence pack

Date: 2026-12-19
Pinned public source: postfiatorg/postfiatd commit
`0085a1ff885d6a446369cf73a4430f75af22be55`.

Labels: **verified** = exercised by the local harness model or read directly
from pinned source; **documented-only** = stated in source/docs, not
exercised; **unproven** = not established here, no claim made.

## Governance map

| Area | Pinned source | Rule | Label |
|---|---|---|---|
| amendment thresholds | `include/xrpl/protocol/SystemParameters.h:83` (pre-fix ratio 204/256), `:85` (post-fix ratio 67/100); `src/xrpld/app/misc/detail/AmendmentTable.cpp:323-340` (`computeThreshold`), `:368-376` (`passes`: strict greater-than post-fix, single-validator exception) | threshold = max(1, floor(trusted * 67/100)) post-fix; activation needs votes > threshold, sustained for `majorityTime` (`AmendmentTable.cpp:886-918`) | verified (local model + source text) |
| validator-list manifest trust and expiry | `src/xrpld/app/misc/ValidatorList.h:146` (list expiration), `:670` (`expires()`); `src/xrpld/app/misc/detail/ValidatorList.cpp:1254,1414-1422` (expiration parsing), `:1587-1639` (`expires`) | publisher lists carry an expiration; expired lists stop being trusted | verified (local model expiry case + source text) |
| duplicate handling | `src/xrpld/app/misc/Manifest.h:294` (highest-sequence manifest remembered), `:71-97` (sequence supersession, 0xFFFFFFFF revokes); trusted set semantics in `ValidatorList.h` (`trustedSigningKeys_`) | duplicate validator entries do not inflate the trusted count; stale-sequence manifests are superseded, max sequence revokes | verified (local model) |
| quorum-intersection rules | `src/xrpld/app/misc/detail/ValidatorList.cpp:1898-1934` | validation quorum = max(ceil(0.67 * effective UNL), ceil(0.6 * UNL)); comment states this fork uses 67% for devnet/testnet vs XRPL 80%, mainnet should revert to 80%; fork-safety bound cited from arXiv:1802.07242 Theorem 8 | verified (local arithmetic + source text); mainnet suitability documented-only (source comment) |

## Failure-mode analysis

| Failure mode | Harness case | Expected vs actual | Label |
|---|---|---|---|
| stalled activation | `stalled_activation`, `below_threshold_activation` | 60/100 and 67/100 votes do not activate (strict > 67 needed); 68/100 passes the vote check | verified (local model) |
| split validator lists | `split_validator_lists`, `quorum_intersection_violations` | overlap 34/100 with quorum 67 is intersection-safe; overlap 20 flagged unsafe-overlap | verified (local model) |
| expired manifests | `expired_manifests`, `manifest_sequence_supersession` | list valid before expiration, expired at expiration; stale sequence rejected, 0xFFFFFFFF revoked | verified (local model) |
| minority veto | `minority_veto` | 33 of 100 withholding keeps yes votes at 67, which does not pass strict greater-than: a one-third minority can block amendment activation under the 67/100 rule | verified (local model) |

Additional cases: `amendment_threshold_arithmetic` (100→67, 35→23, 1→1),
`prefix_threshold_comparison` (pre-fix threshold 79/100 with >= passes,
post-fix 67/100 does not), `validation_quorum_arithmetic`
(100/100→67, 100/80→60 floor, 35/35→24), `duplicate_validators`
(5 entries, 3 unique, duplicates v1/v2). All in `logs/harness.json` with
expected vs actual and pass/fail; harness exits non-zero on failure.

## What this does not prove

- No live network was observed: actual validator behavior, list publication
  cadence, and amendment voting on the running testnet are unproven.
- The 67% quorum / 67/100 amendment threshold suitability for mainnet is
  documented-only; the pinned source itself says mainnet should revert to
  80% (`ValidatorList.cpp:1899-1900`).
- Signature verification of manifests/lists was not executed; trust-chain
  behavior is documented-only from source reading.
- Model arithmetic mirrors the cited formulas; it does not prove the C++
  implementation has no other paths (negative UNL, publisher availability
  fallbacks at `ValidatorList.cpp:1850-1896` were read, not exercised).
