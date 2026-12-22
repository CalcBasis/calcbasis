"""mechanical/M-7309 — flywheel for a wanted evenness of speed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._motion import RPM

CALC_ID = "mechanical/M-7309"

FLUCTUATION = Source(
    title="Energy that a flywheel takes up and gives back in one cycle",
    license_status="own_derivation",
    note="The torque above and below its mean value speeds the machine up and slows it down. The largest difference of the "
    "stored energy is ΔE = J·(ω_max² − ω_min²)/2 = J·δ·ω_m² with the mean speed (ω_max + ω_min)/2.",
)


def _swing(rows) -> tuple[float, float, float]:
    """Mean torque, energy swing and length of the cycle; torque changes evenly between the rows."""
    turn = [math.radians(row["angle"]) for row in rows]
    torque = [row["torque"] for row in rows]
    length = turn[-1] - turn[0]
    pairs = list(zip(turn, turn[1:], torque, torque[1:], strict=False))
    mean = sum((b - a) * (p + q) / 2.0 for a, b, p, q in pairs) / length
    energy, levels = 0.0, [0.0]
    for a, b, p, q in pairs:
        p, q = p - mean, q - mean
        if p * q < 0.0:
            levels.append(energy + p / 2.0 * (b - a) * p / (p - q))
        energy += (b - a) * (p + q) / 2.0
        levels.append(energy)
    return mean, max(levels) - min(levels), length


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "energy_fluctuation", "torque_diagram")
    omega = v["mean_speed"] * RPM
    result = {}
    if given == "torque_diagram":
        rows = v["torque_diagram"]
        if len(rows) < 2 or any(b["angle"] <= a["angle"] for a, b in zip(rows, rows[1:], strict=False)):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the angles of the torque diagram have to rise from row to row.",
                hint="Give one full cycle, for example from 0° to 360°. For a sudden change use two angles close together.",
            )
        mean, energy, length = _swing(rows)
        if energy <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the torque is constant, so there is nothing to even out.",
                hint="Check the torque diagram.",
            )
        result["mean_torque"] = mean
        result["mean_power"] = mean * omega / 1000.0
        if mean != 0.0:
            result["energy_coefficient"] = energy / abs(mean * length)
        if abs(rows[0]["torque"] - rows[-1]["torque"]) > 1e-6 * max(abs(row["torque"]) for row in rows):
            ctx.warn("open_cycle", "First and last torque differ. Check that the diagram covers one full cycle.")
    else:
        energy = 1000.0 * v["energy_fluctuation"]
    present = v["present_inertia"]
    exactly_one(CALC_ID, v, "speed_fluctuation", "flywheel_inertia")
    if v["speed_fluctuation"] is not None:
        delta = v["speed_fluctuation"]
        total = energy / (delta * omega**2)
        wheel = max(total - present, 0.0)
        if wheel == 0.0:
            ctx.warn("no_flywheel_needed", "The parts that turn already are heavy enough.")
            total = present
            delta = energy / (total * omega**2)
    else:
        wheel = v["flywheel_inertia"]
        total = wheel + present
        delta = energy / (total * omega**2)
    if delta >= 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this inertia the machine stops within the cycle.",
            hint="Use a larger flywheel_inertia.",
        )
    if delta > 0.2:
        ctx.warn("uneven", "The speed changes by more than 20 %. The torques then no longer keep to the given diagram.")
    result.update(
        inertia_needed=wheel,
        total_inertia=total,
        fluctuation=delta,
        energy_swing=energy / 1000.0,
        highest_speed=v["mean_speed"] * (1.0 + delta / 2.0),
        lowest_speed=v["mean_speed"] * (1.0 - delta / 2.0),
        stored_energy=total * omega**2 / 2000.0,
        flywheel_effect=4.0 * wheel,
    )
    if v["rim_diameter"] is not None:
        result["rim_mass"] = 4.0 * wheel / (v["rim_diameter"] / 1000.0) ** 2
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Flywheel inertia from speed fluctuation",
        version="1.0.0",
        summary=(
            "Inertia of a flywheel that keeps the speed of an engine, press or pump even, from the energy swing or directly from a "
            "torque diagram."
        ),
        keywords=(
            "flywheel sizing",
            "coefficient of speed fluctuation",
            "energy fluctuation",
            "torque diagram",
            "turning moment diagram",
            "飞轮设计",
            "速度不均匀系数",
            "飞轮转动惯量",
            "盈亏功",
            "速度波动",
        ),
        inputs=(
            positive("mean_speed", "Mean speed of the flywheel.", "rpm", "n_m"),
            Param(
                "speed_fluctuation",
                "Allowed fluctuation, highest less lowest speed over mean speed. Give this or flywheel_inertia.",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("flywheel_inertia", "Inertia of a given flywheel.", "kg*m**2", "J_F", required=False),
            positive(
                "energy_fluctuation",
                "Largest energy swing in a cycle. Give this or torque_diagram.",
                "kJ",
                "ΔE",
                required=False,
            ),
            Param(
                "torque_diagram",
                "Torque on the shaft of the flywheel over one cycle, driving less load torque or only the uneven one of both. The "
                "other one is taken as constant.",
                kind="table",
                required=False,
                min_rows=2,
                max_rows=200,
                fields=(
                    Param("angle", "Angle of the shaft.", unit="deg", symbol="φ_j"),
                    Param("torque", "Torque.", unit="N*m", symbol="T_j"),
                ),
            ),
            Param(
                "present_inertia",
                "Inertia that turns with the flywheel already, such as motor and gears.",
                unit="kg*m**2",
                symbol="J_0",
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            positive("rim_diameter", "Mean diameter of a thin rim, for its mass.", "mm", "D", required=False),
        ),
        outputs=(
            Output("inertia_needed", "Inertia of the flywheel.", "kg*m**2", "J_F"),
            Output("fluctuation", "Fluctuation of the speed.", "1", "δ"),
            Output("highest_speed", "Highest speed.", "rpm", "n_max"),
            Output("lowest_speed", "Lowest speed.", "rpm", "n_min"),
            Output("energy_swing", "Largest energy swing in a cycle.", "kJ", "ΔE"),
            Output("mean_torque", "Mean torque of the diagram.", "N*m", "T_m"),
            Output("mean_power", "Mean power of the diagram.", "kW", "P_m"),
            Output("energy_coefficient", "Energy swing over the work of one cycle.", "1", "k_E"),
            Output("total_inertia", "Inertia with the parts that turn already.", "kg*m**2", "J"),
            Output("stored_energy", "Energy stored at the mean speed.", "kJ", "E"),
            Output("flywheel_effect", "GD², four times the inertia of the flywheel.", "kg*m**2", "GD²"),
            Output("rim_mass", "Mass of a thin rim with this inertia.", "kg", "m"),
        ),
        formulas=(
            "J = ΔE/(δ·ω_m²), J_F = J − J_0, ω_m = π·n_m/30",
            "T_m = ∫ T dφ/φ_0 over the cycle φ_0, k_E = ΔE/(T_m·φ_0)",
            "ΔE = max − min of ∫ (T − T_m) dφ",
            "n_max = n_m·(1 + δ/2), n_min = n_m·(1 − δ/2)",
            "m = 4·J_F/D², GD² = 4·J_F, E = J·ω_m²/2",
        ),
        assumptions=(
            "Steady running, a stiff shaft and a torque that depends on the angle only.",
            "Between two rows of the diagram the torque changes evenly.",
        ),
        limitations=(
            "A flywheel evens out the speed within a cycle, not slow changes of load; these need a governor.",
            "Check the stress of the rim with mechanical/M-7310.",
        ),
        sources=(FLUCTUATION,),
        related=("mechanical/M-7301", "mechanical/M-7310", "mechanical/M-7311"),
        formula=_formula,
    )
)
