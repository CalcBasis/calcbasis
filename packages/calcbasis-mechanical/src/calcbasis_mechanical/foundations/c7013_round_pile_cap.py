"""mechanical/C-7013 — Round or ring pile cap of a chimney (GB 50051)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50051, not_negative, positive, statics, zero

CALC_ID = "mechanical/C-7013"
SCOPE = "Follows GB 50051-2013 for the piles. The moments of the cap are our own derivation from statics."


def _formula(v, ctx):
    rows = v["rings"]
    if any(r["count"] < 3 or abs(r["count"] - round(r["count"])) > 1e-9 for r in rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: each circle needs a whole number of piles, at least 3.",
            hint="The formula holds for piles that are spread evenly over a circle.",
        )
    number = sum(r["count"] for r in rows)
    spread = sum(r["count"] * r["radius"] ** 2 for r in rows) / 2.0
    far = max(r["radius"] for r in rows)
    mean = (v["load"] + v["cap_weight"]) / number
    turn = v["moment"] * far / spread
    top, low = mean + turn, mean - turn
    result = {"max_load": top, "min_load": low, "mean_load": mean, "pile_count": number}
    if v["pile_capacity"] is not None:
        use = 100.0 * max(mean / v["pile_capacity"], top / (1.2 * v["pile_capacity"]))
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The piles are used to {use:.4g} %.")
    if low < -1e-9 * abs(mean):
        ctx.warn(
            "pile_in_tension",
            f"The outer piles are pulled with {-low:.4g} kN. Check their uplift capacity and put steel in the top of the cap.",
        )
    outer, inner = v["wall_outer_radius"], v["wall_inner_radius"]
    if inner is not None and (outer is None or inner >= outer):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: wall_inner_radius must be smaller than wall_outer_radius.",
            hint="Give both radii of the wall on the cap.",
        )
    if outer is not None:
        design, bend = v["design_load"], v["design_moment"]
        if design is None or bend is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the moments of the cap need design_load and design_moment.",
                hint="Design loads at the top and at the underside of the cap, without the weight of the cap.",
            )

        def strip(edge, sign):
            shear = moment = 0.0
            for r in rows:
                arm = sign * (r["radius"] - edge)
                if arm > 0.0:
                    share = r["count"] * (design / number + bend * r["radius"] / spread) / (2.0 * math.pi * edge)
                    shear += share
                    moment += share * arm
            return shear, moment

        result["outer_shear"], result["outer_moment"] = strip(outer, 1.0)
        if inner is not None:
            result["inner_shear"], result["inner_moment"] = strip(inner, -1.0)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Round or ring pile cap of a chimney (GB 50051)",
        version="1.0.0",
        summary="Load on the piles of a round or ring cap with piles in circles, the check against the pile capacity, and the radial moment and shear of the cap at the faces of the wall, to GB 50051-2013, 12.6.",
        keywords=(
            "piles in circles below a chimney",
            "piles that stand in circles",
            "烟囱下面的桩",
            "一圈一圈的桩",
            "pile cap",
            "round pile cap",
            "ring pile cap",
            "chimney foundation",
            "tower foundation",
            "piles in a circle",
            "烟囱桩基",
            "圆形承台",
            "环形承台",
            "塔器基础",
            "桩顶竖向力",
            "环形布桩",
            "承台径向弯矩",
            "GB 50051",
        ),
        inputs=(
            Param(
                "rings",
                "Circles of piles around the centre of the cap.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "radius", "Radius of the circle.", unit="m", symbol="r_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                    Param(
                        "count",
                        "Number of piles on the circle, evenly spread.",
                        unit="1",
                        symbol="n_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            not_negative("load", "Characteristic vertical load at the top of the cap.", "kN", "F_k"),
            zero(
                "cap_weight",
                "Characteristic weight of the cap and of the soil on it.",
                "kN",
                "G_k",
                "the weight is part of the load",
            ),
            not_negative("moment", "Characteristic moment at the underside of the cap.", "kN*m", "M_k"),
            positive("pile_capacity", "Characteristic capacity of one pile in compression.", "kN", "R_a", False),
            positive(
                "wall_outer_radius",
                "Outer radius of the wall on the cap. Needed for the moments of the cap.",
                "m",
                "r_o",
                False,
            ),
            positive("wall_inner_radius", "Inner radius of the wall, for piles inside it.", "m", "r_n", False),
            not_negative(
                "design_load",
                "Design vertical load at the top of the cap, without the cap and the soil on it.",
                "kN",
                "F",
                False,
            ),
            not_negative("design_moment", "Design moment at the underside of the cap.", "kN*m", "M", False),
        ),
        outputs=(
            Output("utilization", "Larger of mean load over R_a and largest load over 1.2·R_a.", "percent", "η"),
            Output("max_load", "Largest load on a pile.", "kN", "N_kmax"),
            Output("min_load", "Smallest load on a pile, negative when pulled.", "kN", "N_kmin"),
            Output("mean_load", "Mean load on a pile.", "kN", "N_k"),
            Output("pile_count", "Number of piles.", "1", "n"),
            Output("outer_moment", "Radial moment per metre at the outer face of the wall.", "kN*m/m", "m_o"),
            Output("outer_shear", "Shear per metre at the outer face of the wall.", "kN/m", "v_o"),
            Output("inner_moment", "Radial moment per metre at the inner face of the wall.", "kN*m/m", "m_n"),
            Output("inner_shear", "Shear per metre at the inner face of the wall.", "kN/m", "v_n"),
        ),
        formulas=(
            "N_k = (F_k + G_k)/n, n = Σ n_i",
            "N_kmax, N_kmin = N_k ± M_k·r_max/(Σ(n_i·r_i²)/2)",
            "η = max(N_k/R_a, N_kmax/(1.2·R_a))",
            "N_i = F/n + M·r_i/(Σ(n_i·r_i²)/2)",
            "v_o = Σ n_i·N_i/(2·π·r_o), m_o = Σ n_i·N_i·(r_i − r_o)/(2·π·r_o), circles outside the wall",
            "v_n = Σ n_i·N_i/(2·π·r_n), m_n = Σ n_i·N_i·(r_n − r_i)/(2·π·r_n), circles inside the wall",
        ),
        assumptions=(
            "The cap is stiff, the piles are equal and hinged to it, and a pile stands on the line of the moment.",
            "For the moments of the cap every pile of a circle is taken as loaded as the worst one, which is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The cap does not rest on the soil. For a cap high above the ground the design loads must include its weight (12.6.6).",
            "The moments along the circles are not calculated. In a round cap the middle needs its own check as a plate (C-5001 to C-5003).",
            "Punching by the wall and by single piles needs its own check (C-7003, C-7004).",
            "With earthquake the capacity may be raised by the seismic code; enter the raised value.",
        ),
        sources=(
            gb50051("12.6.3 to 12.6.6", "Layout, loads on the piles and limits."),
            statics,
        ),
        related=(
            "mechanical/C-6001",
            "mechanical/C-7003",
            "mechanical/C-5003",
            "mechanical/C-9005",
        ),
        formula=_formula,
    )
)
