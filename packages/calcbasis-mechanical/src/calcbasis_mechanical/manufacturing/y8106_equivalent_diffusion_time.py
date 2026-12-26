"""mechanical/Y-8106 — equivalent diffusion time of a varying temperature."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ARRHENIUS, GEAR_CARBURIZING, diffusion_time, scope_error

CALC_ID = "mechanical/Y-8106"


def _formula(v, ctx):
    energy, reference = 1000.0 * v["activation_energy"], v["reference_temperature"]
    if energy > 1e6:
        raise scope_error(CALC_ID, "the activation energy is beyond that of any diffusion.", "Check its unit.")
    total = equal = 0.0
    for part in v["segments"]:
        start = part["start_temperature"]
        end = part["end_temperature"]
        if max(start, end) > reference + 400.0:
            raise scope_error(CALC_ID, "a segment is more than 400 K above the reference.", "Take a higher reference.")
        total += part["duration"]
        equal += part["duration"] * diffusion_time(energy, start, end, reference)
    if total <= 0.0:
        raise scope_error(CALC_ID, "the cycle has no duration.", "Give the durations.")
    out = {"equivalent_time": equal, "total_time": total, "time_ratio": equal / total}
    if v["diffusion_constant"] is not None:
        rate = math.exp(-energy / (8.314462618 * (reference + 273.15)))
        out["diffusion_length"] = math.sqrt(v["diffusion_constant"] * rate * 60.0 * equal)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent diffusion time of a varying temperature",
        version="1.0.0",
        summary="Time at one reference temperature that gives the same diffusion as a cycle with heating, holding and cooling, for carburising, nitriding or homogenising.",
        keywords=(
            "equivalent time",
            "temperature cycle",
            "diffusion integral",
            "carburizing cycle",
            "变温",
            "等效时间",
            "扩散",
            "渗碳周期",
        ),
        inputs=(
            Param(
                "segments",
                "Parts of the cycle in order, each with a constant or evenly changing temperature.",
                kind="table",
                fields=(
                    Param(
                        "start_temperature",
                        "Temperature at the start.",
                        unit="degC",
                        symbol="T_a",
                        hard_min=-273.15,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "end_temperature",
                        "Temperature at the end; the same for a constant part.",
                        unit="degC",
                        symbol="T_e",
                        hard_min=-273.15,
                        hard_min_exclusive=True,
                    ),
                    Param("duration", "Duration.", unit="min", symbol="t_i", hard_min=0.0),
                ),
                min_rows=1,
                max_rows=30,
            ),
            Param(
                "reference_temperature",
                "Reference temperature.",
                unit="degC",
                symbol="T_r",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "activation_energy",
                "Activation energy of the diffusion.",
                unit="kJ/mol",
                symbol="Q",
                required=False,
                default=137.8,
                default_reason="carbon in austenite, cited article",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diffusion_constant",
                "Factor D₀, to get the diffusion length.",
                unit="mm**2/s",
                symbol="D_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("equivalent_time", "Time at the reference temperature.", "min", "t_q"),
            Output("total_time", "Duration of the cycle.", "min", "t_g"),
            Output("time_ratio", "Equivalent over real time.", "1", "r_q"),
            Output("diffusion_length", "Length √(Σ D·t).", "mm", "l_D"),
        ),
        formulas=(
            "t_q = Σ ∫ exp(−Q/R·(1/T − 1/T_r)) dt",
            "l_D = √(D_0·exp(−Q/(R·T_r))·t_q)",
        ),
        assumptions=(
            "One activation energy over the whole cycle.",
            "The surface condition is the same over the cycle; only the temperature changes.",
        ),
        limitations=(
            "Carbon in ferrite moves faster than in austenite: count only the part of a carburising cycle in the austenite range.",
            "The temperature is that of the case, not of the furnace.",
        ),
        sources=(
            ARRHENIUS,
            GEAR_CARBURIZING,
        ),
        related=(
            "mechanical/Y-8102",
            "mechanical/Y-8103",
            "mechanical/Y-7306",
        ),
        formula=_formula,
    )
)
