"""mechanical/Z-6001 — capacity and speed of a screw conveyor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HELIX, one_of

CALC_ID = "mechanical/Z-6001"


def _formula(v, ctx):
    outer, inner = v["screw_diameter"] / 1000.0, v["shaft_diameter"] / 1000.0
    if inner >= outer:
        raise CalcError("invalid_value", f"{CALC_ID}: the shaft must be thinner than the screw.", hint="Check units.")
    one_of(CALC_ID, v, ("speed", "flow"))
    pitch = v["pitch"] / 1000.0
    section = v["filling"] * math.pi / 4.0 * (outer**2 - inner**2)
    turn = section * v["reduction"] * pitch
    per_rpm = 0.06 * turn * v["bulk_density"]
    speed = v["speed"] if v["flow"] is None else v["flow"] / per_rpm
    return {
        "capacity": per_rpm * speed,
        "volume_flow": 60.0 * turn * speed,
        "screw_speed": speed,
        "axial_speed": pitch * speed / 60.0,
        "tip_speed": math.pi * outer * speed / 60.0,
        "line_load": section * v["bulk_density"],
        "volume_per_turn": 1000.0 * turn,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity and speed of a screw conveyor",
        version="1.0.0",
        summary="Flow of a screw conveyor from diameter, pitch, shaft, filling and speed, or the speed for a given flow, with axial and tip speed and the material held per metre.",
        keywords=(
            "screw conveyor capacity",
            "auger flow",
            "screw speed",
            "trough filling",
            "screw pitch",
            "螺旋输送机输送量",
            "螺旋转速",
            "充满率",
            "螺距",
            "绞龙",
        ),
        inputs=(
            Param(
                "screw_diameter",
                "Outer diameter of the screw.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter",
                "Outer diameter of the pipe or shaft.",
                unit="mm",
                symbol="d",
                required=False,
                default=0.0,
                default_reason="no shaft counted",
                hard_min=0.0,
            ),
            Param("pitch", "Pitch of the flights.", unit="mm", symbol="S", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "filling",
                "Share of the ring between shaft and flight that is filled.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "speed",
                "Speed of the screw. Give the speed or the flow.",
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
            Param("bulk_density", "Bulk density.", unit="kg/m**3", symbol="ρ", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "reduction",
                "Factor for a rising screw or for cut and folded flights.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="level screw with full flights",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("capacity", "Mass flow at this speed.", "t/h", "Q_m"),
            Output("volume_flow", "Volume flow.", "m**3/h", "Q_V"),
            Output("screw_speed", "Speed of the screw.", "rpm", "n_s"),
            Output("axial_speed", "Speed of the flights along the axis.", "m/s", "v"),
            Output("tip_speed", "Speed of the outer edge.", "m/s", "u"),
            Output("line_load", "Material per metre.", "kg/m", "m_G"),
            Output("volume_per_turn", "Volume moved per turn.", "L", "V_1"),
        ),
        formulas=(
            "V_1 = φ·k·π/4·(D² − d²)·S",
            "Q_V = 60·V_1·n_s, Q_m = ρ·Q_V",
            "v = S·n_s/60, u = π·D·n_s/60, m_G = φ·ρ·π/4·(D² − d²)",
        ),
        assumptions=(
            "The material moves one pitch per turn; what slips back is part of the factor.",
            "The gap between flight and trough carries nothing.",
        ),
        limitations=(
            "The filling is an input: it depends on how abrasive and free flowing the material is, and no value is suggested here.",
            "Above a certain speed the material is thrown around and the flow no longer grows; compare the tip speed with the data of the maker.",
        ),
        sources=(HELIX,),
        related=(
            "mechanical/Z-6009",
            "mechanical/Z-6105",
            "mechanical/Z-1101",
        ),
        formula=_formula,
    )
)
