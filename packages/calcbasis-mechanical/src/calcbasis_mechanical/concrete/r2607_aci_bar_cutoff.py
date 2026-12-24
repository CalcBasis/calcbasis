"""mechanical/R-2607 — Cut-off and extension of bending bars (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._aci import (
    FY_TIE,
    INCH,
    PSI,
    SCOPE_CODES,
    aci318,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-2607"


def _formula(v, ctx):
    d, bar, need = v["effective_depth"], v["bar_diameter"], v["development_length"]
    span, share = v["span"] * 1000.0, v["continuing_share"] / 100.0
    beyond = max(d, 12.0 * bar)
    result = {"extension": beyond, "continuing_length": need}
    if v["bars"] == "span":
        if v["member"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: bars in the span need member.", hint="Choose simple or continuous."
            )
        simple = v["member"] == "simple"
        least = 1.0 / 3.0 if simple else 0.25
        result |= {"least_share": 100.0 * least, "support_length": 6.0 * INCH}
        if share < least * (1.0 - 1e-3):
            ctx.warn("too_few_bars", f"At least {100.0 * least:.3g} % of the bars must go into the support (12.11.1).")
        if simple:
            point = span / 2.0 * math.sqrt(1.0 - share)
            half = max(point + beyond, need)
            result |= {"cutoff_distance": point, "half_length": half}
            if half >= span / 2.0:
                ctx.warn("no_cutoff", "The cut bars would reach the support. Let all bars run through.")
            if span / 2.0 - point + v["end_embedment"] < need * (1.0 - 1e-9):
                ctx.warn(
                    "continuing_bars_short",
                    "The bars that go on have less than l_d past the cut-off point (12.10.4). Use thinner bars or hooks.",
                )
    else:
        for name in ("member", "nominal_moment", "support_shear"):
            if v[name] is not None:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: {name} belongs to bars in the span.",
                    hint="Leave it out for bars over a support.",
                )
        result |= {"least_share": 100.0 / 3.0, "inflection_extension": max(beyond, span / 16.0)}
        if share < 1.0 / 3.0 * (1.0 - 1e-3):
            ctx.warn(
                "too_few_bars", "At least one third of the bars must go on past the point of zero moment (12.12.3)."
            )
    if need_together(
        CALC_ID,
        "Give nominal_moment and support_shear together, or leave both out.",
        nominal_moment=v["nominal_moment"],
        support_shear=v["support_shear"],
    ):
        rest = v["end_embedment"] if v["place"] == "support" else min(v["end_embedment"], beyond)
        limit = (1.3 if v["pressed_ends"] == "yes" else 1.0) * v["nominal_moment"] * 1000.0 / v["support_shear"] + rest
        result |= {"length_limit": limit, "utilization": 100.0 * need / limit}
        if need > limit * (1.0 + 1e-9):
            ctx.warn(
                "bars_too_thick",
                "l_d is above the limit of Eq. (12-2). Use thinner bars, or a standard hook past the middle of a simple support.",
            )
    if v["shear_use"] is not None:
        relaxed = bar <= 36.0 * (1.0 + 1e-9) and v["moment_use"] <= 50.0 * (1.0 + 1e-9)
        most = 75.0 if relaxed else 200.0 / 3.0
        result |= {"largest_shear_use": most, "extra_spacing": d / (8.0 * (1.0 - share)), "extra_zone": 0.75 * d}
        if v["width"] is not None:
            result["extra_stirrups"] = 1000.0 * 60.0 * PSI * v["width"] / v["tie_strength"]
        if v["shear_use"] > most * (1.0 + 1e-9):
            ctx.warn(
                "cut_in_tension_zone",
                "The shear force is too large to cut bars in the tension zone. Add the extra stirrups, or let the bars run on (12.10.5).",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Cut-off and extension of bending bars (ACI 318-95)",
        version="1.0.0",
        summary="How far bars must go on past the point where they are no longer needed, and whether the bars at a support are thin enough, to ACI 318-95, 12.10 to 12.12.",
        keywords=(
            "bar cutoff",
            "curtailment",
            "development of flexural reinforcement",
            "positive moment reinforcement",
            "negative moment reinforcement",
            "inflection point",
            "ACI 318",
            "钢筋截断",
            "延伸长度",
            "正弯矩钢筋",
            "负弯矩钢筋",
            "反弯点",
            "美标钢筋截断",
        ),
        inputs=(
            Param(
                "bars",
                "span: bottom bars of a span. support: top bars over a support.",
                kind="choice",
                choices=("span", "support"),
            ),
            Param(
                "member",
                "Bars in the span: simple span or continuous beam.",
                kind="choice",
                choices=("simple", "continuous"),
                required=False,
            ),
            positive("span", "Clear span. For a simple span the distance between the supports.", "m", "l_n"),
            positive("effective_depth", "Effective depth.", "mm", "d"),
            positive("bar_diameter", "Diameter of the bars that are cut or go on.", "mm", "d_b"),
            positive("development_length", "Development length of these bars, for example from C-1412.", "mm", "l_d"),
            Param(
                "continuing_share",
                "Part of the bars that goes on past the cut-off point.",
                unit="percent",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=99.0,
            ),
            zero(
                "end_embedment",
                "Length of the bars past the middle of the support, or past the point of zero moment.",
                "mm",
                "l_a",
                "bars end there",
            ),
            positive(
                "nominal_moment",
                "Nominal moment strength of the bars at the support or at the point of zero moment, without φ.",
                "kN*m",
                "M_n",
                False,
            ),
            positive("support_shear", "Factored shear force at the same place.", "kN", "V_u", False),
            Param(
                "place",
                "support: simple support. inflection: point of zero moment.",
                kind="choice",
                choices=("support", "inflection"),
                default="support",
                default_reason="simple support",
            ),
            Param(
                "pressed_ends",
                "Whether the support presses on the ends of the bars.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the smaller length",
            ),
            positive(
                "shear_use",
                "Shear force over the design shear strength at the cut-off point. Give it to check a cut in the tension zone.",
                "percent",
                "η_V",
                False,
            ),
            Param(
                "moment_use",
                "Part of the strength of the bars that go on which the moment uses at the cut-off point.",
                unit="percent",
                symbol="η_M",
                default=100.0,
                default_reason="bars cut where they are no longer needed",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            positive("width", "Width of the web, for the extra stirrups.", "mm", "b_w", False),
            FY_TIE,
        ),
        outputs=(
            Output("extension", "Length past the point where the bars are no longer needed.", "mm", "l_e"),
            Output("continuing_length", "Length of the other bars past this point.", "mm", "l_c"),
            Output(
                "least_share",
                "Least part of the bars that must go into the support or past the point of zero moment.",
                "percent",
                "p_min",
            ),
            Output("support_length", "Least length into the support, in beams.", "mm", "l_s"),
            Output(
                "cutoff_distance",
                "Distance from midspan where the moment has dropped to the continuing bars. Simple span with an even load.",
                "mm",
                "x_c",
            ),
            Output("half_length", "Half of the length of the cut bars. Simple span with an even load.", "mm", "l_h"),
            Output(
                "inflection_extension",
                "Length of one third of the top bars past the point of zero moment.",
                "mm",
                "l_i",
            ),
            Output("length_limit", "Largest development length of Eq. (12-2).", "mm", "l_lim"),
            Output("utilization", "Development length over this limit.", "percent", "η"),
            Output("largest_shear_use", "Largest shear use for a cut in the tension zone.", "percent", "η_max"),
            Output("extra_stirrups", "Extra stirrups along the cut bars. Only with width.", "mm**2/m", "a_x"),
            Output("extra_spacing", "Largest spacing of the extra stirrups.", "mm", "s_x"),
            Output("extra_zone", "Length with the extra stirrups.", "mm", "l_x"),
        ),
        formulas=(
            "l_e = max(d, 12·d_b), l_c = l_d",
            "p_min = 1/3 in simple spans, 1/4 in continuous beams, 1/3 for top bars",
            "l_s = 6 in, l_i = max(d, 12·d_b, l_n/16)",
            "simple span, even load: x_c = l_n/2·√(1 − p), l_h = max(x_c + l_e, l_d)",
            "l_lim = M_n/V_u + l_a, with 1.3·M_n/V_u if the support presses on the bars",
            "at a point of zero moment l_a ≤ max(d, 12·d_b)",
            "cut in the tension zone: η_V ≤ 2/3, or ≤ 3/4 for η_M ≤ 1/2 and bars up to No. 11",
            "else a_x = 60·b_w/f_yv in psi, s_x = d/(8·(1 − p)), l_x = 0.75·d",
        ),
        assumptions=(
            "All bars at the section have the same diameter and stress.",
            "At midspan of a simple span the bars are just strong enough.",
        ),
        limitations=(
            SCOPE_CODES,
            "The point where the bars are no longer needed is only found for simple spans with an even load. Take it from the moment line in other beams.",
            "Primary members against side loads need bars that are fully anchored at the support (12.11.2). Deep beams have their own rules.",
        ),
        sources=(
            aci318("12.10", "Bars past the point where they are no longer needed."),
            aci318("12.11", "Bottom bars at supports, Eq. (12-2)."),
            aci318("12.12", "Top bars."),
        ),
        related=(
            "mechanical/C-1412",
            "mechanical/R-2601",
            "mechanical/R-2602",
            "mechanical/R-6408",
        ),
        formula=_formula,
    )
)
