"""mechanical/C-6302 — Drilled shaft in sand (FHWA NHI-06-089)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, not_negative, positive, zero
from ._piles import FACTOR, FS, LOAD, UNIT_WEIGHT, overburden, profile, usable

CALC_ID = "mechanical/C-6302"
SCOPE = "Follows FHWA NHI-06-089 (2006). FHWA has newer manuals for drilled shafts, with other factors."


def _formula(v, ctx):
    d, rows = v["shaft_diameter"], v["layers"]
    means, _ = overburden(rows, v["ground_pressure"])
    side, depth, betas = 0.0, 0.0, []
    for r, stress in zip(rows, means, strict=True):
        middle = depth + r["thickness"] / 2.0
        depth += r["thickness"]
        if r["counts"] == 0:
            continue
        beta = min(max(1.5 - 0.135 * math.sqrt(middle / 0.3048), 0.25), 1.2)
        betas.append(beta)
        side += math.pi * d * r["thickness"] * min(beta * stress, 191.0)
    unit = 57.4563 * min(v["tip_blows"], 75.0)  # 1.2·N60 in ksf, at most 90 ksf
    area = math.pi * d**2 / 4.0
    tip = unit * area
    weight = v["shaft_weight"]
    total = side + tip - weight
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing is left to carry a load.",
            hint="Let at least one layer count, or give the blow count at the tip.",
        )
    return {
        "ultimate_capacity": total,
        **usable(v, total, ctx, CALC_ID),
        "uplift_capacity": 0.7 * side + weight,
        "side_resistance": side,
        "tip_resistance": tip,
        "unit_tip": unit,
        **({"lowest_beta": min(betas), "highest_beta": max(betas)} if betas else {}),
        "length": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drilled shaft in sand (FHWA NHI-06-089)",
        version="1.0.0",
        summary="Ultimate capacity of a drilled shaft (bored pile) in sand from the effective stress and the blow count N60, in compression and in uplift, to FHWA NHI-06-089, 9.12.3 and 9.12.4.",
        keywords=(
            "drilled shaft",
            "bored pile",
            "sand",
            "beta method",
            "SPT",
            "N60",
            "blow count",
            "tip resistance",
            "钻孔灌注桩",
            "无黏性土",
            "砂土",
            "标准贯入",
            "侧阻力",
            "端阻力",
            "β 法",
            "FHWA",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "m", "D"),
            profile(
                UNIT_WEIGHT,
                Param(
                    "counts",
                    "1 when the sides hold the shaft in this layer, 0 when it only adds weight.",
                    symbol="k_i",
                    whole=True,
                    hard_min=0.0,
                    hard_max=1.0,
                ),
            ),
            not_negative(
                "tip_blows",
                "Blow count N60 of the standard penetration test within two diameters below the tip. Zero leaves the tip out.",
                "1",
                "N_60",
            ),
            zero(
                "ground_pressure",
                "Lasting pressure on the ground over a wide area, such as fill.",
                "kPa",
                "p_0",
                "no fill on the ground",
            ),
            zero(
                "shaft_weight",
                "Weight of the shaft, less the uplift of ground water. It loads the soil, and it helps against uplift.",
                "kN",
                "W",
                "the examples of the manual leave the weight out",
            ),
            FACTOR,
            FS,
            LOAD,
        ),
        outputs=(
            Output("ultimate_capacity", "Ultimate capacity in compression.", "kN", "Q_u"),
            Output("usable_resistance", "Resistance with the resistance factor or the safety factor.", "kN", "R_a"),
            Output("utilization", "Load over the resistance that may be used.", "percent", "η"),
            Output("uplift_capacity", "Ultimate capacity in uplift.", "kN", "Q_up"),
            Output("side_resistance", "Resistance along the side.", "kN", "Q_s"),
            Output("tip_resistance", "Resistance at the tip.", "kN", "Q_t"),
            Output("unit_tip", "Resistance at the tip per area.", "kPa", "q_t"),
            Output("lowest_beta", "Smallest β of the layers that count.", "1", "β_min"),
            Output("highest_beta", "Largest β of the layers that count.", "1", "β_max"),
            Output("length", "Length of the shaft in the soil.", "m", "L"),
        ),
        formulas=(
            "Q_u = Q_s + Q_t − W, Q_up = 0.7·Q_s + W",
            "Q_s = π·D·Σ k_i·f_i·l_i, f_i = β_i·σ_vi ≤ 191 kPa",
            "β_i = 1.5 − 0.135·√(z_i/0.3048 m), 0.25 ≤ β_i ≤ 1.2",
            "σ_vi and z_i in the middle of layer i",
            "Q_t = q_t·π·D²/4",
            "q_t = 57.5 kPa·N_60, N_60 ≤ 75",
            "LRFD: R_a = φ·Q_u; safety factor: R_a = Q_u/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "The shaft is round and straight, and the ground is level.",
            "The soil drains while the load comes on.",
        ),
        limitations=(
            SCOPE,
            "β is taken in the middle of each layer. Split thick layers for a finer result.",
            "The tip needs a settlement of about 5 % of the diameter for its full resistance, the side only 0.1 to 1 %. At 1 % the tip gives about 30 %.",
            "The manual asks for a safety factor of 2.5 without load tests.",
            "For clay layers set counts to 0 and add the side resistance of C-6301.",
        ),
        sources=(
            fhwa_soils("9.12.3, Eq. 9-41 to 9-43", "Side resistance in sand."),
            fhwa_soils("9.12.4, Eq. 9-44 and 9-45", "Tip resistance from the blow count."),
            fhwa_soils("9.12, Eq. 9-34a and 9-34b", "Weight of the shaft and uplift."),
        ),
        related=(
            "mechanical/C-6301",
            "mechanical/C-6203",
            "mechanical/C-6103",
            "mechanical/C-6404",
        ),
        formula=_formula,
    )
)
