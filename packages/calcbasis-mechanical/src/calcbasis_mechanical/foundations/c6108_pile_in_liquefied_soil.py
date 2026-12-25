"""mechanical/C-6108 — Capacity of a pile in soil that liquefies (GB 50011, JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50011, jgj94, not_negative, positive, zero
from ._piles import SAFETY, SCOPE, SOIL_VALUES, layers, solid

CALC_ID = "mechanical/C-6108"

_FACTORS = (0.6, 0.0, 1.0 / 3.0), (0.8, 1.0 / 3.0, 2.0 / 3.0), (math.inf, 2.0 / 3.0, 1.0)


def _formula(v, ctx):
    around, area = solid(v["shape"], v["pile_size"])
    share, top = v["area_replacement"], v["cap_depth"]
    z, crust, parts = top, None, []
    for r in v["layers"]:
        end = z + r["thickness"]
        count, critical = r["blow_count"], r["critical_count"]
        better = count + 100.0 * share * (1.0 - math.exp(-0.3 * count))
        ratio = better / critical if critical > 0.0 else math.inf
        liquid = z < 20.0 and ratio < 1.0
        if liquid and crust is None:
            crust = z - top
        parts.append((z, end, r["side_resistance"], ratio, liquid))
        z = end
    shallow = crust is not None and (v["crust_above"] < 1.5 * (1.0 - 1e-9) or crust < 1.0 - 1e-9)
    still = reduced = after = lost = 0.0
    worst = 1.0
    for low, end, side, ratio, liquid in parts:
        thick = end - low
        still += side * thick
        if not liquid:
            reduced += side * thick
            after += side * max(end - max(low, top + 2.0), 0.0)
            continue
        upper = max(min(end, 10.0) - low, 0.0)
        middle = max(min(end, 20.0) - max(low, 10.0), 0.0)
        deep = thick - upper - middle
        first, second = next((a, b) for limit, a, b in _FACTORS if ratio <= limit * (1.0 + 1e-9))
        if shallow:
            first = second = 0.0
        reduced += side * (first * upper + second * middle + deep)
        after += side * deep
        lost += upper + middle
        worst = min(worst, first if upper > 0.0 else second)
    if crust is None:
        after = still
        ctx.warn("no_liquefaction", "No layer liquefies. The usual seismic check applies (C-6109).")
    elif parts[-1][4] and parts[-1][1] <= 20.0:
        ctx.warn("tip_in_liquefied_soil", "The pile ends in a layer that liquefies. Take it down into firm soil.")
    if shallow:
        ctx.warn(
            "thin_crust",
            "The firm soil at the cap is thinner than 1.5 m above or 1.0 m below its base. The liquefied layers count for nothing.",
        )
    tip, safety = v["tip_resistance"] * area, v["safety_factor"]
    shaking = 1.25 * (around * reduced + tip) / safety
    later = 1.25 * (around * after + tip) / safety
    result = {
        "shaking_capacity": shaking,
        "later_capacity": later,
        "static_capacity": (around * still + tip) / safety,
        "smallest_factor": worst,
        "liquefied_length": lost,
        "side_static": around * still,
        "side_shaking": around * reduced,
        "side_later": around * after,
        "tip_part": tip,
    }
    pairs = ((v["full_load"], shaking), (v["small_load"], later))
    if any(n is not None and r <= 0.0 for n, r in pairs):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: nothing is left of the resistance.",
            hint="The pile must reach firm soil below the liquefied layers.",
        )
    uses = [100.0 * n / r for n, r in pairs if n is not None]
    if uses:
        result["utilization"] = use = max(uses)
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the resistance.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a pile in soil that liquefies (GB 50011, JGJ 94)",
        version="1.0.0",
        summary="Vertical capacity of a pile in an earthquake when layers around it liquefy, for the shaking and for the time after it, to GB 50011-2010, 4.4.3 and JGJ 94-2008, 5.3.12.",
        keywords=(
            "液化后桩的承载力",
            "liquefaction pile",
            "liquefied soil",
            "seismic pile capacity",
            "reduction factor",
            "earthquake pile",
            "densification by driving",
            "液化",
            "液化折减系数",
            "液化土层桩基",
            "液化土中桩基抗震",
            "打桩挤密",
            "标贯锤击数临界值",
            "GB 50011",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "m", "d"),
            not_negative("cap_depth", "Depth of the base of the cap below the ground.", "m", "d_c"),
            not_negative(
                "crust_above",
                "Thickness of the soil right above the base of the cap that neither liquefies nor is soft.",
                "m",
                "h_u",
            ),
            layers(
                "Ultimate side resistance without an earthquake.",
                not_negative("blow_count", "SPT blow count before the piles are driven.", "1", "N_i"),
                not_negative(
                    "critical_count",
                    "Critical blow count of the layer for liquefaction (C-2502). Give 0 for soil that cannot liquefy.",
                    "1",
                    "N_cr",
                ),
                reach="along the pile, from the base of the cap down",
            ),
            not_negative("tip_resistance", "Ultimate tip resistance.", "kPa", "q_pk"),
            zero(
                "area_replacement",
                "Area of the piles over the area of the ground, for driven displacement piles that densify the sand. At least 5 by 5 piles, 2.5 to 4 diameters apart.",
                "1",
                "ρ",
                "no densification",
                hard_max=0.2,
            ),
            SAFETY,
            positive(
                "full_load", "Load on the pile with the full earthquake, characteristic value.", "kN", "N_E1", False
            ),
            positive(
                "small_load", "Load on the pile with 10 % of the largest seismic coefficient.", "kN", "N_E2", False
            ),
        ),
        outputs=(
            Output("shaking_capacity", "Seismic capacity during the shaking.", "kN", "R_E1"),
            Output(
                "later_capacity", "Seismic capacity for the second check, after the soil has liquefied.", "kN", "R_E2"
            ),
            Output("utilization", "Largest load over its capacity.", "percent", "η"),
            Output("static_capacity", "Characteristic capacity without an earthquake.", "kN", "R_a"),
            Output("smallest_factor", "Smallest reduction factor of a layer.", "1", "ψ_l"),
            Output("liquefied_length", "Length of the pile in soil that liquefies.", "m", "l_L"),
            Output("side_static", "Ultimate side resistance without an earthquake.", "kN", "Q_s"),
            Output("side_shaking", "Side resistance that stays during the shaking.", "kN", "Q_s1"),
            Output("side_later", "Side resistance for the second check.", "kN", "Q_s2"),
            Output("tip_part", "Ultimate tip resistance of the pile.", "kN", "Q_p"),
        ),
        formulas=(
            "R_a = (Q_s + Q_p)/K",
            "R_E1 = 1.25·(Q_s1 + Q_p)/K, Q_s1 = u·Σ ψ_l·q_si·l_i",
            "R_E2 = 1.25·(Q_s2 + Q_p)/K",
            "Q_s2: without liquefied layers and without the first 2 m below the cap",
            "N_1/N_cr ≤ 0.6: ψ_l = 0 to a depth of 10 m, 1/3 to 20 m",
            "N_1/N_cr ≤ 0.8: ψ_l = 1/3 to 10 m, 2/3 to 20 m",
            "N_1/N_cr < 1.0: ψ_l = 2/3 to 10 m, 1 to 20 m",
            "N_1 = N_i + 100·ρ·(1 − e^(−0.3·N_i))",
            "η = max(N_E1/R_E1, N_E2/R_E2)",
        ),
        assumptions=(
            "Depths count from the ground. A layer that crosses 10 m or 20 m is split there. Below 20 m nothing liquefies.",
            "If less than 1.5 m of firm soil lies above the base of the cap or less than 1.0 m below it, liquefied layers give no resistance.",
            "A layer liquefies when its blow count, after driving, is below the critical one.",
        ),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            "JGJ 94 lets the factor rise by one step for displacement piles (spacing up to 4 diameters, at least 5 rows and 25 piles). This calculation uses the formula for the blow count instead.",
            "Lateral resistance in liquefied soil gets the same factors. Lateral spreading and the drag of soil that settles after the earthquake are separate checks (4.4.6; C-6501).",
            "For driven piles that count on densification, take no spread of the load outside the group when the bearing layer is checked.",
        ),
        sources=(
            gb50011("4.4.2, 4.4.3, Table 4.4.3", "Two cases, factors, and the blow count after driving."),
            jgj94("5.3.12, Table 5.3.12", "Same factors, and the case of a thin crust."),
        ),
        related=(
            "mechanical/C-2502",
            "mechanical/C-6109",
            "mechanical/C-6101",
            "mechanical/C-6501",
        ),
        formula=_formula,
    )
)
