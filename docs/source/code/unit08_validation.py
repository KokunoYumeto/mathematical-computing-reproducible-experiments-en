"""Deterministic testing and validation for Unit 8.

Original O002 project code, using only the Python standard library. The
repeated-addition implementation is validated against an independently
derived pairing formula.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from math import isclose, isfinite
from pathlib import Path
from typing import Any, Callable


REFERENCE_VALUES: tuple[tuple[int, int], ...] = (
    (0, 0),
    (1, 1),
    (2, 3),
    (10, 55),
    (100, 5050),
)


def require_nonnegative_integer(value: object, *, name: str) -> int:
    """Validate a nonnegative integer; explicitly reject ``bool``."""

    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer")
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")
    return value


def triangular_iterative(n: int) -> int:
    """Compute 1+...+n by repeated addition."""

    n = require_nonnegative_integer(n, name="n")
    total = 0
    for k in range(1, n + 1):
        previous = total
        total += k
        assert total >= previous  # internal invariant, not input validation
    return total


def triangular_pairing_formula(n: int) -> int:
    """Compute the reference result n(n+1)/2 from a pairing argument."""

    n = require_nonnegative_integer(n, name="n")
    return n * (n + 1) // 2


def sqrt2_newton(iterations: int = 5) -> float:
    """Approximate the square root of two with a stated number of Newton iterations."""

    iterations = require_nonnegative_integer(iterations, name="iterations")
    if iterations == 0:
        raise ValueError("iterations must be positive")
    estimate = 1.0
    for _ in range(iterations):
        estimate = 0.5 * (estimate + 2.0 / estimate)
    return estimate


def sqrt2_residual_check(
    *, iterations: int = 5, absolute_tolerance: float = 1e-12
) -> dict[str, object]:
    """Check a square-root-of-two approximation using its squared residual and a tolerance."""

    if not isinstance(absolute_tolerance, (int, float)) or isinstance(
        absolute_tolerance, bool
    ):
        raise TypeError("absolute_tolerance must be a real number")
    tolerance = float(absolute_tolerance)
    if not isfinite(tolerance) or tolerance < 0.0:
        raise ValueError("absolute_tolerance must be finite and nonnegative")

    estimate = sqrt2_newton(iterations)
    residual = estimate * estimate - 2.0
    return {
        "iterations": iterations,
        "estimate": repr(estimate),
        "squared_residual": repr(residual),
        "relative_tolerance": "0.0",
        "absolute_tolerance": repr(tolerance),
        "passed": isclose(
            estimate * estimate,
            2.0,
            rel_tol=0.0,
            abs_tol=tolerance,
        ),
    }


def reference_value_checks() -> list[dict[str, object]]:
    """Compare the implementation with a previously frozen table of values."""

    records: list[dict[str, object]] = []
    for n, expected in REFERENCE_VALUES:
        actual = triangular_iterative(n)
        records.append(
            {
                "n": n,
                "expected": expected,
                "actual": actual,
                "passed": actual == expected,
            }
        )
    return records


def property_violations(limit: int) -> dict[str, list[int]]:
    """Look for violations of three properties on the finite domain 0 <= n <= limit."""

    limit = require_nonnegative_integer(limit, name="limit")
    formula_mismatches: list[int] = []
    increment_violations: list[int] = []
    doubling_violations: list[int] = []

    for n in range(limit + 1):
        value = triangular_iterative(n)
        if value != triangular_pairing_formula(n):
            formula_mismatches.append(n)
        if triangular_iterative(n + 1) - value != n + 1:
            increment_violations.append(n)
        if triangular_iterative(2 * n) != 2 * value + n * n:
            doubling_violations.append(n)

    return {
        "pairing_formula": formula_mismatches,
        "increment_relation": increment_violations,
        "doubling_relation": doubling_violations,
    }


def rejects_exception(
    function: Callable[..., object], exception: type[Exception], *args: object
) -> bool:
    """Return true only if the call rejects the input with the expected exception type."""

    try:
        function(*args)
    except exception:
        return True
    except Exception:
        return False
    return False


def canonical_json_bytes(payload: object) -> bytes:
    """Serialize UTF-8 JSON with fixed keys, indentation, and line endings."""

    return (
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def build_validation_report(limit: int = 1000) -> dict[str, Any]:
    """Build an integrated validation report without timestamps, networking, or randomness."""

    limit = require_nonnegative_integer(limit, name="limit")
    references = reference_value_checks()
    violations = property_violations(limit)
    approximate = sqrt2_residual_check()
    edge_checks = {
        "n_zero_returns_zero": triangular_iterative(0) == 0,
        "negative_n_rejected": rejects_exception(
            triangular_iterative, ValueError, -1
        ),
        "noninteger_n_rejected": rejects_exception(
            triangular_iterative, TypeError, 2.5
        ),
        "boolean_n_rejected": rejects_exception(
            triangular_iterative, TypeError, True
        ),
    }
    all_passed = (
        all(record["passed"] for record in references)
        and all(not items for items in violations.values())
        and bool(approximate["passed"])
        and all(edge_checks.values())
    )

    core: dict[str, Any] = {
        "schema": "o002.unit08.validation.v1",
        "parameters": {"finite_property_limit": limit},
        "unit_examples": references,
        "independent_oracle": {
            "implementation": "repeated addition of 1+...+n",
            "reference": "pairing formula n(n+1)/2",
            "domain_checked": f"0 <= n <= {limit}",
            "mismatches": violations["pairing_formula"],
        },
        "metamorphic_properties": {
            "increment": {
                "relation": "T(n+1)-T(n)=n+1",
                "violations": violations["increment_relation"],
            },
            "doubling": {
                "relation": "T(2n)=2*T(n)+n^2",
                "violations": violations["doubling_relation"],
            },
        },
        "edge_and_domain_checks": edge_checks,
        "tolerant_numeric_assertion": approximate,
        "test_layers": {
            "unit": "an individual function is checked using examples, boundaries, and properties",
            "integration": "the report combines an oracle, properties, and serialization",
            "regression": "the n=0 case is frozen to prevent recurrence of a boundary error",
        },
        "coverage_limit": (
            "Finding no violations on a finite domain does not prove "
            "that the implementation is correct for every nonnegative integer."
        ),
        "all_required_checks_passed": all_passed,
    }
    core_digest = hashlib.sha256(canonical_json_bytes(core)).hexdigest()
    return {**core, "core_sha256": core_digest}


def write_report(report: dict[str, Any], output: Path) -> None:
    """Write a canonical validation report."""

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(canonical_json_bytes(report))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=1000)
    parser.add_argument("--output", type=Path, default=Path("output/unit08-results.json"))
    args = parser.parse_args()
    report = build_validation_report(args.limit)
    write_report(report, args.output)
    return 0 if report["all_required_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
