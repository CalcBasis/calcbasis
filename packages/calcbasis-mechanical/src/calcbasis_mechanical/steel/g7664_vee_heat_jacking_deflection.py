"""mechanical/G-7664 — layout of vee heats and control of the jacking force by deflection, after FHWA-IF-99-004, chapter 3."""

from __future__ import annotations

from math import atan, degrees, floor, radians, tan

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7664"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_CASE = {"simple": 12.0, "fixed": 24.0}
_WIDEST = 254.0  # mm


def _formula(v, ctx):
    width = v["width"]
    height = v["depth_ratio"] * width
    opening = 2.0 * height * tan(radians(v["vee_angle"]) / 2.0)
    most = min(0.5 * width, _WIDEST)
    out = {
        "vee_height": height,
        "vee_opening": opening,
        "opening_ratio": opening / width,
        "largest_opening": most,
        "largest_angle": degrees(2.0 * atan(most / (2.0 * height))),
    }
    if opening > most * (1.0 + 1e-9):
        ctx.warn("vee_too_wide", "The open end is wider than half the plate or 254 mm. Use a smaller angle.")
    if v["yield_zone"] is not None:
        out["vees_at_once"] = float(floor(v["yield_zone"] / width + 1e-9)) + 1.0
    if v["span"] is not None:
        span = v["span"] * 1000.0
        stress = v["stress_ratio"] * v["yield_strength"]
        out["jacking_deflection"] = stress * span**2 / (_CASE[v["support"]] * v["elastic_modulus"] * width / 2.0)
        out["jacking_stress"] = stress
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vee heat layout and jacking deflection for heat straightening",
        version="1.0.0",
        summary="Opening of a vee heat, the largest vee angle for the plate width, the number of vees heated together, and the cold jacking deflection that marks the allowed jacking force.",
        keywords=(
            "vee heat geometry heat straightening",
            "vee angle open end width plate",
            "jacking deflection 50 percent of yield",
            "spacing of simultaneous vee heats",
            "V形加热 尺寸 角度",
            "热矫正 顶推 挠度 控制",
            "火焰矫正 三角形加热 宽度",
        ),
        inputs=(
            Param("width", "Width of the plate or flange in the plane of the bend.", unit="mm", symbol="W", **_POS),
            Param("vee_angle", "Angle of the vee heat.", unit="deg", symbol="θ", hard_max=60.0, **_POS),
            Param(
                "depth_ratio",
                "Height of the vee over the plate width.",
                unit="1",
                symbol="d_r",
                default=1.0,
                default_reason="Vee over the full width.",
                hard_min=0.75,
                hard_max=1.0,
            ),
            Param(
                "yield_zone",
                "Length of the bent zone, for the number of vees.",
                unit="mm",
                symbol="L_z",
                required=False,
                **_POS,
            ),
            Param(
                "span",
                "Distance between the supports of the element, with the jack in the middle.",
                unit="m",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param(
                "support",
                "'simple' for free ends, 'fixed' for ends held against rotation.",
                kind="choice",
                choices=("simple", "fixed"),
                default="simple",
                default_reason="Simple span.",
            ),
            Param(
                "stress_ratio",
                "Bending stress from the jack over the yield strength.",
                unit="1",
                symbol="k",
                default=0.5,
                default_reason="Limit of the manual.",
                hard_max=0.5,
                **_POS,
            ),
            Param("yield_strength", "Yield strength of the steel.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
        ),
        outputs=(
            Output("vee_opening", "Width of the vee at its open end.", "mm", "V"),
            Output("largest_angle", "Largest vee angle for this plate.", "deg", "θ_max"),
            Output(
                "jacking_deflection", "Deflection under the jack, measured cold, at the allowed stress.", "mm", "δ_max"
            ),
            Output("vees_at_once", "Largest number of vees heated at the same time.", "1", "n_v"),
            Output("opening_ratio", "Opening over the plate width.", "1", "V_r"),
            Output("largest_opening", "Largest opening of the vee.", "mm", "V_max", intermediate=True),
            Output("vee_height", "Height of the vee.", "mm", "h", intermediate=True),
            Output("jacking_stress", "Bending stress from the jack.", "MPa", "f_j", intermediate=True),
        ),
        formulas=(
            "h = d_r·W; V = 2·h·tan(θ/2)",
            "V_max = min(W/2, 254 mm); θ_max = 2·atan(V_max/(2·h))",
            "n_v = floor(L_z/W) + 1",
            "δ_max = k·F_y·L²/(12·E·W/2), simple ends",
            "δ_max = k·F_y·L²/(24·E·W/2), fixed ends",
        ),
        assumptions=(
            "Elastic deflection of a uniform element that is symmetric about the bending axis, with one force in the middle.",
            "Vees that are heated together stay at least one plate width apart.",
        ),
        limitations=(
            "The deflection method leaves residual moments out. Use half the value for the first two heats.",
            "A composite girder flange is held by its web: use the calculation for composite girders.",
            "The opening limits are good practice from the manual, which gives 20 to 30 degrees as the usual angles.",
            "The manual is from 1998. Check the current rules of the bridge owner and of AASHTO for heat straightening.",
        ),
        sources=(
            fhwa(
                "heat_straightening",
                "Chapter 3",
                "Equations 3.10 and 3.13 to 3.16 with Example 3.2. The deflection is derived without the rounding of the manual.",
            ),
        ),
        related=(
            "mechanical/G-7661",
            "mechanical/G-7662",
        ),
        formula=_formula,
    )
)
