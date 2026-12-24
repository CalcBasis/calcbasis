"""mechanical/R-7301 — Stiffness of the equivalent frame of a flat slab (JGJ 92)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    gb50010,
    modulus_of_concrete,
    need_together,
    statics,
)
from ._prestress import (
    jgj92,
)

CALC_ID = "mechanical/R-7301"


def _twist(parts):
    """Torsion constant of a strip made of rectangles (C.0.3-2)."""
    total = 0.0
    for one, two in parts:
        x, y = min(one, two), max(one, two)
        total += (1.0 - 0.63 * x / y) * x**3 * y / 3.0
    return total


def _formula(v, ctx):
    span, across = 1000.0 * v["span"], 1000.0 * v["cross_span"]
    c1, c2, h = v["column_depth"], v["column_width"], v["slab_thickness"]
    if c1 >= span / 2.0 or c2 >= across / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the column is wider than half of the span.",
            hint="Columns are in mm, spans in m.",
        )
    slab_modulus = modulus_of_concrete(v["concrete"])
    column_modulus = modulus_of_concrete(v["column_concrete"] or v["concrete"])
    inertia = c2 * c1**3 / 12.0
    if not need_together(
        CALC_ID,
        "Both belong to a beam across the frame at the column.",
        beam_width=v["beam_width"],
        beam_height=v["beam_height"],
    ):
        parts = [(h, c1)]
        torsion = _twist(parts)
    else:
        wide, high = v["beam_width"], v["beam_height"]
        if high <= h or wide > c1 * (1.0 + 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the beam must be deeper than the slab and not wider than the column.",
                hint="beam_height counts from the top of the slab.",
            )
        rest = c1 - wide
        ways = [[(wide, high)] + ([(h, rest)] if rest > 0.0 else []), [(h, c1), (wide, high - h)]]
        torsion = max(_twist(parts) for parts in ways)
    arms = 2.0 if v["place"] == "inner" else 1.0
    beam_factor = v["beam_factor"]
    twist = beam_factor * arms * 9.0 * slab_modulus * torsion / (across * (1.0 - c2 / across) ** 3)

    def stiffness(height):
        rigid, free = h / 2.0, 1000.0 * height - h
        if free <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: the column is shorter than the slab is thick.", hint="Heights are in m."
            )
        part = rigid / free
        return 4.0 * column_modulus * inertia / free * (1.0 + 3.0 * part + 3.0 * part**2)

    columns = stiffness(v["lower_height"]) + (stiffness(v["upper_height"]) if v["upper_height"] is not None else 0.0)
    equal = columns / (1.0 + columns / twist)
    head = v["head_width"] if v["head_width"] is not None else 0.0
    if head >= span:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the column head is wider than the span.", hint="head_width is in mm."
        )
    sideways = min((span + head) / 2.0, 0.75 * across)
    return {
        "column_share": equal / columns,
        "equivalent_stiffness": equal / 1e6,
        "column_stiffness": columns / 1e6,
        "torsion_stiffness": twist / 1e6,
        "torsion_constant": torsion,
        "equivalent_inertia": inertia * equal / columns,
        "sideways_width": sideways / 1000.0,
        "slab_inertia": across * h**3 / 12.0,
        "slab_inertia_at_column": across * h**3 / 12.0 / (1.0 - c2 / across) ** 2,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stiffness of the equivalent frame of a flat slab (JGJ 92)",
        version="1.0.0",
        summary="Stiffness of the equivalent columns of a flat slab, with the twist of the slab strip beside the column, and the width of the slab that counts for sideways loads, to JGJ 92, 5.3.3 and Appendix C.",
        keywords=(
            "flat slab",
            "equivalent column",
            "equivalent frame",
            "torsional stiffness",
            "effective slab width",
            "lateral load",
            "unbonded tendons",
            "等效柱",
            "等代框架",
            "抗扭刚度",
            "板柱结构",
            "无粘结预应力平板",
            "JGJ 92",
        ),
        inputs=(
            positive("span", "Span in the direction of the frame.", "m", "l_1"),
            positive("cross_span", "Distance of the columns across the frame.", "m", "l_2"),
            positive("slab_thickness", "Thickness of the slab.", "mm", "h"),
            positive("column_depth", "Side of the column in the direction of the frame.", "mm", "c_1"),
            positive("column_width", "Side of the column across the frame.", "mm", "c_2"),
            positive("lower_height", "Height of the column below, from middle to middle of the slabs.", "m", "l_c1"),
            positive(
                "upper_height",
                "Height of the column above, from middle to middle of the slabs. Leave it out for the roof.",
                "m",
                "l_c2",
                False,
            ),
            CONCRETE_GRADE,
            Param(
                "column_concrete",
                "Strength grade of the concrete of the columns. Left out: the same as the slab.",
                kind="choice",
                choices=tuple(CONCRETE),
                required=False,
            ),
            Param(
                "place",
                "inner: slab on both sides of the column across the frame. edge: slab on one side only.",
                kind="choice",
                choices=("inner", "edge"),
                default="inner",
                default_reason="an inner frame",
            ),
            positive(
                "beam_width",
                "Width of a beam across the frame at the column, for example an edge beam.",
                "mm",
                "b_w",
                False,
            ),
            positive("beam_height", "Height of this beam with the slab.", "mm", "h_w", False),
            Param(
                "beam_factor",
                "Factor for a beam in the direction of the frame: inertia of the slab with the beam over that of the slab alone.",
                unit="1",
                symbol="β_b",
                default=1.0,
                default_reason="no beam in this direction",
                hard_min=1.0,
            ),
            not_negative(
                "head_width", "Width of a column head or a drop panel, for the sideways width.", "mm", "b_d", False
            ),
        ),
        outputs=(
            Output(
                "column_share",
                "Share of the stiffness of the columns that reaches the slab. Use it in mechanical/R-3202.",
                "1",
                "r_c",
            ),
            Output("equivalent_stiffness", "Stiffness of the equivalent column.", "kN*m", "k_ec"),
            Output("column_stiffness", "Stiffness of the columns above and below.", "kN*m", "k_cs"),
            Output("torsion_stiffness", "Stiffness of the slab strip beside the column against twist.", "kN*m", "k_t"),
            Output("torsion_constant", "Torsion constant of this strip.", "mm**4", "C"),
            Output("equivalent_inertia", "Second moment of area for the equivalent column.", "mm**4", "I_ec"),
            Output("sideways_width", "Width of the slab that counts for sideways loads.", "m", "b_y"),
            Output("slab_inertia", "Second moment of area of the slab in the span.", "mm**4", "I_s"),
            Output(
                "slab_inertia_at_column", "The same between the face and the centre of the column.", "mm**4", "I_s1"
            ),
        ),
        formulas=(
            "k_t = β_b·n·9·E_cs·C/[l_2·(1 − c_2/l_2)³], n = 2 for inner frames and 1 for edge frames",
            "C = Σ(1 − 0.63·x/y)·x³·y/3 for the rectangles x ≤ y of the strip, the best division counts; without a beam x and y are h and c_1",
            "Column with free length l = l_c − h and stiff ends of h/2: k_c = 4·E_c·I_c/l·[1 + 3·h/(2·l) + 3·(h/(2·l))²], I_c = c_2·c_1³/12",
            "k_cs = k_c1 + k_c2, k_ec = k_cs/(1 + k_cs/k_t), r_c = k_ec/k_cs, I_ec = r_c·I_c",
            "b_y = min[(l_1 + b_d)/2, 3·l_2/4]",
            "I_s = l_2·h³/12, I_s1 = I_s/(1 − c_2/l_2)²",
        ),
        assumptions=(
            "The far ends of the columns are fixed. The columns are stiff within the thickness of the slab.",
            "Appendix C divides by the stiffness of the real column. Here this is the sum of the column above and the column below, so that the share cannot be above 1.",
        ),
        limitations=(
            "Follows JGJ 92-2016. No newer edition was found in December 2026; check before use.",
            "Column heads are not in the stiffness.",
            "The moments of sideways loads all go into the column strip (5.3.2).",
            "Cracks make the slab softer. The code gives no factor for this here.",
        ),
        sources=(
            jgj92("5.3.2, 5.3.3 and Appendix C", "Width and stiffness of the equivalent frame."),
            gb50010("4.1.5", "Elastic modulus."),
            statics,
        ),
        related=(
            "mechanical/R-3202",
            "mechanical/R-3303",
            "mechanical/R-7102",
        ),
        formula=_formula,
    )
)
