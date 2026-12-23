"""mechanical/C-4405 — Strip footing beam by statics."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._beam import AXIS, BEAM_LENGTH, COLUMNS, LINEAR, largest, read_strip, static_forces
from ._gb import SCOPE, gb50007

CALC_ID = "mechanical/C-4405"


def _formula(v, ctx):
    strip = read_strip(v["beam_length"], v["columns"], CALC_ID)
    left, right = static_forces(strip)
    result = largest(strip, left, right)
    result["resultant"] = strip.length / 2.0 + strip.slope * strip.length**2 / (12.0 * strip.mean)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Strip footing beam by statics",
        version="1.0.0",
        summary="Moments and shears of the beam of a strip footing below a row of columns, from the real column loads and a linear soil reaction, without help from the building above.",
        keywords=(
            "strip footing beam",
            "static method",
            "soil reaction",
            "column strip foundation",
            "柱下条形基础",
            "静定分析法",
            "静定梁法",
            "基底反力直线分布",
        ),
        inputs=(
            BEAM_LENGTH,
            COLUMNS,
        ),
        outputs=(
            Output("column_moment", "Largest moment at a column, with tension at the bottom.", "kN*m", "M_b"),
            Output("column_place", "Position of that column.", "m", "x_b"),
            Output("span_moment", "Largest moment in a span, with tension at the top.", "kN*m", "M_t"),
            Output("span_place", "Its distance from the left end.", "m", "x_t"),
            Output("shear", "Largest shear at a column.", "kN", "V"),
            Output("left_reaction", "Soil reaction per metre of beam at the left end.", "kN/m", "p_1"),
            Output("right_reaction", "The same at the right end.", "kN/m", "p_2"),
            Output("resultant", "Distance of the resultant from the left end.", "m", "x_r"),
        ),
        formulas=(
            "p(x) = Σ N_i/L + 12·M_0·(x − L/2)/L³, M_0 = Σ (N_i·(x_i − L/2) + M_i)",
            "V(x) = ∫ p dt − Σ N_i, for the columns left of x",
            "M(x) = ∫ p·(x − t) dt − Σ N_i·(x − x_i) + Σ M_i",
            "M_b: largest M at a column, M_t: smallest M in a span, where V = 0",
            "x_r = L/2 + M_0/Σ N_i",
        ),
        assumptions=(
            LINEAR,
            "The building above gives no stiffness; the beam bends freely between the columns.",
            AXIS,
        ),
        limitations=(
            SCOPE,
            "A stiff building above takes part of the bending. The moments of the inverted beam, mechanical/C-4404, then lie closer to the truth.",
            "A long flexible beam on stiff ground has larger soil pressure below the columns than this straight line. Calculate it on elastic ground.",
            "No factor for the end spans is included.",
        ),
        sources=(gb50007("8.3.2", "Linear soil reaction below strip footings."),),
        related=(
            "mechanical/C-4404",
            "mechanical/C-4408",
            "mechanical/C-4401",
            "mechanical/C-2008",
        ),
        formula=_formula,
    )
)
