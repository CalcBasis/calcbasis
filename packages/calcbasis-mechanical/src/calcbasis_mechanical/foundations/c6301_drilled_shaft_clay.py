"""mechanical/C-6301 — Drilled shaft in clay (FHWA NHI-06-089)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import fhwa_soils, not_negative, positive, zero
from ._piles import FACTOR, FS, LOAD, profile, usable

CALC_ID = "mechanical/C-6301"
SCOPE = "Follows FHWA NHI-06-089 (2006). FHWA has newer manuals for drilled shafts, with other factors."
_AIR = 101.0  # atmospheric pressure of the manual, kPa


def _formula(v, ctx):
    d, rows = v["shaft_diameter"], v["layers"]
    length = sum(r["thickness"] for r in rows)
    top = v["top_exclusion"]
    foot = v["bottom_exclusion"] if v.get("bottom_exclusion") is not None else max(1.524, d)
    side, depth, counted = 0.0, 0.0, 0.0
    for i, r in enumerate(rows):
        ratio = r["undrained_strength"] / _AIR
        if ratio > 2.5 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: layer {i + 1} is stronger than {2.5 * _AIR:g} kPa.",
                hint="The manual treats such soil as soft rock, with other formulas.",
            )
        alpha = 0.55 - 0.1 * max(ratio - 1.5, 0.0)
        part = max(min(depth + r["thickness"], length - foot) - max(depth, top), 0.0)
        side += math.pi * d * alpha * r["undrained_strength"] * part
        counted += part
        depth += r["thickness"]
    if counted <= 0.0:
        ctx.warn("no_side_resistance", "The shaft is so short that no part of its side counts.")
    strength = v["tip_strength"]
    nc = min(6.0 * (1.0 + 0.2 * length / d), 9.0)
    if 0.0 < strength < 23.94:  # 0.5 ksf
        nc *= 0.67
    unit = min(nc * strength, 3830.4)  # 80 ksf
    area = math.pi * d**2 / 4.0
    tip = unit * area
    weight = v["shaft_weight"]
    total = side + tip - weight
    if total <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing is left to carry a load.",
            hint="Check the strengths and the weight of the shaft.",
        )
    return {
        "ultimate_capacity": total,
        **usable(v, total, ctx, CALC_ID),
        "uplift_capacity": 0.7 * side + weight,
        "side_resistance": side,
        "tip_resistance": tip,
        "unit_tip": unit,
        "bearing_factor": nc,
        "counted_length": counted,
        "length": length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Drilled shaft in clay (FHWA NHI-06-089)",
        version="1.0.0",
        summary="Ultimate capacity of a drilled shaft (bored pile) in clay from the undrained strength, in compression and in uplift, to FHWA NHI-06-089, 9.12.1 and 9.12.2.",
        keywords=(
            "drilled shaft",
            "bored pile",
            "clay",
            "alpha method",
            "side resistance",
            "tip resistance",
            "undrained strength",
            "钻孔灌注桩",
            "黏性土",
            "侧阻力",
            "端阻力",
            "α 法",
            "FHWA",
        ),
        inputs=(
            positive("shaft_diameter", "Diameter of the shaft.", "m", "D"),
            profile(
                not_negative("undrained_strength", "Undrained shear strength of the layer.", "kPa", "s_ui"),
                reach="from the ground down to the tip",
            ),
            not_negative(
                "tip_strength",
                "Undrained shear strength within two diameters below the tip. Zero leaves the tip out.",
                "kPa",
                "s_ut",
            ),
            not_negative(
                "top_exclusion",
                "Length at the top that does not count.",
                "m",
                "t_1",
                default=1.524,
                default_reason="5 ft, NHI-06-089, 9.12.1",
            ),
            not_negative(
                "bottom_exclusion",
                "Length at the bottom that does not count. Without it, the larger of 1.524 m (5 ft) and the diameter.",
                "m",
                "t_2",
                False,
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
            Output("bearing_factor", "Bearing capacity factor of the tip.", "1", "N_c"),
            Output("counted_length", "Length of the shaft that counts.", "m", "l_c"),
            Output("length", "Length of the shaft in the soil.", "m", "L"),
        ),
        formulas=(
            "Q_u = Q_s + Q_t − W, Q_up = 0.7·Q_s + W",
            "Q_s = π·D·Σ α_i·s_ui·l_ci, l_ci without t_1 and t_2",
            "s_ui ≤ 1.5·p_a: α_i = 0.55; above: α_i = 0.55 − 0.1·(s_ui/p_a − 1.5)",
            "Q_t = q_t·π·D²/4, q_t = N_c·s_ut ≤ 3830 kPa",
            "N_c = 6·(1 + 0.2·L/D) ≤ 9; s_ut < 23.9 kPa: N_c·0.67",
            "p_a = 101 kPa, t_2 = max(1.524 m, D)",
            "LRFD: R_a = φ·Q_u; safety factor: R_a = Q_u/F_S",
            "η = N/R_a",
        ),
        assumptions=(
            "The shaft is round and straight, and the ground is level.",
            "The clay is loaded quickly and does not drain.",
        ),
        limitations=(
            SCOPE,
            "The text of the manual leaves out the bottom 5 ft, its Figure 9-49 one diameter. The larger of the two is used here.",
            "The side reaches its full resistance after 0.2 to 0.8 % of the diameter, the tip only after 2 to 5 %. At a small settlement the tip carries less.",
            "The manual asks for a safety factor of 2.5 without load tests.",
            "When the tip stands in sand, set tip_strength and bottom_exclusion to zero and add C-6302.",
        ),
        sources=(
            fhwa_soils("9.12.1, Eq. 9-36 to 9-38", "Side resistance in clay."),
            fhwa_soils("9.12.2, Eq. 9-39 and 9-40", "Tip resistance in clay."),
            fhwa_soils("9.12, Eq. 9-34a and 9-34b", "Weight of the shaft and uplift."),
        ),
        related=(
            "mechanical/C-6302",
            "mechanical/C-6202",
            "mechanical/C-6103",
            "mechanical/C-6404",
        ),
        formula=_formula,
    )
)
