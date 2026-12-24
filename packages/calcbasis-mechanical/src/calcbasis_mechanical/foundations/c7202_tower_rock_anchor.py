"""mechanical/C-7202 — Rock anchors below the foundation of a tower (GB 50135)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50135, not_negative, positive, zero

CALC_ID = "mechanical/C-7202"
SCOPE = "Follows GB 50135-2019. The loads come from the analysis of the tower."
BOND = {"soft": 100.0, "fairly_soft": 200.0, "hard": 400.0}  # kPa, lower ends of Table 7.3.17


def _formula(v, ctx):
    rows = v["anchors"]
    count = len(rows)
    cx, cy = sum(r["x"] for r in rows) / count, sum(r["y"] for r in rows) / count
    places = [(r["x"] - cx, r["y"] - cy) for r in rows]
    sxx, syy = sum(x * x for x, _ in places), sum(y * y for _, y in places)
    if abs(sum(x * y for x, y in places)) > 1e-6 * (sxx + syy):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the anchors are not symmetrical about x or y.",
            hint="The formula of the standard needs an axis of symmetry along x or y. C-6001 takes any layout.",
        )
    if (v["moment_x"] and sxx < 1e-12) or (v["moment_y"] and syy < 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: one row of anchors cannot carry a moment across the row.",
            hint="Add a second row of anchors.",
        )
    a = v["moment_x"] / sxx if sxx > 1e-12 else 0.0
    b = v["moment_y"] / syy if syy > 1e-12 else 0.0
    pulls = [max(-(v["load"] + v["foundation_weight"]) / count - a * x - b * y, 0.0) for x, y in places]
    largest = max(pulls)
    if largest <= 0.0:
        ctx.warn("no_pull", "No anchor is pulled.")
    hole, length, bar = v["hole_diameter"], v["bond_length"], v["bar_diameter"]
    if v["bond_strength"] is not None:
        bond = v["bond_strength"]
    elif v["rock"] is not None:
        bond = BOND[v["rock"]]
    else:
        raise CalcError(
            "missing_input", f"{CALC_ID}: give rock or bond_strength.", hint="rock takes the lower end of Table 7.3.17."
        )
    counted = min(length, 13.0 * hole / 1000.0)
    capacity = 0.8 * math.pi * hole / 1000.0 * counted * bond
    use = 100.0 * largest / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The largest pull is {use:.4g} % of the strength of an anchor.")
    if counted < length * (1.0 - 1e-9):
        ctx.warn("length_not_counted", f"Only 13 hole diameters, {counted:.4g} m, count for the strength.")
    if hole < max(3.0 * bar, bar + 50.0) * (1.0 - 1e-9) or hole > max(4.0 * bar, bar + 50.0) * (1.0 + 1e-9):
        ctx.warn(
            "hole_size", "The hole must be 3 to 4 bar diameters wide and at least 50 mm wider than the bar (7.3.15)."
        )
    if length * 1000.0 <= 40.0 * bar:
        ctx.warn("short_anchor", "The bar must reach more than 40 diameters into the rock (7.3.15).")
    close = min((math.dist(p, q) for i, p in enumerate(places) for q in places[:i]), default=math.inf)
    if close * 1000.0 < 6.0 * hole * (1.0 - 1e-9):
        ctx.warn("anchors_too_close", "The anchors must stand at least six hole diameters apart (7.3.15).")
    result = {
        "utilization": use,
        "largest_pull": largest,
        "capacity": capacity,
        "counted_length": counted,
        "governing_anchor": float(next(i for i, p in enumerate(pulls) if p >= largest * (1.0 - 1e-9)) + 1),
        "total_pull": sum(pulls),
    }
    if (v["design_pull"] is None) != (v["steel_strength"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the steel check needs design_pull and steel_strength.",
            hint="Largest pull from the design loads and the design strength of the bar.",
        )
    if v["design_pull"] is not None:
        area = 1000.0 * v["design_pull"] / v["steel_strength"]
        result["steel_needed"] = area
        result["steel_utilization"] = 100.0 * area / (math.pi / 4.0 * bar**2)
        if result["steel_utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("bar_too_thin", f"The bar is used to {result['steel_utilization']:.4g} %.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rock anchors below the foundation of a tower (GB 50135)",
        version="1.0.0",
        summary="Pull in the grouted rock anchors below the foundation of a tall structure, the strength of an anchor from its bond, the steel area and the rules for the hole, to GB 50135-2019, 7.3.15 to 7.3.17.",
        keywords=(
            "铁塔锚杆",
            "mast on rock",
            "rock anchor",
            "tower foundation",
            "anchored footing",
            "uplift",
            "bond strength",
            "grouted bar",
            "mast",
            "岩石锚杆",
            "高耸结构",
            "塔基础",
            "锚杆基础",
            "锚杆拔力",
            "粘结强度",
            "抗拔",
            "GB 50135",
        ),
        inputs=(
            Param(
                "anchors",
                "Centres of the anchors, from any fixed point. All anchors are equal.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("x", "Place of the anchor along x.", unit="m", symbol="x_i"),
                    Param("y", "Place of the anchor along y.", unit="m", symbol="y_i"),
                ),
            ),
            Param(
                "load",
                "Characteristic load at the top of the foundation, down positive, uplift negative.",
                unit="kN",
                symbol="F_k",
            ),
            zero(
                "foundation_weight",
                "Characteristic weight of the foundation and of the soil on it, less the uplift of ground water.",
                "kN",
                "G_k",
                "left out, on the safe side for the pull",
            ),
            Param(
                "moment_x",
                "Characteristic moment at the underside that presses the side at large x down.",
                unit="kN*m",
                symbol="M_x",
                default=0.0,
                default_reason="no moment along x",
            ),
            Param(
                "moment_y",
                "Characteristic moment at the underside that presses the side at large y down.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="no moment along y",
            ),
            positive("hole_diameter", "Diameter of the hole in the rock.", "mm", "d_1"),
            positive("bar_diameter", "Diameter of the bar.", "mm", "d"),
            positive("bond_length", "Length of the anchor in the rock.", "m", "l"),
            Param(
                "rock",
                "Hardness of the rock: takes 100, 200 or 400 kPa, the lower ends of Table 7.3.17 for M30 mortar or C30 concrete.",
                kind="choice",
                choices=("soft", "fairly_soft", "hard"),
                required=False,
            ),
            positive(
                "bond_strength",
                "Characteristic bond between grout and rock from tests. Comes before rock.",
                "kPa",
                "f",
                False,
            ),
            not_negative(
                "design_pull", "Largest pull in one anchor from the design loads, for the bar.", "kN", "N_d", False
            ),
            positive("steel_strength", "Design strength of the bar (C-1403).", "MPa", "f_y", False),
        ),
        outputs=(
            Output("utilization", "Largest pull over the strength from bond.", "percent", "η"),
            Output("largest_pull", "Largest characteristic pull in one anchor.", "kN", "N_t"),
            Output("capacity", "Strength of one anchor from its bond.", "kN", "R_t"),
            Output("counted_length", "Length that counts for the strength.", "m", "l_c"),
            Output("governing_anchor", "Number of the anchor with the largest pull.", "1", "i_max"),
            Output("total_pull", "Sum of all pulls.", "kN", "T"),
            Output("steel_needed", "Steel area that the design pull needs.", "mm**2", "A_s"),
            Output("steel_utilization", "Steel needed over the steel of the bar.", "percent", "η_s"),
        ),
        formulas=(
            "N_i = (F_k + G_k)/n + M_x·x_i/Σx_i² + M_y·y_i/Σy_i²",
            "N_t = −min(N_i), at least 0",
            "R_t = 0.8·π·d_1·l_c·f, l_c = min(l, 13·d_1)",
            "η = N_t/R_t",
            "A_s = N_d/f_y, η_s = A_s/(π·d²/4)",
        ),
        assumptions=(
            "A load that presses down is positive. The standard writes the same formula.",
            "The foundation is stiff, and the rock below it carries no part of the moment.",
        ),
        limitations=(
            SCOPE,
            "Structures of safety grade 1 need tests on site in place of this formula (7.3.17).",
            "Loads that change often, as from wind on a turbine, need prestressed anchors (C-7203).",
            "When the foundation also presses on the rock, the anchors on one side pull more than this formula says.",
            "Keep the anchors 150 mm away from the edge of the foundation, and the bar 50 mm above the bottom of the hole.",
            "The bar needs its full anchorage in the foundation (C-1411).",
        ),
        sources=(gb50135("7.3.15 to 7.3.17", "Layout, pull and strength of ordinary rock anchors."),),
        related=(
            "mechanical/C-7201",
            "mechanical/C-7203",
            "mechanical/C-1411",
            "mechanical/C-1403",
        ),
        formula=_formula,
    )
)
