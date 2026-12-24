"""mechanical/R-2707 — Ending beam bars and anchorage at supports (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ..foundations.c1412_anchorage_by_code import _IS_BOND
from ._abroad import (
    CUBE_STRENGTH,
    SCOPE_IS,
    check_range,
    is456,
)

CALC_ID = "mechanical/R-2707"


def _formula(v, ctx):
    f, fy, bar, d = v["concrete_strength"], v["yield_strength"], v["bar_diameter"], v["effective_depth"]
    check_range("is456", f, fy, CALC_ID)
    if f < 20.0 * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: IS 456 gives bond stresses from M20 on.", hint="Use at least M20 concrete."
        )
    bond = (1.6 if v["surface"] == "ribbed" else 1.0) * _IS_BOND[int((min(f, 40.0) - 20.0) / 5.0 + 1e-9)]
    length = bar * 0.87 * fy / (4.0 * bond)
    past = max(d, 12.0 * bar)
    share = 1.0 / 3.0 if v["member"] == "simple" else 0.25
    result = {
        "bond_stress": bond,
        "development_length": length,
        "extension": past,
        "support_share": 100.0 * share,
        "into_support": length / 3.0,
    }
    if v["clear_span"] is not None:
        result["past_zero_moment"] = max(past, v["clear_span"] * 1e3 / 16.0)
    if (v["moment_strength"] is None) != (v["shear"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of the diameter needs moment_strength and shear.",
            hint="Give both, or leave both out.",
        )
    if v["moment_strength"] is not None:
        inflection = v["place"] == "zero_moment"
        extra = min(v["end_anchorage"], past) if inflection else v["end_anchorage"]
        pressed = v["pressed_ends"] == "yes"
        if pressed and inflection:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: only a simple support can press on the ends of the bars.",
                hint="Set pressed_ends to no at a point of zero moment.",
            )
        room = (1.3 if pressed else 1.0) * v["moment_strength"] * 1e3 / v["shear"] + extra
        result.update({"room": room, "utilization": 100.0 * length / room, "largest_diameter": bar * room / length})
        if length > room * (1.0 + 1e-9):
            ctx.warn(
                "bars_too_thick",
                "The anchorage length is longer than the room at this place. Use thinner bars, more bars or a longer anchorage.",
            )
    if v["bar_area"] is not None and v["cut_area"] is not None:
        cut = v["cut_area"] / v["bar_area"]
        if cut > 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: cut_area is above bar_area.",
                hint="bar_area is the area of all bars at the section.",
            )
        result["link_spacing_limit"] = d / (8.0 * cut)
        if v["width"] is not None:
            result["extra_links"] = 1e3 * 0.4 * v["width"] / v["link_strength"]
    elif v["bar_area"] is not None or v["cut_area"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bars that end in a tension zone need bar_area and cut_area.",
            hint="Give both, or leave both out.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Ending beam bars and anchorage at supports (IS 456)",
        version="1.0.0",
        summary="How far bars must run past the point where they are no longer needed, past the point of zero moment and into the support, and the check of the bar diameter at a simple support, to IS 456:2000, clause 26.2.3.",
        keywords=(
            "curtailment",
            "development length",
            "bar cut-off",
            "anchorage at support",
            "point of inflection",
            "IS 456",
            "Indian standard",
            "印度规范",
            "钢筋截断",
            "锚固长度",
            "延伸长度",
            "反弯点",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the bars.", "mm", "φ"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            CUBE_STRENGTH,
            Param(
                "yield_strength",
                "Characteristic yield strength of the bars.",
                unit="MPa",
                symbol="f_y",
                default=500.0,
                default_reason="Fe 500",
                hard_min=250.0,
                hard_max=500.0,
            ),
            Param(
                "surface",
                "Surface of the bars.",
                kind="choice",
                choices=("ribbed", "plain"),
                default="ribbed",
                default_reason="the usual bars",
            ),
            Param(
                "member",
                "simple: one span on two supports. continuous: more spans.",
                kind="choice",
                choices=("simple", "continuous"),
                default="simple",
                default_reason="one span",
            ),
            positive("clear_span", "Clear span, for the top bars at a support.", "m", "l_n", False),
            Param(
                "place",
                "Where the diameter is checked: at a simple support or at a point of zero moment.",
                kind="choice",
                choices=("simple_support", "zero_moment"),
                default="simple_support",
                default_reason="the usual check",
            ),
            positive(
                "moment_strength",
                "For this check: moment strength of the section with the bars that go on.",
                "kN*m",
                "M_1",
                False,
            ),
            positive("shear", "Design shear force there.", "kN", "V", False),
            zero(
                "end_anchorage",
                "Length of the bars past the centre of the support, or past the point of zero moment, with the value of a hook.",
                "mm",
                "L_o",
                "no length past this point",
            ),
            Param(
                "pressed_ends",
                "yes: the support force presses on the ends of the bars, which adds 30 %.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="on the safe side",
            ),
            positive(
                "bar_area",
                "For bars that end in a tension zone: area of all bars at this section.",
                "mm**2",
                "A_s",
                False,
            ),
            positive("cut_area", "Area of the bars that end there.", "mm**2", "A_c", False),
            positive("width", "Width of the beam, for the extra links there.", "mm", "b", False),
            Param(
                "link_strength",
                "Characteristic yield strength of the links.",
                unit="MPa",
                symbol="f_yv",
                default=415.0,
                default_reason="Fe 415",
                hard_min=250.0,
                hard_max=500.0,
            ),
        ),
        outputs=(
            Output("development_length", "Anchorage length for the full design stress.", "mm", "L_d"),
            Output("bond_stress", "Design bond stress.", "MPa", "τ_bd"),
            Output("extension", "Length past the point where a bar is no longer needed.", "mm", "e"),
            Output(
                "past_zero_moment",
                "Length of at least a third of the top bars past the point of zero moment.",
                "mm",
                "e_n",
            ),
            Output("support_share", "Part of the bottom bars that must reach into the support.", "percent", "p_s"),
            Output("into_support", "Length of these bars in the support.", "mm", "e_s"),
            Output("room", "Longest anchorage length that fits here.", "mm", "L_r"),
            Output("utilization", "Anchorage length over this room.", "percent", "η"),
            Output("largest_diameter", "Largest bar diameter that fits.", "mm", "φ_max"),
            Output(
                "link_spacing_limit",
                "Largest spacing of extra links next to bars that end in a tension zone.",
                "mm",
                "s_max",
            ),
            Output("extra_links", "Least extra links there, along 0.75·d from the end of the bars.", "mm**2/m", "a_x"),
        ),
        formulas=(
            "L_d = φ·0.87·f_y/(4·τ_bd)",
            "τ_bd = 1.2, 1.4, 1.5, 1.7, 1.9 MPa for M20, M25, M30, M35, M40 and above, times 1.6 for ribbed bars",
            "e = max(d, 12·φ), e_n = max(d, 12·φ, l_n/16)",
            "p_s = 1/3 for a simple beam, 1/4 for a continuous beam; e_s = L_d/3",
            "L_d ≤ L_r = M_1/V + L_o, or 1.3·M_1/V + L_o with pressed ends",
            "At a point of zero moment L_o ≤ max(d, 12·φ)",
            "s_max = d·A_s/(8·A_c), a_x = 0.4·b/f_yv",
        ),
        assumptions=("Bars in tension that carry the full design stress of 0.87·f_y.",),
        limitations=(
            SCOPE_IS,
            "Single bars. Bars in bundles need longer anchorage and must end at least 40 diameters apart.",
            "A bar may end in a tension zone only if the shear force is at most two thirds of the strength, or the extra links are there, or the bars that go on have twice the needed area and the shear force is at most three quarters of the strength (26.2.3.2).",
            "If the beam is part of the frame that holds the building sideways, the bottom bars need the full anchorage length at the face of the support.",
            "For beams of ductile frames use mechanical/R-2807.",
        ),
        sources=(
            is456("26.2.1", "Anchorage length and bond stress."),
            is456("26.2.3", "Ending of bars."),
        ),
        related=(
            "mechanical/C-1412",
            "mechanical/R-2701",
            "mechanical/R-2702",
            "mechanical/R-2507",
        ),
        formula=_formula,
    )
)
