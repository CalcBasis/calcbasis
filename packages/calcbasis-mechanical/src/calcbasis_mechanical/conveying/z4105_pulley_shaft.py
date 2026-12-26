"""mechanical/Z-4105 — shaft of a conveyor pulley: stress, deflection and slope at the hubs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PULLEY_SHAFT

CALC_ID = "mechanical/Z-4105"


def _formula(v, ctx):
    span, between, size = v["bearing_distance"], v["hub_distance"], v["hub_diameter"]
    if between >= span:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the hubs must lie between the bearings.", hint="Check both lengths."
        )
    ends = v["bearing_diameter"] if v["bearing_diameter"] is not None else size
    arm, force, modulus = (span - between) / 2.0, 1000.0 * v["resultant_force"], 1000.0 * v["modulus"]
    moment, torque = force * arm / 2.0, 1e6 * v["torque"]  # N·mm
    section = math.pi * size**3 / 32.0
    bend, shear = moment / section, torque / (2.0 * section)
    stiff, stiff_end = (modulus * math.pi * d**4 / 64.0 for d in (size, ends))
    slope = moment * between / (2.0 * stiff)
    hub = slope * arm + force * arm**3 / (6.0 * stiff_end)
    out = {
        "bending_moment": moment / 1e6,
        "bending_stress": bend,
        "shear_stress": shear,
        "equivalent_stress": math.hypot(bend, math.sqrt(3.0) * shear),
        "hub_slope": math.degrees(slope),
        "bearing_slope": math.degrees(slope + force * arm**2 / (4.0 * stiff_end)),
        "hub_deflection": hub,
        "middle_deflection": hub + slope * between / 4.0,
    }
    if v["allowed_stress"] is not None:
        both = math.hypot(moment, math.sqrt(3.0) / 2.0 * torque)
        out["stress_diameter"] = (32.0 * both / (math.pi * v["allowed_stress"])) ** (1.0 / 3.0)
        if out["stress_diameter"] > size * (1.0 + 1e-9):
            ctx.warn("stress_too_high", "The equivalent stress is above the allowed one.")
    if v["allowed_slope"] is not None:
        need = 32.0 * moment * between / (math.pi * modulus * math.radians(v["allowed_slope"]))
        out["slope_diameter"] = need**0.25
        if out["slope_diameter"] > size * (1.0 + 1e-9):
            ctx.warn("slope_too_high", "The shaft bends more at the hubs than allowed: this loads the end discs.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shaft of a conveyor pulley: stress, deflection and slope at the hubs",
        version="1.0.0",
        summary="Bending and torsion of the shaft of a conveyor pulley between two bearings with two hubs, its deflection, its slope at the hubs, and the least diameter for an allowed stress and slope.",
        keywords=(
            "pulley shaft",
            "drum shaft",
            "shaft deflection",
            "hub slope",
            "drive pulley shaft diameter",
            "滚筒轴",
            "轴径",
            "辐板处转角",
            "挠度",
            "弯扭合成",
            "传动滚筒轴",
        ),
        inputs=(
            Param(
                "resultant_force",
                "Resultant of belt tensions and pulley weight, for example from mechanical/Z-2106.",
                unit="kN",
                symbol="F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "torque",
                "Torque of the drive that enters at one shaft end; zero for other pulleys.",
                unit="kN*m",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="pulley without drive",
                hard_min=0.0,
            ),
            Param(
                "bearing_distance",
                "Distance between the bearing centres.",
                unit="mm",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_distance",
                "Distance between the centres of the two hubs or end discs.",
                unit="mm",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_diameter",
                "Shaft diameter at and between the hubs.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_diameter",
                "Shaft diameter at the bearings and up to the hubs; left out, the same as at the hubs.",
                unit="mm",
                symbol="d_L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_stress",
                "Allowed equivalent stress, already lowered for keyway, steps and fatigue.",
                unit="MPa",
                symbol="σ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_slope",
                "Allowed slope at the hubs.",
                unit="deg",
                symbol="θ_zul",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="GPa",
                symbol="E",
                required=False,
                default=206.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bending_moment", "Bending moment at and between the hubs.", "kN*m", "M"),
            Output("bending_stress", "Bending stress at the hubs.", "MPa", "σ_b"),
            Output("shear_stress", "Shear stress from the torque at the driven hub.", "MPa", "τ"),
            Output("equivalent_stress", "Equivalent stress at the driven hub.", "MPa", "σ_v"),
            Output("hub_slope", "Slope of the shaft at the hubs.", "deg", "θ"),
            Output("bearing_slope", "Slope of the shaft in the bearings.", "deg", "θ_L"),
            Output("middle_deflection", "Greatest deflection, in the middle.", "mm", "y_m"),
            Output("hub_deflection", "Deflection at the hubs.", "mm", "y_h"),
            Output("stress_diameter", "Least diameter at the hubs for the allowed stress.", "mm", "d_σ"),
            Output("slope_diameter", "Least diameter between the hubs for the allowed slope.", "mm", "d_θ"),
        ),
        formulas=(
            "a = (L − c)/2, M = F·a/2000, σ_b = 32·M/(π·d³), τ = 16·T/(π·d³)",
            "σ_v = √(σ_b² + 3·τ²)",
            "θ = M·c/(2·E·I), I = π·d⁴/64",
            "θ_L = θ + F·a²/(4·E·I_L)",
            "y_h = θ·a + F·a³/(6·E·I_L), y_m = y_h + θ·c/4",
        ),
        assumptions=(
            "The belt loads both hubs equally, and the bearings let the shaft tilt.",
            "The end discs give way to the slope of the shaft: stiff discs lower the bending between the hubs and take a moment themselves.",
            "The change of diameter lies at the hubs.",
        ),
        limitations=(
            "Steps, keyways and fatigue enter only through the allowed stress. See mechanical/M-2007 for the fatigue check.",
            "The section at the bearing and the overhung shaft end with gearbox or coupling must be checked too.",
            "Allowed slopes are a rule of each pulley maker: none is suggested here.",
        ),
        sources=(PULLEY_SHAFT,),
        related=(
            "mechanical/Z-2106",
            "mechanical/Z-4103",
            "mechanical/Z-4111",
            "mechanical/M-2006",
            "mechanical/M-2007",
            "mechanical/M-2101",
            "mechanical/M-2414",
        ),
        formula=_formula,
    )
)
