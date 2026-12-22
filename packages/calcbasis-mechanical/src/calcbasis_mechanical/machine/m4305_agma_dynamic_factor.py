"""mechanical/M-4305 — AGMA dynamic factor of gears."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._agma import QUALITY, SHIGLEY, dynamic
from ._strength import optional

CALC_ID = "mechanical/M-4305"


def _formula(v, ctx):
    speed = v["pitch_line_velocity"]
    if speed is None:
        if v["pitch_diameter"] is None or v["rotational_speed"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the pitch line speed is not known.",
                hint="Give pitch_line_velocity, or pitch_diameter together with rotational_speed.",
            )
        speed = math.pi * v["pitch_diameter"] * v["rotational_speed"] / 60000.0
    elif v["pitch_diameter"] is not None or v["rotational_speed"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: the pitch line speed is given twice.",
            hint="Give either pitch_line_velocity or pitch_diameter with rotational_speed.",
        )
    b, a, factor, limit = dynamic(v["quality_number"], speed)
    if speed > limit * (1.0 + 1e-12):
        ctx.warn(
            "above_speed_limit",
            f"The curve of this quality ends at {limit:.4g} m/s; the teeth run at {speed:.4g} m/s. Choose a better quality.",
        )
    out = {
        "dynamic_factor": factor,
        "speed": speed,
        "speed_limit": limit,
        "exponent": b,
        "constant": a,
    }
    if v["tangential_force"] is not None:
        out["dynamic_force"] = factor * v["tangential_force"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="AGMA dynamic factor of gears",
        version="1.0.0",
        summary="Dynamic factor K_v from the AGMA quality number and the pitch line speed, with the highest speed for that quality.",
        keywords=(
            "AGMA dynamic factor",
            "Kv factor gear",
            "quality number Qv",
            "transmission accuracy",
            "pitch line velocity",
            "gear quality speed limit",
            "AGMA 动载系数",
            "齿轮动载系数",
            "精度等级 Qv",
            "节线速度",
        ),
        inputs=(
            QUALITY,
            optional("pitch_line_velocity", "Speed of the teeth at the pitch circle.", "m/s", "V"),
            optional("pitch_diameter", "Pitch diameter of one gear.", "mm", "d"),
            optional("rotational_speed", "Speed of the same gear.", "rpm", "n"),
            optional("tangential_force", "Tangential force at the pitch circle.", "kN", "W_t"),
        ),
        outputs=(
            Output("dynamic_factor", "Dynamic factor.", "1", "K_v"),
            Output("speed", "Pitch line speed.", "m/s", "V"),
            Output("speed_limit", "Highest pitch line speed for this quality.", "m/s", "V_max"),
            Output("dynamic_force", "Tangential force times the dynamic factor.", "kN", "W_d"),
            Output("exponent", "Exponent of the curve.", "1", "B", intermediate=True),
            Output("constant", "Constant of the curve.", "1", "A", intermediate=True),
        ),
        formulas=(
            "V = π·d·n/60000",
            "B = 0.25·(12 − Q_v)^(2/3), A = 50 + 56·(1 − B)",
            "K_v = [(A + √(196.85·V))/A]^B",
            "V_max = [A + (Q_v − 3)]²/196.85",
            "W_d = K_v·W_t",
        ),
        assumptions=("V in m/s; 1 m/s is 196.85 ft/min, the unit of the original equation.",),
        limitations=(
            "Resonance of the gear pair is not covered; keep the tooth frequency away from it.",
            "Newer AGMA documents grade the accuracy the other way round (A_v, a smaller number is better). Use Q_v here.",
        ),
        sources=(SHIGLEY,),
        related=("mechanical/M-4306", "mechanical/M-4309", "mechanical/M-4412"),
        formula=_formula,
    )
)
