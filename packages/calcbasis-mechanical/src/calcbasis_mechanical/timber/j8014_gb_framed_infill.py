"""mechanical/J-8014 — timber-framed infill wall under wind and earthquake (GB/T 50361)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..masonry._common import gb55001, gb55002
from ._common import gb50005, gb50361

CALC_ID = "mechanical/J-8014"


_ALPHA = {"6": 0.04, "7": 0.08, "7_015g": 0.12, "8": 0.16, "8_030g": 0.24}  # Table 5.1.3


def _formula(v, ctx):
    wind, spacing, height = max(v["wind_load"], 1.0), v["stud_spacing"] / 1000.0, v["height"]
    seismic = 5.0 * _ALPHA[v["intensity"]] * v["weight"]
    load = max(v["wind_factor"] * wind, v["seismic_factor"] * seismic + 0.2 * v["wind_factor"] * wind)
    moment, shear = load * spacing * height**2 / 8.0, load * spacing * height / 2.0
    width, depth = v["width"], v["depth"]
    bending = 6e6 * moment / (width * depth**2)
    stress = 1500.0 * shear / (width * depth)
    # kN/m = N/mm
    deflection = 5.0 * wind * spacing * (1000.0 * height) ** 4 / (384.0 * v["modulus"] * width * depth**3 / 12.0)
    limit = 1000.0 * height / (360.0 if v["finish"] == "rigid" else 250.0)
    parts = bending / v["bending_strength"], stress / v["shear_strength"], deflection / limit
    if max(parts[:2]) > 1.0 + 1e-9:
        ctx.warn("overloaded", "The studs are not strong enough. Use deeper or closer studs.")
    if parts[2] > 1.0 + 1e-9:
        ctx.warn("too_soft", "The studs bend too much in the wind. Use deeper or closer studs.")
    return {
        "utilization": max(parts),
        "design_load": load,
        "moment": moment,
        "bending_stress": bending,
        "shear_stress": stress,
        "deflection": deflection,
        "deflection_limit": limit,
        "seismic_load": seismic,
        "parallel_force": seismic * height * v["length"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber-framed infill wall under wind and earthquake (GB/T 50361)",
        version="1.0.0",
        summary="Bending, shear and deflection of the studs of a timber-framed infill or outer wall under wind and earthquake forces across it, and the earthquake force along the wall for its fixings.",
        keywords=(
            "infill wall",
            "timber framework",
            "wall stud",
            "outer wall",
            "facade",
            "木骨架组合墙体",
            "墙骨柱",
            "外墙",
            "非承重墙",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "height",
                "Height of the studs between their fixings.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stud_spacing",
                "Distance between the studs.",
                unit="mm",
                symbol="s",
                required=False,
                default=610.0,
                default_reason="wall boards of 1220 mm",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "wind_load",
                "Characteristic wind load on the wall. Values below 1.0 kPa count as 1.0 kPa.",
                unit="kPa",
                symbol="w_k",
                hard_min=0.0,
            ),
            Param(
                "intensity",
                "Earthquake intensity, with the design ground acceleration where it is higher.",
                kind="choice",
                choices=("6", "7", "7_015g", "8", "8_030g"),
            ),
            Param(
                "weight",
                "Weight of the wall per area.",
                unit="kPa",
                symbol="g_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of the wall, for the force along it.",
                unit="m",
                symbol="L",
                required=False,
                default=1.0,
                default_reason="force on one metre",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Design bending strength of the studs with its factors.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "finish",
                "rigid: brittle finish, limit H/360. flexible: limit H/250.",
                kind="choice",
                choices=("rigid", "flexible"),
                required=False,
                default="rigid",
                default_reason="gypsum board or plaster",
            ),
            Param(
                "wind_factor",
                "Partial factor of the wind load.",
                symbol="γ_w",
                required=False,
                default=1.5,
                default_reason="GB 55001; GB/T 50361 still prints 1.4",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "seismic_factor",
                "Partial factor of the earthquake force.",
                symbol="γ_E",
                required=False,
                default=1.4,
                default_reason="GB 55002; GB/T 50361 still prints 1.3",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Largest utilization. Safe up to 1.", "1", "u"),
            Output("design_load", "Largest design load across the wall.", "kPa", "q_d"),
            Output("moment", "Bending moment of a stud.", "kN*m", "M"),
            Output("bending_stress", "Bending stress.", "MPa", "σ_m"),
            Output("shear_stress", "Shear stress.", "MPa", "τ"),
            Output("deflection", "Deflection under the characteristic wind load.", "mm", "w"),
            Output("deflection_limit", "Limit of the deflection.", "mm", "w_lim"),
            Output("seismic_load", "Characteristic earthquake load across the wall.", "kPa", "q_Ek"),
            Output("parallel_force", "Characteristic earthquake force along the wall.", "kN", "P_Ek"),
        ),
        formulas=(
            "q_Ek = β_E·α_max·g_k, β_E = 5.0; P_Ek = β_E·α_max·g_k·H·L",
            "q_d = max(γ_w·w_k, γ_E·q_Ek + 0.2·γ_w·w_k)",
            "M = q_d·s·H²/8, σ_m = 6·M/(b·h²) ≤ f_m",
            "τ = 1.5·q_d·s·H/(2·b·h) ≤ f_v",
            "w = 5·w_k·s·H⁴/(384·E·I) ≤ H/360 or H/250",
        ),
        assumptions=(
            "The studs are hinged at both ends and carry the wall alone, without help of the boards.",
            "Wind and earthquake act at right angles to the wall.",
        ),
        limitations=(
            "The wall carries only its own weight. For load-bearing studs use mechanical/J-8008.",
            "The deflection limits are those of wall studs in GB 50005, Table 4.3.15.",
            "Check the fixings at the top and foot of the wall for the same loads; the anchorage in the structure must be stronger than the connector.",
            "For the printed combinations of GB/T 50361 enter 1.4 and 1.3 as factors.",
        ),
        sources=(
            gb50361("5.1.2 to 5.1.8", "Least wind load, earthquake forces, combinations and hinged studs."),
            gb50005("4.3.15", "Limits for the deflection of wall studs."),
            gb55001("3.1.13", "Partial factor 1.5 of variable loads."),
            gb55002("4.3.2", "Partial factor 1.4 of horizontal earthquake action."),
        ),
        related=(
            "mechanical/J-8008",
            "mechanical/J-2302",
            "mechanical/J-6104",
        ),
        formula=_formula,
    )
)
