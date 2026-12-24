"""mechanical/C-9009 — Tower crane foundation on soil: overturning, soil pressure and bending."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import base_pressure, gb50135, jgj196, positive, statics, zero

CALC_ID = "mechanical/C-9009"
SCOPE = "Follows JGJ 196-2010 for slabs on soil. The loads come from the manual of the crane."


def _cross_pressure(load, moment, length, arm):
    """Largest pressure and contact length of a cross with the moment along one arm, without tension."""

    def parts(edge):
        """Area and first moment of the pressed part per unit of slope; the pressure starts at x = edge."""
        force = turn = 0.0
        for low, high, width in (
            (-length / 2.0, -arm / 2.0, arm),
            (-arm / 2.0, arm / 2.0, length),
            (arm / 2.0, length / 2.0, arm),
        ):
            low = max(low, edge)
            if low < high:
                force += width * ((high**2 - low**2) / 2.0 - edge * (high - low))
                turn += width * ((high**3 - low**3) / 3.0 - edge * (high**2 - low**2) / 2.0)
        return force, turn

    area = 2.0 * length * arm - arm**2
    inertia = (arm * length**3 + (length - arm) * arm**3) / 12.0
    change = moment * length / 2.0 / inertia
    if load / area >= change:
        return load / area + change, length
    low, high = -length / 2.0, length / 2.0 * (1.0 - 1e-9)
    for _ in range(200):
        edge = (low + high) / 2.0
        force, turn = parts(edge)
        if turn / force < moment / load:
            low = edge
        else:
            high = edge
    return load / parts(edge)[0] * (length / 2.0 - edge), length / 2.0 - edge


def _formula(v, ctx):
    b, across, height, mast = v["width"], v["length"], v["height"], v["mast_width"]
    cross = v["shape"] == "cross"
    if cross:
        arm = v["arm_width"]
        if arm is None or across is not None:
            raise CalcError(
                "missing_input" if arm is None else "invalid_value",
                f"{CALC_ID}: a cross is given by width and arm_width.",
                hint="width is the length of an arm from tip to tip; leave length out.",
            )
        if arm >= b:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the arm is wider than it is long.",
                hint="arm_width is the width of the beam that forms an arm.",
            )
        area, strip = 2.0 * b * arm - arm**2, arm
    else:
        if v["arm_width"] is not None:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: arm_width belongs to a cross.", hint="Set shape to cross or leave it out."
            )
        strip = b if across is None else across
        area = b * strip
    if mast >= b:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the mast is wider than the foundation.", hint="Both are in metres."
        )
    own = area * (height * v["concrete_unit_weight"] + v["cover_load"])
    total = v["vertical_load"] + own
    turn = v["moment"] + v["horizontal_load"] * height
    e = turn / total
    if e >= b / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the resultant is {e:.4g} m from the centre, outside the foundation. The crane tips over.",
            hint="Make the foundation wider or heavier.",
        )
    if cross:
        largest, contact = _cross_pressure(total, turn, b, arm)
    else:
        found = base_pressure(total, turn, b, strip, CALC_ID)
        largest, contact = found["max"], found["contact"]
    mean, capacity = total / area, v["soil_capacity"]
    result = {
        "foundation_weight": own,
        "eccentricity": e,
        "eccentricity_use": 100.0 * e / (b / 4.0),
        "mean_pressure": mean,
        "largest_pressure": largest,
        "contact": 100.0 * contact / b,
        "utilization": 100.0 * max(mean / capacity, largest / (1.2 * capacity)),
    }
    if e > b / 4.0 * (1.0 + 1e-9):
        ctx.warn(
            "overturning",
            f"The resultant is {e:.4g} m from the centre and may be {b / 4.0:.4g} m away. Make the foundation wider or heavier.",
        )
    if result["utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("soil_overloaded", f"The soil is used to {result['utilization']:.4g} %.")
    if not cross:
        slant = e / math.sqrt(2.0)
        if slant * (1.0 / b + 1.0 / strip) <= 1.0 / 6.0:
            corner = mean * (1.0 + 6.0 * slant * (1.0 / b + 1.0 / strip))
        else:
            ax, ay = b / 2.0 - slant, strip / 2.0 - slant
            corner = total / (3.0 * ax * ay) if min(ax, ay) > 0.0 and ax * ay >= 0.125 * b * strip else None
        if corner is not None:
            result["corner_pressure"] = corner
            if corner > 1.2 * capacity * (1.0 + 1e-9):
                ctx.warn(
                    "corner_overloaded",
                    f"With the jib along the diagonal the corner presses with {corner:.4g} kPa, more than 1.2 times the capacity. JGJ 196 checks only the direction of a side.",
                )
        else:
            ctx.warn(
                "corner_not_covered",
                "With the jib along the diagonal too little of the base stays in contact for the formula of GB 50135.",
            )
    span = (b - (max(mast, arm) if cross else mast)) / 2.0
    pressed = min(span, contact)
    fall = largest / contact if contact < b else 2.0 * (largest - mean) / b
    up = strip * (largest * (span * pressed - pressed**2 / 2.0) - fall * (span * pressed**2 / 2.0 - pressed**3 / 3.0))
    result["section_moment"] = v["load_factor"] * (up - own / area * strip * span**2 / 2.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane foundation on soil: overturning, soil pressure and bending",
        version="1.0.0",
        summary="Overturning, soil pressure and bending moment of a square, rectangular or cross shaped foundation of a tower crane, with the rules of JGJ 196-2010, 3.2.3.",
        keywords=(
            "tower crane foundation",
            "tower crane base",
            "crane pad",
            "cross shaped foundation",
            "gravity base",
            "crane overturning",
            "construction crane",
            "塔机基础",
            "塔式起重机基础",
            "塔吊基础",
            "十字形基础",
            "抗倾覆",
            "基础偏心距",
            "JGJ 196",
        ),
        inputs=(
            Param("shape", "Plan of the foundation.", kind="choice", choices=("rectangle", "cross")),
            positive(
                "width",
                "Side in the direction of the moment, or length of an arm of the cross from tip to tip.",
                "m",
                "b",
            ),
            positive("length", "Other side of a rectangle. Leave out for a square.", "m", "l", False),
            positive("arm_width", "Width of the arms of a cross.", "m", "b_a", False),
            positive("height", "Height of the foundation.", "m", "h"),
            positive("mast_width", "Width of the mast between the axes of its legs.", "m", "b_m"),
            positive(
                "vertical_load",
                "Vertical load of the crane at the top of the foundation, without the foundation.",
                "kN",
                "F_k",
            ),
            positive("moment", "Moment at the top of the foundation, the larger of working and storm.", "kN*m", "M_k"),
            zero(
                "horizontal_load",
                "Horizontal load at the top of the foundation in the same state.",
                "kN",
                "F_vk",
                "no horizontal load",
            ),
            positive(
                "soil_capacity", "Bearing capacity of the soil, corrected for width and depth (C-2101).", "kPa", "f_a"
            ),
            positive(
                "concrete_unit_weight",
                "Unit weight of the foundation.",
                "kN/m**3",
                "γ_c",
                default=25.0,
                default_reason="usual value for reinforced concrete",
            ),
            zero(
                "cover_load",
                "Load from soil or ballast on the foundation that stays there.",
                "kPa",
                "q_c",
                "nothing on the foundation, on the safe side for overturning",
            ),
            positive(
                "load_factor",
                "Partial factor for the bending moment in the foundation.",
                "1",
                "γ_F",
                default=1.35,
                default_reason="the factor of GB 50007, 3.0.6",
            ),
        ),
        outputs=(
            Output("foundation_weight", "Weight of the foundation with its cover.", "kN", "G_k"),
            Output("eccentricity", "Distance from the resultant to the centre.", "m", "e"),
            Output("eccentricity_use", "Eccentricity over its limit b/4.", "percent", "η_e"),
            Output("mean_pressure", "Mean pressure on the soil.", "kPa", "p_k"),
            Output("largest_pressure", "Largest pressure at the edge.", "kPa", "p_kmax"),
            Output("contact", "Part of the width in contact with the soil.", "percent", "κ"),
            Output("utilization", "Worse of p_k/f_a and p_kmax/(1.2·f_a).", "percent", "η"),
            Output("corner_pressure", "Pressure at the corner with the jib along the diagonal.", "kPa", "p_c"),
            Output(
                "section_moment",
                "Design moment in the whole section of the slab or arm at the edge of the mast, or of the crossing of the arms, tension at the bottom.",
                "kN*m",
                "M_d",
            ),
        ),
        formulas=(
            "G_k = A·(h·γ_c + q_c), e = (M_k + F_vk·h)/(F_k + G_k) ≤ b/4",
            "p_k = (F_k + G_k)/A ≤ f_a, p_kmax ≤ 1.2·f_a",
            "p_kmax = p_k + (M_k + F_vk·h)/W for e ≤ b/6 of a rectangle",
            "p_kmax = 2·(F_k + G_k)/(3·l·(b/2 − e)) for e > b/6",
            "p_c = p_k·(1 + 6·e_d/b + 6·e_d/l), e_d = e/√2",
            "p_c = (F_k + G_k)/(3·(b/2 − e_d)·(l/2 − e_d)) when a part lifts off",
            "M_d = γ_F·(moment of the pressure − moment of G_k/A) beyond the mast",
        ),
        assumptions=(
            "The foundation is stiff and the pressure on the soil is linear, without tension.",
            "The moment acts along a side, or along one arm of the cross.",
            "JGJ 196 gives the formulas for a slab. The cross uses the same rules with its own area and a pressure from balance, which is our derivation.",
            "Pressure and moment of the crane are characteristic values from its manual.",
        ),
        limitations=(
            SCOPE,
            "The corner pressure goes beyond JGJ 196. It follows GB 50135-2019, 7.2, for tall structures.",
            "Bending with tension at the top, shear, punching and the reinforcement are separate checks (C-4102, C-1403).",
            "Fixed legs and frames that are cast in must follow the drawings of the maker.",
            "For cranes on piles the standard has other rules (3.2.4).",
        ),
        sources=(
            jgj196,
            gb50135("7.2.2, 7.2.3", "Pressure at the corner for moments about both axes."),
            statics,
        ),
        related=(
            "mechanical/C-2001",
            "mechanical/C-2005",
            "mechanical/C-2101",
            "mechanical/C-4102",
        ),
        formula=_formula,
    )
)
