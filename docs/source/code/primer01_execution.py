"""Execution companion for Primer P01.

Original O002 project code, dedicated to the public domain under CC0 1.0; see
``LICENSE-CODE.md``. This module deliberately uses only the Python standard
library so that the first experiment runs in a clean local environment.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import platform
import sys
from typing import Any, Iterable, MutableMapping


SCHEMA = "o002.p01.execution.v1"


def scalar_snapshot() -> list[dict[str, Any]]:
    """Return examples of five scalar types in a JSON-safe form.

    Cross-edition fixture names are retained: ``jumlah`` means count,
    ``toleransi`` tolerance, ``lulus`` passed, and ``catatan`` note.
    The literal ``uji A`` means trial A; these names are data, not keywords.
    """

    values = (
        ("jumlah", 8),
        ("toleransi", 0.01),
        ("label", "uji A"),
        ("lulus", True),
        ("catatan", None),
    )
    return [
        {"name": name, "type": type(value).__name__, "value": value}
        for name, value in values
    ]


def circle_area(radius: float) -> float:
    """Compute the area of a circle with a nonnegative radius."""

    if radius < 0:
        raise ValueError("radius must not be negative")
    return math.pi * radius**2


def computation_and_display(left: int, right: int) -> dict[str, Any]:
    """Separate the computed value from the text chosen for display."""

    value = left + right
    return {
        "computed_value": value,
        "display_text": f"{left} + {right} = {value}",
    }


def run_cells(
    cells: Iterable[str],
    namespace: MutableMapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Run cells in order and return user-defined names.

    Omitting ``namespace`` creates a clean namespace. Passing an existing
    namespace simulates a notebook kernel that retains state. This function
    is only for trusted code snippets written by the learner.
    """

    working: MutableMapping[str, Any]
    working = {} if namespace is None else namespace
    for number, cell in enumerate(cells, start=1):
        compiled = compile(cell, f"<o002.p01.cell.{number}>", "exec")
        exec(compiled, working)
    return {
        name: value
        for name, value in working.items()
        if not name.startswith("__")
    }


def build_receipt() -> dict[str, Any]:
    """Build a small record tying the P01 examples to the local runtime."""

    # ``hasil`` means ``result``.  It is retained as a cross-edition fixture
    # so the clean-kernel example and its versioned receipt stay comparable.
    clean = run_cells(("data = 7", "hasil = data * 2"))
    return {
        "schema": SCHEMA,
        "runtime": {
            "implementation": platform.python_implementation(),
            "python": platform.python_version(),
        },
        "scalars": scalar_snapshot(),
        "circle_area_radius_3": circle_area(3),
        "computation_and_display": computation_and_display(2, 3),
        "clean_run": {"data": clean["data"], "hasil": clean["hasil"]},
    }


def canonical_json_bytes(payload: dict[str, Any]) -> bytes:
    """Serialize a payload to the project's canonical UTF-8 JSON format."""

    return (
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def write_receipt(output: Path) -> None:
    """Write the P01 record deterministically."""

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(canonical_json_bytes(build_receipt()))


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/p01-results.json"),
        help="path to the JSON record",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    write_receipt(args.output)
    print(f"P01 record written to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
