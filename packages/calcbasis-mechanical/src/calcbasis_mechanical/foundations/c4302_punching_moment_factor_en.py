"""mechanical/C-4302 — Factor β for punching with a column moment (Eurocode 2)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import SCOPE_EN as SCOPE
from ._codes import en1992
from ._gb import positive, zero
from ._pad import en_moment_factor

CALC_ID = "mechanical/C-4302"
_ROUGH = {"interior": 1.15, "edge": 1.4, "corner": 1.5}


def _formula(v, ctx):
    place, round_column = v["place"], v["column_shape"] == "circle"
    c1, c2, d = v["column_length"], v["column_width"], v["effective_depth"]
    if round_column != (c2 is None):
        raise CalcError(
            "invalid_value" if round_column else "missing_input",
            f"{CALC_ID}: a rectangle needs column_length and column_width, a circle only column_length as its diameter.",
            hint="Set column_shape to match the column.",
        )
    if round_column and place != "interior":
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: EN 1992 has the factor of a round column only inside a slab.",
            hint="At an edge or corner use a rectangular column of the same area.",
        )
    e1, e2 = v["moment_1"] * 1e3 / v["shear"], v["moment_2"] * 1e3 / v["shear"]
    result = {}
    if round_column:
        around = math.pi * (c1 + 4.0 * d)
        beta = 1.0 + 0.6 * math.pi * math.hypot(e1, e2) / (c1 + 4.0 * d)
    elif place == "interior":
        around = 2.0 * (c1 + c2) + 4.0 * math.pi * d
        if e1 > 0.0 and e2 > 0.0:
            beta = 1.0 + 1.8 * math.hypot(e1 / (c2 + 4.0 * d), e2 / (c1 + 4.0 * d))
        else:
            a, b, e = (c1, c2, e1) if e2 == 0.0 else (c2, c1, e2)
            k = en_moment_factor(a / b)
            modulus = a**2 / 2.0 + a * b + 4.0 * b * d + 16.0 * d**2 + 2.0 * math.pi * d * a
            beta = 1.0 + k * e * around / modulus
            result.update(moment_factor=k, perimeter_modulus=modulus)
    elif place == "edge":
        around = 2.0 * c1 + c2 + 2.0 * math.pi * d
        reduced = c2 + 2.0 * min(1.5 * d, 0.5 * c1) + 2.0 * math.pi * d
        k = en_moment_factor(c1 / (2.0 * c2))
        modulus = c2**2 / 4.0 + c1 * c2 + 4.0 * c1 * d + 8.0 * d**2 + math.pi * d * c2
        beta = around / reduced + k * around / modulus * e2
        result.update(moment_factor=k, perimeter_modulus=modulus, reduced_perimeter=reduced)
    else:
        around = c1 + c2 + math.pi * d
        reduced = min(1.5 * d, 0.5 * c1) + min(1.5 * d, 0.5 * c2) + math.pi * d
        beta = around / reduced
        result["reduced_perimeter"] = reduced
    if place != "interior" and (e1 > 0.0 or (place == "corner" and e2 > 0.0)):
        ctx.warn("towards_inside", "The rule holds only if the moment moves the load towards the inside of the slab.")
    stress = beta * v["shear"] * 1e3 / (around * d)
    result.update(beta=beta, rough_beta=_ROUGH[place], basic_perimeter=around, shear_stress=stress)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Factor β for punching with a column moment (Eurocode 2)",
        version="1.0.0",
        summary="Factor β on the punching force for columns inside, at the edge or at the corner of a slab or raft, with a column moment, and the shear stress on the basic perimeter, to EN 1992-1-1, 6.4.3.",
        keywords=(
            "beta factor",
            "eccentric punching",
            "unbalanced moment",
            "EN 1992-1-1",
            "edge column",
            "corner column",
            "control perimeter",
            "偏心冲切",
            "冲切系数 β",
            "边柱",
            "角柱",
            "欧标冲切",
        ),
        inputs=(
            Param(
                "place",
                "Place of the column in the slab or raft.",
                kind="choice",
                choices=("interior", "edge", "corner"),
                default="interior",
                default_reason="most columns stand inside",
            ),
            Param(
                "column_shape",
                "Section of the column.",
                kind="choice",
                choices=("rectangle", "circle"),
                default="rectangle",
                default_reason="most columns are rectangular",
            ),
            positive(
                "column_length",
                "Side c_1 of the column: along moment_1, and square to the edge for an edge column. Diameter of a round column.",
                "mm",
                "c_1",
            ),
            positive(
                "column_width",
                "Side c_2 of the column: along moment_2, and along the edge for an edge column.",
                "mm",
                "c_2",
                False,
            ),
            positive("effective_depth", "Mean effective depth of the slab.", "mm", "d"),
            positive("shear", "Punching force.", "kN", "V_Ed"),
            zero("moment_1", "Moment that shifts the load along c_1.", "kN*m", "M_1", "a centred load"),
            zero("moment_2", "Moment that shifts the load along c_2.", "kN*m", "M_2", "a centred load"),
        ),
        outputs=(
            Output("beta", "Factor on the punching force.", "1", "β"),
            Output("rough_beta", "Value for braced buildings with nearly equal spans.", "1", "β_r"),
            Output("shear_stress", "Largest shear stress on the basic perimeter.", "MPa", "v_Ed"),
            Output("basic_perimeter", "Basic perimeter at 2d from the column.", "mm", "u_1"),
            Output("reduced_perimeter", "Reduced perimeter of an edge or corner column.", "mm", "u_r"),
            Output("perimeter_modulus", "Modulus of the basic perimeter.", "mm**2", "W_1"),
            Output("moment_factor", "k of Table 6.1.", "1", "k"),
        ),
        formulas=(
            "v_Ed = β·V_Ed/(u_1·d), e_1 = M_1/V_Ed, e_2 = M_2/V_Ed",
            "rectangle inside: β = 1 + k·e_1·u_1/W_1, u_1 = 2·(c_1 + c_2) + 4·π·d",
            "W_1 = c_1²/2 + c_1·c_2 + 4·c_2·d + 16·d² + 2·π·d·c_1",
            "two moments: β = 1 + 1.8·√((e_1/(c_2 + 4·d))² + (e_2/(c_1 + 4·d))²)",
            "circle inside: β = 1 + 0.6·π·e/(c_1 + 4·d)",
            "edge: β = u_1/u_r + k·e_2·u_1/W_1, u_r = c_2 + 2·min(1.5·d, 0.5·c_1) + 2·π·d",
            "edge: W_1 = c_2²/4 + c_1·c_2 + 4·c_1·d + 8·d² + π·d·c_2",
            "corner: β = u_1/u_r, u_r = min(1.5·d, 0.5·c_1) + min(1.5·d, 0.5·c_2) + π·d",
            "k = 0.45, 0.60, 0.70, 0.80 at c_1/c_2 = 0.5, 1, 2, 3; edge: c_1/(2·c_2)",
        ),
        assumptions=(
            "Between the values of Table 6.1 k is interpolated.",
            "A moment along c_2 alone inside a slab uses the same formula with the sides swapped.",
        ),
        limitations=(
            SCOPE,
            "At an edge or a corner the moment must shift the load towards the inside of the slab. If not, expression (6.39) with the centroid of the perimeter applies.",
            "For pad footings use mechanical/C-4301, which also takes the soil pressure off.",
            "The column stands right at the edge or corner. No openings nearby.",
        ),
        sources=(
            en1992(
                "6.4.2 and 6.4.3, expressions (6.38) to (6.46), Table 6.1 and Figure 6.21N",
                "Punching with eccentric load.",
            ),
        ),
        related=(
            "mechanical/C-4301",
            "mechanical/C-1407",
            "mechanical/C-4202",
        ),
        formula=_formula,
    )
)
