"""mechanical/F-2110 — surface pressure and pv value of pistons and slippers."""

from __future__ import annotations

import math

from calcbasis import Calculation, Check, Output, Param, register

from ._common import MECHANICS
from ._oil import positive

CALC_ID = "mechanical/F-2110"


def _formula(v, ctx):
    d, tilt, length = v["piston_diameter"], math.radians(v["swash_angle"]), v["guide_length"]
    force = v["pressure"] * math.pi * d**2 / 40.0
    normal, side = force / math.cos(tilt), force * math.tan(tilt)
    ring = math.pi * (v["slipper_outer_diameter"] ** 2 - v["slipper_inner_diameter"] ** 2) / 4.0
    slide = math.pi * v["pitch_circle_diameter"] * v["speed"] / 60000.0
    stroke_speed = slide * math.tan(tilt)
    slipper = (1.0 - v["carried_share"]) * normal / ring
    mean = side / (d * length)
    edge = mean * (4.0 + 6.0 * v["overhang"] / length)
    out = {
        "slipper_pressure": slipper,
        "slipper_speed": slide,
        "slipper_pv": slipper * slide,
        "bore_pressure": mean,
        "bore_edge_pressure": edge,
        "piston_speed": stroke_speed,
        "bore_pv": mean * stroke_speed,
        "side_force": side / 1000.0,
        "slipper_force": normal / 1000.0,
    }
    limit = v["allowable_pv"]
    if limit is not None:
        out["pv_ratio"] = max(out["slipper_pv"], out["bore_pv"]) / limit
        if out["pv_ratio"] > 1.0 + 1e-9:
            ctx.warn("pv_too_high", "The pv value is above the one the material pair allows.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Axial piston pump: surface pressure and pv value of pistons and slippers",
        version="1.0.0",
        summary=(
            "Surface pressure, sliding speed and pv value between slipper and swash plate and between piston and "
            "cylinder block of an axial piston pump or motor, with the higher pressure at the edge of the bore "
            "caused by the side force."
        ),
        keywords=(
            "pv value piston pump",
            "slipper surface pressure",
            "piston side load cylinder block",
            "slipper pad pv",
            "axial piston pump wear",
            "柱塞比压",
            "滑靴比压",
            "柱塞泵 pv 值",
            "柱塞副磨损",
            "滑靴 斜盘 pv",
        ),
        inputs=(
            positive("pressure", "Pressure behind the piston.", "bar", "p", hard_max=5000.0),
            positive("piston_diameter", "Diameter of the piston.", "mm", "d"),
            positive("pitch_circle_diameter", "Pitch circle of the pistons.", "mm", "D"),
            Param(
                "swash_angle",
                "Angle of the swash plate.",
                unit="deg",
                symbol="α",
                hard_min=0.0,
                hard_max=60.0,
                soft_max=25.0,
                range_reason="swash plate machines work up to about 20 degrees",
            ),
            positive("speed", "Speed of the shaft.", "rpm", "n", hard_max=200000.0),
            positive("slipper_outer_diameter", "Outer diameter of the running face of the slipper.", "mm", "d_a"),
            Param(
                "slipper_inner_diameter",
                "Diameter of the pocket in the slipper.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
            ),
            positive("guide_length", "Length of the piston inside the block at this position.", "mm", "l_F"),
            Param(
                "overhang",
                "Distance from the centre of the slipper ball to the edge of the block.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
            ),
            Param(
                "carried_share",
                "Share of the slipper force that oil under pressure in the pocket carries.",
                symbol="x_h",
                required=False,
                default=0.0,
                default_reason="metal carries all, the worst case",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("allowable_pv", "Allowed pv value of the material pair.", "MPa*m/s", "pv_all", required=False),
        ),
        checks=(
            Check(
                "slipper_ring",
                "hard",
                "The pocket must be smaller than the slipper.",
                lambda v: v["slipper_inner_diameter"] < v["slipper_outer_diameter"],
                hint="Check that the two diameters were not swapped.",
            ),
        ),
        outputs=(
            Output("slipper_pressure", "Surface pressure under the slipper.", "MPa", "p_S"),
            Output("slipper_speed", "Sliding speed of the slipper on its pitch circle.", "m/s", "v_S"),
            Output("slipper_pv", "pv value of the slipper.", "MPa*m/s", "pv_S"),
            Output("bore_pressure", "Mean surface pressure between piston and bore.", "MPa", "p_B"),
            Output("bore_edge_pressure", "Largest surface pressure at the edge of the bore.", "MPa", "p_E"),
            Output("piston_speed", "Greatest speed of the piston in its bore.", "m/s", "v_K"),
            Output("bore_pv", "pv value of the piston with the mean pressure.", "MPa*m/s", "pv_B"),
            Output("side_force", "Side force on the piston.", "kN", "F_s"),
            Output("slipper_force", "Force of the slipper on the swash plate.", "kN", "F_N"),
            Output("pv_ratio", "Larger pv value over the allowed one.", "1", "x_pv"),
        ),
        formulas=(
            "F = p·π·d²/4, F_N = F/cos α, F_s = F·tan α",
            "p_S = (1 − x_h)·4·F_N/[π·(d_a² − d_i²)]",
            "v_S = π·D·n, v_K = v_S·tan α",
            "p_B = F_s/(d·l_F), p_E = p_B·(4 + 6·a/l_F)",
            "pv_S = p_S·v_S, pv_B = p_B·v_K",
            "x_pv = max(pv_S, pv_B)/pv_all",
        ),
        assumptions=(
            ("The side force acts at the centre of the ball; the pressure along the bore changes in a straight line."),
            ("The slipper runs on the pitch circle; the small ellipse on a tilted plate is left out."),
            ("Friction and the mass of the piston are not included."),
        ),
        limitations=(
            (
                "In a sound pump oil carries most of the slipper force; without a figure for that share the "
                "slipper values are an upper limit."
            ),
            ("The allowed pv value depends on the materials, the oil and the temperature: take it from the supplier."),
            ("The edge pressure peaks higher when piston and bore are very stiff or the clearance is large."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/F-2104",
            "mechanical/F-2108",
            "mechanical/F-2109",
        ),
        formula=_formula,
    )
)
