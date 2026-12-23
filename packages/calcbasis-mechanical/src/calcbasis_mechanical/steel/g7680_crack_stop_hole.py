"""mechanical/G-7680 — drilled hole that stops a fatigue crack, after FHWA-IF-13-020, chapter 3."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7680"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    given = v["stress_intensity_range"]
    if given is not None:
        intensity, edge = given, 1.0
    elif v["stress_range"] is None or v["crack_length"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the stress range and the crack length are needed. No result is returned.",
            hint="Enter both, or enter stress_intensity_range from your own analysis.",
        )
    else:
        intensity = v["stress_range"] * sqrt(pi * v["crack_length"] / 1000.0)
        edge = 1.25 if v["crack_type"] == "edge" else 1.0
    needed = 2000.0 * edge * (intensity / 10.5) ** 2 / v["yield_strength"]
    least = max(needed, 25.4)
    out = {"least_diameter": least, "calculated_diameter": needed, "intensity_range": intensity}
    hole = v["hole_diameter"]
    if hole is not None:
        out["utilisation"] = least / hole
        if hole < least:
            ctx.warn("hole_too_small", "The hole is smaller than the crack needs. The crack can start again.")
    if (hole or least) <= 38.1:
        ctx.warn(
            "fill_with_bolt",
            "For holes up to 38 mm the manual recommends a fully tensioned high strength bolt with hardened washers.",
        )
    if least > 101.6:
        ctx.warn(
            "very_large_hole",
            "The hole is larger than the 50 to 100 mm that is usual. Restore the section with splice plates instead.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stop hole for a fatigue crack in a steel girder",
        version="1.0.0",
        summary="Least diameter of the hole that is drilled at the tip of a fatigue crack so that the crack does not grow on.",
        keywords=(
            "crack stop hole diameter",
            "drill hole at fatigue crack tip",
            "crack arrest hole steel bridge repair",
            "stop hole size stress intensity range",
            "止裂孔 直径 疲劳裂纹",
            "钢桥 裂纹 钻孔止裂",
            "裂纹尖端 钻孔 修复",
        ),
        inputs=(
            Param("yield_strength", "Yield stress of the plate.", unit="MPa", symbol="σ_y", **_POS),
            Param(
                "stress_range",
                "Nominal stress range at the crack tip.",
                unit="MPa",
                symbol="S_r",
                required=False,
                **_POS,
            ),
            Param(
                "crack_length",
                "Half the length between the tips of a crack inside the plate, or the full length of a crack from an edge.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "crack_type",
                "Crack inside the plate with two tips, or crack from a free edge.",
                kind="choice",
                choices=("center", "edge"),
                default="center",
                default_reason="Crack with two tips.",
            ),
            Param(
                "stress_intensity_range",
                "Range of the stress intensity factor from your own analysis. It replaces the stress range, crack length and crack type.",
                unit="MPa*m^0.5",
                symbol="K_u",
                required=False,
                **_POS,
            ),
            Param("hole_diameter", "Diameter of the planned hole.", unit="mm", symbol="D_h", required=False, **_POS),
        ),
        outputs=(
            Output("least_diameter", "Least diameter of the hole.", "mm", "D_min"),
            Output("utilisation", "Least diameter over the planned one. At most 1.", "1", "η_D"),
            Output("calculated_diameter", "Diameter by the formula, before the least size of 25.4 mm.", "mm", "D_c"),
            Output("intensity_range", "Range of the stress intensity factor.", "MPa*m^0.5", "K_r"),
        ),
        formulas=(
            "K_r = S_r·√(π·a)",
            "K_r/√ρ ≤ 10.5·√σ_y, with K_r in MPa·√m, ρ in m and σ_y in MPa",
            "D_c = 2·ρ = 2·(K_r/10.5)²/σ_y",
            "Crack from an edge: D_c is increased by 25 %",
            "D_min = max(D_c; 25.4 mm)",
        ),
        assumptions=(
            "The hole removes the whole crack tip, and its edge is smooth.",
            "The stress at the crack is a uniform membrane stress.",
        ),
        limitations=(
            "Figures 20 and 21 of the manual print S_r without its square. Figures 18 and 19, which they are derived from, give the square, and it is used here.",
            "Holes alone do not stop cracks from distortion. Remove the cause of the movement first.",
            "Check the strength of the section with the crack and the holes, and find the tips with dye or ultrasonic tests.",
            "Do not cut the holes with a flame.",
            "The manual dates from 2013 and serves steel highway bridges in service. Check the rules that your project uses.",
        ),
        sources=(fhwa("fatigue_repair", "Chapter 3, Hole Drilling", "Figures 18 to 21 on pages 27 and 28."),),
        related=(
            "mechanical/G-7681",
            "mechanical/G-7654",
        ),
        formula=_formula,
    )
)
