"""mechanical/Q-4004 — rod load and crank torque of a plunger pump."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KINEMATICS, circle

CALC_ID = "mechanical/Q-4004"


def _formula(v, ctx):
    n, lam, high, low = round(v["cylinders"]), v["rod_ratio"], v["discharge_pressure"], v["suction_pressure"]
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the discharge pressure must be above the suction pressure.",
            hint="Give both as gauge pressures.",
        )
    area = 1e6 * circle(v["plunger_diameter"])  # mm²
    load = high * area / 1000.0
    lever = area * v["stroke"] / 2000.0  # N·m per MPa
    steps = 720 * n
    torques = []
    for j in range(720):
        total = 0.0
        for i in range(n):
            a = 2.0 * math.pi * ((j + 720 * i) % steps) / steps
            s, c = math.sin(a), math.cos(a)
            total += (high if s > 0.0 else low) * s * (1.0 + lam * c / math.sqrt(1.0 - (lam * s) ** 2))
        torques.append(lever * total)
    mean = (high - low) * lever * n / math.pi
    tilt = math.sqrt(1.0 - lam * lam)
    out = {
        "plunger_load": load,
        "connecting_rod_load": load / tilt,
        "side_force": load * lam / tilt,
        "mean_torque": mean,
        "largest_torque": max(torques),
        "least_torque": min(torques),
        "torque_ratio": max(torques) / mean,
        "shaft_power": mean * v["speed"] * math.pi / 30000.0 / v["mechanical_efficiency"],
    }
    if v["allowed_rod_load"] is not None:
        out["use"] = load / v["allowed_rod_load"]
        if out["use"] > 1.0:
            ctx.warn("overload", "The plunger load exceeds the allowed one.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rod load and crank torque of a plunger pump",
        version="1.0.0",
        summary="Load on plunger, connecting rod and crosshead of a single acting pump, its crank torque over the turn with largest, least and mean value, and the power at the shaft.",
        keywords=(
            "plunger load",
            "crankshaft torque pump",
            "triplex pump rod load",
            "crosshead side force",
            "柱塞力",
            "连杆力",
            "曲轴扭矩",
            "三缸泵扭矩",
        ),
        inputs=(
            Param(
                "cylinders",
                "Number of plungers, evenly spaced on the crankshaft, single acting.",
                symbol="n",
                hard_min=1.0,
                whole=True,
                hard_max=12.0,
            ),
            Param(
                "plunger_diameter",
                "Diameter of the plunger.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("stroke", "Stroke.", unit="mm", symbol="s", hard_min=0.0, hard_min_exclusive=True),
            Param("speed", "Speed of the crankshaft.", unit="rpm", symbol="N", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rod_ratio",
                "Crank radius over the length of the connecting rod.",
                symbol="λ",
                required=False,
                default=0.0,
                default_reason="long rod, sine motion",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "discharge_pressure",
                "Gauge pressure in the cylinder during discharge.",
                unit="MPa",
                symbol="p_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_pressure",
                "Gauge pressure in the cylinder during suction.",
                unit="MPa",
                symbol="p_1",
                required=False,
                default=0.0,
                default_reason="atmospheric pressure",
                hard_min=0.0,
            ),
            Param(
                "mechanical_efficiency",
                "Mechanical efficiency of the pump.",
                symbol="η_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "allowed_rod_load",
                "Plunger load that the maker allows.",
                unit="kN",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("plunger_load", "Load on the plunger during discharge.", "kN", "F"),
            Output("connecting_rod_load", "Largest load along the connecting rod.", "kN", "F_c"),
            Output("side_force", "Largest side force on the crosshead.", "kN", "F_s"),
            Output("mean_torque", "Mean torque of the liquid on the crankshaft.", "N*m", "T_m"),
            Output("largest_torque", "Largest torque of the liquid.", "N*m", "T_max"),
            Output("least_torque", "Least torque of the liquid; negative when it drives the shaft.", "N*m", "T_min"),
            Output("torque_ratio", "Largest over mean torque.", "1", "k_T"),
            Output("shaft_power", "Power at the crankshaft with friction.", "kW", "P"),
            Output("use", "Plunger load over the load allowed.", "1", "n_u"),
        ),
        formulas=(
            "F = p_2·π·d²/4",
            "F_c = F/√(1 − λ²), F_s = F·λ/√(1 − λ²)",
            "T(φ) = (π·d²/4)·(s/2)·Σ_j p_j·x'(φ_j), x' = sin φ + λ·sin φ·cos φ/√(1 − λ²·sin² φ)",
            "T_m = (p_2 − p_1)·(π·d²/4)·s·n/(2·π), P = 2·π·N·T_m/η_m",
        ),
        assumptions=(
            "The pressure in the cylinder changes at once at the dead centres.",
            "Atmospheric pressure acts on the back of the plunger.",
            "Friction only enters the shaft power, not the loads.",
            "The largest and least torque are read at steps of half a degree over the number of plungers.",
        ),
        limitations=(
            "Inertia of plungers and rods is not counted; it matters at high speed and low pressure.",
            "Bearings and crankshaft need the loads of all cranks together with a stress analysis.",
        ),
        sources=(KINEMATICS,),
        related=(
            "mechanical/Q-4001",
            "mechanical/Q-4003",
            "mechanical/Q-4005",
            "mechanical/M-8104",
        ),
        formula=_formula,
    )
)
