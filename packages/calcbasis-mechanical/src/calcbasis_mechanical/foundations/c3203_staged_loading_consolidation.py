"""mechanical/C-3203 — Consolidation under a load placed in stages (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._drains import ALPHA, radial_rate, vertical_rate
from ._gb import jgj79, positive

CALC_ID = "mechanical/C-3203"
SCOPE = "Follows JGJ 79-2012. The standard asks for measured settlement and pore pressure during preloading."


def _formula(v, ctx):
    drainage, t = v["drainage"], v["time"]
    names = {
        "vertical": ("vertical_coefficient", "drainage_path"),
        "radial": ("radial_coefficient", "served_diameter", "drain_factor"),
    }
    names["both"] = names["vertical"] + names["radial"]
    for name in names[drainage]:
        if v[name] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {name} is missing for drainage = {drainage}.",
                hint="C-3204 gives the served diameter and the drain factor.",
            )
    rate = 0.0
    if drainage != "radial":
        rate += vertical_rate(v["vertical_coefficient"], v["drainage_path"])
    if drainage != "vertical":
        rate += radial_rate(v["radial_coefficient"], v["drain_factor"], v["served_diameter"])
    alpha = 1.0 if drainage == "radial" else ALPHA
    total = now = done = last = 0.0
    for number, row in enumerate(v["stages"], 1):
        start, end, load = row["start"], row["end"], row["load"]
        if start < last * (1.0 - 1e-9) or end <= start or load <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: stage {number} is out of order.",
                hint="Each stage needs a load above 0, an end after its start, and a start not before the end of the stage before.",
            )
        total += load
        last = end
        if t > start:
            until = min(t, end)
            speed = load / (end - start)
            now += speed * (until - start)
            done += speed * (
                until - start - alpha / rate * (math.exp(-rate * (t - until)) - math.exp(-rate * (t - start)))
            )
    done = max(done, 0.0)
    degree = done / total
    if drainage != "radial" and degree < 0.3:
        ctx.warn(
            "early_stage",
            "The formula is only good for a degree above about 30 %. Here it gives too much, so do not rely on it.",
        )
    result = {
        "degree": 100.0 * degree,
        "applied_load": now,
        "total_load": total,
        "degree_of_applied_load": 100.0 * done / now if now > 0.0 else 0.0,
        "rate_factor": rate,
        "effective_stress_gain": done,
    }
    if v["final_settlement"] is not None:
        result["settlement"] = degree * v["final_settlement"]
    if v["friction_angle"] is not None:
        result["strength_gain"] = done * math.tan(math.radians(v["friction_angle"]))
    if t >= last and degree < 0.9:
        ctx.warn("not_ready", "The degree is below 90 %, the usual aim before the load is taken off.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Consolidation under a load placed in stages (JGJ 79)",
        version="1.0.0",
        summary="Mean degree of consolidation of preloaded ground while the load is raised in stages, with or without vertical drains, by JGJ 79-2012, 5.2.7, and the gain in strength.",
        keywords=(
            "staged loading",
            "preloading",
            "surcharge preloading",
            "degree of consolidation",
            "ramp loading",
            "vertical drains",
            "strength gain",
            "分级加载",
            "堆载预压",
            "平均固结度",
            "等速加载",
            "改进高木俊介法",
            "强度增长",
            "JGJ 79",
        ),
        inputs=(
            Param(
                "stages",
                "Loading stages in order. Between them the load stays.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param("load", "Load added in the stage.", unit="kPa", symbol="Δp_i", hard_min=0.0),
                    Param(
                        "start",
                        "Start of the stage, counted from the first loading.",
                        unit="day",
                        symbol="t_ai",
                        hard_min=0.0,
                    ),
                    Param("end", "End of the stage.", unit="day", symbol="t_bi", hard_min=0.0),
                ),
            ),
            positive("time", "Time for which the degree is wanted, counted from the first loading.", "day", "t"),
            Param(
                "drainage",
                "Way of the water: vertical only, to vertical drains only, or both.",
                kind="choice",
                choices=("vertical", "radial", "both"),
            ),
            positive(
                "vertical_coefficient", "Coefficient of consolidation for vertical flow.", "m**2/day", "c_v", False
            ),
            positive(
                "drainage_path",
                "Longest vertical way of the water: the layer thickness, or half of it with drainage at both faces.",
                "m",
                "H",
                False,
            ),
            positive(
                "radial_coefficient", "Coefficient of consolidation for horizontal flow.", "m**2/day", "c_h", False
            ),
            positive("served_diameter", "Diameter of the ground that one drain serves.", "m", "d_e", False),
            positive(
                "drain_factor",
                "Factor of the drain spacing, with smear and well resistance when they count (C-3204).",
                "1",
                "F",
                False,
            ),
            positive("final_settlement", "Final settlement under the whole load.", "mm", "s_f", False),
            Param(
                "friction_angle",
                "Friction angle from consolidated undrained tests, for the gain in strength.",
                unit="deg",
                symbol="φ_cu",
                hard_min=0.0,
                hard_max=45.0,
                required=False,
            ),
        ),
        outputs=(
            Output("degree", "Degree of consolidation for the whole load.", "percent", "U_t"),
            Output("applied_load", "Load that is on the ground at the time.", "kPa", "p_t"),
            Output("total_load", "Load of all stages.", "kPa", "p_s"),
            Output(
                "degree_of_applied_load",
                "Degree of consolidation for the load that is on the ground.",
                "percent",
                "U_p",
            ),
            Output("rate_factor", "Rate of the consolidation.", "1/day", "β"),
            Output("effective_stress_gain", "Mean gain in effective stress.", "kPa", "Δσ_e"),
            Output("settlement", "Settlement at the time.", "mm", "s_t"),
            Output("strength_gain", "Gain in undrained strength where the load acts in full.", "kPa", "Δτ"),
        ),
        formulas=(
            "β_v = π²·c_v/(4·H²), β_r = 8·c_h/(F·d_e²), β = β_v + β_r",
            "α = 8/π², or 1 with radial flow only",
            "q_i = Δp_i/(t_bi − t_ai), T_i = min(t, t_bi)",
            "g_i = α/β·(exp(−β·(t − T_i)) − exp(−β·(t − t_ai)))",
            "Δσ_e = Σ q_i·(T_i − t_ai − g_i)",
            "U_t = Δσ_e/p_s, U_p = Δσ_e/p_t, s_t = U_t·s_f",
            "Δτ = Δσ_e·tan φ_cu",
        ),
        assumptions=(
            "In each stage the load grows at an even speed.",
            "The consolidation coefficients stay the same during the loading.",
        ),
        limitations=(
            SCOPE,
            "The ground below the tips of the drains consolidates more slowly; work it out as a layer of its own.",
            "Check the stability of the edge at each stage with the strength reached by then.",
            "The strength at a point uses the stress and the degree at that point. Here the mean degree and the full load are taken.",
        ),
        sources=(
            jgj79(
                "5.2.7, 5.2.8 and 5.2.11, Table 5.2.7",
                "Degree of consolidation for staged loading, factors α and β, and the gain in strength.",
            ),
        ),
        related=(
            "mechanical/C-3204",
            "mechanical/C-3201",
            "mechanical/C-3105",
        ),
        formula=_formula,
    )
)
