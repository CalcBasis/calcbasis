"""mechanical/R-6502 — Bearing length of a precast member (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    ALPHA_CC,
    CYLINDER,
    SAFETY,
    SCOPE_EN,
    check_range,
    en1992,
)

CALC_ID = "mechanical/R-6502"
# Tables 10.2 and 10.3 for a relative pressure up to 0.15, up to 0.4 and above
_NET = {"line": (25.0, 30.0, 40.0), "ribs": (55.0, 70.0, 80.0), "point": (90.0, 110.0, 140.0)}
_OUTER = {
    ("steel", True): (0.0, 0.0, 10.0),
    ("steel", False): (5.0, 10.0, 15.0),
    ("concrete_c30", True): (5.0, 10.0, 15.0),
    ("concrete_c30", False): (10.0, 15.0, 25.0),
    ("weak_concrete", True): (10.0, 15.0, 25.0),
    ("weak_concrete", False): (20.0, 25.0, 35.0),
    ("brickwork", True): (10.0, 15.0, None),
    ("brickwork", False): (20.0, 25.0, None),
}


def _formula(v, ctx):
    f, kind, support = v["concrete_strength"], v["support_type"], v["support_material"]
    check_range("en1992", f, None, CALC_ID)
    design = v["long_term_factor"] * f / v["concrete_factor"]
    if v["bedding"] == "dry":
        if v["bedding_strength"] is not None:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a dry bearing has no bedding_strength.",
                hint="Choose bedding mortar_or_pad, or leave it out.",
            )
        strength = 0.4 * design
    else:
        strength = 0.85 * design if v["bedding_strength"] is None else min(v["bedding_strength"], 0.85 * design)
    width = v["bearing_width"]
    if v["bedding"] == "dry" or v["even_pressure"] == "no":
        width = min(width, 600.0)
    needed = v["reaction"] * 1e3 / (width * strength)
    for step, top in enumerate((0.15, 0.4, math.inf)):
        net = max(needed, _NET[kind][step])
        level = v["reaction"] * 1e3 / (width * net) / design
        if level <= top * (1.0 + 1e-9):
            break
    line = kind == "line"
    outer = _OUTER[support, line][step]
    if outer is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure is too high for a bearing straight on brickwork.",
            hint="Put a concrete padstone below the member.",
        )
    end = v["bar_ends"]
    if end == "continuous":
        inner = 0.0
    elif end == "upright_loops":
        if line:
            inner = 15.0
        elif v["end_cover"] is None or v["bend_radius"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: upright loops need end_cover and bend_radius.",
                hint="The lost length is the end cover plus the inner radius of the bend.",
            )
        else:
            inner = v["end_cover"] + v["bend_radius"]
    elif line:
        inner = 5.0
    else:
        inner = max(15.0, v["end_cover"] or 0.0) if end == "straight" else 15.0
    long = v["member_length"] * 1e3
    if support == "brickwork" or (support != "steel" and v["cast_in_place"] == "yes"):
        first = min(max(long / 1200.0 + 5.0, 15.0), 40.0)
    else:
        first = min(max(long / 1200.0, 10.0), 30.0)
    second = long / 2500.0
    allowance = math.hypot(first, second)
    alone = 20.0 if v["isolated"] == "yes" else 0.0
    whole = net + outer + inner + allowance + alone
    result = {
        "nominal_length": whole,
        "net_length": net,
        "pressure_length": needed,
        "bearing_strength": strength,
        "relative_pressure": level,
        "outer_loss": outer,
        "inner_loss": inner,
        "support_allowance": first,
        "member_allowance": second,
        "allowance": allowance,
        "used_width": width,
    }
    if v["given_length"] is not None:
        result["utilization"] = 100.0 * whole / v["given_length"]
        if whole > v["given_length"] * (1.0 + 1e-9):
            ctx.warn("bearing_too_short", "The bearing is shorter than the nominal length.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bearing length of a precast member (EN 1992-1-1)",
        version="1.0.0",
        summary="Nominal length of a simple bearing for precast floors and beams: net length for the pressure, lost lengths at both ends and allowances, to EN 1992-1-1, 10.9.5.",
        keywords=(
            "bearing length",
            "precast floor support",
            "seating length",
            "bedding",
            "simple support",
            "tolerance",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "搁置长度",
            "支承长度",
            "预制构件支座",
        ),
        inputs=(
            positive("reaction", "Design support force on the bearing.", "kN", "F_Ed"),
            positive("bearing_width", "Width of the bearing across the member.", "mm", "b"),
            Param(
                "support_type",
                "line: floors and roofs on a line. ribs: ribbed floors and purlins. point: beams on single supports.",
                kind="choice",
                choices=("line", "ribs", "point"),
            ),
            Param(
                "support_material",
                "What the member rests on. concrete_c30: reinforced concrete of C30/37 or better. weak_concrete: weaker or plain concrete.",
                kind="choice",
                choices=("steel", "concrete_c30", "weak_concrete", "brickwork"),
            ),
            Param(
                "cast_in_place",
                "yes: the concrete below was cast on site, so its place is less exact.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="precast concrete below",
            ),
            CYLINDER,
            Param(
                "bedding",
                "dry: concrete on concrete with nothing between. mortar_or_pad: mortar, neoprene or the like.",
                kind="choice",
                choices=("dry", "mortar_or_pad"),
            ),
            positive(
                "bedding_strength",
                "Design strength of the bedding. Left out: at least 0.85·f_cd.",
                "MPa",
                "f_bed",
                False,
            ),
            Param(
                "even_pressure",
                "yes: a bedding spreads the pressure evenly over the whole width. no: at most 600 mm of the width count.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="on the safe side",
            ),
            Param(
                "bar_ends",
                "How the bottom bars of the member end. continuous: they run on over the support. straight: straight bars or level loops close to the end. exposed: tendons or bars visible at the end face. upright_loops: bars bent up.",
                kind="choice",
                choices=("continuous", "straight", "exposed", "upright_loops"),
                default="straight",
                default_reason="the usual end",
            ),
            positive("end_cover", "Cover of the bars at the end face.", "mm", "c_e", False),
            positive("bend_radius", "Inner radius of the bend of upright loops.", "mm", "r_i", False),
            positive("member_length", "Length of the member, also taken as the span between supports.", "m", "l_n"),
            Param(
                "isolated",
                "yes: if this member fails, no other member can take its load.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="floors with cross ties",
            ),
            positive("given_length", "Nominal bearing length that you plan, for a check.", "mm", "a_g", False),
            ALPHA_CC,
            SAFETY,
        ),
        outputs=(
            Output("nominal_length", "Nominal length of the bearing.", "mm", "a_nom"),
            Output("net_length", "Net length for the pressure.", "mm", "a_1"),
            Output("pressure_length", "Length that the pressure alone needs.", "mm", "a_F"),
            Output("bearing_strength", "Design strength of the bearing.", "MPa", "f_Rd"),
            Output("relative_pressure", "Pressure on the net length over f_cd.", "1", "σ_r"),
            Output("outer_loss", "Length that does not count at the edge of the support.", "mm", "a_2"),
            Output("inner_loss", "Length that does not count at the end of the member.", "mm", "a_3"),
            Output("support_allowance", "Allowance for the distance between the supports.", "mm", "Δa_2"),
            Output("member_allowance", "Allowance for the length of the member.", "mm", "Δa_3"),
            Output("allowance", "Both allowances together.", "mm", "Δa"),
            Output("used_width", "Width that counts.", "mm", "b_1"),
            Output("utilization", "Nominal over planned length.", "percent", "η"),
        ),
        formulas=(
            "a_nom = a_1 + a_2 + a_3 + Δa, Δa = √(Δa_2² + Δa_3²), plus 20 mm for an isolated member",
            "a_1 = max(a_F, least value), a_F = F_Ed/(b_1·f_Rd)",
            "f_Rd = 0.4·f_cd dry, else f_bed ≤ 0.85·f_cd; f_cd = α_cc·f_ck/γ_c",
            "Least a_1 for σ_r ≤ 0.15, ≤ 0.4, above: line 25, 30, 40; ribs 55, 70, 80; point 90, 110, 140 mm",
            "Δa_2 = l_n/1200 from 10 to 30 mm on steel or precast concrete, l_n/1200 + 5 mm from 15 to 40 mm on brickwork or concrete cast on site",
            "Δa_3 = l_n/2500",
            "a_3 = 0 for continuous bars; straight: 5 mm on a line, else max(15 mm, c_e); exposed: 5 or 15 mm; upright loops: 15 mm on a line, else c_e + r_i",
        ),
        assumptions=(
            "Concrete strength: the weaker of the member and the support.",
            "Ribs count as single supports for the lost lengths a_2 and a_3, on the safe side.",
        ),
        limitations=(
            SCOPE_EN,
            "If the bearing lets the member move, add this movement to the net length. If the member is tied at another level, add the length lost by its turn (10.9.5.3).",
            "Check the bars at the support as well (10.9.4.7), so that they reach past the net length.",
            "For half joints see mechanical/R-6203.",
        ),
        sources=(
            en1992("10.9.5.2, Expression (10.6), Tables 10.2 to 10.5", "Bearing length."),
            en1992("10.9.5.3", "Isolated members."),
        ),
        related=(
            "mechanical/R-6203",
            "mechanical/R-6202",
            "mechanical/R-8302",
            "mechanical/C-1409",
        ),
        formula=_formula,
    )
)
