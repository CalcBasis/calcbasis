"""mechanical/L-9106 — dynamic force of hard and soft impact, EN 1991-1-7 Annex C."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_7

CALC_ID = "mechanical/L-9106"


def _formula(v, ctx):
    mass, stiffness, speed = v["mass"], v["stiffness"], v["speed"]
    out = {}
    if v["distance"] is not None:
        braking = speed**2 / (2.0 * v["deceleration"]) * math.sin(math.radians(v["angle"])) * v["slope_factor"]
        out["braking_distance"] = braking
        if v["distance"] >= braking:
            ctx.warn("vehicle_stops", "The vehicle stops before it reaches the structure.")
            speed = 0.0
        else:
            speed *= math.sqrt(1.0 - v["distance"] / braking)
    force = speed * math.sqrt(1000.0 * stiffness * mass) / 1000.0
    energy = 0.5 * mass * speed**2 / 1000.0
    out |= {
        "dynamic_force": force,
        "design_force": v["amplification"] * force,
        "impact_speed": speed,
        "kinetic_energy": energy,
        "pulse_duration": math.sqrt(mass / (1000.0 * stiffness)),
    }
    resistance = v["plastic_resistance"]
    if resistance is not None:
        needed = energy / resistance
        out["required_deformation"] = 1000.0 * needed
        if v["deformation_capacity"] is not None:
            out["utilization"] = 1000.0 * needed / v["deformation_capacity"]
            if out["utilization"] > 1.0 + 1e-9:
                ctx.warn(
                    "energy_not_absorbed", "The structure cannot absorb the kinetic energy by plastic deformation."
                )
    elif v["deformation_capacity"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: deformation_capacity needs plastic_resistance.",
            hint="The static force at which the structure yields.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Dynamic impact force, hard and soft impact (EN 1991-1-7 Annex C)",
        version="1.0.0",
        summary="Largest contact force v √(k m) and duration of an impact, the speed left after braking over the distance from the road, and the plastic deformation that absorbs the energy, by EN 1991-1-7 Annex C.",
        keywords=(
            "EN 1991-1-7",
            "hard impact",
            "soft impact",
            "impact dynamics",
            "collision force",
            "kinetic energy absorption",
            "equivalent stiffness",
            "braking distance",
            "硬撞击",
            "软撞击",
            "撞击动力分析",
            "撞击动能",
        ),
        inputs=(
            Param("mass", "Mass of the moving object.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "speed",
                "Speed of the object, for a vehicle when it leaves the lane.",
                unit="m/s",
                symbol="v_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stiffness",
                "Hard impact: stiffness of the object, force over total deformation. Soft elastic impact: stiffness of the structure.",
                unit="kN/m",
                symbol="k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "distance",
                "Distance from the centre of the traffic lane to the structure, perpendicular to the lane.",
                unit="m",
                symbol="d",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "deceleration",
                "Average deceleration of the vehicle after it leaves the lane.",
                unit="m/s^2",
                symbol="a",
                default=4.0,
                default_reason="Mean value of Table C.1.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "angle",
                "Angle between the lane and the course of the vehicle.",
                unit="deg",
                symbol="φ",
                hard_max=90.0,
                default=10.0,
                default_reason="Mean value of Table C.1.",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "slope_factor",
                "Factor on the braking distance: 0.6 for an uphill slope, 1.6 downhill.",
                symbol="c_s",
                hard_min=0.6,
                hard_max=1.6,
                default=1.0,
                default_reason="Level ground.",
            ),
            Param(
                "amplification",
                "Dynamic amplification of the response: 1.4 without a dynamic analysis of a vehicle impact, 2.0 as the upper bound for a step load.",
                symbol="φ_dyn",
                hard_min=1.0,
                hard_max=2.0,
                default=1.4,
                default_reason="C.3(4).",
            ),
            Param(
                "plastic_resistance",
                "Static force at which the structure yields, for soft impact.",
                unit="kN",
                symbol="F_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deformation_capacity",
                "Displacement the structure can undergo at the point of impact.",
                unit="mm",
                symbol="y_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("dynamic_force", "Largest dynamic contact force.", "kN", "F_dyn"),
            Output("design_force", "Force times the dynamic amplification, for a static analysis.", "kN", "F_d"),
            Output("impact_speed", "Speed at impact.", "m/s", "v_r"),
            Output("kinetic_energy", "Kinetic energy at impact.", "kJ", "E_k"),
            Output("pulse_duration", "Duration of the rectangular force pulse.", "s", "Δt"),
            Output(
                "braking_distance",
                "Distance from the lane, perpendicular to it, at which the vehicle stops.",
                "m",
                "d_b",
            ),
            Output("required_deformation", "Plastic displacement that absorbs the energy.", "mm", "y_req"),
            Output("utilization", "Required over available displacement.", "1", "y_req/y_0"),
        ),
        formulas=(
            "d_b = c_s (v_0²/(2 a)) sin φ",
            "v_r = v_0 √(1 − d/d_b)",
            "F_dyn = v_r √(k m)",
            "F_d = φ_dyn F_dyn",
            "Δt = √(m/k)",
            "y_req = ½ m v_r²/F_0",
        ),
        assumptions=(
            "Hard impact: the structure is rigid and the object deforms linearly. For soft elastic impact the object is rigid and k is the stiffness of the structure.",
            "Without a distance the full speed acts at the structure.",
        ),
        limitations=(
            "Kerbs, barriers and the ground beside the road are ignored.",
            "The mean values of Table C.1 are 20 000 kg for a lorry, 1 500 kg for a car and 300 kN/m for the stiffness; the design values of Table C.2 are higher.",
        ),
        sources=(
            en1991_1_7(
                "Annex C, C.2.1, C.2.2 and C.3, expressions (C.1), (C.2) and (C.5) to (C.7), Tables C.1 and C.2",
                "Mean deceleration 4.0 m/s², mean angle 10°, amplification 1.4 or at most 2.0.",
            ),
        ),
        related=(
            "mechanical/L-9101",
            "mechanical/L-9109",
            "mechanical/L-9006",
        ),
        formula=_formula,
    )
)
