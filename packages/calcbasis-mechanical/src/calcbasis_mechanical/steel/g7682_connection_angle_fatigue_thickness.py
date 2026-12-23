"""mechanical/G-7682 — thickness of connection angles that avoids fatigue cracks, after FHWA-IF-13-020, chapter 4."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7682"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    gauge, span, thick = v["gauge"], v["span"], v["angle_thickness"]
    limit = 12.0 * gauge**2 / span
    out = {"greatest_thickness": limit, "thickness_use": thick / limit, "least_gauge": sqrt(thick * span / 12.0)}
    if thick > limit:
        ctx.warn(
            "angle_too_stiff", "The angle is thicker than the rule allows. Use a thinner angle or a wider bolt gauge."
        )
    if v["stress_range"] is not None:
        out["stress_use"] = v["stress_range"] / 165.0
        if v["stress_range"] >= 165.0:
            ctx.warn(
                "stress_range_too_high",
                "The measured bending stress range is not below 165 MPa (24 ksi). Expect fatigue cracks.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Greatest thickness of connection angles against fatigue cracks",
        version="1.0.0",
        summary="Greatest thickness and least bolt gauge of the angles at the end of a stringer or floor beam, so that they bend without fatigue cracks.",
        keywords=(
            "connection angle thickness fatigue cracking",
            "stringer end connection angle flexibility",
            "clip angle bolt gauge fatigue bridge",
            "double angle connection secondary bending cracks",
            "连接角钢 厚度 疲劳开裂",
            "纵梁 端部 角钢 柔性 螺栓线距",
            "铁路桥 连接角钢 裂纹",
        ),
        inputs=(
            Param(
                "gauge",
                "Distance from the back of the angle to the bolt line in the outstanding leg.",
                unit="mm",
                symbol="g",
                **_POS,
            ),
            Param("span", "Distance between the girders that the beam spans.", unit="mm", symbol="L", **_POS),
            Param("angle_thickness", "Thickness of the angle.", unit="mm", symbol="t", **_POS),
            Param(
                "stress_range",
                "Measured bending stress range in the angle.",
                unit="MPa",
                symbol="S_m",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("greatest_thickness", "Greatest thickness of the angle.", "mm", "t_max"),
            Output("thickness_use", "Thickness over the greatest one. At most 1.", "1", "η_t"),
            Output("least_gauge", "Least bolt gauge for this thickness.", "mm", "g_min"),
            Output("stress_use", "Measured stress range over 165 MPa. Must be below 1.", "1", "η_S"),
        ),
        formulas=(
            "t ≤ 12·g²/L",
            "g_min = √(t·L/12)",
            "S_m < 165 MPa (24 ksi)",
        ),
        assumptions=(
            "The gauge, span and thickness are in the same unit.",
            "The beam is designed as simply supported, and the angles only follow its end rotation.",
        ),
        limitations=(
            "The angles must still carry the shear. This rule only limits their stiffness.",
            "Prying, the bolts or rivets, and coped beam ends are not covered.",
            "The manual dates from 2013 and serves steel highway bridges in service. Check the rules that your project uses.",
        ),
        sources=(fhwa("fatigue_repair", "Chapter 4, Connection Angles", "Figure 67 on page 85."),),
        related=(
            "mechanical/G-7680",
            "mechanical/G-6304",
        ),
        formula=_formula,
    )
)
