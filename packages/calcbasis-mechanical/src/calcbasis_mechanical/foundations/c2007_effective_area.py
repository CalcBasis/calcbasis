"""mechanical/C-2007 — Effective area of an eccentrically loaded footing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, positive, zero

CALC_ID = "mechanical/C-2007"


def _formula(v, ctx):
    load, b, length = v["load"], v["width"], v["length"]
    eb, el = v["moment_b"] / load, v["moment_l"] / load
    if eb >= b / 2.0 or el >= length / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the resultant lies outside the base ({eb:.4g} m and {el:.4g} m from the centre).",
            hint="Make the base larger, add weight, or reduce the moments.",
        )
    share = 1.0 / 6.0 if v["ground"] == "soil" else 0.25
    use = max(eb / b, el / length) / share
    if use > 1.0 + 1e-9:
        ctx.warn(
            "large_eccentricity",
            f"The eccentricity is above {share:.3g} of the side, the limit of the manual on {v['ground']}. Make the base larger.",
        )
    b1, l1 = b - 2.0 * eb, length - 2.0 * el
    return {
        "effective_width": b1,
        "effective_length": l1,
        "effective_area": b1 * l1,
        "equivalent_pressure": load / (b1 * l1),
        "area_share": 100.0 * b1 * l1 / (b * length),
        "eccentricity_b": eb,
        "eccentricity_l": el,
        "eccentricity_use": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective area of an eccentrically loaded footing",
        version="1.0.0",
        summary="Reduced width, length and area of a rectangular footing for a load off the centre in one or two directions, and the even pressure on this area, as FHWA uses it for bearing capacity and settlement.",
        keywords=(
            "effective area",
            "Meyerhof pressure",
            "effective width",
            "eccentric footing",
            "biaxial eccentricity",
            "有效面积",
            "有效宽度",
            "偏心荷载",
            "双向偏心",
        ),
        inputs=(
            positive("load", "Vertical load at the base.", "kN", "N"),
            positive("width", "Side of the base.", "m", "B_f"),
            positive("length", "Other side of the base.", "m", "L_f"),
            zero("moment_b", "Moment that tilts the footing along width.", "kN*m", "M_B", "no moment along width"),
            zero("moment_l", "Moment that tilts the footing along length.", "kN*m", "M_L", "no moment along length"),
            Param(
                "ground",
                "What the footing stands on; sets the limit of the eccentricity.",
                kind="choice",
                choices=("soil", "rock"),
                default="soil",
                default_reason="the stricter limit",
            ),
        ),
        outputs=(
            Output("effective_width", "Reduced width.", "m", "B'"),
            Output("effective_length", "Reduced length.", "m", "L'"),
            Output("effective_area", "Reduced area.", "m**2", "A'"),
            Output("equivalent_pressure", "Even pressure on the reduced area.", "kPa", "q_eu"),
            Output("area_share", "Reduced area as a part of the whole base.", "percent", "A'/A"),
            Output("eccentricity_b", "Eccentricity along width.", "m", "e_B"),
            Output("eccentricity_l", "Eccentricity along length.", "m", "e_L"),
            Output("eccentricity_use", "Larger eccentricity over its limit; more than 1 is too much.", "1", "η"),
        ),
        formulas=(
            "e_B = M_B/N, e_L = M_L/N",
            "B' = B_f − 2·e_B, L' = L_f − 2·e_L, A' = B'·L'",
            "q_eu = N/A'",
            "η = max(e_B/B_f, e_L/L_f)/k, k = 1/6 on soil, 1/4 on rock",
        ),
        assumptions=("The pressure is even over an area whose centre lies under the resultant.",),
        limitations=(
            SCOPE,
            "Use the result for bearing capacity and settlement. For the concrete use the linear pressure of mechanical/C-2001.",
        ),
        sources=(fhwa_soils("8.4.3.1, equations 8-7 to 8-9", "Reduced dimensions and limits of the eccentricity."),),
        related=(
            "mechanical/C-2001",
            "mechanical/C-1006",
            "mechanical/C-2104",
        ),
        formula=_formula,
    )
)
