"""mechanical/C-8706 — Post-installed reinforcing bars: anchorage depth (JGJ 145)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._concrete import CONCRETE, STEEL, cube
from ._gb import jgj145, positive

CALC_ID = "mechanical/C-8706"
SCOPE = "Follows JGJ 145-2013. The adhesive must be of the grade that is chosen, and tests on site decide."
_GRADES = (20.0, 25.0, 30.0, 40.0, 60.0)
# design bond strength for s >= 5d, 6d, 7d and c >= 2.5d, 3d, 3.5d (Table 6.3.3)
_BOND = {5.0: (2.3, 2.7, 3.7, 4.0, 4.5), 6.0: (2.3, 2.7, 4.0, 4.5, 5.0), 7.0: (2.3, 2.7, 4.5, 5.0, 5.5)}
# factor against splitting for bars above 20 mm by cover and stirrup (Table 6.3.2)
_SPLIT = {
    25.0: {25.0: (1.10, 1.05), 30.0: (1.05, 1.00), 35.0: (1.00, 1.00)},
    32.0: {25.0: (1.25, 1.15), 30.0: (1.15, 1.10), 35.0: (1.10, 1.10), 40.0: (1.05, 1.05)},
}
# hole for organic and for inorganic adhesive (Table 7.2.2)
_HOLES = {
    8: (12, 12),
    10: (14, 14),
    12: (16, 16),
    14: (18, 18),
    16: (20, 20),
    18: (22, 24),
    20: (25, 26),
    22: (28, 28),
    25: (32, 32),
    28: (35, 36),
    32: (40, 40),
}
_MEMBER = {"cantilever": 1.5, "splice": 1.15, "other": 1.0}
_QUAKE = {"none": 1.0, "6_or_7_firm": 1.1, "7_soft_or_8": 1.25}


def _formula(v, ctx):
    d, edge, gap = v["bar_diameter"], v["edge_distance"], v["spacing"]
    size = round(d)
    if size not in _HOLES or abs(d - size) > 1e-6:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the standard lists bars of 8 to 32 mm.",
            hint="Use one of " + ", ".join(map(str, _HOLES)) + " mm.",
        )
    if gap < 5.0 * d * (1.0 - 1e-9) or edge < 5.0 * d * (1.0 - 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: bars closer than 5 diameters to each other or to the edge are not covered.",
            hint=f"Keep at least {5.0 * d:g} mm.",
        )
    grade = v["concrete"]
    column = max(i for i, g in enumerate(_GRADES) if g <= cube(grade))
    rank = 5.0
    if v["adhesive"] == "grade_a":
        rank = max(r for r in _BOND if r == 5.0 or (gap >= r * d * (1.0 - 1e-9) and edge >= r / 2.0 * d * (1.0 - 1e-9)))
    bond = _BOND[rank][column]
    if v["fast_curing"] == "yes" and cube(grade) > 30.0:
        bond *= 0.8
    cover = edge - d / 2.0
    split = 1.0
    if d > 20.0 and cover <= 5.0 * d:
        if cover < 25.0:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: the cover is below 25 mm.", hint="Keep the bar further from the edge."
            )
        table = _SPLIT[25.0 if d <= 25.0 else 32.0]
        split = table[max(c for c in table if c <= cover)][0 if v["stirrup_diameter"] < 8.0 else 1]
    basic = 0.2 * split * d * STEEL[v["steel"]][1] / bond
    place = _MEMBER[v["use"]] * v["damp_factor"]
    quake = _QUAKE[v["earthquake"]] if cube(grade) <= 30.0 else 1.0
    design = place * quake * basic
    least = max((0.6 if v["bar_force"] == "compression" else 0.3) * basic, 10.0 * d, 100.0)
    if v["use"] == "cantilever":
        least *= 1.5
    depth = max(design, least)
    hole = _HOLES[size][1 if v["adhesive"] == "inorganic" else 0]
    if edge < 100.0 * (1.0 - 1e-9):
        ctx.warn(
            "small_edge_distance", "Below 100 mm from the edge the standard asks for cross bars around the glued bar."
        )
    if v["embedment"] is not None and v["embedment"] < depth * (1.0 - 1e-9):
        ctx.warn("too_short", f"The bar goes {v['embedment']:g} mm deep and needs {depth:.4g} mm.")
    return {
        "needed_depth": depth,
        "design_depth": design,
        "basic_depth": basic,
        "least_depth": least,
        "bond_strength": bond,
        "splitting_factor": split,
        "bar_capacity": STEEL[v["steel"]][1] * math.pi * d**2 / 4.0 / 1000.0,
        "hole_diameter": float(hole),
        "least_thickness": max(depth, v["embedment"] or 0.0) + 2.0 * hole,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Post-installed reinforcing bars: anchorage depth (JGJ 145)",
        version="1.0.0",
        summary="Depth of a reinforcing bar glued into existing concrete, with the diameter of the hole and the least thickness of the member, to JGJ 145-2013, 6.3 and 7.2.",
        keywords=(
            "post-installed rebar",
            "rebar dowel",
            "adhesive anchorage",
            "anchorage depth",
            "drill hole",
            "chemical rebar",
            "bond strength",
            "植筋",
            "植筋深度",
            "锚固深度",
            "结构胶",
            "钻孔直径",
            "化学植筋",
            "后锚固",
            "JGJ 145",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            Param(
                "steel",
                "Steel grade of the bar.",
                kind="choice",
                choices=("HRB400", "HRB500"),
                symbol="s_y",
                default="HRB400",
                default_reason="usual grade",
            ),
            Param("concrete", "Grade of the existing concrete.", kind="choice", choices=tuple(CONCRETE), symbol="C"),
            Param(
                "adhesive",
                "Adhesive: organic of grade A or B, or inorganic.",
                kind="choice",
                choices=("grade_a", "grade_b", "inorganic"),
            ),
            Param(
                "fast_curing",
                "Fast curing adhesive.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="an adhesive with normal curing",
            ),
            positive("edge_distance", "Distance from the axis of the bar to the nearest edge.", "mm", "c"),
            positive("spacing", "Distance between the axes of the bars.", "mm", "s"),
            Param(
                "stirrup_diameter",
                "Diameter of the stirrups around the bars, at most 100 mm apart. Matters above 20 mm.",
                unit="mm",
                symbol="d_v",
                default=6.0,
                default_reason="the smallest stirrup of the table",
                hard_min=6.0,
                hard_max=20.0,
            ),
            Param(
                "use",
                "Where the bar is used: a cantilever, an important splice, or another member.",
                kind="choice",
                choices=("cantilever", "splice", "other"),
            ),
            Param(
                "bar_force",
                "Force in the bar.",
                kind="choice",
                choices=("tension", "compression"),
                default="tension",
                default_reason="for tension; compression needs a larger least depth",
            ),
            Param(
                "damp_factor",
                "Factor for a damp hole with an adhesive that allows it, at least 1.1, from the maker.",
                unit="1",
                symbol="ψ_w",
                default=1.0,
                default_reason="a dry hole",
                hard_min=1.0,
                hard_max=3.0,
            ),
            Param(
                "earthquake",
                "Seismic intensity and site: 6_or_7_firm for 6, and 7 on sites of class I or II; 7_soft_or_8 for 7 on class III or IV, and 8.",
                kind="choice",
                choices=("none", "6_or_7_firm", "7_soft_or_8"),
                default="7_soft_or_8",
                default_reason="the largest factor",
            ),
            positive("embedment", "Depth that is planned, to check it.", "mm", "l", False),
        ),
        outputs=(
            Output("needed_depth", "Depth of the bar in the concrete.", "mm", "l_req"),
            Output("design_depth", "Depth from the strength of the bar.", "mm", "l_d"),
            Output("basic_depth", "Basic depth.", "mm", "l_s"),
            Output("least_depth", "Least depth from the detailing rules.", "mm", "l_min"),
            Output("bond_strength", "Design bond strength.", "MPa", "f_bd"),
            Output("splitting_factor", "Factor against splitting.", "1", "α_spt"),
            Output("bar_capacity", "Design tension of the bar at its yield strength.", "kN", "N_Rd"),
            Output("hole_diameter", "Diameter of the hole.", "mm", "D"),
            Output("least_thickness", "Least thickness of the concrete.", "mm", "h_min"),
        ),
        formulas=(
            "l_s = 0.2·α_spt·d·f_y/f_bd",
            "l_d = ψ_br·ψ_w·ψ_ae·l_s, ψ_br = 1.5 cantilever, 1.15 splice, 1.0 other",
            "l_min = max(0.3·l_s, 10·d, 100 mm), 0.6·l_s in compression, times 1.5 for a cantilever",
            "l_req = max(l_d, l_min), h_min = l_req + 2·D",
            "N_Rd = f_y·π·d²/4",
        ),
        assumptions=(
            "The bar is anchored for its full design strength.",
            "Between two columns of the tables for concrete, cover and bar diameter the unfavourable one is used.",
            "ψ_ae for earthquake is 1.1 or 1.25 up to C30 and 1.0 above.",
            "The adhesive stays at 50 °C or less, so the factor for temperature is 1.",
        ),
        limitations=(
            SCOPE,
            "The standard covers reinforced concrete of C20 to C60 and design lives as in its Table 4.2.1. It has no rules for masonry or light concrete.",
            "The seismic factor covers intensity 6 to 8. For 9 the standard gives none here.",
            "Fire weakens the adhesive and needs its own check.",
            "For less than the needed depth the standard treats the bar as a bonded anchor (C-8704).",
            "Stirrups or cross bars around the glued length must be at most 100 mm apart, otherwise the member needs strengthening first.",
            "Clause 4.3.15 of the standard was replaced by GB 55021-2021 in 2022 and is not used here.",
        ),
        sources=(
            jgj145("6.3.1 to 6.3.6, 7.2", "Depth of glued bars, bond strengths, holes, distances and thickness."),
        ),
        related=(
            "mechanical/C-1406",
            "mechanical/C-8704",
            "mechanical/C-1401",
        ),
        formula=_formula,
    )
)
