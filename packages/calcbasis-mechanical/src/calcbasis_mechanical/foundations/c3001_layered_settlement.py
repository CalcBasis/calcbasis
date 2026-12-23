"""mechanical/C-3001 — Settlement of a footing by layers (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive
from ._ground import LAYERS, by_layers, corner, experience_factor, need, step

CALC_ID = "mechanical/C-3001"

POINTS = {
    "centre": (4.0, 0.5, 0.5),
    "corner": (1.0, 1.0, 1.0),
    "middle_of_width": (2.0, 0.5, 1.0),
    "middle_of_length": (2.0, 1.0, 0.5),
}


def _formula(v, ctx):
    p, b, length = v["pressure"], v["width"], v["length"]
    count, part_b, part_l = POINTS[v["point"]]
    side_b, side_l = part_b * b, part_l * length
    height = step(min(b, length))
    s = by_layers(lambda z: count * corner(side_b, side_l, z), v["layers"], min(side_b, side_l), height)
    psi = v["experience_factor"]
    if psi is None:
        f_ak = need(
            v["bearing_capacity"],
            "bearing_capacity",
            CALC_ID,
            "Give bearing_capacity f_ak for Table 5.3.5, or experience_factor from local records.",
        )
        psi = experience_factor(s["modulus"], p / f_ak)
        if not 2.5 <= s["modulus"] <= 20.0:
            ctx.warn(
                "modulus_outside_table",
                f"The mean modulus of {s['modulus']:.3g} MPa lies outside Table 5.3.5 (2.5 to 20 MPa). The value at the end of the table is used.",
            )
    if v["bottom"] == "soil" and s["share"] > 2.5 * (1.0 + 1e-9):
        ctx.warn(
            "layers_too_shallow",
            f"The lowest {height:g} m still give {s['share']:.3g} % of the settlement; the limit is 2.5 %. Add deeper layers.",
        )
    if v["bottom"] == "rock":
        ctx.warn(
            "rock_below",
            "Rock close below the base raises the stress above it. GB 50007, 5.3.8 and 6.2.2, then asks for a larger settlement.",
        )
    return {
        "settlement": psi * p * s["settlement"],
        "calculated_settlement": p * s["settlement"],
        "used_factor": psi,
        "mean_modulus": s["modulus"],
        "lowest_share": s["share"],
        "calculation_depth": s["depth"],
        "slice_height": height,
        "stress_area": s["area"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Settlement of a footing by layers (GB 50007)",
        version="1.0.0",
        summary="Final settlement of a rectangular footing on layered soil to GB 50007-2011, 5.3.5 to 5.3.7, with the experience factor and the test whether the layers reach deep enough.",
        keywords=(
            "footing settlement",
            "settlement by layers",
            "compression modulus",
            "分层总和法",
            "最终沉降",
            "沉降计算经验系数",
            "地基变形",
            "压缩模量",
            "GB 50007",
        ),
        inputs=(
            positive(
                "pressure",
                "Pressure at the base from the quasi-permanent loads, less the weight of the soil dug out.",
                "kPa",
                "p_0",
            ),
            positive("width", "Side of the base.", "m", "b"),
            positive("length", "Other side of the base. For a strip take at least 10 times the width.", "m", "l"),
            LAYERS,
            Param(
                "point",
                "Point of the base for which the settlement counts.",
                kind="choice",
                choices=tuple(POINTS),
                default="centre",
                default_reason="the largest settlement",
            ),
            positive(
                "bearing_capacity",
                "Characteristic bearing capacity, for the experience factor of Table 5.3.5.",
                "kPa",
                "f_ak",
                False,
            ),
            positive(
                "experience_factor", "Experience factor from local records. It replaces the table.", "1", "ψ_s", False
            ),
            Param(
                "bottom",
                "What lies below the last layer.",
                kind="choice",
                choices=("soil", "rock"),
                default="soil",
                default_reason="the test of the depth then applies",
            ),
        ),
        outputs=(
            Output("settlement", "Final settlement.", "mm", "s"),
            Output("calculated_settlement", "Settlement before the experience factor.", "mm", "s'"),
            Output("used_factor", "Experience factor that is used.", "1", "ψ"),
            Output("mean_modulus", "Mean modulus of the layers, weighted with the stress.", "MPa", "E_m"),
            Output("lowest_share", "Share of the lowest slice in the settlement; at most 2.5 %.", "percent", "δ_n"),
            Output("calculation_depth", "Depth of all layers.", "m", "z_n"),
            Output("slice_height", "Height of the lowest slice.", "m", "Δz"),
            Output("stress_area", "Integral of the stress factor over the depth.", "m", "A_z"),
        ),
        formulas=(
            "A_i = ∫ α dz over layer i = z_i·α_i − z_(i−1)·α_(i−1), α for the chosen point",
            "s' = Σ p_0·A_i/E_si",
            "E_m = Σ A_i/Σ(A_i/E_si)",
            "s = ψ·s', ψ = ψ_s from Table 5.3.5 by E_m and p_0/f_ak",
            "δ_n = Δs'_n/s' ≤ 2.5 %, Δs'_n from the lowest Δz",
            "Δz = 0.3, 0.6, 0.8 or 1.0 m for b ≤ 2, 4, 8 or > 8 m",
        ),
        assumptions=(
            "The base is flexible and the stress is that of uniform elastic ground.",
            "Between the two rows of Table 5.3.5 and between its columns the factor is linear.",
        ),
        limitations=(
            SCOPE,
            "Without neighbouring loads; with them use mechanical/C-3003.",
            "Rebound of a deep pit is not included.",
            "The settlement of soft clay may take years, see mechanical/C-3201.",
        ),
        sources=(
            gb50007(
                "5.3.5 to 5.3.7, Tables 5.3.5 and 5.3.7, Appendix K",
                "Settlement by layers, experience factor and depth.",
            ),
        ),
        related=(
            "mechanical/C-3002",
            "mechanical/C-3003",
            "mechanical/C-1307",
            "mechanical/C-3101",
        ),
        formula=_formula,
    )
)
