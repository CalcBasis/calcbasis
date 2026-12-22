"""mechanical/M-6306 — polygon effect of a chain drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import ISO_606, positive, whole

CALC_ID = "mechanical/M-6306"

POLYGON = Source(
    title="Chain on a wheel as a polygon",
    license_status="own_derivation",
    note="The joint on the tooth moves on the pitch circle with r·ω. Its share along the chain is r·ω·cos φ with φ from "
    "−180°/z to +180°/z, so the chain speed swings once per tooth, and the span rises and falls by "
    "r·(1 − cos(180°/z)).",
)


def _formula(v, ctx):
    pitch, speed = v["pitch"], v["speed"]
    teeth = whole(CALC_ID, v["teeth"], "the number of teeth", 5)
    angle = math.pi / teeth
    omega = 2.0 * math.pi * speed / 60.0
    radius = pitch / (2.0 * math.sin(angle)) / 1000.0
    top, low = omega * radius, omega * radius * math.cos(angle)
    mean = teeth * pitch * speed / 60000.0
    peak = omega**2 * pitch / 2000.0
    return {
        "mean_speed": mean,
        "max_speed": top,
        "min_speed": low,
        "speed_variation": 100.0 * (top - low) / mean,
        "chain_rise": 1000.0 * radius * (1.0 - math.cos(angle)),
        "peak_acceleration": peak,
        "meshing_frequency": teeth * speed / 60.0,
        "inertia_force": peak * v["moving_mass"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Polygon effect of a chain drive",
        version="1.0.0",
        summary=(
            "Variation of the chain speed because a chain runs over its wheel as a polygon: highest, lowest and mean speed, "
            "rise and fall of the chain, largest acceleration and meshing frequency."
        ),
        keywords=(
            "polygon effect",
            "chordal action",
            "chain speed variation",
            "chain vibration",
            "meshing frequency",
            "chain acceleration",
            "sprocket teeth",
            "多边形效应",
            "链速波动",
            "速度不均匀系数",
            "啮合频率",
            "链传动",
            "动载荷",
        ),
        inputs=(
            positive("pitch", "Pitch of the chain.", "mm", "p"),
            positive("teeth", "Teeth of the wheel, usually the small one.", None, "z"),
            positive("speed", "Speed of the wheel.", "rpm", "n"),
            Param(
                "moving_mass",
                "Mass that follows the chain speed, for example a conveyor load. Used for the force from the "
                "acceleration.",
                unit="kg",
                symbol="m",
                default=0.0,
                default_reason="no mass given",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("mean_speed", "Mean chain speed.", "m/s", "v_m"),
            Output("max_speed", "Highest chain speed.", "m/s", "v_max"),
            Output("min_speed", "Lowest chain speed.", "m/s", "v_min"),
            Output("speed_variation", "Highest minus lowest speed over the mean speed.", "percent", "δ"),
            Output("chain_rise", "Rise and fall of the chain at the wheel.", "mm", "h"),
            Output("peak_acceleration", "Largest acceleration along the chain.", "m/s**2", "a_max"),
            Output("meshing_frequency", "Frequency at which teeth come into mesh.", "Hz", "f_z"),
            Output("inertia_force", "Largest force from this acceleration on the given mass.", "N", "F_d"),
        ),
        formulas=(
            "v_m = z·p·n/60",
            "v_max = π·d·n/60, d = p/sin(180°/z)",
            "v_min = v_max·cos(180°/z)",
            "δ = (v_max − v_min)/v_m",
            "h = d/2·[1 − cos(180°/z)]",
            "a_max = ω²·p/2, F_d = m·a_max",
            "f_z = z·n/60",
        ),
        assumptions=(
            "The wheel turns at constant speed, and the span leaves it in a fixed direction.",
            "The chain is stiff; its own vibration is not followed.",
        ),
        limitations=(
            "The driven wheel adds its own variation; both can add up or partly cancel, depending on the centre distance.",
            "A resonance of the span with the meshing frequency raises the forces; compare with its natural frequency.",
            "The force on a mass that hangs on an elastic chain can be higher than for a stiff one.",
        ),
        sources=(POLYGON, ISO_606),
        related=("mechanical/M-6302", "mechanical/M-6307"),
        formula=_formula,
    )
)
