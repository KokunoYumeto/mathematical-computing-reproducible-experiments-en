from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from fractions import Fraction
import json
import math
from pathlib import Path
import sys
from typing import Callable, Iterable

import scipy
from scipy.optimize import root_scalar


SCIPY_VERSION = scipy.__version__


@dataclass(frozen=True)
class BisectionResult:
    left: float
    right: float
    midpoint: float
    width: float
    iterations: int


def square_minus_two(value: float) -> float:
    """Return the reference function value ``x*x - 2``."""

    return value * value - 2.0


def square(value: float) -> float:
    """Return the square of a value for the quadrature example."""

    return value * value


def identity_derivative(_time: float, state: float) -> float:
    """Return the derivative ``y' = y`` for the Euler example."""

    return state


def finite_function_value(
    function: Callable[[float], float],
    point: float,
    *,
    label: str,
) -> float:
    """Evaluate a function and reject results that are not finite real numbers."""

    try:
        value = float(function(point))
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError(f"the function value at {label} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"the function value at {label} must be finite")
    return value


def bisection(
    function: Callable[[float], float],
    left: float,
    right: float,
    *,
    width_tolerance: float,
    max_iterations: int = 10_000,
) -> BisectionResult:
    if not all(math.isfinite(value) for value in (left, right, width_tolerance)):
        raise ValueError("interval endpoints and width_tolerance must be finite")
    if not left < right:
        raise ValueError("left must be less than right")
    if not width_tolerance > 0:
        raise ValueError("width_tolerance must be positive")
    f_left = finite_function_value(function, left, label="left endpoint")
    f_right = finite_function_value(function, right, label="right endpoint")
    if f_left == 0:
        return BisectionResult(left, left, left, 0.0, 0)
    if f_right == 0:
        return BisectionResult(right, right, right, 0.0, 0)
    if (f_left < 0) == (f_right < 0):
        raise ValueError("function values at the interval endpoints must have opposite signs")

    iterations = 0
    width = right - left
    if not math.isfinite(width):
        raise ValueError("interval width must be finite")
    while width > width_tolerance:
        if iterations >= max_iterations:
            raise RuntimeError("iteration limit reached")
        midpoint = left + width / 2
        if not math.isfinite(midpoint):
            raise ValueError("midpoint must be finite")
        f_midpoint = finite_function_value(function, midpoint, label="midpoint")
        if f_midpoint == 0:
            return BisectionResult(midpoint, midpoint, midpoint, 0.0, iterations + 1)
        if (f_left < 0) != (f_midpoint < 0):
            right = midpoint
            f_right = f_midpoint
        else:
            left = midpoint
            f_left = f_midpoint
        iterations += 1
        width = right - left
    midpoint = left + width / 2
    if not math.isfinite(midpoint):
        raise ValueError("midpoint must be finite")
    return BisectionResult(left, right, midpoint, width, iterations)


def compare_bisection_with_scipy(
    function: Callable[[float], float],
    left: float,
    right: float,
    *,
    original_width_tolerance: float,
    scipy_xtol: float,
    scipy_rtol: float = 4 * sys.float_info.epsilon,
    max_iterations: int = 10_000,
) -> dict[str, object]:
    """Compare the original bisection implementation with ``scipy.optimize.root_scalar``.

    The comparison checks the endpoint-sign prerequisite and runs both
    implementations on the same interval. Tolerances are deliberately separate:
    ``original_width_tolerance`` bounds the original implementation's final
    interval width, while ``scipy_xtol`` and ``scipy_rtol`` follow SciPy's root
    closeness criterion. Agreement between two implementations is computational
    evidence, not a proof of continuity or a root-existence theorem.
    """

    tolerances = (original_width_tolerance, scipy_xtol, scipy_rtol)
    if not all(math.isfinite(value) for value in tolerances):
        raise ValueError("all comparison tolerances must be finite")
    if original_width_tolerance <= 0 or scipy_xtol <= 0:
        raise ValueError("the original width tolerance and scipy_xtol must be positive")
    if scipy_rtol < 4 * sys.float_info.epsilon:
        raise ValueError("scipy_rtol is too small for binary64")

    f_left = finite_function_value(function, left, label="left endpoint")
    f_right = finite_function_value(function, right, label="right endpoint")
    sign_change = (f_left < 0) != (f_right < 0)
    if f_left == 0 or f_right == 0:
        raise ValueError("the comparison requires a strictly bracketed root")
    if not sign_change:
        raise ValueError("function values at the interval endpoints must have opposite signs")

    original = bisection(
        function,
        left,
        right,
        width_tolerance=original_width_tolerance,
        max_iterations=max_iterations,
    )
    scipy_result = root_scalar(
        function,
        bracket=(left, right),
        method="bisect",
        xtol=scipy_xtol,
        rtol=scipy_rtol,
        maxiter=max_iterations,
    )
    if not scipy_result.converged:
        raise RuntimeError(f"SciPy bisection did not converge: {scipy_result.flag}")

    scipy_root = float(scipy_result.root)
    if not math.isfinite(scipy_root):
        raise ValueError("the SciPy root must be finite")
    roots_inside_initial_bracket = (
        left <= original.midpoint <= right and left <= scipy_root <= right
    )
    absolute_difference = abs(original.midpoint - scipy_root)
    agreement_tolerance = max(
        original_width_tolerance / 2
        + scipy_xtol
        + scipy_rtol * abs(scipy_root),
        8 * math.ulp(max(abs(original.midpoint), abs(scipy_root), 1.0)),
    )
    roots_agree = absolute_difference <= agreement_tolerance
    if not roots_inside_initial_bracket:
        raise RuntimeError("the bisection result lies outside the initial interval")
    if not roots_agree:
        raise RuntimeError("the original implementation and SciPy disagree")

    return {
        "method": "bisect",
        "scipy_version": SCIPY_VERSION,
        "initial_bracket": [left, right],
        "endpoint_values": [f_left, f_right],
        "tolerances": {
            "original_width_tolerance": original_width_tolerance,
            "scipy_xtol": scipy_xtol,
            "scipy_rtol": scipy_rtol,
            "semantics": {
                "original": "bound on the final interval width",
                "scipy": "absolute and relative root-closeness criterion",
            },
        },
        "max_iterations": max_iterations,
        "original": asdict(original),
        "scipy": {
            "root": scipy_root,
            "converged": bool(scipy_result.converged),
            "flag": str(scipy_result.flag),
            "iterations": int(scipy_result.iterations),
            "function_calls": int(scipy_result.function_calls),
        },
        "verification": {
            "strict_sign_change": sign_change,
            "roots_inside_initial_bracket": roots_inside_initial_bracket,
            "absolute_root_difference": absolute_difference,
            "agreement_tolerance": agreement_tolerance,
            "roots_agree": roots_agree,
            "original_absolute_residual": abs(
                finite_function_value(function, original.midpoint, label="original root")
            ),
            "scipy_absolute_residual": abs(
                finite_function_value(function, scipy_root, label="SciPy root")
            ),
        },
        "proof_boundary": (
            "Agreement between two implementations on this interval is computational evidence. "
            "Continuity and the guarantee that a root exists follow from assumptions and theorems, "
            "not from SciPy or the digits in the result."
        ),
    }


def trapezoid(function: Callable[[float], float], left: float, right: float, intervals: int) -> float:
    if intervals <= 0:
        raise ValueError("intervals must be positive")
    width = (right - left) / intervals
    interior = sum(function(left + index * width) for index in range(1, intervals))
    return width * ((function(left) + function(right)) / 2 + interior)


def solve_2x2_exact(
    matrix: tuple[tuple[int, int], tuple[int, int]],
    vector: tuple[int, int],
) -> tuple[Fraction, Fraction]:
    (a, b), (c, d) = matrix
    e, f = vector
    determinant = a * d - b * c
    if determinant == 0:
        raise ValueError("singular matrix")
    return Fraction(e * d - b * f, determinant), Fraction(a * f - e * c, determinant)


def residual(
    matrix: tuple[tuple[float, float], tuple[float, float]],
    vector: tuple[float, float],
    solution: tuple[float, float],
) -> tuple[float, float]:
    return tuple(
        vector[row] - sum(matrix[row][column] * solution[column] for column in range(2))
        for row in range(2)
    )  # type: ignore[return-value]


def euler(
    derivative: Callable[[float, float], float],
    initial_time: float,
    initial_value: float,
    step: float,
    steps: int,
) -> float:
    if step <= 0 or steps < 0:
        raise ValueError("step must be positive and steps must not be negative")
    time = initial_time
    value = initial_value
    for _ in range(steps):
        value += step * derivative(time, value)
        time += step
    return value


def canonical_json_bytes(payload: object) -> bytes:
    return (json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def build_results() -> dict[str, object]:
    bisection_left = 1.0
    bisection_right = 2.0
    bisection_tolerance = 1e-12
    scipy_xtol = 1e-12
    bisection_max_iterations = 10_000
    root = bisection(
        square_minus_two,
        bisection_left,
        bisection_right,
        width_tolerance=bisection_tolerance,
        max_iterations=bisection_max_iterations,
    )
    bisection_comparison = compare_bisection_with_scipy(
        square_minus_two,
        bisection_left,
        bisection_right,
        original_width_tolerance=bisection_tolerance,
        scipy_xtol=scipy_xtol,
        max_iterations=bisection_max_iterations,
    )

    quadrature_left = 0.0
    quadrature_right = 1.0
    quadrature_grid = (4, 8, 16, 32)
    quadrature_reference = Fraction(1, 3)
    quadrature = []
    for intervals in quadrature_grid:
        value = trapezoid(
            square,
            quadrature_left,
            quadrature_right,
            intervals,
        )
        quadrature.append(
            {
                "intervals": intervals,
                "value": value,
                "absolute_error": abs(value - float(quadrature_reference)),
            }
        )

    matrix = ((2, 1), (1, -1))
    vector = (7, 1)
    exact_solution = solve_2x2_exact(matrix, vector)
    float_solution = tuple(float(value) for value in exact_solution)
    system_residual = residual(matrix, vector, float_solution)  # type: ignore[arg-type]

    euler_initial_time = 0.0
    euler_initial_value = 1.0
    euler_target_time = 1.0
    euler_steps_grid = (10, 20, 40)
    euler_reference = math.exp(euler_target_time)
    euler_rows = []
    for steps in euler_steps_grid:
        step = (euler_target_time - euler_initial_time) / steps
        value = euler(
            identity_derivative,
            euler_initial_time,
            euler_initial_value,
            step,
            steps,
        )
        euler_rows.append(
            {
                "steps": steps,
                "step": step,
                "value": value,
                "absolute_error": abs(value - euler_reference),
            }
        )

    return {
        "schema": "o002.unit11-results.v1",
        "bisection": {
            **asdict(root),
            "function": {
                "id": "square_minus_two",
                "expression": "x*x - 2.0",
            },
            "initial_interval": [bisection_left, bisection_right],
            "width_tolerance": bisection_tolerance,
            "max_iterations": bisection_max_iterations,
            "reference_root": {
                "kind": "exact positive root",
                "expression": "sqrt(2)",
                "decimal": repr(math.sqrt(2.0)),
            },
        },
        "bisection_scipy_comparison": bisection_comparison,
        "curriculum_routes": {
            "b80_a30_core": [
                "bisection",
                "bisection_scipy_comparison",
                "error_sources",
            ],
            "deferred_extensions_not_b80_core": {
                "B30": ["quadrature_x_squared"],
                "B40": ["linear_system"],
                "B70": ["euler_y_prime_y"],
            },
        },
        "quadrature_x_squared": quadrature,
        "quadrature_parameters": {
            "function": {"id": "square", "expression": "x*x"},
            "bounds": [quadrature_left, quadrature_right],
            "interval_grid": list(quadrature_grid),
            "reference_integral": {
                "kind": "exact value",
                "fraction": str(quadrature_reference),
                "decimal": float(quadrature_reference),
            },
        },
        "linear_system": {
            "matrix": [list(row) for row in matrix],
            "right_hand_side": list(vector),
            "exact_solution": [str(value) for value in exact_solution],
            "floating_solution": list(float_solution),
            "residual": list(system_residual),
        },
        "euler_y_prime_y": euler_rows,
        "euler_parameters": {
            "derivative": {
                "id": "identity_derivative",
                "expression": "y",
            },
            "initial_time": euler_initial_time,
            "initial_value": euler_initial_value,
            "target_time": euler_target_time,
            "steps_grid": list(euler_steps_grid),
            "step_rule": "(target_time - initial_time) / steps",
            "reference_solution": {
                "expression": "exp(t)",
                "value_at_target": repr(euler_reference),
            },
        },
        "proof_boundary": "experiments check cases; general guarantees require the method's theorem",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical_json_bytes(build_results()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
