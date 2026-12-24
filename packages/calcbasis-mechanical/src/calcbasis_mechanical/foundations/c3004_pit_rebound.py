"""mechanical/C-3004 — Rebound of the ground below a deep pit (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive
from ._ground import by_layers, corner, step

CALC_ID = "mechanical/C-3004"

POINTS = {
    "centre": (4.0, 0.5, 0.5),
    "corner": (1.0, 1.0, 1.0),
    "middle_of_width": (2.0, 0.5, 1.0),
    "middle_of_length": (2.0, 1.0, 0.5),
}


def _formula(v, ctx):
    p, b, length = v["removed_pressure"], v["width"], v["length"]
    count, part_b, part_l = POINTS[v["point"]]
    side_b, side_l = part_b * b, part_l * length
    s = by_layers(lambda z: count * corner(side_b, side_l, z), v["layers"], min(side_b, side_l), step(min(b, length)))
    psi = v["experience_factor"]
    return {
        "rebound": psi * p * s["settlement"],
        "calculated_rebound": p * s["settlement"],
        "mean_modulus": s["modulus"],
        "calculation_depth": s["depth"],
        "stress_at_bottom": p * count * corner(side_b, side_l, s["depth"]),
        "lowest_share": s["share"],
        "slice_height": step(min(b, length)),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rebound of the ground below a deep pit (GB 50007)",
        version="1.0.0",
        summary="Upward movement of the bottom of an excavation when the weight of the soil is taken away, layer by layer with rebound moduli, from GB 50007-2011, 5.3.10.",
        keywords=(
            "pit rebound",
            "heave of excavation",
            "unloading",
            "rebound modulus",
            "basement excavation",
            "deep pit",
            "地基回弹",
            "回弹变形",
            "基坑回弹",
            "坑底隆起",
            "回弹模量",
            "卸荷",
            "GB 50007",
        ),
        inputs=(
            positive(
                "removed_pressure",
                "Weight of the soil above the bottom of the pit, per area. Below the ground water take off the buoyancy.",
                "kPa",
                "p_c",
            ),
            positive("width", "Side of the pit.", "m", "b"),
            positive("length", "Other side of the pit.", "m", "l"),
            Param(
                "layers",
                "Soil layers below the bottom of the pit, from the top down.",
                kind="table",
                min_rows=1,
                max_rows=50,
                fields=(
                    Param("thickness", "Thickness of the layer.", unit="m", symbol="h_i", hard_min=0.0),
                    Param(
                        "modulus",
                        "Rebound modulus of the layer for the drop of the pressure from its own weight to what is left after the excavation.",
                        unit="MPa",
                        symbol="E_ci",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "point",
                "Point of the pit for which the rebound counts.",
                kind="choice",
                choices=("centre", "corner", "middle_of_width", "middle_of_length"),
                default="centre",
                default_reason="the largest rebound",
            ),
            positive(
                "experience_factor",
                "Experience factor from local records.",
                "1",
                "ψ_c",
                default=1.0,
                default_reason="value of the standard without local experience",
            ),
        ),
        outputs=(
            Output("rebound", "Rebound of the ground at the point.", "mm", "s_c"),
            Output("calculated_rebound", "Rebound before the experience factor.", "mm", "s_c0"),
            Output("mean_modulus", "Mean rebound modulus of the layers, weighted with the stress.", "MPa", "E_m"),
            Output("calculation_depth", "Depth of all layers.", "m", "z_n"),
            Output("stress_at_bottom", "Drop of the pressure at the bottom of the last layer.", "kPa", "σ_n"),
            Output("lowest_share", "Share of the lowest slice in the rebound.", "percent", "δ_n"),
            Output("slice_height", "Height of the lowest slice.", "m", "Δz"),
        ),
        formulas=(
            "A_i = ∫ α dz over layer i = z_i·α_i − z_(i−1)·α_(i−1), α for the chosen point",
            "s_c0 = Σ p_c·A_i/E_ci, s_c = ψ_c·s_c0",
            "E_m = Σ A_i/Σ(A_i/E_ci)",
            "σ_n = α(z_n)·p_c",
            "δ_n = Δs_n/s_c0, Δs_n from the lowest Δz",
        ),
        assumptions=(
            "The excavation acts like an upward load on uniform elastic ground.",
            "The pit is open long enough for the clay to swell.",
        ),
        limitations=(
            SCOPE,
            "The rebound modulus grows fast with depth, because the pressure drops by a smaller part of the own weight there. Use moduli from tests in the right pressure range, not one value for all layers.",
            "Swelling clay, a pit softened by water, or a base that fails by heave need their own checks.",
            "The soil comes back when the building is loaded, see mechanical/C-3005.",
        ),
        sources=(
            gb50007(
                "5.3.10 and its commentary",
                "Formula, factor of 1.0 without local experience, and a worked example with 21.58 mm.",
            ),
        ),
        related=(
            "mechanical/C-3005",
            "mechanical/C-3001",
            "mechanical/C-1307",
        ),
        formula=_formula,
    )
)
