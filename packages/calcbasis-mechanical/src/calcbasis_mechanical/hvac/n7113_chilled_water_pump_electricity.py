"""mechanical/N-7113 — electricity of air conditioning water pumps."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50189_WATER, GB_50736_WATER, missing, scope_error
from ._hydronic import PUMPS, flow_factor, pump_ratio

CALC_ID = "mechanical/N-7113"


LENGTH = {  # α up to 400 m; then a + b/ΣL below and from 1000 m; tables 8.5.12-4 and 8.5.12-5
    "cooling": (0.02, 0.016, 1.6, 0.013, 4.6),
    "heating": (0.014, 0.0125, 0.6, 0.009, 4.1),
    "severe_cold": (0.009, 0.0072, 0.72, 0.0059, 2.02),
    "cold": (0.0024, 0.002, 0.16, 0.0016, 0.56),
    "hot_summer_cold_winter": (0.0024, 0.002, 0.16, 0.0016, 0.56),
    "hot_summer_warm_winter": (0.0032, 0.0026, 0.24, 0.0021, 0.74),
}
DIFFERENCE = {"severe_cold": 15.0, "cold": 15.0, "hot_summer_cold_winter": 10.0, "hot_summer_warm_winter": 5.0}  # K


def _formula(v, ctx):
    service, climate, length, more = v["service"], v["climate"], v["pipe_length"], v["pump_stages"] - 1
    two = v["pipes"] == "two_pipe" and service == "heating"
    if climate is None and service == "heating" and (two or v["temperature_difference"] is None):
        raise missing(CALC_ID, "the climate zone is missing.", "Hot water needs climate for its factors.")
    row = LENGTH[climate if two else service]
    alpha = row[0] if length <= 400.0 else row[1] + row[2] / length if length < 1000.0 else row[3] + row[4] / length
    if service == "cooling":
        base = 28.0 + 5.0 * more
    else:
        base = (21.0 if two else 22.0) + (0.0 if more == 0 else (4.0 if two else 5.0) + 4.0 * (more - 1))
    difference = v["temperature_difference"]
    if difference is None:
        difference = 5.0 if service == "cooling" else DIFFERENCE[climate]
    factor, ratio = flow_factor(v["pumps"]), pump_ratio(v["pumps"], v["load"])
    if ratio > 1.0:
        raise scope_error(CALC_ID, "the pumps would use more than the load.", "Check the pumps and the load.")
    limit = factor * (base + alpha * length) / difference
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn("above_limit", "The ratio is above its limit. Use larger pipes, a better pump or more difference.")
    return {
        "ratio": ratio,
        "limit": limit,
        "utilization": ratio / limit,
        "pump_power": ratio * v["load"],
        "length_factor": alpha,
        "flow_factor": factor,
        "design_difference": difference,
        "system_factor": base,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chilled and hot water pumps: electricity per load carried (EC(H)R, GB 50736 and GB 50189)",
        version="1.0.0",
        summary=(
            "Ratio of the electricity of the circulating pumps to the cooling or heating load of an air "
            "conditioning water system, EC(H)R, and its limit after clause 8.5.12 of GB 50736-2012 and clause "
            "4.3.9 of GB 50189-2015."
        ),
        keywords=(
            "ECR",
            "EC(H)R",
            "chilled water pump electricity",
            "pump energy ratio",
            "transport energy factor",
            "耗电输冷比",
            "耗电输冷(热)比",
            "空调冷水循环泵",
            "空调热水循环泵",
            "水泵输送能效",
        ),
        inputs=(
            PUMPS,
            Param(
                "load",
                "Design cooling or heating load of the system.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "service",
                "Chilled water, or hot water for air conditioning.",
                kind="choice",
                choices=("cooling", "heating"),
            ),
            Param(
                "pipes",
                "Four-pipe system or separate pipes, or two-pipe system for both seasons.",
                kind="choice",
                choices=("four_pipe", "two_pipe"),
                default="four_pipe",
                default_reason="chilled water has the same factors in both",
            ),
            Param(
                "climate",
                "Climate zone, for hot water.",
                kind="choice",
                choices=("severe_cold", "cold", "hot_summer_cold_winter", "hot_summer_warm_winter"),
                required=False,
            ),
            Param(
                "pump_stages",
                "Stages of pumps in series: 1 for primary pumps only.",
                symbol="n_s",
                hard_min=1.0,
                hard_max=5.0,
                whole=True,
                default=1,
                default_reason="primary pumps only",
            ),
            Param(
                "pipe_length",
                "Length of supply and return pipe from the plant to the last unit; less 100 m if this is a fan coil unit.",
                unit="m",
                symbol="ΣL",
                hard_min=0.0,
            ),
            Param(
                "temperature_difference",
                "Difference of supply and return water of the unit, for heat pumps, absorption chillers and high temperature chillers.",
                unit="delta_degC",
                symbol="ΔT_u",
                hard_min=1.0,
                hard_max=60.0,
                required=False,
            ),
        ),
        outputs=(
            Output("ratio", "Electricity of the pumps per cooling or heat.", "1", "ECR"),
            Output("limit", "Highest ratio allowed.", "1", "ECR_a"),
            Output("utilization", "Ratio over its limit.", "1", "u"),
            Output("pump_power", "Electric power of the pumps.", "kW", "N_e"),
            Output("length_factor", "Factor of the pipe length.", "1/m", "α"),
            Output("flow_factor", "Factor of the pump flow.", "1", "A"),
            Output("design_difference", "Temperature difference used.", "delta_degC", "ΔT"),
            Output("system_factor", "Factor of the plant and the units.", "1", "B"),
        ),
        formulas=(
            "ECR = 0.003096·Σ(n_i·G_i·H_i/η_i)/Q",
            "ECR_a = A·(B + α·ΣL)/ΔT",
            "A = 0.004225 (G_i ≤ 60 m³/h), 0.003858 (≤ 200 m³/h), 0.003749 (above), for the largest pump",
            (
                "cooling: B = 28 + 5·(n_s − 1); heating: 22 + 5 for the second and 4 for each further stage, two-pipe "
                "21, 25 and 4 more each"
            ),
            (
                "ΔT = 5 K for cooling; heating 15 K (severe cold, cold), 10 K (hot summer, cold winter), 5 K (hot "
                "summer, warm winter); or ΔT_u"
            ),
            (
                "α = 0.02, 0.016 + 1.6/ΣL, 0.013 + 4.6/ΣL for cooling (ΣL ≤ 400 m, up to 1000 m, above); other values "
                "for heating"
            ),
            "N_e = ECR·Q",
            "u = ECR/ECR_a",
        ),
        assumptions=(
            "Motor and drive have an efficiency of 0.88, which is contained in 0.003096.",
            "Stand-by pumps do not count.",
        ),
        limitations=(
            "State the ratio in the design notes, as both codes ask.",
            "GB 55015-2021 is the general code for energy saving. It was not read for this ratio.",
            "The condenser water of the chillers is not part of this ratio.",
        ),
        sources=(
            GB_50736_WATER,
            GB_50189_WATER,
        ),
        related=(
            "mechanical/N-7112",
            "mechanical/N-7101",
            "mechanical/Q-5201",
        ),
        formula=_formula,
    )
)
