"""mechanical/Z-5204 — change in length of a plastic belt and sag of its return strand."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HANGING, MODULAR_EXPANSION, MODULAR_HEAT, G, bisect, catenary

CALC_ID = "mechanical/Z-5204"


def _formula(v, ctx):
    expansion = v["expansion"]
    if expansion is None:
        if v["material"] == "other":
            raise CalcError("missing_input", f"{CALC_ID}: this material needs expansion.", hint="See its data sheet.")
        expansion = MODULAR_EXPANSION[v["material"]] / 1000.0
    rise = v["operating_temperature"] - v["start_temperature"]
    if expansion * rise <= -1.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the belt would shrink to nothing.", hint="Check the coefficient.")
    growth = v["belt_length"] * expansion * rise
    out = {
        "length_change": 1000.0 * growth,
        "width_change": v["belt_width"] * expansion * rise,
        "coefficient": expansion,
    }
    span, sag = v["sag_span"], v["start_sag"]
    if (span is None) != (sag is None):
        raise CalcError("missing_input", f"{CALC_ID}: the sag needs sag_span and start_sag.", hint="Give both.")
    if span is None:
        return out
    sag /= 1000.0
    weight = None if v["belt_line_mass"] is None else v["belt_line_mass"] * G
    extra = growth
    if sag > 0.0:
        # sag/span = (cosh x - 1)/(2x) = sinh(x/2)²/x rises with x = span/(2c)
        high = 1.0
        while math.sinh(high / 2.0) ** 2 / high < sag / span:
            high *= 2.0
        x = bisect(lambda u: (math.sinh(u / 2.0) ** 2 / u if u > 0.0 else 0.0) - sag / span, 0.0, high)
        extra += span * (math.sinh(x) / x - 1.0 if x > 0.01 else x * x / 6.0 * (1.0 + x * x / 20.0))
        if weight is not None:
            out["start_tension"] = weight * (span / (2.0 * x) + sag)
    if extra <= 0.0:
        ctx.warn("no_slack", "The belt shrinks by more than the sag holds: it gets tight. Allow more length.")
        return out
    c, new = catenary(span, extra)
    out["new_sag"] = 1000.0 * new
    if weight is not None:
        out["back_tension"] = weight * (c + new)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Change in length of a plastic belt and sag of its return strand",
        version="1.0.0",
        summary="Growth or shrinkage of a plastic belt in length and width with temperature, how the hanging part of the return strand takes it up, and the back tension that this sag gives.",
        keywords=(
            "thermal expansion of belt",
            "catenary sag",
            "belt sag",
            "back tension",
            "return strand",
            "modular belt length",
            "热胀冷缩",
            "悬垂量",
            "回程垂度",
            "悬链线",
            "链板带伸长",
        ),
        inputs=(
            Param(
                "belt_length",
                "Length of the belt at the start temperature.",
                unit="m",
                symbol="l_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "belt_width",
                "Width of the belt at the start temperature.",
                unit="mm",
                symbol="b_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("start_temperature", "Temperature at installation.", unit="degC", symbol="T_1", hard_min=-273.15),
            Param("operating_temperature", "Temperature in service.", unit="degC", symbol="T_2", hard_min=-273.15),
            Param(
                "material",
                "Material of the belt; gives the expansion coefficient.",
                kind="choice",
                choices=("PE", "PP", "POM", "PA", "PA_HT", "PBT", "other"),
            ),
            Param(
                "expansion",
                "Expansion coefficient; needed for other materials.",
                unit="1/K",
                symbol="a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sag_span",
                "Free span in which the belt hangs.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_sag",
                "Sag in this span at the start temperature.",
                unit="mm",
                symbol="h_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "belt_line_mass",
                "Mass of the belt per length.",
                unit="kg/m",
                symbol="m_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("length_change", "Growth in length; negative if the belt shrinks.", "mm", "Δl"),
            Output("width_change", "Growth in width.", "mm", "Δb"),
            Output("coefficient", "Expansion coefficient used.", "1/K", "a_u"),
            Output("new_sag", "Sag in service.", "mm", "h_2"),
            Output("start_tension", "Back tension at the ends of the span at the start.", "N", "T_s1"),
            Output("back_tension", "Back tension at the ends of the span in service.", "N", "T_s2"),
        ),
        formulas=(
            "Δl = l_0·a·(T_2 − T_1), Δb = b_0·a·(T_2 − T_1)",
            "2·c·sinh(s/(2·c)) = s_1 + Δl, h_2 = c·(cosh(s/(2·c)) − 1)",
            "T_s = m_b·g·(c + h)",
        ),
        assumptions=(
            "The whole belt takes the service temperature.",
            "One free span takes up the whole change in length, and its supports are level.",
        ),
        limitations=(
            "Moisture (PA), wear of the pins and stretch under load also make the belt longer.",
            "Rail and frame expansion is left out.",
        ),
        sources=(
            MODULAR_HEAT,
            HANGING,
        ),
        related=(
            "mechanical/Z-5201",
            "mechanical/M-6311",
            "mechanical/Z-6107",
        ),
        formula=_formula,
    )
)
