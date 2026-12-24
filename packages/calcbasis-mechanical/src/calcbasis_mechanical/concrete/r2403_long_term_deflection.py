"""mechanical/R-2403 — Long-term deflection of a reinforced concrete beam (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    SCOPE,
    gb50010,
    statics,
)

CALC_ID = "mechanical/R-2403"
CASES = {
    "even_load": 5.0 / 48.0,
    "midspan_load": 1.0 / 12.0,
    "cantilever_even_load": 0.25,
    "cantilever_end_load": 1.0 / 3.0,
}


def _formula(v, ctx):
    span, case = v["span"], v["load_case"]
    if (v["coefficient"] is None) == (case == "other"):
        raise CalcError(
            "missing_input" if case == "other" else "invalid_value",
            f"{CALC_ID}: coefficient goes only with load_case other.",
            hint="Deflection = coefficient · M · L² / B, from any beam table.",
        )
    factor = v["coefficient"] if case == "other" else CASES[case]
    growth = (2.0 - 0.4 * min(v["steel_share"], 1.0)) * (1.2 if v["inverted_t"] == "yes" else 1.0)
    stiffness = v["short_term_stiffness"] / growth
    deflection = 1000.0 * factor * v["moment"] * span**2 / stiffness
    cantilever = case.startswith("cantilever") or v["cantilever"] == "yes"
    length = 2.0 * span if cantilever else span
    if v["member"] == "crane_manual":
        part = 500.0
    elif v["member"] == "crane_electric":
        part = 600.0
    else:
        strict = v["strict_limit"] == "yes"
        part = (
            (250.0 if strict else 200.0)
            if length < 7.0
            else (300.0 if strict else 250.0)
            if length <= 9.0
            else 400.0
            if strict
            else 300.0
        )
    limit = 1000.0 * length / part
    camber = v["camber"]
    left = deflection - camber
    if camber > deflection * (1.0 + 1e-9):
        ctx.warn(
            "camber_too_large", "The camber should not be above the calculated deflection (note 4 of Table 3.4.3)."
        )
    if left > limit * (1.0 + 1e-9):
        ctx.warn("deflection_too_large", f"The deflection is {100.0 * left / limit:.4g} % of the limit.")
    return {
        "deflection": deflection,
        "utilization": 100.0 * max(left, 0.0) / limit,
        "limit": limit,
        "deflection_less_camber": left,
        "stiffness": stiffness,
        "growth_factor": growth,
        "limit_part": part,
        "short_term_deflection": deflection / growth,
        "needed_stiffness": factor * v["moment"] * span**2 * growth * 1000.0 / (limit + camber),
        "coefficient_used": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Long-term deflection of a reinforced concrete beam (GB/T 50010)",
        version="1.0.0",
        summary="Long-term stiffness and deflection of a reinforced concrete beam under the quasi-permanent load, the limit of the code and the effect of a camber, to GB/T 50010, 7.2.2, 7.2.5 and 3.4.3.",
        keywords=(
            "deflection",
            "long-term deflection",
            "creep",
            "camber",
            "deflection limit",
            "serviceability",
            "挠度验算",
            "长期刚度",
            "挠度限值",
            "起拱",
            "挠度增大系数",
            "准永久组合",
            "悬臂梁挠度",
            "GB 50010",
        ),
        inputs=(
            positive(
                "moment",
                "Largest moment under the quasi-permanent load, in the span or at the support of a cantilever.",
                "kN*m",
                "M_q",
            ),
            positive("span", "Span of the beam, or length of the cantilever.", "m", "L"),
            positive(
                "short_term_stiffness", "Short-term stiffness at the section of this moment (R-2402).", "kN*m**2", "B_s"
            ),
            Param(
                "load_case",
                "Beam and load, for the shape of the deflection. other takes your coefficient.",
                kind="choice",
                choices=("even_load", "midspan_load", "cantilever_even_load", "cantilever_end_load", "other"),
                default="even_load",
                default_reason="a beam on two hinges with an even load",
            ),
            positive("coefficient", "Coefficient S in S·M·L²/B, for load_case other.", "1", "S", False),
            Param(
                "steel_share",
                "Compression steel over tension steel, A'_s/A_s. Above 1 counts as 1.",
                unit="1",
                symbol="r_s",
                default=0.0,
                default_reason="no compression steel, on the safe side",
                hard_min=0.0,
            ),
            Param(
                "inverted_t",
                "Whether the section is an inverted T with its flange in tension. The deflection then grows by 20 %.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="rectangle or T-section",
            ),
            Param(
                "member",
                "Kind of member, for the limit.",
                kind="choice",
                choices=("floor", "crane_manual", "crane_electric"),
                default="floor",
                default_reason="roofs, floors and stairs",
            ),
            Param(
                "strict_limit",
                "yes: the values in brackets of Table 3.4.3, for members with higher demands.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the normal limits",
            ),
            Param(
                "cantilever",
                "Whether the member is a cantilever, for load_case other. Its span counts twice for the limit.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a beam between supports",
            ),
            zero("camber", "Camber that the formwork gives.", "mm", "f_0", "no camber"),
        ),
        outputs=(
            Output("deflection", "Deflection with long-term effects.", "mm", "f"),
            Output("utilization", "Deflection less camber over the limit.", "percent", "η"),
            Output("limit", "Largest deflection that the code allows.", "mm", "f_lim"),
            Output("deflection_less_camber", "Deflection less camber.", "mm", "f_n"),
            Output("stiffness", "Long-term stiffness.", "kN*m**2", "B"),
            Output("growth_factor", "Growth of the deflection with time.", "1", "θ"),
            Output("limit_part", "Span over the allowed deflection.", "1", "k_l"),
            Output("short_term_deflection", "Deflection without long-term effects.", "mm", "f_s"),
            Output("needed_stiffness", "Short-term stiffness that just meets the limit.", "kN*m**2", "B_n"),
            Output("coefficient_used", "Coefficient for the shape of the load.", "1", "S_u"),
        ),
        formulas=(
            "θ = 2.0 − 0.4·r_s, r_s ≤ 1; inverted T: 1.2·θ",
            "B = B_s/θ, f = S_u·M_q·L²/B",
            "S_u = 5/48 even load, 1/12 load at midspan, 1/4 cantilever with even load, 1/3 with a load at its end",
            "f_lim = l_0/k_l, l_0 = L, cantilever: 2·L",
            "k_l = 200 for l_0 < 7 m, 250 up to 9 m, 300 above; strict 250, 300, 400; cranes 500 by hand, 600 electric",
            "f_n = f − f_0, η = f_n/f_lim, f_s = f/θ",
            "B_n = S_u·M_q·L²·θ/(f_lim + f_0)",
        ),
        assumptions=(
            "The stiffness at the largest moment holds for the whole part of the beam where the moment keeps its sign (7.2.1).",
        ),
        limitations=(
            SCOPE,
            "Reinforced concrete under the quasi-permanent load. Prestressed beams have θ = 2.0 and other loads.",
            "In a continuous beam one stiffness is allowed if the stiffness at the support lies between half and twice that at midspan. Take the coefficient with the end moments.",
            "Partitions, tiles and glass may need smaller deflections than the code.",
            "The rotation of the support adds to the deflection of a cantilever and is not in here.",
        ),
        sources=(
            gb50010("7.2.1, 7.2.2, 7.2.5 and Table 3.4.3", "Long-term stiffness, deflection and limits."),
            statics,
        ),
        related=(
            "mechanical/R-2402",
            "mechanical/R-2401",
        ),
        formula=_formula,
    )
)
