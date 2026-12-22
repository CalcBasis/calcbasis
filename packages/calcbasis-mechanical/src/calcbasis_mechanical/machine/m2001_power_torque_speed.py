"""mechanical/M-2001 — power, torque and speed of a rotating shaft."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._shaft import nasa_rp1123

CALC_ID = "mechanical/M-2001"


def _formula(v, ctx):
    power, torque, speed = v["power"], v["torque"], v["speed"]
    given = [name for name in ("power", "torque", "speed") if v[name] is not None]
    if len(given) != 2:
        raise CalcError(
            "missing_input" if len(given) < 2 else "invalid_value",
            f"{CALC_ID}: give exactly two of power, torque and speed; {len(given)} given.",
            hint="The third one is calculated from P = T·ω.",
        )
    per_rpm = 2.0 * math.pi / 60.0
    if power is None:
        power = torque * speed * per_rpm / 1000.0
    elif torque is None:
        torque = 1000.0 * power / (speed * per_rpm)
    else:
        speed = 1000.0 * power / (torque * per_rpm)
    return {"torque": torque, "power": power, "speed": speed, "angular_velocity": speed * per_rpm}


def _input(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(
        name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Power, torque and speed of a shaft",
        version="1.0.0",
        summary=(
            "Any one of power, torque and rotational speed from the other two, P = T·ω. In kW, N·m and rpm this "
            "is T = 9550·P/n; in hp, lbf·in and rpm T = 63 025·P/n. Any units can be mixed."
        ),
        keywords=(
            "power torque speed",
            "torque from power",
            "T = 9550 P/n",
            "horsepower to torque",
            "motor torque",
            "shaft torque",
            "rpm",
            "功率扭矩转速",
            "扭矩换算",
            "电机扭矩",
            "9550",
            "转矩计算",
        ),
        inputs=(
            _input("power", "Transmitted power.", "kW", "P"),
            _input("torque", "Torque in the shaft.", "N*m", "T"),
            _input("speed", "Rotational speed.", "rpm", "n"),
        ),
        outputs=(
            Output("torque", "Torque in the shaft.", "N*m", "T"),
            Output("power", "Transmitted power.", "kW", "P"),
            Output("speed", "Rotational speed.", "rpm", "n"),
            Output("angular_velocity", "Angular velocity.", "rad/s", "ω"),
        ),
        formulas=("P = T·ω", "ω = 2π·n/60", "T [N·m] = 9549.3·P [kW]/n [rpm]"),
        assumptions=("Steady speed; the torque is the mean torque.",),
        limitations=(
            "Starting, braking and shock torques are higher than the mean; apply a service factor for design.",
            "Losses are not included: use the power at the shaft considered.",
        ),
        sources=(nasa_rp1123("Eq. (1)", "T = 9550·P/n (kW, rpm, N·m) and T = 63 025·P/n (hp, rpm, lbf·in)."),),
        related=("mechanical/M-2005", "mechanical/M-2006", "mechanical/M-2205", "mechanical/P-338"),
        formula=_formula,
    )
)
