"""Deterministic experiment design for Unit 7.

Original O002 project code; see LICENSE-CODE.md.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import platform
import random
from typing import NamedTuple, Sequence


SCHEMA = "o002.unit07.experiment-design.v1"


class Case(NamedTuple):
    """One synthetic case with an integer score and a binary outcome."""

    score: int
    positive: bool


class ExperimentPlan(NamedTuple):
    """Experimental decisions frozen before generating the data."""

    parameter_grid: tuple[int, ...]
    reference_threshold: int
    minimum_meaningful_effect: Fraction
    development_seed: int
    development_repetitions: int
    development_cases_per_repetition: int
    holdout_seed: int
    holdout_repetitions: int
    holdout_cases_per_repetition: int


DEFAULT_PLAN = ExperimentPlan(
    parameter_grid=(3, 4, 5, 6, 7),
    reference_threshold=6,
    minimum_meaningful_effect=Fraction(1, 10),
    development_seed=1729,
    development_repetitions=20,
    development_cases_per_repetition=200,
    holdout_seed=271828,
    holdout_repetitions=12,
    holdout_cases_per_repetition=250,
)


def validate_plan(plan: ExperimentPlan) -> None:
    """Check that the plan is complete, ordered, and keeps the holdout separate."""

    grid = plan.parameter_grid
    if not grid or tuple(sorted(set(grid))) != grid:
        raise ValueError("parameter_grid must be unique and sorted in ascending order")
    if plan.reference_threshold not in grid:
        raise ValueError("reference_threshold must be in parameter_grid")
    if not 0 <= plan.minimum_meaningful_effect <= 1:
        raise ValueError("minimum_meaningful_effect must be between 0 and 1")
    if plan.development_seed == plan.holdout_seed:
        raise ValueError("development and holdout seeds must differ")
    if plan.development_seed < 0 or plan.holdout_seed < 0:
        raise ValueError("seeds must be nonnegative integers")
    positive_counts = (
        plan.development_repetitions,
        plan.development_cases_per_repetition,
        plan.holdout_repetitions,
        plan.holdout_cases_per_repetition,
    )
    if any(value <= 0 for value in positive_counts):
        raise ValueError("repetition and case counts must be positive")


def generate_cases(seed: int, count: int) -> tuple[Case, ...]:
    """Generate pseudorandom cases from one recorded seed."""

    if seed < 0:
        raise ValueError("seed must be nonnegative")
    if count <= 0:
        raise ValueError("count must be positive")

    generator = random.Random(seed)
    cases: list[Case] = []
    for _ in range(count):
        score = generator.randrange(10)
        successes_out_of_five = 4 if score >= 5 else 1
        positive = generator.randrange(5) < successes_out_of_five
        cases.append(Case(score=score, positive=positive))
    return tuple(cases)


def correct_predictions(cases: Sequence[Case], threshold: int) -> int:
    """Count correct predictions under the rule `score >= threshold`."""

    return sum((case.score >= threshold) == case.positive for case in cases)


def fraction_record(value: Fraction) -> dict[str, object]:
    """Store an exact fraction alongside a four-decimal representation for readers."""

    return {
        "fraction": f"{value.numerator}/{value.denominator}",
        "numerator": value.numerator,
        "denominator": value.denominator,
        "decimal": f"{float(value):.4f}",
    }


def run_phase(
    *,
    base_seed: int,
    repetitions: int,
    cases_per_repetition: int,
    thresholds: Sequence[int],
) -> dict[str, object]:
    """Run paired replications for every threshold on the same data."""

    threshold_grid = tuple(thresholds)
    if not threshold_grid or len(set(threshold_grid)) != len(threshold_grid):
        raise ValueError("thresholds must be nonempty and unique")
    if repetitions <= 0 or cases_per_repetition <= 0:
        raise ValueError("repetitions and cases_per_repetition must be positive")

    totals = {threshold: 0 for threshold in threshold_grid}
    replication_records: list[dict[str, object]] = []
    for index in range(repetitions):
        seed = base_seed + index
        cases = generate_cases(seed, cases_per_repetition)
        counts = {
            threshold: correct_predictions(cases, threshold)
            for threshold in threshold_grid
        }
        for threshold, count in counts.items():
            totals[threshold] += count
        replication_records.append(
            {
                "index": index + 1,
                "seed": seed,
                "cases": cases_per_repetition,
                "correct_by_threshold": {
                    str(threshold): counts[threshold]
                    for threshold in threshold_grid
                },
            }
        )

    total_cases = repetitions * cases_per_repetition
    return {
        "base_seed": base_seed,
        "seed_schedule": "base_seed + repetition_index",
        "repetitions_completed": repetitions,
        "cases_per_repetition": cases_per_repetition,
        "total_cases": total_cases,
        "paired_cases_across_thresholds": True,
        "by_threshold": {
            str(threshold): {
                "correct": totals[threshold],
                "total": total_cases,
                "accuracy": fraction_record(Fraction(totals[threshold], total_cases)),
            }
            for threshold in threshold_grid
        },
        "replications": replication_records,
    }


def select_threshold(
    development: dict[str, object],
    parameter_grid: Sequence[int],
) -> int:
    """Choose the highest development accuracy; break ties with the smallest threshold."""

    by_threshold = development["by_threshold"]
    assert isinstance(by_threshold, dict)

    def selection_key(threshold: int) -> tuple[int, int]:
        record = by_threshold[str(threshold)]
        assert isinstance(record, dict)
        correct = record["correct"]
        assert isinstance(correct, int)
        return correct, -threshold

    return max(parameter_grid, key=selection_key)


def canonical_json_bytes(payload: object) -> bytes:
    """Serialize UTF-8 JSON with fixed order, indentation, and line endings."""

    return (
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def build_results(plan: ExperimentPlan = DEFAULT_PLAN) -> dict[str, object]:
    """Run the development plan, then evaluate the choice once on the holdout."""

    validate_plan(plan)
    minimum_effect = fraction_record(plan.minimum_meaningful_effect)
    minimum_effect_sentence = str(minimum_effect["decimal"])
    development = run_phase(
        base_seed=plan.development_seed,
        repetitions=plan.development_repetitions,
        cases_per_repetition=plan.development_cases_per_repetition,
        thresholds=plan.parameter_grid,
    )
    selected = select_threshold(development, plan.parameter_grid)

    holdout_thresholds = tuple(sorted({selected, plan.reference_threshold}))
    holdout = run_phase(
        base_seed=plan.holdout_seed,
        repetitions=plan.holdout_repetitions,
        cases_per_repetition=plan.holdout_cases_per_repetition,
        thresholds=holdout_thresholds,
    )
    by_threshold = holdout["by_threshold"]
    assert isinstance(by_threshold, dict)
    selected_record = by_threshold[str(selected)]
    reference_record = by_threshold[str(plan.reference_threshold)]
    assert isinstance(selected_record, dict)
    assert isinstance(reference_record, dict)
    selected_correct = selected_record["correct"]
    reference_correct = reference_record["correct"]
    total_cases = holdout["total_cases"]
    assert isinstance(selected_correct, int)
    assert isinstance(reference_correct, int)
    assert isinstance(total_cases, int)

    effect = Fraction(selected_correct - reference_correct, total_cases)
    hypothesis_supported = effect >= plan.minimum_meaningful_effect

    payload: dict[str, object] = {
        "schema": SCHEMA,
        "runtime": {
            "implementation": platform.python_implementation(),
            "python": platform.python_version(),
            "random_generator": "random.Random",
        },
        "question": (
            "Does the threshold chosen on the development data improve "
            f"holdout accuracy by at least {minimum_effect['fraction']} "
            f"(about {minimum_effect_sentence}) over the reference threshold "
            f"{plan.reference_threshold}?"
        ),
        "hypothesis": {
            "direction": "the selected threshold has higher accuracy",
            "minimum_meaningful_effect": minimum_effect,
            "declared_before_run": True,
        },
        "variables": {
            "independent": "decision threshold in parameter_grid",
            "dependent": "proportion of correct predictions",
            "controlled": [
                "case-generation rule",
                "cases per replication",
                "number of replications",
                "seed schedule",
                "the same cases for every threshold within a replication",
            ],
        },
        "plan": {
            "parameter_grid": list(plan.parameter_grid),
            "reference_threshold": plan.reference_threshold,
            "minimum_meaningful_effect": minimum_effect,
            "development_seed": plan.development_seed,
            "development_repetitions": plan.development_repetitions,
            "development_cases_per_repetition": (
                plan.development_cases_per_repetition
            ),
            "holdout_seed": plan.holdout_seed,
            "holdout_repetitions": plan.holdout_repetitions,
            "holdout_cases_per_repetition": plan.holdout_cases_per_repetition,
            "selection_rule": (
                "highest development accuracy; break ties with the smallest threshold"
            ),
            "stopping_rule": {
                "development": (
                    f"exactly {plan.development_repetitions} replications x "
                    f"{plan.development_cases_per_repetition} cases"
                ),
                "holdout": (
                    f"exactly {plan.holdout_repetitions} replications x "
                    f"{plan.holdout_cases_per_repetition} cases"
                ),
                "early_stopping_allowed": False,
            },
            "holdout_policy": (
                "the holdout is not used to choose the threshold and is evaluated once "
                "after the choice is frozen"
            ),
        },
        "randomness": {
            "kind": "pseudorandom with recorded seeds",
            "replayable": True,
            "genuine_nondeterminism_note": (
                "A seed cannot reproduce physical disturbances, system scheduling, "
                "or unrecorded sources of genuine nondeterminism."
            ),
        },
        "development": development,
        "selected_threshold": selected,
        "holdout": holdout,
        "conclusion": {
            "selected_accuracy": selected_record["accuracy"],
            "reference_accuracy": reference_record["accuracy"],
            "effect_size": fraction_record(effect),
            "effect_unit": "difference in proportions; multiply by 100 for percentage points",
            "hypothesis_supported": hypothesis_supported,
            "result_label": (
                "supports the initial hypothesis"
                if hypothesis_supported
                else "negative result against the prespecified effect threshold"
            ),
            "minimum_effect_was_not_changed_after_run": True,
        },
        "proof_boundary": {
            "proves_selected_threshold_is_universally_best": False,
            "reason": (
                "The experiment checks the grid, generator, seeds, and finite "
                "samples; a general claim requires a separate argument."
            ),
        },
    }
    payload["core_sha256"] = hashlib.sha256(canonical_json_bytes(payload)).hexdigest()
    return payload


def write_result(result: dict[str, object], output: Path) -> None:
    """Write one canonical JSON record."""

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(canonical_json_bytes(result))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    write_result(build_results(), args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
