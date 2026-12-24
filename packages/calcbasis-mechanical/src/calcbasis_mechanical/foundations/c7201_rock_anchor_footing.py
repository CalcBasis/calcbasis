"""mechanical/C-7201 — Rock anchors below a footing (GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, positive, zero

CALC_ID = "mechanical/C-7201"


def _formula(v, ctx):
    rows = v["anchors"]
    count = len(rows)
    cx, cy = sum(r["x"] for r in rows) / count, sum(r["y"] for r in rows) / count
    places = [(r["x"] - cx, r["y"] - cy) for r in rows]
    sxx, syy = sum(x * x for x, _ in places), sum(y * y for _, y in places)
    sxy = sum(x * y for x, y in places)
    if abs(sxy) > 1e-6 * (sxx + syy):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the anchors are not symmetrical about x or y.",
            hint="The formula of the code needs a layout with an axis of symmetry along x or y. C-6001 takes any layout.",
        )
    turns = v["moment_x"], v["moment_y"]
    if (turns[0] and sxx < 1e-12) or (turns[1] and syy < 1e-12):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: one row of anchors cannot carry a moment across the row.",
            hint="Add a second row of anchors.",
        )
    slopes = [turn / total if total > 1e-12 else 0.0 for turn, total in zip(turns, (sxx, syy), strict=True)]
    loads = [(v["load"] + v["footing_weight"]) / count + slopes[0] * x + slopes[1] * y for x, y in places]
    pulls = [max(-n, 0.0) for n in loads]
    largest = max(pulls)
    if largest <= 0.0:
        ctx.warn("no_pull", "No anchor is pulled.")
    hole, length = v["hole_diameter"], v["bond_length"]
    capacity = 0.8 * math.pi * hole * length * v["bond_strength"]  # mm * m * MPa = kN
    use = 100.0 * largest / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The largest pull is {use:.4g} % of what an anchor can hold.")
    if length * 1000.0 > 13.0 * hole * (1.0 + 1e-9):
        ctx.warn(
            "long_anchor",
            "The anchor is longer than 13 times the hole. For slopes the code does not count more than that (6.8.6), since the deep part hardly works.",
        )
    if v["bar_diameter"] is not None:
        bar = v["bar_diameter"]
        if hole < max(bar + 50.0, 2.0 * bar) * (1.0 - 1e-9):
            ctx.warn(
                "narrow_hole",
                "The hole must be at least 50 mm wider than the bar, and better three times as wide (8.6.1).",
            )
        if length * 1000.0 <= 40.0 * bar:
            ctx.warn("short_anchor", "Figure 8.6.1 asks for more than 40 bar diameters in the rock.")
    close = min((math.dist(a, b) for i, a in enumerate(places) for b in places[:i]), default=math.inf)
    if close * 1000.0 < 6.0 * hole * (1.0 - 1e-9):
        ctx.warn("anchors_too_close", "The anchors must stand at least six hole diameters apart (Figure 8.6.1).")
    first = next(i for i, p in enumerate(pulls) if p >= largest * (1.0 - 1e-9))
    return {
        "utilization": use,
        "largest_pull": largest,
        "capacity": capacity,
        "length_needed": largest / (0.8 * math.pi * hole * v["bond_strength"]),
        "governing_anchor": float(first + 1),
        "smallest_pull": min(pulls),
        "total_pull": sum(pulls),
        "anchor_count": float(count),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Rock anchors below a footing (GB 50007)",
        version="1.0.0",
        summary="Pull in each anchor of a footing that is tied to rock, and the strength of one anchor from its bond to the rock, to GB 50007-2011, 8.6.",
        keywords=(
            "rock anchor",
            "anchored footing",
            "anchor pull",
            "bond strength",
            "uplift",
            "footing on rock",
            "岩石锚杆",
            "岩石锚杆基础",
            "锚杆拔力",
            "锚杆抗拔承载力",
            "锚固长度",
            "粘结强度",
            "抗拔基础",
            "GB 50007",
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
                "load", "Characteristic load of the column, down positive, uplift negative.", unit="kN", symbol="F_k"
            ),
            zero(
                "footing_weight",
                "Weight of the footing and of the soil on it, less the uplift of ground water.",
                "kN",
                "G_k",
                "left out, on the safe side for the pull",
            ),
            Param(
                "moment_x",
                "Moment at the underside that presses the side at large x down.",
                unit="kN*m",
                symbol="M_x",
                default=0.0,
                default_reason="no moment along x",
            ),
            Param(
                "moment_y",
                "Moment at the underside that presses the side at large y down.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="no moment along y",
            ),
            positive("hole_diameter", "Diameter of the hole in the rock.", "mm", "d_1"),
            positive("bond_length", "Length of the anchor in the rock.", "m", "l"),
            positive(
                "bond_strength",
                "Characteristic bond between grout and rock. The code gives below 0.2 MPa for soft, 0.2 to 0.4 for fairly soft and 0.4 to 0.6 for hard rock.",
                "MPa",
                "f",
            ),
            positive("bar_diameter", "Diameter of the bar, for the rules on the hole.", "mm", "d_b", False),
        ),
        outputs=(
            Output("utilization", "Largest pull over the strength.", "percent", "η"),
            Output("largest_pull", "Largest pull in one anchor.", "kN", "N_t"),
            Output("capacity", "Characteristic strength of one anchor.", "kN", "R_t"),
            Output("length_needed", "Length in the rock that the largest pull needs.", "m", "l_min"),
            Output("governing_anchor", "Number of the anchor with the largest pull.", "1", "i_max"),
            Output("smallest_pull", "Smallest pull.", "kN", "N_t0"),
            Output("total_pull", "Sum of all pulls.", "kN", "T"),
            Output("anchor_count", "Number of anchors.", "1", "n"),
        ),
        formulas=(
            "N_i = (F_k + G_k)/n + M_x·x_i/Σx_i² + M_y·y_i/Σy_i²",
            "N_t = −min(N_i), at least 0, x_i and y_i from the centre of the anchors",
            "R_t = 0.8·π·d_1·l·f",
            "l_min = N_t/(0.8·π·d_1·f)",
            "η = N_t/R_t",
        ),
        assumptions=(
            "Here a load that presses down is positive, so an anchor is pulled when N_i is negative. The code writes the same formula for the pull.",
            "The footing is stiff, and the rock below it carries no part of the moment.",
        ),
        limitations=(
            SCOPE,
            "For buildings of design grade A the strength must come from tests on site (8.6.3).",
            "The bar itself needs its own check, with design loads (C-1403 lists the steel strengths).",
            "When the footing also presses on the rock, the anchors on one side pull more than this formula says. Check that case with contact pressure (C-2001).",
            "The bar needs its full anchorage in the footing (C-1411).",
        ),
        sources=(
            gb50007("8.6.1 to 8.6.3, Figure 8.6.1", "Layout, pull and strength of anchors in rock."),
            gb50007("6.8.6, Table 6.8.6", "Bond strength, and the length that counts for slopes."),
        ),
        related=(
            "mechanical/C-7204",
            "mechanical/C-7205",
            "mechanical/C-6001",
            "mechanical/C-1411",
        ),
        formula=_formula,
    )
)
