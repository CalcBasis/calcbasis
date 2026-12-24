"""mechanical/C-9010 — Tower crane on piles: loads on the piles and bending of the cap (JGJ 196)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, jgj196_piles, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-9010"
SCOPE = (
    "Follows JGJ 196-2010 and JGJ 94-2008. The loads come from the manual of the crane, in service and out of service."
)


def _formula(v, ctx):
    rows = v["piles"]
    count = len(rows)
    cx, cy = sum(r["x"] for r in rows) / count, sum(r["y"] for r in rows) / count
    places = [(r["x"] - cx, r["y"] - cy) for r in rows]
    sxx, syy = sum(x * x for x, _ in places), sum(y * y for _, y in places)
    sxy = sum(x * y for x, y in places)
    det = sxx * syy - sxy**2
    if det <= 1e-9 * (sxx + syy) ** 2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the piles stand in one line or at one place.",
            hint="A tower crane turns, so the piles must spread in two directions.",
        )
    load, weight = v["load"], v["cap_weight"]
    mean = (load + weight) / count
    turn = v["moment"] + v["horizontal_load"] * v["cap_height"]
    # load of a pile per unit of moment along x and along y
    units = [((syy * x - sxy * y) / det, (sxx * y - sxy * x) / det) for x, y in places]
    shift = (-load * cx, -load * cy)  # the crane stands at x = y = 0
    still = [mean + shift[0] * a + shift[1] * b for a, b in units]
    swing = [turn * math.hypot(a, b) for a, b in units]
    tops = [s + w for s, w in zip(still, swing, strict=True)]
    lows = [s - w for s, w in zip(still, swing, strict=True)]
    top, low = max(tops), min(lows)
    result = {
        "max_load": top,
        "min_load": low,
        "mean_load": mean,
        "max_pile": float(next(i for i, t in enumerate(tops) if t >= top - 1e-9 * abs(top)) + 1),
        "group_moment": turn,
        "horizontal_per_pile": v["horizontal_load"] / count,
    }
    if v["pile_capacity"] is not None:
        use = 100.0 * max(mean, top / 1.2) / v["pile_capacity"]
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The piles are used to {use:.4g} %.")
    if low < -1e-9 * abs(mean):
        pull = -low
        if v["uplift_capacity"] is None:
            ctx.warn(
                "pile_in_tension",
                f"A pile is pulled with {pull:.4g} kN. Check its uplift capacity, its bars into the cap and the top steel of the cap.",
            )
        else:
            result["uplift_utilization"] = 100.0 * pull / v["uplift_capacity"]
            if result["uplift_utilization"] > 100.0 * (1.0 + 1e-9):
                ctx.warn("uplift", f"The pull of {pull:.4g} kN is more than the uplift capacity.")
    if v["mast_width"] is not None:
        half, best = v["mast_width"] / 2.0, 0.0
        net = [s - weight / count for s in still]
        for pick in (0, 1):
            for sign in (1.0, -1.0):
                arms = [max(sign * (r["x"], r["y"])[pick] - half, 0.0) for r in rows]
                steady = sum(a * n for a, n in zip(arms, net, strict=True))
                parts = [turn * sum(a * u[k] for a, u in zip(arms, units, strict=True)) for k in (0, 1)]
                best = max(best, steady + math.hypot(*parts))
        if best <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: no pile lies outside the mast.",
                hint="Measure x and y from the middle of the mast.",
            )
        result["section_moment"] = v["load_factor"] * best
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane on piles: loads on the piles and bending of the cap (JGJ 196)",
        version="1.0.0",
        summary="Largest and smallest load on the piles below a tower crane for the worst direction of the jib, the check to JGJ 196-2010, 3.2.4, and the design moment of the cap at the faces of the mast.",
        keywords=(
            "塔吊下面的桩",
            "四根桩",
            "piles below a tower crane",
            "tower crane",
            "crane foundation",
            "pile foundation",
            "pile cap",
            "load on piles",
            "uplift of piles",
            "塔式起重机",
            "塔吊基础",
            "塔吊桩基础",
            "桩基承台",
            "桩顶反力",
            "抗拔桩",
            "四桩承台",
            "JGJ 196",
        ),
        inputs=(
            Param(
                "piles",
                "Centres of the piles, from the middle of the mast. All piles are equal.",
                kind="table",
                min_rows=3,
                max_rows=60,
                fields=(
                    Param("x", "Place of the pile along x.", unit="m", symbol="x_i"),
                    Param("y", "Place of the pile along y.", unit="m", symbol="y_i"),
                ),
            ),
            positive("load", "Characteristic vertical load of the crane at the top of the cap.", "kN", "F_k"),
            not_negative("moment", "Characteristic moment of the crane at the top of the cap.", "kN*m", "M_k"),
            zero(
                "horizontal_load",
                "Characteristic horizontal load at the top of the cap, in the direction of the moment.",
                "kN",
                "F_vk",
                "no horizontal load; enter the value of the manual when it gives one",
            ),
            positive("cap_height", "Height of the cap.", "m", "h"),
            not_negative("cap_weight", "Characteristic weight of the cap and of the soil on it.", "kN", "G_k"),
            positive("pile_capacity", "Characteristic capacity of one pile in compression.", "kN", "R_a", False),
            positive(
                "uplift_capacity",
                "Characteristic capacity of one pile against uplift, with its weight.",
                "kN",
                "T_a",
                False,
            ),
            positive("mast_width", "Width of the mast, for the moment of the cap at its faces.", "m", "b_m", False),
            positive(
                "load_factor",
                "Partial factor for the moment of the cap.",
                "1",
                "γ_F",
                default=1.35,
                default_reason="the factor of GB 50007, 3.0.6",
            ),
        ),
        outputs=(
            Output("utilization", "Larger of mean load over R_a and largest load over 1.2·R_a.", "percent", "η"),
            Output("max_load", "Largest load on a pile for any direction of the jib.", "kN", "N_kmax"),
            Output("min_load", "Smallest load on a pile, negative when pulled.", "kN", "N_kmin"),
            Output("mean_load", "Mean load on a pile.", "kN", "N_k"),
            Output("max_pile", "Row of the pile with the largest load.", "1", "i_max"),
            Output("uplift_utilization", "Pull over the uplift capacity.", "percent", "η_t"),
            Output("group_moment", "Moment at the underside of the cap.", "kN*m", "M_g"),
            Output(
                "section_moment", "Design moment of the whole cap in the section at a face of the mast.", "kN*m", "M_d"
            ),
            Output("horizontal_per_pile", "Horizontal load on each pile.", "kN", "H_ik"),
        ),
        formulas=(
            "N_k = (F_k + G_k)/n, M_g = M_k + F_vk·h",
            "N_i = N_k + a_i·M_gx + b_i·M_gy, a_i = (S_yy·x_i − S_xy·y_i)/D, b_i = (S_xx·y_i − S_xy·x_i)/D, D = S_xx·S_yy − S_xy²",
            "N_kmax, N_kmin = N_k ± M_g·√(a_i² + b_i²), the worst direction for each pile",
            "Square of 4 piles with side s: N_kmax = N_k + M_g/(√2·s)",
            "η = max(N_k/R_a, N_kmax/(1.2·R_a))",
            "M_d = γ_F·Σ (N_i − G_k/n)·(x_i − b_m/2), piles beyond the face, worst direction",
        ),
        assumptions=(
            "The cap is stiff, the piles are equal, upright and hinged to it. x_i and y_i in the formulas count from the centre of the piles.",
            "The jib can point in any direction, so the moment turns over the full circle.",
            "The load of the crane acts at the middle of the mast; an eccentric group adds its own moment.",
        ),
        limitations=(
            SCOPE,
            "Check the crane in service and out of service. The larger moment can come with either.",
            "Shear and punching of the cap need their own check (C-7003 to C-7005), as do the bending of the piles from the horizontal load (C-6601) and cracks in pulled piles.",
            "The rule of JGJ 196 does not cover steel columns between piles and crane.",
            "Settlement and tilt of the crane need their own check against the manual.",
        ),
        sources=(
            jgj196_piles,
            jgj94("5.1.1", "Loads on the piles below a stiff cap."),
            statics,
        ),
        related=(
            "mechanical/C-9009",
            "mechanical/C-6001",
            "mechanical/C-7001",
            "mechanical/C-6601",
        ),
        formula=_formula,
    )
)
