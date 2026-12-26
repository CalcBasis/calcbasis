"""mechanical/Z-7105 — flow of a rotary feeder or rotary valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CELLS, one_of

CALC_ID = "mechanical/Z-7105"


def _formula(v, ctx):
    outer, inner = v["rotor_diameter"] / 1000.0, v["hub_diameter"] / 1000.0
    if inner >= outer:
        raise CalcError("invalid_value", f"{CALC_ID}: the hub must be thinner than the rotor.", hint="Check units.")
    area = math.pi / 4.0 * (outer**2 - inner**2) - v["vanes"] * v["vane_thickness"] / 1000.0 * (outer - inner) / 2.0
    if area <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the vanes leave no room for material.", hint="Check the vanes.")
    cells = area * v["rotor_length"] / 1000.0
    per_rpm = 0.06 * v["filling"] * cells * v["bulk_density"]
    speed = v["speed"] if one_of(CALC_ID, v, ("speed", "flow")) == "speed" else v["flow"] / per_rpm
    return {
        "capacity": per_rpm * speed,
        "volume_flow": 60.0 * v["filling"] * cells * speed,
        "rotor_speed": speed,
        "cell_volume": 1000.0 * cells,
        "tip_speed": math.pi * outer * speed / 60.0,
        "cells_per_second": v["vanes"] * speed / 60.0,
        "carried_gas": 60.0 * cells * speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flow of a rotary feeder or rotary valve",
        version="1.0.0",
        summary="Volume per turn, mass flow and tip speed of a rotary feeder from rotor, hub, vanes, filling and speed, or the speed for a wanted flow.",
        keywords=(
            "rotary valve",
            "star feeder",
            "rotary airlock",
            "vane feeder",
            "volume per revolution",
            "星形给料机",
            "旋转阀",
            "叶轮给料机",
            "关风器",
            "卸灰阀",
        ),
        inputs=(
            Param(
                "rotor_diameter",
                "Outer diameter of the rotor.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hub_diameter", "Diameter of the hub.", unit="mm", symbol="d", hard_min=0.0),
            Param("rotor_length", "Length of the rotor.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param("vanes", "Number of vanes.", symbol="z", hard_min=1.0, whole=True, hard_max=60.0),
            Param("vane_thickness", "Thickness of a vane.", unit="mm", symbol="t", hard_min=0.0),
            Param(
                "filling",
                "Share of the cells that is filled.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed",
                "Speed of the rotor. Give the speed or the flow.",
                unit="rpm",
                symbol="n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow",
                "Flow wanted, for the speed.",
                unit="t/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("capacity", "Mass flow.", "t/h", "Q_m"),
            Output("volume_flow", "Volume flow of the material.", "m**3/h", "Q_V"),
            Output("rotor_speed", "Speed of the rotor.", "rpm", "n_r"),
            Output("cell_volume", "Volume of all cells.", "L", "V_1"),
            Output("tip_speed", "Speed of the vane tips.", "m/s", "u"),
            Output("cells_per_second", "Cells emptied per second, the beat of the flow.", "Hz", "f"),
            Output(
                "carried_gas",
                "Gas that the empty cells carry back, at the pressure on the outlet side.",
                "m**3/h",
                "Q_g",
            ),
        ),
        formulas=(
            "V_1 = L·(π/4·(D² − d²) − z·t·(D − d)/2)",
            "Q_V = 60·φ·V_1·n_r, Q_m = ρ·Q_V, Q_g = 60·V_1·n_r",
            "u = π·D·n_r/60, f = z·n_r/60",
        ),
        assumptions=("Every cell gets the same filling and empties completely.",),
        limitations=(
            "The filling drops at high speed, with sticky material and with gas that leaks upwards; no value is suggested here.",
            "Gas that leaks through the gaps comes on top of the gas carried by the cells.",
        ),
        sources=(CELLS,),
        related=(
            "mechanical/Z-7106",
            "mechanical/Z-6001",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
