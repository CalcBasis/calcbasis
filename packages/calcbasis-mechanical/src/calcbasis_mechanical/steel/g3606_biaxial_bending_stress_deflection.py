"""mechanical/G-3606 — elastic stress and deflection of a beam bent about both principal axes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3606"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Unsymmetrical (biaxial) bending of beams (strength of materials)",
    license_status="public_domain",
    note="A load inclined to the principal axes is resolved into components. Stresses and deflections of the two "
    "bendings add; the neutral axis makes the angle β with the x axis, tan β = (M_y/M_x)·(I_x/I_y), so the beam "
    "deflects at right angles to the neutral axis and not along the load.",
)


def _formula(v, ctx):
    mx, my = v["moment_x"], v["moment_y"]
    stress_x = mx * 1.0e6 / v["section_modulus_x"]
    stress_y = my * 1.0e6 / v["section_modulus_y"]
    out = {"max_stress": stress_x + stress_y, "stress_x": stress_x, "stress_y": stress_y}
    if mx > 0.0:
        out["load_angle"] = math.degrees(math.atan2(my, mx))
        out["neutral_axis_angle"] = math.degrees(math.atan2(my * v["inertia_x"], mx * v["inertia_y"]))
    if v["deflection_x_bending"] is not None and v["deflection_y_bending"] is not None:
        out["total_deflection"] = math.hypot(v["deflection_x_bending"], v["deflection_y_bending"])
    if v["yield_strength"] is not None:
        out["utilization"] = out["max_stress"] / v["yield_strength"]
        if out["utilization"] > 1.0:
            ctx.warn("yield_exceeded", f"The largest stress is {out['utilization']:.2f} times the yield strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Biaxial bending of a beam: elastic stress and deflection",
        version="1.0.0",
        summary=(
            "Largest elastic bending stress in a beam bent about both principal axes at once, the direction of "
            "its neutral axis, and the total deflection from the two components. Typical cases are purlins on a "
            "sloping roof and crane girders with lateral load. For an I-section with a weak minor axis even a "
            "small inclination of the load swings the neutral axis a long way."
        ),
        keywords=(
            "biaxial bending",
            "unsymmetrical bending",
            "oblique bending",
            "purlin",
            "neutral axis",
            "combined bending stress",
            "resultant deflection",
            "双向受弯",
            "斜弯曲",
            "檩条",
            "中和轴",
            "挠度合成",
        ),
        inputs=(
            Param(
                "moment_x",
                "Bending moment about the strong (x) principal axis.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
            ),
            Param(
                "moment_y",
                "Bending moment about the weak (y) principal axis.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
            ),
            Param(
                "section_modulus_x",
                "Elastic section modulus about x.",
                unit="mm**3",
                symbol="W_x",
                **_POS,
            ),
            Param(
                "section_modulus_y",
                "Elastic section modulus about y, at the same corner as W_x.",
                unit="mm**3",
                symbol="W_y",
                **_POS,
            ),
            Param("inertia_x", "Second moment of area about x.", unit="mm**4", symbol="I_x", **_POS),
            Param("inertia_y", "Second moment of area about y.", unit="mm**4", symbol="I_y", **_POS),
            Param(
                "deflection_x_bending",
                "Deflection from bending about x alone (in the y direction). Optional; give both deflections.",
                unit="mm",
                symbol="δ_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "deflection_y_bending",
                "Deflection from bending about y alone (in the x direction). Optional.",
                unit="mm",
                symbol="δ_2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "yield_strength",
                "Yield strength, to compare with the largest stress. Optional.",
                unit="MPa",
                symbol="f_y",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "max_stress",
                "Largest bending stress, at the corner where both stresses have the same sign.",
                "MPa",
                "σ_max",
            ),
            Output("stress_x", "Stress from bending about x.", "MPa", intermediate=True),
            Output("stress_y", "Stress from bending about y.", "MPa", intermediate=True),
            Output(
                "neutral_axis_angle",
                "Angle β between the neutral axis and the x axis.",
                "deg",
                "β",
            ),
            Output(
                "load_angle",
                "Angle between the plane of the resultant moment and the plane of strong-axis bending, atan(M_y/M_x).",
                "deg",
                intermediate=True,
            ),
            Output("total_deflection", "Resultant of the two deflections (when both are given).", "mm", "δ"),
            Output("utilization", "σ_max/f_y (when the yield strength is given).", "1"),
        ),
        formulas=(
            "σ_max = M_x/W_x + M_y/W_y",
            "tan β = (M_y/M_x)·(I_x/I_y)",
            "δ = √(δ_1² + δ_2²)",
        ),
        assumptions=(
            "x and y are the principal axes, and the load passes through the shear centre (no torsion).",
            "Elastic behaviour; the section has a corner where the two section moduli apply together.",
        ),
        limitations=(
            "Angles and Z-sections, whose principal axes are inclined, need moments resolved about those axes first.",
            "The comparison with f_y carries no partial or resistance factor; design checks to a standard are "
            "separate calculations.",
            "Lateral-torsional buckling is not checked.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-4102", "mechanical/G-3101", "mechanical/G-1201"),
        formula=_formula,
    )
)
