"""mechanical/Y-7306 — equivalent cure time at another temperature."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ARRHENIUS, scope_error

CALC_ID = "mechanical/Y-7306"


GAS = 8.314462618e-3  # kJ/(mol·K)


def _formula(v, ctx):
    known = v["known_temperature"] + 273.15

    def rate(celsius: float) -> float:
        power = v["activation_energy"] / GAS * (1.0 / known - 1.0 / (celsius + 273.15))
        if power > 600.0:
            raise scope_error(CALC_ID, "the reaction would be endlessly fast.", "Check temperature and energy.")
        return math.exp(power)

    ratio = rate(v["new_temperature"])
    if ratio < 1e-12:
        raise scope_error(CALC_ID, "the reaction practically stops at the new temperature.", "Raise the temperature.")
    if abs(v["new_temperature"] - v["known_temperature"]) > 40.0:
        ctx.warn("far_from_test", "The new temperature is more than 40 K away; the reaction may follow another path.")
    total = sum(row["step_time"] * rate(row["step_temperature"]) for row in v["steps"] or [])
    return {
        "new_time": v["known_time"] / ratio,
        "rate_ratio": ratio,
        "ten_degree_factor": rate(v["known_temperature"] + 10.0),
        "equivalent_time": total,
        "cure_state": 100.0 * total / v["known_time"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent cure time at another temperature",
        version="1.0.0",
        summary="Cure time at a new temperature from a known one with the Arrhenius equation, and the state of cure of a part that passes through several temperatures.",
        keywords=(
            "cure time",
            "vulcanisation",
            "Arrhenius",
            "equivalent cure",
            "activation energy",
            "硫化时间",
            "等效硫化",
            "阿伦尼乌斯",
            "活化能",
            "固化时间",
        ),
        inputs=(
            Param(
                "known_temperature",
                "Temperature of the known cure.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "known_time", "Time of the known cure.", unit="min", symbol="t_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "activation_energy",
                "Activation energy of the reaction.",
                unit="kJ/mol",
                symbol="E_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "new_temperature",
                "New temperature.",
                unit="degC",
                symbol="T_2",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "steps",
                "Temperature steps the part passes through.",
                kind="table",
                fields=(
                    Param(
                        "step_temperature",
                        "Temperature of the step.",
                        unit="degC",
                        symbol="T_i",
                        hard_min=-273.15,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "step_time",
                        "Time of the step.",
                        unit="min",
                        symbol="t_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=50,
                required=False,
            ),
        ),
        outputs=(
            Output("new_time", "Cure time at the new temperature.", "min", "t_2"),
            Output("rate_ratio", "Rate at the new over rate at the known temperature.", "1", "k_r"),
            Output("ten_degree_factor", "Factor of the rate for 10 K more, from the known temperature.", "1", "q_10"),
            Output("equivalent_time", "All steps as time at the known temperature; zero without steps.", "min", "t_e"),
            Output("cure_state", "Equivalent over known time; zero without steps.", "percent", "S"),
        ),
        formulas=(
            "k_r = exp(E_a/R·(1/T_1 − 1/T_2)), t_2 = t_1/k_r (T in K)",
            "t_e = Σ t_i·exp(E_a/R·(1/T_1 − 1/T_i)), S = t_e/t_1",
        ),
        assumptions=(
            "One activation energy holds for the whole range.",
            "The part has the same temperature everywhere in a step.",
        ),
        limitations=(
            "Reversion of natural rubber at high temperature is not covered.",
            "Thick parts heat up slowly; divide the measured curve of the middle into steps.",
            "The activation energy comes from rheometer tests at two temperatures.",
        ),
        sources=(ARRHENIUS,),
        related=(
            "mechanical/Y-7305",
            "mechanical/H-2004",
        ),
        formula=_formula,
    )
)
