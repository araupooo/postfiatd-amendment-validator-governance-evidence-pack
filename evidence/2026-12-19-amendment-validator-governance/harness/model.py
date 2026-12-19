#!/usr/bin/env python3
"""Deterministic local model of postfiatd governance arithmetic.

Standard library only, offline, no secrets. Mirrors pinned-source rules:
- Amendment threshold post-fix ratio 67/100, pre-fix 204/256
  (include/xrpl/protocol/SystemParameters.h:83,85); passes() is strict
  greater-than post-fix except single-validator
  (src/xrpld/app/misc/detail/AmendmentTable.cpp:368-376).
- Validation quorum = max(ceil(0.67*effectiveUnl), ceil(0.6*unl))
  (src/xrpld/app/misc/detail/ValidatorList.cpp:1898-1934).
- Manifest sequence supersession, 0xFFFFFFFF = revoked
  (src/xrpld/app/misc/Manifest.h:71-97).
"""
import json
import math
import sys


def threshold(trusted, post_fix=True):
    num, den = (67, 100) if post_fix else (204, 256)
    return max(1, (trusted * num) // den)


def passes(votes, trusted, post_fix=True):
    t = threshold(trusted, post_fix)
    if not post_fix or trusted == 1:
        return votes >= t
    return votes > t


def quorum(unl, effective):
    return max(math.ceil(effective * 0.67), math.ceil(unl * 0.6))


def run_cases():
    cases = []

    def record(name, expected, actual):
        cases.append({"case": name, "expected": expected,
                      "actual": actual, "pass": expected == actual})

    record("amendment_threshold_arithmetic",
           {"trusted_100": 67, "trusted_35": 23, "trusted_1": 1},
           {"trusted_100": threshold(100), "trusted_35": threshold(35),
            "trusted_1": threshold(1)})

    record("below_threshold_activation",
           [False, False, True],
           [passes(66, 100), passes(67, 100), passes(68, 100)])

    record("prefix_threshold_comparison",
           [79, True, False],
           [threshold(100, post_fix=False),
            passes(79, 100, post_fix=False),
            passes(67, 100)])

    record("stalled_activation",
           "stalled-below-threshold",
           "stalled-below-threshold" if not passes(60, 100) else "activated")

    record("minority_veto",
           {"blocking_minority_of_100": 33, "veto_possible": True},
           {"blocking_minority_of_100": 100 - 67,
            "veto_possible": not passes(67, 100)})

    record("validation_quorum_arithmetic",
           {"unl_100_eff_100": 67, "unl_100_eff_80": 60,
            "unl_35_eff_35": 24},
           {"unl_100_eff_100": quorum(100, 100),
            "unl_100_eff_80": quorum(100, 80),
            "unl_35_eff_35": quorum(35, 35)})

    # Quorum intersection: two quorums of 67 from 100 must overlap >= 34;
    # split lists with overlap below the safety bound are flagged.
    def intersection_ok(n, q, overlap):
        return 2 * q - n <= overlap

    record("quorum_intersection_violations",
           [True, False],
           [intersection_ok(100, 67, 34), intersection_ok(100, 67, 20)])

    record("split_validator_lists",
           "unsafe-overlap",
           "safe-overlap" if intersection_ok(100, 67, 20)
           else "unsafe-overlap")

    # Expired manifests / validator lists.
    def list_status(now, expiration):
        return "expired" if now >= expiration else "valid"

    record("expired_manifests",
           ["valid", "expired"],
           [list_status(999, 1000), list_status(1000, 1000)])

    # Duplicate validators: set semantics, duplicates do not inflate count.
    entries = ["v1", "v2", "v2", "v3", "v1"]
    record("duplicate_validators",
           {"entries": 5, "unique": 3, "duplicates": ["v1", "v2"]},
           {"entries": len(entries), "unique": len(set(entries)),
            "duplicates": sorted({e for e in entries
                                   if entries.count(e) > 1})})

    # Manifest sequence supersession and revocation.
    def manifest_accept(current_seq, new_seq):
        if new_seq == 0xFFFFFFFF:
            return "revoked"
        return "accepted" if new_seq > current_seq else "stale-rejected"

    record("manifest_sequence_supersession",
           ["accepted", "stale-rejected", "revoked"],
           [manifest_accept(5, 6), manifest_accept(5, 5),
            manifest_accept(5, 0xFFFFFFFF)])

    overall = all(c["pass"] for c in cases)
    return {"cases": cases, "overall_pass": overall}


def main():
    summary = run_cases()
    print(json.dumps(summary, indent=2, sort_keys=True))
    if not summary["overall_pass"]:
        print("HARNESS ABORT: one or more cases failed", file=sys.stderr)
        return 1
    print("HARNESS PASS: all cases passed", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
