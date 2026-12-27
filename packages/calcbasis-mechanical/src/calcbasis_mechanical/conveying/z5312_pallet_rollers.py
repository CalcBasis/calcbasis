"""mechanical/Z-5312 — driven roller conveyor for pallets: force, chain pull and power."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ROLLER_LOOPS, G, scope_error

CALC_ID = "mechanical/Z-5312"


def _formula(v, ctx):
    count, size = v["rollers"], v["roller_diameter"]
    loads, rolls = v["loads"] * v["load_mass"], count * v["roller_mass"]
    if v["axle_diameter"] >= size:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the axle is not thinner than the roller.", hint="Check diameters."
        )
    if v["loads"] * v["load_length"] > count * v["roller_pitch"] * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pallets do not fit on the rollers.", hint="Check loads and rollers."
        )
    below = math.floor(v["load_length"] / v["roller_pitch"] * (1.0 + 1e-12))
    if below < 2:
        raise scope_error(CALC_ID, "fewer than two rollers carry a pallet.", "Set the rollers closer.")
    bearing = v["bearing_friction"] * v["axle_diameter"] / size
    running = G * (loads * (2.0 * v["rolling_lever"] / size + bearing) + rolls * bearing)
    starting = running + (loads + rolls) * v["acceleration"]
    torque = starting * size / 2000.0 / count
    if v["chain"] == "roller_to_roller":
        passed = sum(v["loop_efficiency"] ** -i for i in range(1, int(count) + 1))
    else:
        passed = count / v["loop_efficiency"]
    loss = passed / count / v["motor_efficiency"]
    out = {
        "running_force": running,
        "starting_force": starting,
        "rollers_below": float(below),
        "roller_load": v["load_mass"] * G / max(2.0, below / 2.0),
        "roller_torque": torque,
        "chain_pull": 2000.0 * torque / v["sprocket_diameter"] * passed,
        "running_power": running * v["speed"] / 1000.0 * loss,
        "starting_power": starting * v["speed"] / 1000.0 * loss,
        # grip of the pallets against their own rolling friction and inertia
        "greatest_acceleration": max(0.0, G * (v["grip"] - 2.0 * v["rolling_lever"] / size)),
    }
    if v["acceleration"] > out["greatest_acceleration"]:
        ctx.warn("pallet_slips", "The pallets slip on the rollers at this start.")
    if below < 3:
        ctx.warn("few_rollers", "Fewer than three rollers lie below a pallet: it tips from roller to roller.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Driven roller conveyor for pallets: force, chain pull and power",
        version="1.0.1",
        summary="Force to move and to start pallets on driven rollers, load of one roller, pull of the first chain with loops from roller to roller or with one long chain, and the motor power.",
        keywords=(
            "pallet conveyor",
            "chain driven live roller",
            "roller to roller chain",
            "CDLR",
            "heavy load roller",
            "托盘输送机",
            "链传动辊道",
            "辊到辊链",
            "动力辊道",
            "托盘辊道",
        ),
        inputs=(
            Param(
                "load_mass",
                "Mass of one pallet with its load.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "loads",
                "Number of pallets that one motor moves at the same time.",
                symbol="n_L",
                required=False,
                default=1.0,
                default_reason="one pallet",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "load_length",
                "Length of the pallet along the track.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rollers",
                "Number of rollers that one motor drives.",
                symbol="n_R",
                hard_min=1.0,
                whole=True,
                hard_max=200.0,
            ),
            Param(
                "roller_pitch", "Distance of the rollers.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("roller_mass", "Turning mass of one roller.", unit="kg", symbol="m_R", hard_min=0.0),
            Param(
                "roller_diameter", "Diameter of a roller.", unit="mm", symbol="D", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "axle_diameter",
                "Diameter of its axle or bearing.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("bearing_friction", "Friction factor in the bearings.", symbol="μ_b", hard_min=0.0, hard_max=1.0),
            Param(
                "rolling_lever",
                "Lever of rolling friction between pallet and roller.",
                unit="mm",
                symbol="f",
                hard_min=0.0,
            ),
            Param(
                "sprocket_diameter",
                "Pitch diameter of the chain wheel on the roller.",
                unit="mm",
                symbol="d_K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chain",
                "Loops from roller to roller, or one chain along all rollers.",
                kind="choice",
                choices=("roller_to_roller", "one_chain"),
            ),
            Param(
                "loop_efficiency",
                "Efficiency of one chain loop.",
                symbol="η_K",
                required=False,
                default=0.98,
                default_reason="assumed for a clean, oiled chain",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "motor_efficiency",
                "Efficiency of gear and head chain.",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("speed", "Speed.", unit="m/s", symbol="v", hard_min=0.0, hard_min_exclusive=True),
            Param("acceleration", "Acceleration at the start.", unit="m/s**2", symbol="a", hard_min=0.0),
            Param(
                "grip",
                "Friction factor between pallet and roller.",
                symbol="μ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("running_force", "Force to keep the pallets moving.", "N", "F_r"),
            Output("starting_force", "Force to start them.", "N", "F_a"),
            Output("rollers_below", "Rollers below one pallet at the least.", "1", "z"),
            Output("roller_load", "Load of one roller if only half of them carry.", "N", "P_R"),
            Output("roller_torque", "Torque on one roller at the start.", "N*m", "T_R"),
            Output("chain_pull", "Pull of the most loaded chain at the start.", "N", "F_K"),
            Output("running_power", "Motor power while running.", "kW", "P"),
            Output("starting_power", "Motor power at the end of the start.", "kW", "P_a"),
            Output(
                "greatest_acceleration", "Acceleration at which the pallets slip on the rollers.", "m/s**2", "a_max"
            ),
        ),
        formulas=(
            "F_r = n_L·m·g·(2·f + μ_b·d)/D + n_R·m_R·g·μ_b·d/D",
            "F_a = F_r + (n_L·m + n_R·m_R)·a, T_R = F_a·D/(2000·n_R)",
            "F_K = 2000·T_R/d_K·Σ_(i=1..n_R) η_K^(−i)",
            "P = F_r·v/(1000·η·η_m), η_m = n_R/Σ η_K^(−i)",
            "a_max = g·(μ_s − 2·f/D)",
        ),
        assumptions=(
            "The torque is spread evenly over all driven rollers, and the motor drives the first of them.",
            "The turning mass of a roller counts as if it sat on its surface.",
        ),
        limitations=(
            "Pallets with loose boards run rougher: use a larger lever of rolling friction.",
            "Compare the chain pull with the rated pull of the chain at this speed and service.",
        ),
        sources=(ROLLER_LOOPS,),
        related=(
            "mechanical/Z-5303",
            "mechanical/Z-5304",
            "mechanical/Z-5306",
            "mechanical/Z-5309",
            "mechanical/M-6301",
        ),
        formula=_formula,
    )
)
