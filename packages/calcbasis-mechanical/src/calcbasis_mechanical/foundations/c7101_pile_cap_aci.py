"""mechanical/C-7101 — Pile cap: shear, punching and bending (ACI 318-95)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import INCH, PSI, aci318, bending_steel, check_range, root_psi, slab_minimum_steel
from ._codes import SCOPE_CODES as SCOPE
from ._gb import positive
from ._pile_cap import clamp

CALC_ID = "mechanical/C-7101"


def _formula(v, ctx):
    f, fy = v["concrete_strength"], v["yield_strength"]
    check_range("aci318_95", f, fy, CALC_ID)
    d, h, dp = v["effective_depth"], v["height"], v["pile_diameter"] * 1000.0
    if d >= h:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="effective_depth is measured from the top to the centre of the bars.",
        )
    column = [v["column_x"] * 1000.0, (v["column_x"] if v["column_y"] is None else v["column_y"]) * 1000.0]
    cap = [v["cap_x"] * 1000.0, v["cap_y"] * 1000.0]
    piles = [((r["x"] * 1000.0, r["y"] * 1000.0), r["force"] * 1000.0) for r in v["piles"]]
    if any(abs(place[k]) + dp / 2.0 > cap[k] / 2.0 * (1.0 + 1e-9) for place, _ in piles for k in (0, 1)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a pile reaches past the edge of the cap.",
            hint="x and y start at the centre of the column, which stands in the middle of the cap.",
        )

    def share(outside):
        return clamp(outside / dp + 0.5, 0.0, 1.0)

    unit = 0.85 * root_psi(f) * PSI
    result = {}
    for k, name in ((0, "x"), (1, "y")):
        ends = [(sign, column[k] / 2.0) for sign in (1.0, -1.0)]
        force = max(sum(load * share(sign * place[k] - face - d) for place, load in piles) for sign, face in ends)
        moment = max(sum(load * max(sign * place[k] - face, 0.0) for place, load in piles) for sign, face in ends)
        wide = cap[1 - k]
        result[f"shear_use_{name}"] = 100.0 * force / (2.0 * unit * wide * d)
        result[f"shear_{name}"] = force / 1000.0
        result[f"moment_{name}"] = moment / 1e6
        least = slab_minimum_steel("aci318_95", f, fy, wide, d, h)
        by_moment = bending_steel("aci318_95", f, fy, moment, wide, d, CALC_ID) if moment > 0.0 else 0.0
        result[f"steel_{name}"] = max(by_moment, least)
    around = 2.0 * (column[0] + column[1]) + 4.0 * d
    punch = sum(load * share(max(abs(place[k]) - (column[k] + d) / 2.0 for k in (0, 1))) for place, load in piles)
    factor = min(4.0, 2.0 + 4.0 * min(column) / max(column), 40.0 * d / around + 2.0)
    result["column_use"] = 100.0 * punch / (factor * unit * around * d)
    ring = dp + d
    single = []
    for place, load in piles:
        ex, ey = cap[0] / 2.0 - abs(place[0]), cap[1] / 2.0 - abs(place[1])
        options = (
            (math.pi * ring, 40.0),
            (math.pi * ring / 2.0 + 2.0 * min(ex, ey), 30.0),
            (math.pi * ring / 4.0 + ex + ey, 20.0),
        )
        strength = min(min(4.0, corner * d / length + 2.0) * unit * length * d for length, corner in options)
        single.append((100.0 * load / strength, strength, min(o[0] for o in options)))
    use, strength, length = max(single)
    result |= {
        "pile_use": use,
        "punching_force": punch / 1000.0,
        "column_perimeter": around,
        "column_factor": factor,
        "pile_strength": strength / 1000.0,
        "pile_perimeter": length,
    }
    top = max(result["shear_use_x"], result["shear_use_y"], result["column_use"], use)
    if top > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "shear_too_high",
            f"The shear uses {top:.4g} % of the strength: make the cap thicker or the concrete stronger.",
        )
    if d < 12.0 * INCH * (1.0 - 1e-9):
        ctx.warn("too_thin", "A cap on piles needs at least 305 mm (12 in) above its bottom steel (15.7).")
    if any(math.dist(a[0], b[0]) < ring * (1.0 - 1e-9) for i, a in enumerate(piles) for b in piles[:i]):
        ctx.warn(
            "perimeters_overlap",
            "The critical sections of neighbouring piles overlap. Check these piles together too (R15.5).",
        )
    if punch < 0.5 * sum(load for _, load in piles):
        ctx.warn(
            "deep_cap",
            "Most of the load goes straight into the piles near the column. Limit the shear at the column face too (R15.5.3), or use a truss (C-7105).",
        )
    return {"utilization": top, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Pile cap: shear, punching and bending (ACI 318-95)",
        version="1.0.0",
        summary="Shear in one direction, punching of the column and of a single pile, and bending steel of a pile cap, with only part of the load for piles that stand near the section, to ACI 318-95, 15.5.3.",
        keywords=(
            "美国规范承台",
            "美国规范承台 桩计入剪力",
            "pile cap",
            "ACI 318",
            "punching shear",
            "one-way shear",
            "two-way shear",
            "pile reaction",
            "corner pile",
            "pile cap reinforcement",
            "桩承台",
            "美标承台",
            "承台冲切",
            "承台受剪",
            "桩反力折减",
            "临界截面",
            "ACI 318",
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
                        "Factored load of the pile, without the weight of the cap and of the soil on it.",
                        unit="kN",
                        symbol="R_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive("pile_diameter", "Diameter of the piles.", "m", "d_p"),
            positive("column_x", "Side of the column along x.", "m", "c_1"),
            positive("column_y", "Side of the column along y. Leave out for a square column.", "m", "c_2", False),
            positive("cap_x", "Length of the cap along x. The column stands in the middle.", "m", "L"),
            positive("cap_y", "Length of the cap along y.", "m", "B"),
            positive("height", "Height of the cap.", "mm", "h"),
            positive("effective_depth", "Mean effective depth of the bars in both directions.", "mm", "d"),
            positive("concrete_strength", "Cylinder strength of the concrete.", "MPa", "f_c"),
            positive(
                "yield_strength", "Yield strength of the bars.", "MPa", "f_y", default=413.7, default_reason="Grade 60"
            ),
        ),
        outputs=(
            Output("utilization", "Largest use of the shear strength.", "percent", "η"),
            Output("shear_use_x", "Use of the strength on the section across x.", "percent", "η_x"),
            Output("shear_use_y", "Use of the strength on the section across y.", "percent", "η_y"),
            Output("column_use", "Use of the punching strength around the column.", "percent", "η_c"),
            Output("pile_use", "Largest use of the punching strength around one pile.", "percent", "η_p"),
            Output("steel_x", "Steel of the bars along x, over the width of the cap.", "mm**2", "A_sx"),
            Output("steel_y", "Steel of the bars along y, over the length of the cap.", "mm**2", "A_sy"),
            Output("shear_x", "Shear on the section across x.", "kN", "V_x"),
            Output("shear_y", "Shear on the section across y.", "kN", "V_y"),
            Output("moment_x", "Moment at the column face across x.", "kN*m", "M_x"),
            Output("moment_y", "Moment at the column face across y.", "kN*m", "M_y"),
            Output("punching_force", "Punching force around the column.", "kN", "V_c"),
            Output("column_perimeter", "Critical section around the column.", "mm", "b_0"),
            Output("column_factor", "Strength factor around the column.", "1", "k_c"),
            Output("pile_strength", "Punching strength around the pile that decides.", "kN", "V_p"),
            Output("pile_perimeter", "Critical section around that pile.", "mm", "b_p"),
        ),
        formulas=(
            "share of a pile = t/d_p + 0.5, from 0 to 1, t: centre beyond the section",
            "V_x: section at c_1/2 + d; η_x = V_x/(0.85·2·√f_c·B·d), √f_c in psi",
            "V_c: section at d/2 from the column, b_0 = 2·(c_1 + c_2) + 4·d",
            "k_c = min(4, 2 + 4/β, 40·d/b_0 + 2), β: long over short side",
            "η_c = V_c/(0.85·k_c·√f_c·b_0·d)",
            "inner pile: b_p = π·(d_p + d), edge: π·(d_p + d)/2 + 2·e, corner: π·(d_p + d)/4 + e_x + e_y",
            "V_p = 0.85·min(4, α_s·d/b_p + 2)·√f_c·b_p·d, α_s = 40, 30, 20",
            "M_x = Σ R_i·(x_i − c_1/2), piles beyond the face",
            "A_sx from M_x/0.9, at least 0.0018·B·h (Grade 60)",
        ),
        assumptions=(
            "The loads are factored, and the weight of the cap and of the soil on it is left out.",
            "The code says that near piles count in part. The share changes in a straight line over the diameter of the pile.",
            "For the critical section of a pile at an edge or a corner the shortest of the three lines is used.",
        ),
        limitations=(
            SCOPE,
            "ACI 318 now also allows strut-and-tie models for caps. The 1995 edition does not have them.",
            "The bars need their full anchorage beyond the pile centres (C-1412).",
            "A moment in the column only enters through the different pile loads.",
        ),
        sources=(
            aci318("15.2.3, 15.4, 15.5.1 to 15.5.3, 15.7", "Pile loads at their centres, shear, and least depth."),
            aci318("9.3.2, 11.3.1.1, 11.12.1, 11.12.2.1, 10.5.4", "Strength in shear and punching, and least steel."),
        ),
        related=(
            "mechanical/C-7105",
            "mechanical/C-7102",
            "mechanical/C-4202",
            "mechanical/C-6001",
        ),
        formula=_formula,
    )
)
