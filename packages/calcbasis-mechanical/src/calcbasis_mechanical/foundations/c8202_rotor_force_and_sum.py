"""mechanical/C-8202 — Vibration force at another speed and sum of several forces (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8202"
_SUMS = (("displacements", "displacement"), ("velocities", "velocity"), ("member_forces", "member_force"))


def _formula(v, ctx):
    speed, other = v["speed"], v["other_speed"]
    result = {}
    if v["forces"]:
        if speed is None or other is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: forces need speed and other_speed.",
                hint="Give the operating speed and the speed you want the force for.",
            )
        share = (other / speed) ** 2
        forces = [r["force"] * share for r in v["forces"]]
        result = {
            "speed_factor": share,
            "largest_force": max(forces),
            "force_sum": sum(forces),
            "first_force": forces[0],
        }
        if not 0.75 * (1.0 - 1e-9) <= other / speed <= 1.25 * (1.0 + 1e-9):
            ctx.warn(
                "outside_sweep",
                "The speed is outside 0.75 to 1.25 times the operating speed. The standard looks for the largest vibration inside this range.",
            )
    for table, name in _SUMS:
        if v[table]:
            values = [r["value"] for r in v[table]]
            total = math.sqrt(sum(x * x for x in values))
            result[name] = total
            result[f"{name}_share"] = 100.0 * max(values) / total if total > 0.0 else 100.0
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: nothing to calculate.",
            hint="Give forces, displacements, velocities or member_forces.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Vibration force at another speed and sum of several forces (GB 50040)",
        version="1.0.0",
        summary="Vibration force of a rotary machine at any speed on the way up to full speed, and the joint displacement, velocity or member force from several vibration forces, to GB 50040-2020, 4.1.7, 4.1.8, 4.1.17 and 4.2.8.",
        keywords=(
            "机器升速时的扰力",
            "扰力随转速变化",
            "shaking force while a rotor speeds up",
            "vibration force",
            "rotor speed",
            "start-up",
            "square root of sum of squares",
            "combined displacement",
            "turbine",
            "compressor",
            "frequency sweep",
            "GB 50040",
            "扰力换算",
            "任意转速",
            "振动位移组合",
            "平方和开方",
            "振动速度",
            "动内力组合",
            "扫频",
        ),
        inputs=(
            positive("speed", "Operating speed.", "rpm", "n", False),
            positive("other_speed", "Speed that you want the forces for.", "rpm", "n_0", False),
            Param(
                "forces",
                "Vibration forces at the operating speed.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(Param("force", "Amplitude of the force.", unit="kN", symbol="F_gi", hard_min=0.0),),
            ),
            Param(
                "displacements",
                "Displacements of one point, one row for each force.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(Param("value", "Amplitude from this force alone.", unit="um", symbol="u_ik", hard_min=0.0),),
            ),
            Param(
                "velocities",
                "Velocities of one point, one row for each group of forces.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(Param("value", "Amplitude from this group alone.", unit="mm/s", symbol="v_i", hard_min=0.0),),
            ),
            Param(
                "member_forces",
                "Dynamic force in one member, one row for each vibration force.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "value",
                        "Force in the member from this vibration force alone.",
                        unit="kN",
                        symbol="S_ik",
                        hard_min=0.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("speed_factor", "Factor on the forces.", "1", "k_n"),
            Output("largest_force", "Largest force at the other speed.", "kN", "F_0max"),
            Output("force_sum", "Sum of the forces at the other speed.", "kN", "ΣF_0"),
            Output("first_force", "Force of the first row at the other speed.", "kN", "F_01"),
            Output("displacement", "Joint displacement of the point.", "um", "u_i"),
            Output("displacement_share", "Largest part over the joint displacement.", "percent", "η_u"),
            Output("velocity", "Joint velocity of the point.", "mm/s", "v"),
            Output("velocity_share", "Largest part over the joint velocity.", "percent", "η_v"),
            Output("member_force", "Joint dynamic force in the member.", "kN", "S_i"),
            Output("member_force_share", "Largest part over the joint force.", "percent", "η_S"),
        ),
        formulas=(
            "F_0i = F_gi·(n_0/n)²",
            "u_i = √(Σ u_ik²)",
            "v = √(Σ v_i²)",
            "S_i = √(Σ S_ik²)",
        ),
        assumptions=(
            "The rotors run without a fixed phase to each other, so their effects add as squares.",
            "The force grows with the square of the speed, as for a rotor that is out of balance.",
        ),
        limitations=(
            SCOPE,
            "Forces with a known phase, such as two cranks of one shaft, add as in C-8104.",
            "For the strength of the frame the standard takes 4 times the vibration force of the displacement check (4.1.10).",
        ),
        sources=(
            gb50040(
                "4.1.7, 4.1.8, 4.1.10, 4.1.16, 4.1.17 and 4.2.8",
                "Force at any speed and joint effect of several forces.",
            ),
        ),
        related=(
            "mechanical/C-8104",
            "mechanical/C-8203",
            "mechanical/C-8204",
            "mechanical/C-8116",
        ),
        formula=_formula,
    )
)
