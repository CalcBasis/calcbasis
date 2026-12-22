"""mechanical/M-2110 — torsional natural frequencies of a chain of many inertias (Holzer model)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._vibration import NEAR, OPERATING_SPEED, rpm

CALC_ID = "mechanical/M-2110"

CHAIN = Source(
    title="Free torsional vibration of a chain of inertias (Holzer model)",
    license_status="own_derivation",
    note="Equations of motion J_i·φ_i'' = k_(i−1)·(φ_(i−1) − φ_i) − k_i·(φ_i − φ_(i+1)) with free ends. The number of "
    "frequencies below a trial value is counted from the signs in the elimination of the matrix (Sturm sequence), "
    "and each frequency is closed in by bisection. The mode shape follows from the torque balance from rotor to "
    "rotor, as in Holzer's table.",
)


def _count(squares: float, inertia: list[float], stiffness: list[float]) -> int:
    """How many ω² of the chain lie below ``squares``."""
    below, pivot = 0, 1.0
    for i, j in enumerate(inertia):
        left = stiffness[i - 1] if i else 0.0
        right = stiffness[i] if i < len(stiffness) else 0.0
        pivot = (left + right) / j - squares - (left * left / (j * inertia[i - 1] * pivot) if i else 0.0)
        if pivot == 0.0:
            pivot = -1e-300
        below += pivot < 0.0
    return below


def natural_squares(inertia: list[float], stiffness: list[float]) -> list[float]:
    """All ω² above zero, in rising order."""
    top = 2.0 * max(
        ((stiffness[i - 1] if i else 0.0) + (stiffness[i] if i < len(stiffness) else 0.0)) / j
        for i, j in enumerate(inertia)
    )
    found = []
    for order in range(1, len(inertia)):
        low, high = 0.0, top * (1.0 + 1e-9)
        for _ in range(200):
            middle = 0.5 * (low + high)
            if middle in (low, high):
                break
            low, high = (low, middle) if _count(middle, inertia, stiffness) > order else (middle, high)
        found.append(0.5 * (low + high))
    return found


def _formula(v, ctx):
    rows = v["rotors"]
    for number, row in enumerate(rows[:-1], 1):
        if row["stiffness"] <= 0.0:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: row {number} has no stiffness to the next rotor.",
                hint="Give the stiffness between each rotor and the next; only the last row goes without. Join rotors "
                "that are rigidly connected into one row, see mechanical/M-2111.",
            )
    inertia = [row["inertia"] * row["speed_ratio"] ** 2 for row in rows]
    stiffness = [row["stiffness"] * row["speed_ratio"] ** 2 for row in rows[:-1]]
    squares = natural_squares(inertia, stiffness)
    order = v["excitation_order"]
    speeds = [rpm(math.sqrt(x)) / order for x in squares]
    names = ("first", "second", "third")
    out = {f"{name}_natural_frequency": math.sqrt(x) / (2.0 * math.pi) for name, x in zip(names, squares, strict=False)}
    out |= {f"{name}_resonance_speed": n for name, n in zip(names, speeds, strict=False)}
    # first mode, referred to the reference shaft, from the torque balance
    amplitude, torque, torques = 1.0, 0.0, []
    for j, k in zip(inertia, stiffness, strict=False):
        torque += squares[0] * j * amplitude
        torques.append(abs(torque) / rows[len(torques)]["speed_ratio"])
        amplitude -= torque / k
    out["most_loaded_shaft"] = float(torques.index(max(torques)) + 1)
    out["last_amplitude_ratio"] = amplitude * rows[-1]["speed_ratio"] / rows[0]["speed_ratio"]
    out["total_inertia"] = sum(inertia)
    speed = v["operating_speed"]
    if speed is not None:
        nearest = min(speeds, key=lambda value: abs(speed / value - 1.0))
        out["speed_ratio"] = speed / nearest
        if abs(speed / nearest - 1.0) <= NEAR:
            ctx.warn(
                "near_resonance",
                f"The operating speed is within 20 % of the resonance at {nearest:.4g} rpm (mode "
                f"{speeds.index(nearest) + 1}) for excitation order {order:g}.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional natural frequencies of a shaft line with many rotors",
        version="1.0.0",
        summary=(
            "First three torsional natural frequencies of a shaft line reduced to a chain of rotors joined by "
            "elastic shafts (Holzer model), also with shafts running at different speeds, the resonance speeds for an "
            "excitation order and the shaft that carries the largest torque in the first mode."
        ),
        keywords=(
            "Holzer method",
            "multi-mass torsional vibration",
            "torsional natural frequency",
            "shaft line",
            "crankshaft torsional vibration",
            "geared shafts",
            "excitation order",
            "霍尔茨法",
            "多质量扭振",
            "扭振固有频率",
            "轴系扭振",
            "多盘轴系",
            "扭转振动",
        ),
        inputs=(
            Param(
                "rotors",
                "Rotors in their order along the shaft line, one row each, with the shaft to the next rotor.",
                kind="table",
                fields=(
                    Param(
                        "inertia",
                        "Moment of inertia of the rotor.",
                        unit="kg*m**2",
                        symbol="J_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "stiffness",
                        "Torsional stiffness between this rotor and the next; not used in the last row.",
                        unit="N*m/rad",
                        symbol="k_i",
                        default=0.0,
                        default_reason="last rotor, no shaft behind it",
                        hard_min=0.0,
                    ),
                    Param(
                        "speed_ratio",
                        "Speed of this rotor and its shaft over the speed of the reference shaft.",
                        symbol="i_i",
                        default=1.0,
                        default_reason="all rotors turn at the same speed",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=2,
            ),
            Param(
                "excitation_order",
                "Excitations per revolution of the reference shaft: teeth, blades or firings.",
                symbol="h",
                default=1.0,
                default_reason="one excitation per revolution",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            OPERATING_SPEED,
        ),
        outputs=(
            Output("first_natural_frequency", "First torsional natural frequency.", "Hz", "f_1"),
            Output("second_natural_frequency", "Second natural frequency.", "Hz", "f_2"),
            Output("third_natural_frequency", "Third natural frequency.", "Hz", "f_3"),
            Output("first_resonance_speed", "Speed at which order h meets f_1.", "rpm", "n_1"),
            Output("second_resonance_speed", "Speed at which order h meets f_2.", "rpm", "n_2"),
            Output("third_resonance_speed", "Speed at which order h meets f_3.", "rpm", "n_3"),
            Output("speed_ratio", "Operating speed over the nearest resonance speed.", "1", "n/n_r"),
            Output("most_loaded_shaft", "Row of the shaft with the largest torque in the first mode.", "1"),
            Output("last_amplitude_ratio", "Amplitude of the last rotor over the first, first mode.", "1", "φ_z/φ_1"),
            Output("total_inertia", "Inertia of the whole line, on the reference shaft.", "kg*m**2", "J"),
        ),
        formulas=(
            "J_i' = J_i·i_i², k_i' = k_i·i_i²",
            "T_i = T_(i−1) + ω²·J_i'·φ_i",
            "φ_(i+1) = φ_i − T_i/k_i'",
            "T_z = 0 (free end)",
            "f = ω/(2π), n = 60·f/h",
        ),
        assumptions=(
            "The shafts have no mass and the rotors are rigid; both ends of the line are free to turn.",
            "Linear stiffness, no damping, no backlash; gear meshes are rigid.",
        ),
        limitations=(
            "A branched gear train is not a chain; reduce the side branches first.",
            "Rubber couplings stiffen with load and frequency; use their dynamic stiffness.",
            "Amplitudes and stresses at resonance are not calculated.",
        ),
        sources=(CHAIN,),
        related=("mechanical/M-2109", "mechanical/M-2111", "mechanical/M-2103"),
        formula=_formula,
    )
)
