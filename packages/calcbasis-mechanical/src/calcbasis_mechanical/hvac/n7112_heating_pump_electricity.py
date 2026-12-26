"""mechanical/N-7112 — electricity of heating pumps."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50189_WATER, GB_50736_WATER, scope_error
from ._hydronic import PUMPS, flow_factor, pump_ratio

CALC_ID = "mechanical/N-7112"


def _formula(v, ctx):
    length = v["pipe_length"]
    alpha = 0.0115 if length <= 400.0 else 0.003833 + 3.067 / length if length < 1000.0 else 0.0069
    factor, ratio = flow_factor(v["pumps"]), pump_ratio(v["pumps"], v["heat_load"])
    base = 17.0 if v["stages"] == "primary" else 21.0
    limit = factor * (base + alpha * length) / v["temperature_difference"]
    if ratio > 1.0:
        raise scope_error(CALC_ID, "the pumps would use more than the heat.", "Check the pumps and the load.")
    if ratio > limit * (1.0 + 1e-9):
        ctx.warn("above_limit", "The ratio is above its limit. Use larger pipes, a better pump or more difference.")
    return {
        "ratio": ratio,
        "limit": limit,
        "utilization": ratio / limit,
        "pump_power": ratio * v["heat_load"],
        "length_factor": alpha,
        "flow_factor": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Heating pumps: electricity per heat carried (EHR, GB 50736 and GB 50189)",
        version="1.0.0",
        summary=(
            "Ratio of the electricity of the circulating pumps to the heat of a central heating system, EHR, and "
            "its limit after clause 8.11.13 of GB 50736-2012 and clause 4.3.3 of GB 50189-2015."
        ),
        keywords=(
            "EHR",
            "pump electricity ratio",
            "heating circulation pump",
            "pump energy limit",
            "transport energy",
            "耗电输热比",
            "循环水泵",
            "集中供暖水泵",
            "EHR-h",
            "水泵节能",
        ),
        inputs=(
            PUMPS,
            Param(
                "heat_load",
                "Design heat load of the system.",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "temperature_difference",
                "Design difference of supply and return water.",
                unit="delta_degC",
                symbol="ΔT",
                hard_min=1.0,
                hard_max=80.0,
            ),
            Param(
                "pipe_length",
                "Length of supply and return pipe from the heat station to the last radiator or manifold.",
                unit="m",
                symbol="ΣL",
                hard_min=0.0,
            ),
            Param(
                "stages",
                "Primary pumps only, or primary and secondary pumps.",
                kind="choice",
                choices=("primary", "secondary"),
                default="primary",
                default_reason="one stage of pumps",
            ),
        ),
        outputs=(
            Output("ratio", "Electricity of the pumps per heat.", "1", "EHR"),
            Output("limit", "Highest ratio allowed.", "1", "EHR_a"),
            Output("utilization", "Ratio over its limit.", "1", "u"),
            Output("pump_power", "Electric power of the pumps.", "kW", "N_e"),
            Output("length_factor", "Factor of the pipe length.", "1/m", "α"),
            Output("flow_factor", "Factor of the pump flow.", "1", "A"),
        ),
        formulas=(
            "EHR = 0.003096·Σ(n_i·G_i·H_i/η_i)/Q",
            "EHR_a = A·(B + α·ΣL)/ΔT",
            "A = 0.004225 (G_i ≤ 60 m³/h), 0.003858 (≤ 200 m³/h), 0.003749 (above), for the largest pump",
            "B = 17 (primary pumps) or 21 (with secondary pumps)",
            "α = 0.0115 (ΣL ≤ 400 m), 0.003833 + 3.067/ΣL (up to 1000 m), 0.0069 (from 1000 m)",
            "N_e = EHR·Q",
            "u = EHR/EHR_a",
        ),
        assumptions=(
            "Motor and drive have an efficiency of 0.88, which is contained in 0.003096.",
            "Stand-by pumps do not count.",
        ),
        limitations=(
            "State the ratio in the design notes, as both codes ask.",
            "GB 55015-2021 is the general code for energy saving. It was not read for this ratio.",
            "The outdoor network of a district heating system has other rules.",
        ),
        sources=(
            GB_50189_WATER,
            GB_50736_WATER,
        ),
        related=(
            "mechanical/N-7113",
            "mechanical/N-7101",
            "mechanical/Q-5201",
        ),
        formula=_formula,
    )
)
