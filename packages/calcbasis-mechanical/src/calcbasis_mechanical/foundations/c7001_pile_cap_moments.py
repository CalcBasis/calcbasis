"""mechanical/C-7001 — Bending moments and steel of a rectangular pile cap (JGJ 94)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj94, positive
from ._pile_cap import COLUMN_SHAPE, NET_LOADS, RULES, SCOPE, column_sides

CALC_ID = "mechanical/C-7001"


def _formula(v, ctx):
    sides = column_sides(v, CALC_ID)
    moments, sums = [], []
    for name, side in zip(("x", "y"), sides, strict=True):
        ends = [sum(r["force"] * max(sign * r[name] - side / 2.0, 0.0) for r in v["piles"]) for sign in (1.0, -1.0)]
        moments.append(max(ends))
        sums.append(min(ends))
    if max(moments) <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no pile lies beyond the faces of the column.",
            hint="Check x and y of the piles. They start at the centre of the column.",
        )
    result = {"moment_x": moments[0], "moment_y": moments[1], "other_moment_x": sums[0], "other_moment_y": sums[1]}
    names = ("effective_depth", "height", "cap_x", "cap_y")
    given = [v[n] for n in names]
    if any(g is not None for g in given):
        if any(g is None for g in given):
            raise CalcError(
                "missing_input", f"{CALC_ID}: the steel needs {', '.join(names)}.", hint="Give all four or none."
            )
        h0, h, cap_x, cap_y = given
        if h0 >= h:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: effective_depth must be below height.",
                hint="effective_depth is the height less cover and half a bar.",
            )
        for key, moment, width in (("x", moments[0], cap_y), ("y", moments[1], cap_x)):
            by_moment = moment * 1e6 / (0.9 * v["steel_strength"] * h0)
            least = 0.0015 * width * 1000.0 * h
            if by_moment < least:
                ctx.warn(f"minimum_steel_{key}", f"For the bars along {key} the least steel of 0.15 % decides.")
            result[f"steel_{key}"] = max(by_moment, least)
            result[f"steel_by_moment_{key}"] = by_moment
            result[f"minimum_steel_{key}"] = least
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Bending moments and steel of a rectangular pile cap (JGJ 94)",
        version="1.0.0",
        summary="Design moments of a rectangular pile cap at the faces of the column or of a step, from the loads of the piles, and the steel they need, to JGJ 94-2008, 5.9.2, and GB 50007-2011, 8.5.18.",
        keywords=(
            "四桩承台要配多少钢筋",
            "pile cap",
            "pile cap moment",
            "bending of a pile cap",
            "pile cap reinforcement",
            "four piles",
            "承台弯矩",
            "承台受弯",
            "矩形承台",
            "多桩承台",
            "承台配筋",
            "四桩承台",
            "六桩承台",
            "柱边弯矩",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            Param(
                "piles",
                "Centres and loads of all piles.",
                kind="table",
                min_rows=2,
                max_rows=200,
                fields=(
                    Param("x", "Place of the pile along x, from the centre of the column.", unit="m", symbol="x_i"),
                    Param("y", "Place of the pile along y, from the centre of the column.", unit="m", symbol="y_i"),
                    Param(
                        "force",
                        "Design load of the pile, without the weight of the cap and of the soil on it.",
                        unit="kN",
                        symbol="N_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            COLUMN_SHAPE,
            positive(
                "column_x",
                "Side of the column along x, or its diameter. For the section at a step give the size of the step.",
                "m",
                "c_x",
            ),
            positive(
                "column_y", "Side of the column along y. Leave out for a square or round column.", "m", "c_y", False
            ),
            RULES,
            positive("effective_depth", "Effective depth of the cap, for the steel.", "mm", "h_0", False),
            positive("height", "Height of the cap, for the least steel.", "mm", "h", False),
            positive("cap_x", "Length of the cap along x, for the least steel.", "m", "B_x", False),
            positive("cap_y", "Length of the cap along y, for the least steel.", "m", "B_y", False),
            positive(
                "steel_strength", "Design strength of the bars.", "MPa", "f_y", default=360.0, default_reason="HRB400"
            ),
        ),
        outputs=(
            Output("moment_x", "Largest moment at the faces across x. The bars along x carry it.", "kN*m", "M_y"),
            Output("moment_y", "Largest moment at the faces across y. The bars along y carry it.", "kN*m", "M_x"),
            Output("steel_x", "Steel of the bars along x, over the whole width of the cap.", "mm**2", "A_sx"),
            Output("steel_y", "Steel of the bars along y, over the whole width of the cap.", "mm**2", "A_sy"),
            Output("steel_by_moment_x", "Steel along x from the moment alone.", "mm**2", "A_x1"),
            Output("steel_by_moment_y", "Steel along y from the moment alone.", "mm**2", "A_y1"),
            Output("minimum_steel_x", "Least steel along x.", "mm**2", "A_x0"),
            Output("minimum_steel_y", "Least steel along y.", "mm**2", "A_y0"),
            Output("other_moment_x", "Moment at the other face across x.", "kN*m", "M_y2"),
            Output("other_moment_y", "Moment at the other face across y.", "kN*m", "M_x2"),
        ),
        formulas=(
            "M_y = Σ N_i·(x_i − c_x/2), piles beyond one face, larger side",
            "M_x = Σ N_i·(y_i − c_y/2), piles beyond one face, larger side",
            "round column: c_x = c_y = 0.8·d_c (jgj94) or 0.886·d_c (gb50007)",
            "A_sx = max(M_y/(0.9·f_y·h_0), 0.0015·B_y·h)",
            "A_sy = max(M_x/(0.9·f_y·h_0), 0.0015·B_x·h)",
        ),
        assumptions=(
            NET_LOADS,
            "The lever arm of the steel is taken as 0.9 of the effective depth, as GB 50007 does for footings.",
            "The code names the moments after the axis they turn about. M_y belongs to the distances along x.",
        ),
        limitations=(
            SCOPE,
            "A stepped cap needs a check at each step, with the size of the step and its own depth.",
            "For three piles see C-7002, for two piles C-7008.",
            "Punching and shear often decide the height (C-7003, C-7004, C-7006).",
        ),
        sources=(
            jgj94("5.9.2, 4.2.3", "Moments at the faces of the column, and least steel."),
            gb50007("8.5.18, 8.5.17", "The same moments, and least steel."),
        ),
        related=(
            "mechanical/C-7003",
            "mechanical/C-7004",
            "mechanical/C-7006",
            "mechanical/C-6001",
        ),
        formula=_formula,
    )
)
