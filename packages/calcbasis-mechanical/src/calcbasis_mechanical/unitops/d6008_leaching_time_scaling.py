"""mechanical/D-6008 — leaching time at another size, temperature and concentration."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ARRHENIUS, SHRINKING_CORE, one_of, positive, scope_error

CALC_ID = "mechanical/D-6008"

GAS = 8.314463  # J/(mol·K)


def _formula(v, ctx):
    t1, t2 = v["test_temperature"] + 273.15, v["temperature"] + 273.15
    if one_of(CALC_ID, v, ("activation_energy", "second_test_time")) == "activation_energy":
        energy = v["activation_energy"] * 1000.0
    else:
        if v["second_test_temperature"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: second_test_time needs second_test_temperature.",
                hint="Both tests must reach the same extraction with the same size and concentration.",
            )
        t3 = v["second_test_temperature"] + 273.15
        if abs(t3 - t1) < 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the two tests must differ by at least 1 °C.",
                hint="Choose tests 20 °C apart or more.",
            )
        energy = GAS * math.log(v["test_time"] / v["second_test_time"]) / (1.0 / t1 - 1.0 / t3)
        if energy < 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the leaching is faster in the colder test.",
                hint="Check the times and the temperatures.",
            )
    exponent = energy / GAS * (1.0 / t2 - 1.0 / t1)
    if abs(exponent) > 50.0:
        raise scope_error(
            CALC_ID, "the temperature changes the time by more than e^50.", "Check the activation energy."
        )
    power = 2.0 if v["control"] == "layer_diffusion" else 1.0
    warm = math.exp(exponent)
    size = (v["size_ratio"]) ** power
    strength = v["concentration_ratio"] ** -v["reaction_order"]
    if v["size_ratio"] > 10.0 or v["size_ratio"] < 0.1:
        ctx.warn("far_scaling", "The size changes by more than ten times: the controlling step may change.")
    if energy < 20000.0 and v["control"] == "reaction":
        ctx.warn("low_activation_energy", "Such a low activation energy points to diffusion, not to a reaction.")
    return {
        "leaching_time": v["test_time"] * warm * size * strength,
        "time_ratio": warm * size * strength,
        "temperature_factor": warm,
        "size_factor": size,
        "concentration_factor": strength,
        "activation_energy_used": energy / 1000.0,
        "rate_per_ten_degrees": math.exp(energy / GAS * (1.0 / t1 - 1.0 / (t1 + 10.0))),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Leaching time scaled from a test",
        version="1.0.0",
        summary=(
            "Leaching time for another particle size, temperature and reagent concentration from the time of a "
            "test, by the law of Arrhenius and the step that controls, with the activation energy from two tests."
        ),
        keywords=(
            "leaching time",
            "scale up leaching",
            "Arrhenius",
            "activation energy",
            "particle size effect",
            "浸出时间",
            "浸取放大",
            "活化能",
            "阿伦尼乌斯",
            "粒度影响",
        ),
        inputs=(
            positive("test_time", "Time to the wanted extraction in the test.", "hour", "t_1"),
            Param(
                "test_temperature",
                "Temperature of the test.",
                unit="degC",
                symbol="T_1",
                hard_min=-20.0,
                hard_max=300.0,
            ),
            Param(
                "temperature", "Temperature of the plant.", unit="degC", symbol="T_2", hard_min=-20.0, hard_max=300.0
            ),
            Param(
                "activation_energy",
                "Activation energy. Give this or a second test.",
                unit="kJ/mol",
                symbol="E_a",
                required=False,
                hard_min=0.0,
                hard_max=1000.0,
            ),
            positive(
                "second_test_time",
                "Time to the same extraction in a second test at another temperature.",
                "hour",
                "t_3",
                required=False,
            ),
            Param(
                "second_test_temperature",
                "Temperature of the second test.",
                unit="degC",
                symbol="T_3",
                required=False,
                hard_min=-20.0,
                hard_max=300.0,
            ),
            Param(
                "control",
                "Step that controls the leaching: diffusion through the particle or its leached layer, or reaction at the surface.",
                kind="choice",
                choices=("layer_diffusion", "reaction"),
                required=True,
            ),
            positive(
                "size_ratio",
                "Particle size in the plant over the size in the test.",
                "1",
                "R_d",
                required=False,
                default=1.0,
                default_reason="same particle size",
            ),
            positive(
                "concentration_ratio",
                "Reagent concentration in the plant over that in the test.",
                "1",
                "R_c",
                required=False,
                default=1.0,
                default_reason="same concentration",
            ),
            Param(
                "reaction_order",
                "Order of the rate in the reagent concentration.",
                unit="1",
                symbol="m",
                required=False,
                default=1.0,
                default_reason="rate in proportion to the concentration",
                hard_min=0.0,
                hard_max=3.0,
            ),
        ),
        outputs=(
            Output("leaching_time", "Leaching time in the plant.", "hour", "t_2"),
            Output("time_ratio", "Time over the time of the test.", "1", "f_t"),
            Output("temperature_factor", "Factor of the temperature.", "1", "f_T"),
            Output("size_factor", "Factor of the particle size.", "1", "f_d"),
            Output("concentration_factor", "Factor of the concentration.", "1", "f_c"),
            Output("activation_energy_used", "Activation energy.", "kJ/mol", "E_u"),
            Output(
                "rate_per_ten_degrees", "Factor by which the rate grows with 10 °C more than in the test.", "1", "k_10"
            ),
        ),
        formulas=(
            "E_u = E_a, or E_u = 0.008314463·ln(t_1/t_3)/(1/T_1 − 1/T_3)",
            "f_T = exp[E_u/0.008314463·(1/T_2 − 1/T_1)]",
            "f_d = R_d² (diffusion) or R_d (reaction)",
            "f_c = R_c^(−m)",
            "f_t = f_T·f_d·f_c, t_2 = f_t·t_1",
            "k_10 = exp{E_u/0.008314463·[1/T_1 − 1/(T_1 + 10)]}, T in K",
        ),
        assumptions=(
            ("The same step controls in the test and in the plant, and the extraction reached is the same."),
            ("The reagent is in excess in both, so that its concentration hardly falls."),
        ),
        limitations=(
            (
                "When the control changes between test and plant the result is wrong: test near the conditions of "
                "the plant."
            ),
            ("Poor mixing in the plant adds the resistance of the liquid film."),
        ),
        sources=(
            ARRHENIUS,
            SHRINKING_CORE,
        ),
        related=(
            "mechanical/D-6006",
            "mechanical/D-6001",
            "mechanical/D-6002",
        ),
        formula=_formula,
    )
)
