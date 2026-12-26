"""mechanical/Z-2209 — friction coefficient and energy use of a belt conveyor from measured power."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BACK_FRICTION, G, scope_error

CALC_ID = "mechanical/Z-2209"


def _formula(v, ctx):
    if abs(v["lift"]) >= v["length"]:
        raise CalcError("invalid_value", f"{CALC_ID}: the lift is not below the length.", hint="Check the units.")
    load = v["mass_flow"] / 3.6 / v["speed"]
    level = math.sqrt(1.0 - (v["lift"] / v["length"]) ** 2)
    force = 1000.0 * v["motor_power"] * v["efficiency"] / v["speed"]
    lift = load * v["lift"] * G
    rest = force - lift - v["special_force"]
    if rest <= 0.0:
        raise scope_error(
            CALC_ID,
            "lift and special resistances already need more than the measured power.",
            "Check flow, lift, speed and power, and that all belong to the same moment.",
        )
    moved = v["carry_roller_mass"] + v["return_roller_mass"] + (2.0 * v["belt_line_mass"] + load) * level
    friction = rest / (v["secondary_factor"] * v["length"] * G * moved)
    out = {"friction": friction, "drive_force": force, "lift_force": lift, "friction_force": rest}
    if v["mass_flow"] > 0.0:
        out["energy_per_tonne"] = v["motor_power"] / v["mass_flow"]
        out["energy_per_tonne_km"] = 1000.0 * out["energy_per_tonne"] / v["length"]
    if v["yearly_hours"] is not None:
        out["yearly_energy"] = v["motor_power"] * v["yearly_hours"] / 1000.0
    if friction > 0.03:
        ctx.warn(
            "high_friction", "Above 0.030, the upper value of the code: look for dragging rollers, skirts or scrapers."
        )
    if lift > 0.8 * force:
        ctx.warn(
            "lift_dominates", "The lift takes most of the force: small errors of measurement change the result a lot."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Friction coefficient and energy use of a belt conveyor from measured power",
        version="1.0.0",
        summary="Friction coefficient of a running belt conveyor from the measured motor power, with the lift taken out, and the energy per tonne, per tonne kilometre and per year.",
        keywords=(
            "measured power",
            "artificial friction coefficient",
            "conveyor energy use",
            "kWh per tonne kilometre",
            "energy audit",
            "实测功率",
            "模拟摩擦系数",
            "反算",
            "吨公里电耗",
            "年耗电量",
        ),
        inputs=(
            Param(
                "motor_power",
                "Electrical power taken by the motors.",
                unit="kW",
                symbol="P_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of motors, converters and gears together.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("speed", "Belt speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("mass_flow", "Flow of material during the measurement.", unit="t/h", symbol="Q", hard_min=0.0),
            Param("length", "Length between the pulleys.", unit="m", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "lift",
                "Lift of the material, negative downhill.",
                unit="m",
                symbol="H",
                required=False,
                default=0.0,
                default_reason="level conveyor",
            ),
            Param(
                "belt_line_mass",
                "Mass of the belt per length.",
                unit="kg/m",
                symbol="q_B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "carry_roller_mass",
                "Rotating mass of the carrying idlers per length.",
                unit="kg/m",
                symbol="q_RO",
                hard_min=0.0,
            ),
            Param(
                "return_roller_mass",
                "Rotating mass of the return idlers per length.",
                unit="kg/m",
                symbol="q_RU",
                hard_min=0.0,
            ),
            Param(
                "secondary_factor",
                "Coefficient C for the secondary resistances, as in mechanical/Z-2101.",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            Param(
                "special_force",
                "Special resistances, for example from mechanical/Z-2108.",
                unit="N",
                symbol="F_S",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "yearly_hours",
                "Hours per year at this power.",
                unit="h",
                symbol="t_a",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("friction", "Friction coefficient of the conveyor.", "1", "f"),
            Output("drive_force", "Force at the drive pulleys.", "N", "F_U"),
            Output("lift_force", "Part of it that lifts the material.", "N", "F_St"),
            Output("friction_force", "Part that overcomes main and secondary resistances.", "N", "F_N"),
            Output("energy_per_tonne", "Electrical energy per tonne.", "kWh/t", "w_t"),
            Output("energy_per_tonne_km", "Electrical energy per tonne and kilometre.", "kWh/(t*km)", "w_tk"),
            Output("yearly_energy", "Electrical energy per year.", "MWh", "W_a"),
        ),
        formulas=(
            "F_U = P_e·η/v",
            "f = (F_U − q_G·H·g − F_S)/(C·L·g·(q_RO + q_RU + (2·q_B + q_G)·cos δ))",
            "w_t = P_e/Q, W_a = P_e·t_a",
        ),
        assumptions=(
            "Power, flow and speed were measured at the same time in steady running.",
            "The motors drive; a conveyor that brakes needs its own balance.",
        ),
        limitations=(
            "The power factor and the harmonics of a converter must be right in the reading of the power.",
            "The result is a mean over the whole conveyor. It cannot tell which part drags.",
        ),
        sources=(BACK_FRICTION,),
        related=(
            "mechanical/Z-2101",
            "mechanical/Z-2108",
            "mechanical/Z-2201",
            "mechanical/Z-1104",
        ),
        formula=_formula,
    )
)
