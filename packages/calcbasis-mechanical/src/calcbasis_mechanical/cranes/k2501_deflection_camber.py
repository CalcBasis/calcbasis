"""mechanical/K-2501 — deflection and camber of a crane girder (IS 807)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import GRAVITY, INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-2501"


def _formula(v, ctx):
    span = v["span"]
    base = v["trolley_base"]
    if base >= span:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the trolley is longer than the span.", hint="Check trolley_base and span."
        )
    stiffness = v["modulus"] * 1e9 * v["inertia"] * 1e-8  # N·m²
    dead = 5.0 * v["girder_mass"] * GRAVITY * span**4 / (384.0 * stiffness)
    wheels = (v["trolley_mass"] + v["load_mass"]) * 1000.0 * GRAVITY
    arm = (span - base) / 2.0
    live = wheels / 2.0 * arm * (3.0 * span**2 - 4.0 * arm**2) / (24.0 * stiffness)
    total = dead + live
    divisor = 750.0 if span >= 12.0 else 600.0
    allowed = span / divisor
    use = total / allowed
    if use > 1.0 + 1e-9:
        ctx.warn("deflection_too_large", f"The girder bends more than span/{divisor:.0f}.")
    camber = dead + live / 2.0
    return {
        "utilization": 100.0 * use,
        "total_deflection": total * 1000.0,
        "allowed_deflection": allowed * 1000.0,
        "dead_deflection": dead * 1000.0,
        "live_deflection": live * 1000.0,
        "span_ratio": span / total,
        "needed_inertia": v["inertia"] * use,
        "camber": camber * 1000.0,
        "quarter_camber": 0.75 * camber * 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Deflection and camber of a bridge crane girder",
        version="1.0.0",
        summary="Deflection of a crane girder at midspan from its own mass, the trolley and the rated load, the limit of span/750 or span/600, the needed second moment of area, and the camber, by IS 807.",
        keywords=(
            "crane girder deflection limit",
            "bridge crane span/750",
            "crane girder camber",
            "overhead crane deflection",
            "IS 807",
            "主梁挠度",
            "主梁上拱度",
            "桥式起重机静刚度",
        ),
        inputs=(
            positive("span", "Span of the crane.", "m", "l"),
            positive("inertia", "Second moment of area of one girder about its level axis.", "cm**4", "I"),
            positive("girder_mass", "Mass of one girder for each metre, with walkway and rail.", "kg/m", "q"),
            positive("load_mass", "Rated load on this girder: half of it for two girders.", "t", "m_Q"),
            optional_zero("trolley_mass", "Trolley mass on this girder.", "t", "m_t", "no trolley mass given"),
            optional_zero("trolley_base", "Distance of the trolley wheels on this girder.", "m", "a", "one point load"),
            positive(
                "modulus",
                "Elastic modulus.",
                "GPa",
                "E",
                required=False,
                default=210.0,
                default_reason="structural steel, IS 807 table 2 (2.1·10⁵ N/mm²)",
            ),
        ),
        outputs=(
            Output("utilization", "Deflection over its limit.", "percent", "η"),
            Output("total_deflection", "Deflection from all loads.", "mm", "δ"),
            Output("allowed_deflection", "Largest deflection.", "mm", "δ_all"),
            Output("dead_deflection", "Deflection from the mass of the girder.", "mm", "δ_G"),
            Output("live_deflection", "Deflection from trolley and rated load.", "mm", "δ_Q"),
            Output("span_ratio", "Span over deflection.", "1", "l/δ"),
            Output("needed_inertia", "Second moment of area that just meets the limit.", "cm**4", "I_req"),
            Output("camber", "Camber at midspan.", "mm", "c_0"),
            Output("quarter_camber", "Camber at the quarter points, for a parabola.", "mm", "c_4"),
        ),
        formulas=(
            "δ_G = 5·q·g·l⁴/(384·E·I)",
            "δ_Q = (m_Q + m_t)·g/2·e·(3·l² − 4·e²)/(24·E·I), e = (l − a)/2",
            "δ = δ_G + δ_Q ≤ δ_all = l/750 from 12 m on, l/600 below 12 m",
            "η = δ/δ_all, I_req = I·η",
            "c_0 = δ_G + δ_Q/2, c_4 = 0.75·c_0",
        ),
        assumptions=(
            "The girder rests freely on the end carriages and has the same section over its length.",
            "The trolley stands in the middle and loads its two wheels equally. No impact factor is used, as IS 807 asks.",
        ),
        limitations=(
            INDIAN + " Many codes count only trolley and load, or ask for other limits.",
            "IS 807 names the camber as roughly the dead load deflection plus half the live load deflection. The parabola is the usual shape, not a rule of that code.",
            "At exactly 12 m the code gives no limit; the stricter one is used.",
            "Shear deflection is left out. It adds a few percent for deep, short girders.",
        ),
        sources=(is807("clauses 20 and 21", "Limits of deflection, and camber."), STATICS),
        related=("mechanical/K-2309", "mechanical/K-3305", "mechanical/G-8210"),
        formula=_formula,
    )
)
