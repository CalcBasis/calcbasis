"""mechanical/Q-4205 — hydraulic ram pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import RAM_CYCLE, G, circle, scope_error

CALC_ID = "mechanical/Q-4205"


def _formula(v, ctx):
    drive, lift = v["drive_head"], v["delivery_head"]
    if lift <= drive:
        raise scope_error(
            CALC_ID, "the tank is not above the supply, so water runs there by itself.", "Raise delivery_head."
        )
    share = v["closing_velocity"] / v["steady_velocity"]
    if share >= 0.999:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the waste valve must close below the steady velocity.",
            hint="Otherwise the valve stays open and the ram stops.",
        )
    area, length = circle(v["pipe_diameter"]), v["pipe_length"]
    if length < drive:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the drive pipe is shorter than its height.", hint="Check pipe_length."
        )
    pull = 2.0 * G * drive / length
    steady, closing = v["steady_velocity"], v["closing_velocity"]
    speeding = steady / pull * math.log((1.0 + share) / (1.0 - share))
    logarithm = -math.log1p(-(share**2))
    spilled = area * steady**2 / pull * logarithm
    step = G * (lift + v["delivery_loss"] - drive) / v["wave_speed"]
    count = math.floor((closing / step + 1.0) / 2.0 + 1e-9)
    if count < 1:
        raise scope_error(
            CALC_ID,
            "the pressure wave is too weak to open the delivery valve.",
            "Raise closing_velocity or lower the delivery head.",
        )
    lifting = 2.0 * count * length / v["wave_speed"]
    raised = area * lifting * (closing - count * step)
    cycle = speeding + lifting + v["other_time"]
    if closing / step < 3.0:
        ctx.warn(
            "few_waves", "Only one pressure wave lifts water: small changes of the closure change the output a lot."
        )
    return {
        "delivered_flow": 60000.0 * raised / cycle,
        "daily_volume": 86400.0 * raised / cycle,
        "waste_flow": 60000.0 * spilled / cycle,
        "supply_flow": 60000.0 * (spilled + raised) / cycle,
        "efficiency": raised * lift / ((spilled + raised) * drive),
        "rankine_efficiency": raised * (lift - drive) / (spilled * drive),
        "acceleration_efficiency": share**2 / logarithm,
        "acceleration_time": speeding,
        "delivery_time": lifting,
        "beats": 60.0 / cycle,
        "delivery_steps": count,
        "joukowsky_velocity": step,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic ram pump",
        version="1.0.0",
        summary="Water that a hydraulic ram lifts per day from the drive head, the delivery head and the drive pipe, with the duration of the cycle, the strokes per minute, the water that is spilled and the efficiency.",
        keywords=(
            "hydraulic ram",
            "ram pump",
            "hydram",
            "drive pipe",
            "impulse valve",
            "水锤泵",
            "水力冲击泵",
            "自动扬水泵",
            "驱动管",
        ),
        inputs=(
            Param(
                "drive_head",
                "Height from the supply level down to the waste valve.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "delivery_head",
                "Height from the waste valve up to the delivery tank.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "delivery_loss",
                "Head lost in the delivery valve and pipe.",
                unit="m",
                symbol="h_f",
                required=False,
                default=0.0,
                default_reason="neglected",
                hard_min=0.0,
            ),
            Param(
                "pipe_length", "Length of the drive pipe.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pipe_diameter",
                "Inner diameter of the drive pipe.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steady_velocity",
                "Velocity in the drive pipe when the waste valve is held open.",
                unit="m/s",
                symbol="c_M",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "closing_velocity",
                "Velocity at which the waste valve closes.",
                unit="m/s",
                symbol="c_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wave_speed",
                "Speed of pressure waves in the drive pipe.",
                unit="m/s",
                symbol="a",
                required=False,
                default=1300.0,
                default_reason="steel pipe full of water",
                hard_min=50.0,
                hard_max=2000.0,
            ),
            Param(
                "other_time",
                "Time of a cycle for recoil and valve movement.",
                unit="s",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="neglected",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("delivered_flow", "Water that is lifted.", "L/min", "q"),
            Output("daily_volume", "The same per day.", "m**3", "V_d"),
            Output("waste_flow", "Water that is spilled at the waste valve.", "L/min", "Q_w"),
            Output("supply_flow", "Water that the source must give.", "L/min", "Q_s"),
            Output("efficiency", "Energy of the lifted water over the energy of all water from the source.", "1", "η"),
            Output("rankine_efficiency", "Efficiency counted from the supply level: q·(h − H)/(Q_w·H).", "1", "η_R"),
            Output(
                "acceleration_efficiency",
                "Kinetic energy at the closure over the energy spent to reach it.",
                "1",
                "η_a",
            ),
            Output("acceleration_time", "Time to speed up.", "s", "t_a"),
            Output("delivery_time", "Time during which water is lifted.", "s", "t_d"),
            Output("beats", "Strokes per minute.", "1/min", "n"),
            Output("delivery_steps", "Number of pressure waves that deliver water.", "1", "k"),
            Output("joukowsky_velocity", "Velocity change that just opens the delivery valve.", "m/s", "c_J"),
        ),
        formulas=(
            "t_a = L·c_M/(2·g·H)·ln[(1 + λ)/(1 − λ)], λ = c_p/c_M",
            "V_w = A·L·c_M²/(2·g·H)·ln[1/(1 − λ²)]",
            "c_J = g·(h + h_f − H)/a, k = ⌊(c_p/c_J + 1)/2⌋",
            "t_d = 2·k·L/a, V_q = A·t_d·(c_p − k·c_J)",
            "q = V_q/(t_a + t_d + t_r), η = V_q·h/[(V_w + V_q)·H]",
        ),
        assumptions=(
            "The loss in the drive pipe and at the open waste valve grows with the square of the velocity.",
            "The waste valve closes at once.",
            "Friction in the drive pipe is neglected during the short delivery.",
        ),
        limitations=(
            "Leaking valves, a waste valve that closes slowly and an air vessel without air lower the output.",
            "The recoil that opens the waste valve again is only counted by its time.",
            "Plastic drive pipes have much lower wave speeds: enter them.",
        ),
        sources=(RAM_CYCLE,),
        related=(
            "mechanical/P-336",
            "mechanical/Q-4208",
            "mechanical/F-6108",
        ),
        formula=_formula,
    )
)
