"""mechanical/G-8007 — deflection and rotation limits of a steel member that carries brick."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8007"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    span = v["clear_span"]
    limit = min(span / 600.0, 0.3 * 25.4)
    per_inertia = 5.0 * v["load"] * span**4 / (384.0 * v["elastic_modulus"])
    deflection = per_inertia / (v["second_moment"] * 1e4)
    out = {
        "deflection": deflection,
        "deflection_limit": limit,
        "use": deflection / limit,
        "required_inertia": per_inertia / limit / 1e4,
        "load_at_limit": v["load"] * limit / deflection,
        "reaction": v["load"] * span / 2e3,
    }
    if out["use"] > 1.0:
        ctx.warn(
            "deflection_exceeded",
            f"The deflection is {deflection:.1f} mm. The limit is {limit:.1f} mm. The brick above can crack.",
        )
    if v["toe_movement"] is not None:
        out["rotation_use"] = v["toe_movement"] / (25.4 / 16.0)
        if out["rotation_use"] > 1.0:
            ctx.warn(
                "rotation_exceeded", "The member twists too much. The limit is 1/16 in, 1.6 mm, at the edge of the leg."
            )
    if v["masonry_stress"] is not None:
        if v["bearing_width"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the bearing width is missing. No result is returned.",
                hint="Enter the width of the leg on the brick.",
            )
        out["bearing_length"] = max(out["reaction"] * 1e3 / (v["masonry_stress"] * v["bearing_width"]), 3.0 * 25.4)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection limits of a steel member that carries brick",
        version="1.0.0",
        summary="Deflection of a lintel or shelf beam under brick against span/600 and 0.3 in, the twist limit of 1/16 in, the moment of inertia needed and the bearing length, BIA Technical Note 31B.",
        keywords=(
            "brick lintel deflection limit",
            "L/600 masonry",
            "steel angle lintel deflection",
            "deflection limit beam supporting masonry",
            "BIA Technical Note 31B",
            "shelf angle deflection brick veneer",
            "lintel bearing length",
            "砌体过梁 挠度限值",
            "支承砖墙的梁 挠度",
            "角钢过梁 变形",
            "砖饰面 挠度限值",
        ),
        inputs=(
            Param("clear_span", "Clear span of the opening.", unit="mm", symbol="L", **_POS),
            Param(
                "load",
                "Uniform dead and live load with the weight of the member, without load factors.",
                unit="kN/m",
                symbol="w",
                **_POS,
            ),
            Param("second_moment", "Moment of inertia about the horizontal axis.", unit="cm**4", symbol="I", **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "toe_movement",
                "Vertical movement of the outer edge of the leg from twist.",
                unit="mm",
                symbol="δ_t",
                required=False,
                hard_min=0.0,
            ),
            Param("bearing_width", "Width of the leg on the brick.", unit="mm", symbol="b", required=False, **_POS),
            Param(
                "masonry_stress",
                "Allowable compressive stress of the masonry below the ends.",
                unit="MPa",
                symbol="f_m",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("use", "Deflection over its limit.", "1", "Δ/Δ_lim"),
            Output("deflection", "Deflection at midspan.", "mm", "Δ"),
            Output("deflection_limit", "Smaller of span/600 and 0.3 in (7.62 mm).", "mm", "Δ_lim"),
            Output("required_inertia", "Moment of inertia that just meets the limit.", "cm**4", "I_req"),
            Output("load_at_limit", "Uniform load at which the limit is reached.", "kN/m", "w_lim"),
            Output("rotation_use", "Movement from twist over its limit of 1/16 in.", "1", "δ_t/δ_lim"),
            Output("bearing_length", "Length of bearing needed at each end, at least 3 in (76 mm).", "mm", "F"),
            Output("reaction", "Reaction at each end.", "kN", "R", intermediate=True),
        ),
        formulas=(
            "Δ = 5·w·L⁴/(384·E·I)",
            "Δ_lim = min(L/600, 7.62 mm)",
            "I_req = I·Δ/Δ_lim, w_lim = w·Δ_lim/Δ",
            "δ_lim = 25.4/16 = 1.59 mm",
            "R = w·L/2, F = R/(f_m·b) ≥ 76.2 mm",
        ),
        assumptions=("Simple span with a uniform load.",),
        limitations=(
            "The technical note is a guide for brick masonry. Your building code or project may ask for other limits, and a curtain wall maker often sets its own.",
            "The stress in the member is checked in G-9208.",
            "Extra bearing stress from twist is not included.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="Technical Notes on Brick Construction 31B, Structural Steel Lintels, reissued May 1987",
                publisher="Brick Industry Association",
                url="https://www.gobrick.com/media/file/31b-structural-steel-lintels.pdf",
                license_status="method_cited",
                section="Bearing; deflection limitations; torsional limitations",
                note="Limits for deflection, twist and bearing length. Method cited; text not reproduced. Read on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-9208",
            "mechanical/G-8006",
            "mechanical/G-8004",
        ),
        formula=_formula,
    )
)
