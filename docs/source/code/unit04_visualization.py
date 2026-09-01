"""Deterministic visualization artifacts for Unit 4.

Original O002 project code; see LICENSE-CODE.md.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import hashlib
import io
import json
from math import isfinite
from pathlib import Path
from typing import Sequence

import matplotlib


matplotlib.use("Agg")
from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.collections import PathCollection  # noqa: E402
from matplotlib.container import ErrorbarContainer  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402


SCHEMA = "o002.unit04.visualization.v1"
FIGURE_TITLE = "Measured distance and a constant-speed model"
ALT_TEXT = (
    "A line-and-scatter plot of seven observations at times 0 through 6 seconds. "
    "The horizontal axis shows time in seconds and the vertical axis shows "
    "distance in meters; both start at zero. Circular markers show "
    "measured distances of 1.0, 3.1, 4.8, 7.2, 9.0, 10.9, and 13.1 meters, each "
    "with an uncertainty bar of plus or minus 0.4 meters. A dashed line "
    "shows the model d equals 2t plus 1; every model value lies "
    "within the corresponding observation's uncertainty interval."
)


@dataclass(frozen=True)
class Observation:
    """One distance observation with explicit units and uncertainty."""

    time_s: int
    measured_distance_m: float
    uncertainty_m: float
    model_distance_m: float


OBSERVATIONS = (
    Observation(0, 1.0, 0.4, 1.0),
    Observation(1, 3.1, 0.4, 3.0),
    Observation(2, 4.8, 0.4, 5.0),
    Observation(3, 7.2, 0.4, 7.0),
    Observation(4, 9.0, 0.4, 9.0),
    Observation(5, 10.9, 0.4, 11.0),
    Observation(6, 13.1, 0.4, 13.0),
)


def validate_observations(observations: Sequence[Observation]) -> None:
    """Reject empty, nonfinite, unordered data or nonpositive uncertainties."""

    if not observations:
        raise ValueError("observations must not be empty")

    times = [observation.time_s for observation in observations]
    if times != sorted(times) or len(set(times)) != len(times):
        raise ValueError("times must be unique and sorted in ascending order")

    for observation in observations:
        numeric_values = (
            observation.time_s,
            observation.measured_distance_m,
            observation.uncertainty_m,
            observation.model_distance_m,
        )
        if not all(isfinite(value) for value in numeric_values):
            raise ValueError("all values must be finite")
        if observation.uncertainty_m <= 0:
            raise ValueError("uncertainty must be positive")


def model_is_within_uncertainty(observation: Observation) -> bool:
    """Check whether the model value lies within the observation interval."""

    lower = observation.measured_distance_m - observation.uncertainty_m
    upper = observation.measured_distance_m + observation.uncertainty_m
    return lower <= observation.model_distance_m <= upper


def visible_height_ratio(lower_value: float, upper_value: float, baseline: float) -> float:
    """Compute the apparent-height ratio of two values relative to a baseline."""

    if not all(isfinite(value) for value in (lower_value, upper_value, baseline)):
        raise ValueError("values and baseline must be finite")
    if upper_value < lower_value:
        raise ValueError("upper_value must not be less than lower_value")
    if baseline >= lower_value:
        raise ValueError("the baseline must be less than both values")
    return (upper_value - baseline) / (lower_value - baseline)


def canonical_csv_bytes(observations: Sequence[Observation] = OBSERVATIONS) -> bytes:
    """Serialize data and their units to UTF-8 CSV with LF line endings."""

    validate_observations(observations)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        (
            "time_s",
            "measured_distance_m",
            "uncertainty_m",
            "model_distance_m",
        )
    )
    for observation in observations:
        writer.writerow(
            (
                str(observation.time_s),
                f"{observation.measured_distance_m:.1f}",
                f"{observation.uncertainty_m:.1f}",
                f"{observation.model_distance_m:.1f}",
            )
        )
    return stream.getvalue().encode("utf-8")


def canonical_json_bytes(payload: object) -> bytes:
    """Serialize JSON canonically for hash-based comparisons."""

    return (
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    ).encode("utf-8")


def start_figure() -> tuple[Figure, Axes]:
    """Start explicit construction with a ``figure`` and ``axes`` pair."""

    return plt.subplots(figsize=(8.0, 4.8))


def add_model_line(
    axes: Axes,
    observations: Sequence[Observation] = OBSERVATIONS,
) -> Line2D:
    """Add the model series as a labeled dashed line."""

    validate_observations(observations)
    times = [observation.time_s for observation in observations]
    model = [observation.model_distance_m for observation in observations]
    (line,) = axes.plot(
        times,
        model,
        color="#D55E00",
        linestyle="--",
        linewidth=2,
        label="Model d = 2t + 1",
    )
    return line


def add_measurement_points(
    axes: Axes,
    observations: Sequence[Observation] = OBSERVATIONS,
) -> PathCollection:
    """Add measurements as markers whose meaning does not depend on color."""

    validate_observations(observations)
    times = [observation.time_s for observation in observations]
    measured = [observation.measured_distance_m for observation in observations]
    return axes.scatter(
        times,
        measured,
        marker="o",
        s=36,
        color="#0072B2",
        label="Measurements",
        zorder=3,
    )


def add_uncertainty_bars(
    axes: Axes,
    observations: Sequence[Observation] = OBSERVATIONS,
) -> ErrorbarContainer:
    """Add vertical uncertainty bars without duplicating point markers."""

    validate_observations(observations)
    times = [observation.time_s for observation in observations]
    measured = [observation.measured_distance_m for observation in observations]
    uncertainty = [observation.uncertainty_m for observation in observations]
    return axes.errorbar(
        times,
        measured,
        yerr=uncertainty,
        fmt="none",
        capsize=4,
        ecolor="#4D4D4D",
        label="Uncertainty (±0.4 m)",
        zorder=2,
    )


def label_and_finish_axes(
    axes: Axes,
    observations: Sequence[Observation] = OBSERVATIONS,
) -> None:
    """Explicitly add a title, units, scales, a grid, and a legend."""

    validate_observations(observations)
    times = [observation.time_s for observation in observations]
    axes.set_title(FIGURE_TITLE)
    axes.set_xlabel("Time, t (s)")
    axes.set_ylabel("Distance, d (m)")
    axes.set_xlim(0, 6.25)
    axes.set_ylim(0, 14)
    axes.set_xticks(times)
    axes.set_yticks(range(0, 15, 2))
    axes.grid(True, color="#D9D9D9", linewidth=0.8)
    axes.set_axisbelow(True)
    axes.legend(loc="upper left", frameon=True)


def create_figure(
    observations: Sequence[Observation] = OBSERVATIONS,
) -> tuple[Figure, Axes]:
    """Create a plot with units, honest scales, and redundant visual encodings."""

    validate_observations(observations)
    figure, axes = start_figure()
    add_model_line(axes, observations)
    add_measurement_points(axes, observations)
    add_uncertainty_bars(axes, observations)
    label_and_finish_axes(axes, observations)
    figure.subplots_adjust(left=0.11, right=0.97, bottom=0.15, top=0.87)
    return figure, axes


def write_svg(
    output: Path,
    observations: Sequence[Observation] = OBSERVATIONS,
) -> None:
    """Write a stable SVG with an accessible title and description."""

    output.parent.mkdir(parents=True, exist_ok=True)
    with matplotlib.rc_context(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "svg.fonttype": "none",
            "svg.hashsalt": "o002-unit04-visualization-v1",
        }
    ):
        figure, _ = create_figure(observations)
        try:
            figure.savefig(
                output,
                format="svg",
                metadata={
                    "Title": FIGURE_TITLE,
                    "Description": ALT_TEXT,
                    "Creator": "O002",
                    "Date": None,
                },
            )
        finally:
            plt.close(figure)


def sha256_file(path: Path) -> str:
    """Return a file's SHA-256 digest as lowercase hexadecimal text."""

    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_artifacts(output_dir: Path) -> dict[str, Path]:
    """Write deterministic data, figure, alternative-text, and manifest files."""

    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "data": output_dir / "unit04-data.csv",
        "figure": output_dir / "unit04-figure.svg",
        "alt_text": output_dir / "unit04-alt.txt",
        "manifest": output_dir / "unit04-manifest.json",
    }

    paths["data"].write_bytes(canonical_csv_bytes())
    paths["alt_text"].write_text(ALT_TEXT + "\n", encoding="utf-8", newline="\n")
    write_svg(paths["figure"])

    manifest = {
        "schema": SCHEMA,
        "question": "Are the measurements consistent with the model d = 2t + 1?",
        "units": {"distance": "m", "time": "s", "uncertainty": "m"},
        "encoding": {
            "measurement": "circular markers",
            "model": "dashed line",
            "uncertainty": "vertical error bars",
        },
        "construction": [
            "figure_axes",
            "plot_model",
            "scatter_measurements",
            "errorbar_uncertainty",
            "labels_with_units",
            "legend",
            "accessible_description",
            "deterministic_save",
        ],
        "accessibility": {
            "description": ALT_TEXT,
            "description_file": paths["alt_text"].name,
            "data_table": paths["data"].name,
            "svg_metadata": True,
        },
        "axis_policy": {"x_starts_at_zero": True, "y_starts_at_zero": True},
        "all_model_values_within_uncertainty": all(
            model_is_within_uncertainty(observation)
            for observation in OBSERVATIONS
        ),
        "claim_limit": (
            "The plot shows consistency across seven observations; it does not "
            "prove the model for all times."
        ),
        "artifacts": {
            paths["data"].name: sha256_file(paths["data"]),
            paths["figure"].name: sha256_file(paths["figure"]),
            paths["alt_text"].name: sha256_file(paths["alt_text"]),
        },
    }
    paths["manifest"].write_bytes(canonical_json_bytes(manifest))
    return paths


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    write_artifacts(args.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
