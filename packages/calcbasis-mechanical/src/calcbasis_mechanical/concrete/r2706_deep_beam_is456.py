"""mechanical/R-2706 — Deep beam (IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive, zero
from ._abroad import (
    SCOPE_IS,
    is456,
)

CALC_ID = "mechanical/R-2706"


def _formula(v, ctx):
    clear, height, b, fy = v["clear_span"], v["height"], v["width"], v["yield_strength"]
    if v["centre_span"] <= clear:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: centre_span must be above clear_span.",
            hint="It goes from centre to centre of the supports.",
        )
    span = min(v["centre_span"], 1.15 * clear) * 1e3
    slim, simple = span / height, v["spans"] == "simple"
    top = 2.0 if simple else 2.5
    if slim >= top * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the span is {slim:.3g} times the height, so this is not a deep beam.",
            hint="Use mechanical/R-2701. The limit is 2 for a single span and 2.5 for a continuous beam.",
        )
    if simple:
        arm = 0.6 * span if slim < 1.0 else 0.2 * (span + 2.0 * height)
    else:
        arm = 0.5 * span if slim < 1.0 else 0.2 * (span + 1.5 * height)
    design = 0.87 * fy
    ribbed = v["mesh"] == "ribbed_up_to_16" and fy >= 415.0 * (1.0 - 1e-9)
    result = {
        "effective_span": span / 1e3,
        "slenderness": slim,
        "lever_arm": arm,
        "bottom_steel": v["span_moment"] * 1e6 / (design * arm),
        "bottom_zone": 0.25 * height - 0.05 * span,
        "vertical_mesh": 1e3 * (0.0012 if ribbed else 0.0015) * b,
        "horizontal_mesh": 1e3 * (0.0020 if ribbed else 0.0025) * b,
    }
    moment = v["support_moment"]
    if moment is not None:
        if simple:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a simply supported beam has no support_moment.",
                hint="Leave it out, or choose spans continuous.",
            )
        steel = moment * 1e6 / (design * arm)
        wide = clear * 1e3 / height
        result["top_steel"] = steel
        if wide >= 1.0:
            share = 0.5 * (wide - 0.5)
            result.update(
                {
                    "upper_share": 100.0 * share,
                    "upper_steel": share * steel,
                    "upper_zone": 0.2 * height,
                    "middle_steel": (1.0 - share) * steel,
                    "middle_zone": 0.6 * height,
                }
            )
        else:
            result.update({"spread_zone": 0.8 * height})
    if v["hung_load"] > 0.0:
        result["hanger_steel"] = v["hung_load"] * 1e3 / design
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Deep beam (IS 456)",
        version="1.0.0",
        summary="Lever arm, main bars and their place in the height for simply supported and continuous deep beams, with hanger and side face bars, to IS 456:2000, clause 29.",
        keywords=(
            "deep beam",
            "lever arm",
            "wall beam",
            "hanging load",
            "side face reinforcement",
            "IS 456",
            "Indian standard",
            "印度规范",
            "深梁",
            "内力臂",
            "深受弯构件",
        ),
        inputs=(
            positive("clear_span", "Clear span between the supports.", "m", "l_n"),
            positive("centre_span", "Span from centre to centre of the supports.", "m", "l_c"),
            positive("height", "Whole height of the beam.", "mm", "D"),
            positive("width", "Width of the beam.", "mm", "b"),
            Param(
                "spans",
                "simple: one span on two supports. continuous: more spans.",
                kind="choice",
                choices=("simple", "continuous"),
            ),
            not_negative("span_moment", "Largest design moment in the span.", "kN*m", "M_u"),
            not_negative(
                "support_moment",
                "Design moment at an inner support of a continuous beam, as a size.",
                "kN*m",
                "M_s",
                False,
            ),
            zero(
                "hung_load",
                "Design load per metre that hangs at the bottom of the beam.",
                "kN/m",
                "w_h",
                "no load hangs from the beam",
            ),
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
                "mesh",
                "Bars of the side faces: ribbed bars up to 16 mm, or others.",
                kind="choice",
                choices=("ribbed_up_to_16", "other"),
                default="ribbed_up_to_16",
                default_reason="the usual mesh",
            ),
        ),
        outputs=(
            Output("effective_span", "Effective span.", "m", "l"),
            Output("slenderness", "Effective span over height.", "1", "λ"),
            Output("lever_arm", "Lever arm.", "mm", "z"),
            Output("bottom_steel", "Bars for the moment in the span.", "mm**2", "A_b"),
            Output("bottom_zone", "Height above the bottom edge where these bars stand.", "mm", "h_b"),
            Output("top_steel", "Bars for the moment at the support.", "mm**2", "A_t"),
            Output("upper_share", "Part of these bars in the upper zone.", "percent", "p_u"),
            Output("upper_steel", "Bars in the upper zone.", "mm**2", "A_u"),
            Output("upper_zone", "Height of the upper zone, from the top edge.", "mm", "h_u"),
            Output("middle_steel", "Rest of the bars, around the middle of the height.", "mm**2", "A_m"),
            Output("middle_zone", "Height of this middle zone.", "mm", "h_m"),
            Output(
                "spread_zone",
                "For a clear span below the height: height from the top edge over which all bars are spread evenly.",
                "mm",
                "h_s",
            ),
            Output("hanger_steel", "Hanger bars per metre for the hanging load.", "mm**2/m", "a_h"),
            Output("vertical_mesh", "Least upright bars of both faces together.", "mm**2/m", "a_v"),
            Output("horizontal_mesh", "Least level bars of both faces together.", "mm**2/m", "a_l"),
        ),
        formulas=(
            "l = min(l_c, 1.15·l_n), λ = l/D",
            "Simple: z = 0.2·(l + 2·D) for 1 ≤ λ < 2, z = 0.6·l for λ < 1",
            "Continuous: z = 0.2·(l + 1.5·D) for 1 ≤ λ < 2.5, z = 0.5·l for λ < 1",
            "A_b = M_u/(0.87·f_y·z), A_t = M_s/(0.87·f_y·z), h_b = 0.25·D − 0.05·l",
            "p_u = 0.5·(l_n/D − 0.5), A_u = p_u·A_t, h_u = 0.2·D, A_m = A_t − A_u, h_m = 0.6·D",
            "l_n < D: h_s = 0.8·D",
            "a_h = w_h/(0.87·f_y)",
            "a_v = 0.0012·b, a_l = 0.0020·b for ribbed bars up to 16 mm of 415 MPa or more, else 0.0015·b and 0.0025·b",
        ),
        assumptions=("A beam that keeps these rules also passes for shear (29.1 b).",),
        limitations=(
            SCOPE_IS,
            "Bottom bars must run through from support to support and have 0.8 of their anchorage length past the face of the support.",
            "At most half of the top bars may end at 0.5·D from the face of the support. The others run through the whole span.",
            "Check the pressure at the supports too.",
            "The side face bars follow the least bars of a wall, 32.5, because clause 29.3.4 asks for the rules of walls.",
        ),
        sources=(
            is456("29.1 to 29.3", "Deep beams."),
            is456("32.5", "Least bars of walls."),
        ),
        related=(
            "mechanical/R-2301",
            "mechanical/R-6303",
            "mechanical/R-5506",
            "mechanical/R-2701",
        ),
        formula=_formula,
    )
)
