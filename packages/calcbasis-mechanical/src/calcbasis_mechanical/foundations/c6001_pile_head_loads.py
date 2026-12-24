"""mechanical/C-6001 — Load on each pile below a rigid cap (JGJ 94, GB 50007)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj94, jgj406, zero
from ._piles import SCOPE

CALC_ID = "mechanical/C-6001"


def _formula(v, ctx):
    rows = v["piles"]
    count = len(rows)
    cx, cy = sum(r["x"] for r in rows) / count, sum(r["y"] for r in rows) / count
    load, cap = v["load"], v["cap_weight"]
    total = load + cap
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the loads pull the whole group up.",
            hint="Use this calculation for groups that are pressed down as a whole.",
        )
    ex = v["load_x"] - cx if v.get("load_x") is not None else 0.0
    ey = v["load_y"] - cy if v.get("load_y") is not None else 0.0
    turn_x = v["moment_x"] + load * ex + v["shear_x"] * v["shear_height"]
    turn_y = v["moment_y"] + load * ey + v["shear_y"] * v["shear_height"]
    places = [(r["x"] - cx, r["y"] - cy) for r in rows]
    sxx, syy = sum(x * x for x, _ in places), sum(y * y for _, y in places)
    sxy = sum(x * y for x, y in places)
    spread = sxx + syy
    det = sxx * syy - sxy**2
    if det > 1e-9 * spread**2:
        a = (turn_x * syy - turn_y * sxy) / det
        b = (turn_y * sxx - turn_x * sxy) / det
    elif spread > 0.0:  # one straight row
        a, b = ((turn_x * sxx + turn_y * sxy) / spread**2, (turn_x * sxy + turn_y * syy) / spread**2)
        lost = math.hypot(turn_x - a * sxx - b * sxy, turn_y - a * sxy - b * syy)
        if lost > 1e-6 * math.hypot(turn_x, turn_y):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a single row of piles cannot carry a moment across the row by axial loads.",
                hint="Add a second row, or let tie beams or the bending of the piles take this moment.",
            )
    elif math.hypot(turn_x, turn_y) > 1e-9 * total:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a single pile cannot carry a moment by axial loads.",
            hint="Add piles, or check the bending of the pile.",
        )
    else:
        a = b = 0.0
    mean = total / count
    loads = [mean + a * x + b * y for x, y in places]
    top, low = max(loads), min(loads)
    slack = 1e-9 * (abs(top) + abs(low))
    first = next(i for i, n in enumerate(loads) if n >= top - slack)
    last = next(i for i, n in enumerate(loads) if n <= low + slack)
    if low < -1e-9 * mean:
        ctx.warn(
            "pile_in_tension",
            f"Pile {last + 1} is pulled with {-low:.4g} kN. Check its uplift capacity and its bars into the cap.",
        )
    return {
        "max_load": top,
        "min_load": low,
        "mean_load": mean,
        "max_pile": float(first + 1),
        "min_pile": float(last + 1),
        "horizontal_load": math.hypot(v["shear_x"], v["shear_y"]) / count,
        "pile_count": float(count),
        "centroid_x": cx,
        "centroid_y": cy,
        "group_moment_x": turn_x,
        "group_moment_y": turn_y,
        "sum_xx": sxx,
        "sum_yy": syy,
        "sum_xy": sxy,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load on each pile below a rigid cap (JGJ 94, GB 50007)",
        version="1.0.0",
        summary="Largest and smallest load on the piles of a group below a rigid pile cap from a vertical load, moments in two directions and a horizontal load, for any layout of equal piles.",
        keywords=(
            "pile group",
            "pile cap",
            "load on piles",
            "pile head load",
            "rigid cap",
            "eccentric load",
            "biaxial moment",
            "群桩",
            "桩顶作用效应",
            "桩顶竖向力",
            "承台",
            "基桩",
            "偏心竖向力",
            "JGJ 94",
            "GB 50007",
        ),
        inputs=(
            Param(
                "piles",
                "Centres of the piles, from any fixed point. All piles are equal.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("x", "Place of the pile along x.", unit="m", symbol="x_i"),
                    Param("y", "Place of the pile along y.", unit="m", symbol="y_i"),
                ),
            ),
            Param("load", "Vertical load on top of the cap.", unit="kN", symbol="F_k"),
            zero(
                "cap_weight",
                "Weight of the cap and of the soil on it, less the uplift of ground water. It acts at the centre of the piles.",
                "kN",
                "G_k",
                "the weight of the cap is part of the load",
            ),
            Param(
                "moment_x",
                "Moment at the underside of the cap that presses the piles at large x down.",
                unit="kN*m",
                symbol="M_x",
                default=0.0,
                default_reason="no moment along x",
            ),
            Param(
                "moment_y",
                "Moment at the underside of the cap that presses the piles at large y down.",
                unit="kN*m",
                symbol="M_y",
                default=0.0,
                default_reason="no moment along y",
            ),
            Param(
                "shear_x",
                "Horizontal load along x.",
                unit="kN",
                symbol="H_x",
                default=0.0,
                default_reason="no horizontal load along x",
            ),
            Param(
                "shear_y",
                "Horizontal load along y.",
                unit="kN",
                symbol="H_y",
                default=0.0,
                default_reason="no horizontal load along y",
            ),
            zero(
                "shear_height",
                "Height of the horizontal load above the underside of the cap. It adds H·h to the moments.",
                "m",
                "h",
                "the moments are given for the underside of the cap",
            ),
            Param("load_x", "Place of the load along x.", unit="m", symbol="x_F", required=False),
            Param(
                "load_y",
                "Place of the load along y. Without load_x and load_y the load acts at the centre of the piles.",
                unit="m",
                symbol="y_F",
                required=False,
            ),
        ),
        outputs=(
            Output("max_load", "Largest load on a pile.", "kN", "N_kmax"),
            Output("min_load", "Smallest load on a pile. Negative when the pile is pulled.", "kN", "N_kmin"),
            Output("mean_load", "Mean load on a pile.", "kN", "N_k"),
            Output("max_pile", "Row of the pile with the largest load in the table.", "1", "i_max"),
            Output("min_pile", "Row of the pile with the smallest load.", "1", "i_min"),
            Output("horizontal_load", "Horizontal load on each pile.", "kN", "H_ik"),
            Output("pile_count", "Number of piles.", "1", "n"),
            Output("centroid_x", "Centre of the piles along x.", "m", "x_c"),
            Output("centroid_y", "Centre of the piles along y.", "m", "y_c"),
            Output("group_moment_x", "Whole moment along x about the centre of the piles.", "kN*m", "M_xg"),
            Output("group_moment_y", "Whole moment along y about the centre of the piles.", "kN*m", "M_yg"),
            Output("sum_xx", "Sum of the squares of the distances along x.", "m**2", "S_xx", True),
            Output("sum_yy", "Sum of the squares of the distances along y.", "m**2", "S_yy", True),
            Output("sum_xy", "Sum of the products of the distances.", "m**2", "S_xy", True),
        ),
        formulas=(
            "N_k = (F_k + G_k)/n",
            "N_ik = N_k + a·(x_i − x_c) + b·(y_i − y_c)",
            "a = (M_xg·S_yy − M_yg·S_xy)/(S_xx·S_yy − S_xy²)",
            "b = (M_yg·S_xx − M_xg·S_xy)/(S_xx·S_yy − S_xy²)",
            "M_xg = M_x + F_k·(x_F − x_c) + H_x·h, M_yg = M_y + F_k·(y_F − y_c) + H_y·h",
            "S_xx = Σ (x_i − x_c)², S_yy = Σ (y_i − y_c)², S_xy = Σ (x_i − x_c)·(y_i − y_c)",
            "H_ik = √(H_x² + H_y²)/n",
        ),
        assumptions=(
            "The cap is rigid, and the piles are equal, upright and hinged to the cap.",
            "With S_xy = 0 the result is the formula of the codes, N_k ± M·y_i/Σy² ± M·x_i/Σx².",
        ),
        limitations=(
            SCOPE,
            "The cap does not rest on the soil here, so the piles carry everything.",
            "Large horizontal loads bend the piles and change their axial loads. JGJ 94-2008, 5.1.3, then asks for the method of its Appendix C.",
            "The moments follow the direction in which they press piles down, not the axis about which they turn.",
        ),
        sources=(
            jgj94("5.1.1", "Loads on the heads of the piles below a rigid cap."),
            gb50007("8.5.4", "The same formulas."),
            jgj406("5.2.1 with commentary", "General formula for axes that are not the main axes of the group."),
        ),
        related=(
            "mechanical/C-6002",
            "mechanical/C-6007",
            "mechanical/C-5101",
            "mechanical/C-1002",
        ),
        formula=_formula,
    )
)
