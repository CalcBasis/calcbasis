"""mechanical/B-01 — ISO metric thread geometry and tensile stress area."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import H_OVER_P, ISO_68_1, ISO_261, ISO_898_1, pitch_diameter, pitch_plausible, resolve_pitch


def _formula(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    height = H_OVER_P * pitch  # H
    d2 = pitch_diameter(d, pitch)  # d - 0.75 H
    d1 = d - 1.25 * height  # basic minor diameter
    d3 = d1 - height / 6.0  # external-thread root diameter
    ds = (d2 + d3) / 2.0
    return {
        "pitch": pitch,
        "fundamental_triangle_height": height,
        "pitch_diameter": d2,
        "minor_diameter": d1,
        "root_diameter": d3,
        "stress_diameter": ds,
        "stress_area": math.pi / 4.0 * ds**2,
        "root_area": math.pi / 4.0 * d3**2,
    }


register(
    Calculation(
        id="mechanical/B-01",
        name="ISO metric thread geometry and tensile stress area",
        version="1.0.0",
        summary=(
            "Basic dimensions of an ISO metric (M) 60° thread from nominal diameter and pitch: "
            "pitch diameter d2, minor diameter d1, root diameter d3 and the nominal tensile stress "
            "area As used for bolt stress calculations. Not for unified inch (UN), trapezoidal or pipe threads."
        ),
        keywords=(
            "thread",
            "metric",
            "ISO",
            "stress area",
            "As",
            "pitch diameter",
            "minor diameter",
            "bolt",
            "screw",
            "M12",
            "螺纹",
            "应力截面积",
            "中径",
            "小径",
        ),  # fmt: skip
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal (major) thread diameter d, for example 12 mm for M12.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=1.0,
                soft_max=64.0,
                range_reason="The built-in ISO coarse-pitch series covers M1 to M64.",
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param(
                "pitch",
                "Thread pitch P. Optional: defaults to the ISO coarse pitch for standard sizes. "
                "Give it explicitly for fine-pitch threads.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        checks=(
            Check(
                "pitch_too_large",
                "hard",
                "pitch must not exceed 0.3 × nominal_diameter (no ISO metric thread is that coarse)",
                pitch_plausible,
                hint="Check that pitch and nominal_diameter are not swapped and that both carry the right unit.",
            ),
        ),
        outputs=(
            Output("stress_area", "Nominal tensile stress area As.", "mm**2", "As"),
            Output("pitch_diameter", "Basic pitch diameter d2.", "mm", "d2"),
            Output("minor_diameter", "Basic minor diameter d1 (D1 of the internal thread).", "mm", "d1"),
            Output("root_diameter", "Minor (root) diameter of the external thread d3.", "mm", "d3"),
            Output("root_area", "Cross-section area at the root diameter d3.", "mm**2", "A3"),
            Output("pitch", "Pitch used (given, or the ISO coarse default).", "mm", "P"),
            Output(
                "fundamental_triangle_height", "Height of the fundamental triangle H.", "mm", "H", intermediate=True
            ),
            Output("stress_diameter", "Stress diameter ds = (d2 + d3)/2.", "mm", "ds", intermediate=True),
        ),
        formulas=(
            "H = (√3 / 2) · P",
            "d2 = d − 0.75 · H = d − 0.649519 · P",
            "d1 = d − 1.25 · H = d − 1.082532 · P",
            "d3 = d1 − H / 6 = d − 1.226869 · P",
            "ds = (d2 + d3) / 2",
            "As = (π / 4) · ds²",
            "A3 = (π / 4) · d3²",
        ),
        assumptions=(
            "ISO metric thread with the 60° basic profile (ISO 68-1).",
            "Nominal (basic) dimensions; tolerances and coatings are not included.",
        ),
        limitations=(
            "Not valid for unified inch (UN/UNR), Whitworth, trapezoidal, buttress or pipe threads.",
            "Fine-pitch values are computed as given and are not checked against the standard fine-pitch series.",
        ),
        sources=(ISO_68_1, ISO_898_1, ISO_261),
        related=("mechanical/B-02-long", "mechanical/B-05"),
        formula=_formula,
    )
)
