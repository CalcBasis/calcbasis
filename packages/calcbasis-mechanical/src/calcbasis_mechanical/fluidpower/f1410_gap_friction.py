"""mechanical/F-1410 — viscous friction in an oil film."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._oil import NPTEL_FILM, VISCOSITY, positive

CALC_ID = "mechanical/F-1410"


def _need(v, name: str, shape: str) -> float:
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {shape} needs {name}.",
            hint="sliding_piston: length and speed. rotating_shaft: length and rotational_speed. "
            "rotating_disc: inner_diameter and rotational_speed.",
        )
    return v[name]


def _formula(v, ctx):
    shape, d, gap = v["gap_shape"], v["diameter"] / 1000.0, v["gap"] / 1e6
    mu, dp = v["dynamic_viscosity"] / 1000.0, v["pressure_difference"]
    if shape == "rotating_disc":
        omega = 2.0 * math.pi * _need(v, "rotational_speed", shape) / 60.0
        inner = _need(v, "inner_diameter", shape) / 1000.0
        if inner >= d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the inner diameter must be smaller than the outer one. No result is returned.",
                hint="Use 0 for a full disc.",
            )
        torque = math.pi * mu * omega * (d**4 - inner**4) / (32.0 * gap)
        return {"friction_torque": torque, "power_loss": torque * omega, "largest_shear_rate": omega * d / 2.0 / gap}
    length = _need(v, "length", shape) / 1000.0
    if shape == "sliding_piston":
        speed = _need(v, "speed", shape)
    else:
        speed = math.pi * d * _need(v, "rotational_speed", shape) / 60.0
    force = mu * math.pi * d * length * speed / gap
    out = {"friction_force": force, "power_loss": force * speed, "largest_shear_rate": speed / gap}
    if shape == "rotating_shaft":
        out["friction_torque"] = force * d / 2.0
    if dp is not None:
        out["leakage_loss"] = math.pi * d * gap**3 * (dp * 1e5) ** 2 / (12.0 * mu * length)
        out["best_gap"] = 1e6 * math.sqrt(2.0 * mu * length * speed / (dp * 1e5))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Viscous friction and power loss of an oil gap, with the best clearance",
        version="1.0.0",
        summary=(
            "Drag of the oil film between a sliding piston, a turning shaft or a turning disc and its housing: "
            "force or torque, power loss, and the clearance at which friction and leakage loss together are "
            "smallest."
        ),
        keywords=(
            "viscous friction",
            "oil film drag",
            "Petroff",
            "shear loss",
            "optimum clearance",
            "piston friction",
            "churning gap loss",
            "粘性摩擦",
            "油膜摩擦力",
            "剪切功率损失",
            "最佳间隙",
            "缝隙摩擦",
        ),
        inputs=(
            Param(
                "gap_shape",
                "sliding_piston: a piston moves along its bore. rotating_shaft: a shaft or spool turns in "
                "its bore. rotating_disc: a flat ring turns in front of a flat face.",
                kind="choice",
                choices=("sliding_piston", "rotating_shaft", "rotating_disc"),
            ),
            positive("diameter", "Diameter of piston or shaft, or outer diameter of the disc.", "mm", "d"),
            positive("gap", "Gap on one side, half of the clearance on the diameter.", "um", "h"),
            VISCOSITY,
            positive("length", "Length of the gap, for piston and shaft.", "mm", "l", required=False),
            Param(
                "inner_diameter",
                "Inner diameter of the disc face; 0 for a full disc.",
                unit="mm",
                symbol="d_i",
                required=False,
                hard_min=0.0,
            ),
            Param("speed", "Speed of the piston.", unit="m/s", symbol="v", required=False, hard_min=0.0),
            Param("rotational_speed", "Speed of shaft or disc.", unit="rpm", symbol="n", required=False, hard_min=0.0),
            positive(
                "pressure_difference",
                "Pressure difference along the gap, to get the leakage loss and the best gap of piston or shaft.",
                "bar",
                "Δp",
                required=False,
            ),
        ),
        outputs=(
            Output("friction_force", "Friction force at the surface.", "N", "F_f"),
            Output("friction_torque", "Friction torque.", "N*m", "T_f"),
            Output("power_loss", "Power lost by friction.", "W", "P_f"),
            Output("leakage_loss", "Power lost by leakage through the centred gap.", "W", "P_L"),
            Output("best_gap", "Gap with the smallest sum of both losses.", "um", "h_b"),
            Output("largest_shear_rate", "Largest shear rate in the film.", "1/s", "γ", intermediate=True),
        ),
        formulas=(
            "piston: F_f = μ·π·d·l·v/h, P_f = F_f·v",
            "shaft: v = π·d·n, F_f = μ·π·d·l·v/h, T_f = F_f·d/2",
            "disc: T_f = μ·π·2·π·n·(d⁴ − d_i⁴)/(32·h), P_f = 2·π·n·T_f",
            "P_L = π·d·h³·Δp²/(12·μ·l)",
            "h_b = √(2·μ·l·v/Δp)",
        ),
        assumptions=(
            ("Even, thin film without metal contact; piston or shaft runs in the middle of its bore."),
            ("The oil keeps its viscosity: take the value at the temperature of the film, not of the tank."),
        ),
        limitations=(
            (
                "The film heats up by its own friction, which lowers viscosity and friction; repeat with the new "
                "viscosity."
            ),
            ("An off-centre piston leaks up to 2.5 times as much; its best gap is smaller."),
        ),
        sources=(NPTEL_FILM,),
        related=(
            "mechanical/F-1406",
            "mechanical/F-1405",
            "mechanical/F-1408",
            "mechanical/F-1105",
        ),
        formula=_formula,
    )
)
