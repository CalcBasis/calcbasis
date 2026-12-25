"""mechanical/Q-7307 — rotating stall: frequency on the blades and resonance."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ROTATING_STALL

CALC_ID = "mechanical/Q-7307"


def _formula(v, ctx):
    turns = v["speed"] / 60.0
    ratio, zones = v["speed_ratio"], v["zones"]
    if not 0.10 - 1e-9 <= ratio <= 0.85 + 1e-9:
        ctx.warn("unusual_speed", "The source saw stall zones turn at 10 to 85 % of the rotor speed.")
    on_rotor = zones * (1.0 - ratio)
    out = {
        "stall_speed": ratio * v["speed"],
        "stator_frequency": zones * ratio * turns,
        "rotor_frequency": on_rotor * turns,
        "rotor_second": 2.0 * on_rotor * turns,
        "rotor_third": 3.0 * on_rotor * turns,
    }
    if v["blade_frequency"] is not None:
        per_turn = on_rotor if v["blade"] == "rotor" else zones * ratio
        meets = [60.0 * v["blade_frequency"] / (k * per_turn) for k in (1, 2, 3)]
        out |= dict(zip(("resonance_first", "resonance_second", "resonance_third"), meets, strict=True))
        out["margin"] = min(abs(v["speed"] / m - 1.0) for m in meets)
        if out["margin"] < v["needed_margin"] * (1.0 - 1e-9):
            ctx.warn(
                "near_resonance", "The stall frequency or a harmonic is close to the natural frequency of the blade."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rotating stall: frequency on the blades and resonance",
        version="1.0.0",
        summary="Frequency with which the zones of a rotating stall strike the rotor and stator blades of an axial compressor or fan, their first two harmonics, and the speeds at which they meet the natural frequency of a blade.",
        keywords=(
            "rotating stall",
            "stall zones",
            "blade vibration",
            "resonance",
            "axial compressor",
            "harmonics",
            "旋转失速",
            "失速团",
            "叶片振动",
            "共振",
            "轴流压缩机",
            "谐波",
        ),
        inputs=(
            Param("speed", "Speed of the rotor.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param("zones", "Number of stall zones.", symbol="z", hard_min=1.0, hard_max=20.0, whole=True),
            Param(
                "speed_ratio",
                "Speed of the stall zones over the speed of the rotor, both seen from the casing.",
                symbol="r_s",
                hard_min=0.01,
                hard_max=0.99,
            ),
            Param(
                "blade_frequency",
                "Natural frequency of the blade.",
                unit="Hz",
                symbol="f_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "blade",
                "Row to which the natural frequency belongs.",
                kind="choice",
                choices=("rotor", "stator"),
                required=False,
                default="rotor",
                default_reason="rotor blade",
            ),
            Param(
                "needed_margin",
                "Least distance from resonance that is wanted.",
                symbol="m_z",
                required=False,
                default=0.1,
                default_reason="value to be set by the designer",
                hard_min=0.0,
                hard_max=0.5,
            ),
        ),
        outputs=(
            Output("stall_speed", "Speed of the stall zones seen from the casing.", "rpm", "n_s"),
            Output("stator_frequency", "Frequency on the stator blades and on a probe in the casing.", "Hz", "f_s"),
            Output("rotor_frequency", "Frequency on the rotor blades.", "Hz", "f_r"),
            Output("rotor_second", "Its first harmonic.", "Hz", "f_r2"),
            Output("rotor_third", "Its second harmonic.", "Hz", "f_r3"),
            Output("resonance_first", "Rotor speed at which the fundamental meets the blade.", "rpm", "n_1"),
            Output("resonance_second", "Rotor speed for the first harmonic.", "rpm", "n_2"),
            Output("resonance_third", "Rotor speed for the second harmonic.", "rpm", "n_3"),
            Output("margin", "Distance of the running speed from the nearest of the three.", "1", "m"),
        ),
        formulas=(
            "n_s = r_s·n, f_s = z·n_s, f_r = z·(n − n_s)",
            "f_r2 = 2·f_r, f_r3 = 3·f_r",
            "n_k = f_b/[k·z·(1 − r_s)] for a rotor, f_b/(k·z·r_s) for a stator",
            "m = min|n/n_k − 1|",
        ),
        assumptions=(
            "The zones are alike, evenly spaced and turn in the direction of the rotor at one speed.",
            "The natural frequency of the blade does not change with the speed.",
        ),
        limitations=(
            "Number and speed of the zones cannot be predicted here; take them from tests or try the range of the source.",
            "The amplitude of the vibration and the stress are not calculated.",
            "Several patterns can follow each other as the flow falls: check each.",
        ),
        sources=(ROTATING_STALL,),
        related=(
            "mechanical/Q-7203",
            "mechanical/Q-7304",
            "mechanical/Q-9002",
        ),
        formula=_formula,
    )
)
