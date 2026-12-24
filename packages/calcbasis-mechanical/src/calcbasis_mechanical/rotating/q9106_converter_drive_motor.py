"""mechanical/Q-9106 — motor for a pump or fan on a frequency converter."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SIMILARITY, SQUARE_TORQUE

CALC_ID = "mechanical/Q-9106"


def _formula(v, ctx):
    top, rated = v["largest_speed"], v["motor_speed"]
    least, rating = v["least_speed"], v["motor_rating"]
    if least is not None and least > top:
        raise CalcError("invalid_value", f"{CALC_ID}: the least speed is above the largest.", hint="Swap the two.")
    if v["breakdown_ratio"] is not None and rating is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the breakdown torque needs the motor.", hint="Give motor_rating as well."
        )

    def power(speed: float) -> float:
        return v["load_power"] * (speed / v["load_speed"]) ** 3

    def torque(kilowatts: float, speed: float) -> float:
        return 30000.0 * kilowatts / (math.pi * speed)

    # Below the rated speed the torque decides, above it the power.
    load = power(top) * max(1.0, rated / top)
    out = {
        "needed_rating": (1.0 + v["reserve"]) * load / v["derating"],
        "power_at_largest_speed": power(top),
        "torque_at_largest_speed": torque(power(top), top),
        "largest_frequency": v["motor_frequency"] * top / rated,
    }
    if top > 1.2 * rated:
        ctx.warn("far_above_rated", "More than 20 % above the rated speed: ask the makers of motor and machine first.")
    if least is not None:
        out["power_at_least_speed"] = power(least)
        out["least_frequency"] = v["motor_frequency"] * least / rated
    if rating is not None:
        may = v["derating"] * rating
        out["motor_load"] = load / may
        # torque limit below the rated speed, power limit above it
        square = v["load_speed"] * math.sqrt(may * v["load_speed"] / (v["load_power"] * rated))
        cube = v["load_speed"] * (may / v["load_power"]) ** (1.0 / 3.0)
        out["speed_at_full_load"] = square if square <= rated else cube
        if load > may:
            ctx.warn(
                "motor_overloaded",
                "The motor is too small for the largest speed; limit the speed or take a larger one.",
            )
        if v["breakdown_ratio"] is not None:
            field = min(1.0, (rated / top) ** 2)
            out["breakdown_reserve"] = (
                v["breakdown_ratio"] * field * torque(rating, rated) / out["torque_at_largest_speed"]
            )
            if out["breakdown_reserve"] < 1.3:
                ctx.warn("near_breakdown", "Less than 30 % is left to the breakdown torque.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Motor for a pump or fan on a frequency converter",
        version="1.0.0",
        summary="Motor rating for a pump, fan or turbo compressor on a frequency converter up to its largest speed, also above the rated frequency, with torque, frequency, load and the reserve to the breakdown torque.",
        keywords=(
            "motor for variable speed pump",
            "frequency converter fan motor",
            "square torque load",
            "above rated frequency",
            "field weakening",
            "变频电机选型",
            "平方转矩",
            "超频运行",
            "变频器 风机",
            "弱磁",
        ),
        inputs=(
            Param(
                "load_power",
                "Shaft power of the machine at a known speed.",
                unit="kW",
                symbol="P_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("load_speed", "That speed.", unit="rpm", symbol="n_0", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "largest_speed",
                "Largest speed in service.",
                unit="rpm",
                symbol="n_max",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_speed",
                "Least speed in service.",
                unit="rpm",
                symbol="n_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_speed",
                "Rated speed of the motor.",
                unit="rpm",
                symbol="n_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "motor_frequency",
                "Rated frequency of the motor.",
                unit="Hz",
                symbol="f_N",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reserve",
                "Reserve on the power, as 0.1 for 10 %.",
                symbol="s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "derating",
                "Share of the rating that the motor may give on the converter and at the site.",
                symbol="k_d",
                required=False,
                default=1.0,
                default_reason="none",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_rating",
                "Rating of the chosen motor.",
                unit="kW",
                symbol="P_N",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "breakdown_ratio",
                "Breakdown torque of the motor over its rated torque.",
                symbol="m_k",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("needed_rating", "Rating that the motor must have.", "kW", "P_req"),
            Output("power_at_largest_speed", "Shaft power at the largest speed.", "kW", "P_max"),
            Output("torque_at_largest_speed", "Torque at the largest speed.", "N*m", "T_max"),
            Output("largest_frequency", "Frequency at the largest speed.", "Hz", "f_max"),
            Output("power_at_least_speed", "Shaft power at the least speed.", "kW", "P_min"),
            Output("least_frequency", "Frequency at the least speed.", "Hz", "f_min"),
            Output("motor_load", "Largest load over the rating that the motor may give.", "1", "y"),
            Output("breakdown_reserve", "Breakdown torque over the load torque at the largest speed.", "1", "m_r"),
            Output("speed_at_full_load", "Speed at which the chosen motor is fully loaded.", "rpm", "n_x"),
        ),
        formulas=(
            "P(n) = P_0·(n/n_0)³, T = P/(2·π·n), f = f_N·n/n_N",
            "P_req = (1 + s)/k_d·P_max·max(1, n_N/n_max)",
            "y = P_max·max(1, n_N/n_max)/(k_d·P_N)",
            "m_r = m_k·(T_N/T_max)·min[1, (n_N/n_max)²]",
        ),
        assumptions=(
            "The load follows the cube of the speed, as without a static head or with a fixed system.",
            "The converter keeps the flux up to the rated frequency and the voltage above it.",
            "Slip is not counted in the frequency.",
        ),
        limitations=(
            "A pump against a high static head needs its power from mechanical/Q-2003 instead of the cube.",
            "Blowers and pumps with constant torque need forced cooling at low speed; they are not covered.",
        ),
        sources=(
            SIMILARITY,
            SQUARE_TORQUE,
        ),
        related=(
            "mechanical/Q-1105",
            "mechanical/Q-2003",
            "mechanical/Q-9108",
            "mechanical/M-7305",
        ),
        formula=_formula,
    )
)
