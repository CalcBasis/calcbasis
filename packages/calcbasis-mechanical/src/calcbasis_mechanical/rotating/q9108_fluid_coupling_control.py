"""mechanical/Q-9108 — losses of a fluid coupling that controls a pump or fan."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SLIP, scope_error

CALC_ID = "mechanical/Q-9108"


def _formula(v, ctx):
    motor, least = v["motor_speed"], v["full_load_slip"]
    x, top = v["speed"] / motor, 1.0 - least
    if x > top * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "the wanted speed is above that at full load slip.", "A coupling only turns slower than the motor."
        )
    # Power of the machine if it could turn at the speed of the motor.
    fictive = v["full_load_power"] / top**3
    output = fictive * x**3
    loss = fictive * x * x * (1.0 - x)
    worst = min(2.0 / 3.0, top)
    largest = fictive * worst * worst * (1.0 - worst)
    out = {
        "output_power": output,
        "input_power": output + loss + v["other_losses"],
        "slip_loss": loss,
        "efficiency": output / (output + loss + v["other_losses"]),
        "slip": 1.0 - x,
        "largest_slip_loss": largest,
        "worst_speed": worst * motor,
    }
    if (v["oil_temperature_rise"] is None) != (v["oil_heat_capacity"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the oil flow needs both oil_temperature_rise and oil_heat_capacity.",
            hint="Mineral oil has about 1700 kJ/(m³·K).",
        )
    if v["oil_temperature_rise"] is not None:
        out["oil_flow"] = 3600.0 * (largest + v["other_losses"]) / (v["oil_heat_capacity"] * v["oil_temperature_rise"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Losses of a fluid coupling that controls a pump or fan",
        version="1.0.0",
        summary="Input power, slip loss and efficiency of a variable speed fluid coupling or another slip drive when a pump or fan runs at reduced speed, with the largest heat for its cooler.",
        keywords=(
            "fluid coupling speed control",
            "slip loss",
            "variable speed coupling efficiency",
            "hydraulic coupling cooler heat",
            "magnetic coupling slip",
            "液力耦合器调速",
            "转差损失",
            "调速效率",
            "耦合器发热",
            "磁力耦合器",
        ),
        inputs=(
            Param(
                "motor_speed", "Speed of the motor.", unit="rpm", symbol="n_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "full_load_power",
                "Power that the machine needs at its full speed.",
                unit="kW",
                symbol="P_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("full_load_slip", "Slip of the coupling at full speed.", symbol="s_N", hard_min=0.0, hard_max=0.5),
            Param(
                "speed", "Wanted speed of the machine.", unit="rpm", symbol="n_2", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "other_losses",
                "Losses of the coupling that do not depend on the slip, such as its oil pump.",
                unit="kW",
                symbol="P_x",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "oil_temperature_rise",
                "Allowed temperature rise of the oil in the cooler, to find the oil flow.",
                unit="K",
                symbol="Δt",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "oil_heat_capacity",
                "Volumetric heat capacity of the oil, density times specific heat.",
                unit="kJ/(m**3*K)",
                symbol="ρc",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("output_power", "Power of the machine at the wanted speed.", "kW", "P_2"),
            Output("input_power", "Power that the motor gives.", "kW", "P_1"),
            Output("slip_loss", "Heat by the slip.", "kW", "P_s"),
            Output("efficiency", "Output over input power.", "1", "η"),
            Output("slip", "Slip at the wanted speed.", "1", "s"),
            Output("largest_slip_loss", "Largest heat by the slip over all speeds.", "kW", "P_smax"),
            Output("worst_speed", "Speed with the largest heat.", "rpm", "n_w"),
            Output("oil_flow", "Oil flow through the cooler for the largest heat.", "m**3/h", "Q_o"),
        ),
        formulas=(
            "s = 1 − n_2/n_1, P_2 = P_N·(n_2/n_N)³, n_N = n_1·(1 − s_N)",
            "P_1 = P_2/(1 − s) + P_x, P_s = P_2·s/(1 − s)",
            "η = P_2/P_1",
            "P_smax = (4/27)·P_N/(1 − s_N)³ at n_w = (2/3)·n_1",
            "Q_o = (P_smax + P_x)/(ρc·Δt)",
        ),
        assumptions=(
            "The torque is the same on both sides of the coupling.",
            "The torque of the machine follows the square of its speed.",
        ),
        limitations=(
            "A pump with a static head needs more torque at low speed than the square law; then the losses are larger.",
            "Conveyors and other loads with a constant torque lose far more at reduced speed.",
        ),
        sources=(SLIP,),
        related=(
            "mechanical/M-7014",
            "mechanical/Q-1105",
            "mechanical/Q-2003",
        ),
        formula=_formula,
    )
)
