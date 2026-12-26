"""mechanical/Z-3009 — load sharing of two motors on one belt."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SLIP_LINES, scope_error

CALC_ID = "mechanical/Z-3009"


def _formula(v, ctx):
    if v["first_slip"] >= 1.0 or v["second_slip"] >= 1.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the rated slip must be below 1.", hint="Typical is a few percent."
        )
    idle, rated, slip = [], [], (v["first_slip"], v["second_slip"])
    for k, name in enumerate(("first", "second")):
        free = math.pi * v[f"{name}_diameter"] / 1000.0 * v["synchronous_speed"] / 60.0 / v["ratio"]
        idle.append(free)
        rated.append(v["efficiency"] * v[f"{name}_power"] / (free * (1.0 - slip[k])))
    stiff = [rated[k] / slip[k] for k in (0, 1)]
    speed = (sum(stiff) - v["drive_force"]) / (stiff[0] / idle[0] + stiff[1] / idle[1])
    if speed <= 0.0:
        raise scope_error(CALC_ID, "the motors cannot turn against this force.", "Check force and rated powers.")
    load = [(1.0 - speed / idle[k]) / slip[k] for k in (0, 1)]
    if max(load) > 1.0 + 1e-9:
        ctx.warn("overload", "A motor carries more than its rated torque.")
    if min(load) < 0.0:
        ctx.warn("motor_brakes", "One motor runs above its synchronous speed and brakes the other.")
    return {
        "belt_speed": speed,
        "first_force": rated[0] * load[0],
        "second_force": rated[1] * load[1],
        "first_load": load[0],
        "second_load": load[1],
        "first_share": rated[0] * load[0] / v["drive_force"],
        "shift": load[0] - load[1],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Load sharing of two motors on one belt",
        version="1.0.0",
        summary="How two induction motors that drive the same belt share the force when their pulleys differ in diameter or the motors in slip: speed of the belt, force and load of each motor.",
        keywords=(
            "load sharing",
            "pulley diameter difference",
            "motor slip",
            "two motors one belt",
            "lagging wear",
            "负载不均",
            "功率不平衡",
            "转差率",
            "滚筒直径差",
            "双电机",
        ),
        inputs=(
            Param(
                "drive_force",
                "Total force at the two pulleys.",
                unit="kN",
                symbol="F_U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_power",
                "Rated power of the first motor.",
                unit="kW",
                symbol="P_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_power",
                "Rated power of the second motor.",
                unit="kW",
                symbol="P_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "first_slip",
                "Slip of the first motor at rated torque.",
                symbol="s_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "second_slip",
                "Slip of the second motor at rated torque.",
                symbol="s_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "synchronous_speed",
                "Synchronous speed of both motors.",
                unit="rpm",
                symbol="n_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("ratio", "Gear ratio of both drives.", symbol="i", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "first_diameter",
                "Diameter of the first pulley with lagging.",
                unit="mm",
                symbol="D_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "second_diameter",
                "Diameter of the second pulley with lagging.",
                unit="mm",
                symbol="D_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of each gear.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="losses left out",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("belt_speed", "Speed of the belt.", "m/s", "v"),
            Output("first_force", "Force of the first pulley.", "kN", "F_1"),
            Output("second_force", "Force of the second pulley.", "kN", "F_2"),
            Output("first_load", "Torque of the first motor over its rated torque.", "1", "u_1"),
            Output("second_load", "The same for the second motor.", "1", "u_2"),
            Output("first_share", "Share of the first pulley.", "1", "k_1"),
            Output("shift", "Load of the first motor less that of the second.", "1", "Δu"),
        ),
        formulas=(
            "v_0i = π·D_i·n_0/(60·i)",
            "F_i = F_Ni·(1 − v/v_0i)/s_i, F_Ni = η·P_i/(v_0i·(1 − s_i))",
            "F_1 + F_2 = F_U",
        ),
        assumptions=(
            "Torque is proportional to slip, which holds up to about the rated torque.",
            "The belt has the same speed at both pulleys: its stretch between them is left out.",
        ),
        limitations=(
            "Fluid couplings add their own slip: take the slip of motor and coupling together.",
            "Converters with load sharing control follow their setting, not this balance.",
        ),
        sources=(SLIP_LINES,),
        related=(
            "mechanical/Z-3006",
            "mechanical/Z-2201",
        ),
        formula=_formula,
    )
)
