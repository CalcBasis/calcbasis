"""mechanical/F-7007 — flat wall of a rectangular tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

G = 9.80665
TERMS = 120
STEPS = 200

CALC_ID = "mechanical/F-7007"

PLATE = Source(
    title="CalcBasis derivation: thin rectangular plate, simply supported, under a pressure that grows evenly with the depth",
    license_status="own_derivation",
    note="Kirchhoff plate equation, solved with a sine series along the length and the exact solution of each term over the "
    "height.",
)


def _bending(length, height, top, slope, stiffness, nu, y):
    """Deflection and the two bending moments (per width) at mid-length, at the depth y (N, mm)."""
    deflection = along = across = 0.0
    for k in range(TERMS):
        m = 2 * k + 1
        a = m * math.pi / length
        sign = 4.0 / (m * math.pi) * (-1.0 if k % 2 else 1.0)
        load = sign * (top + slope * y)
        value, curve = load / (a**4 * stiffness), 0.0
        full = 1.0 - math.exp(-2.0 * a * height)
        coth = (1.0 + math.exp(-2.0 * a * height)) / full
        for edge, z in ((sign * top, height - y), (sign * (top + slope * height), y)):
            # part that brings the edge at the distance `height - z` back to zero deflection and moment
            start = edge / (a**4 * stiffness)
            decay = math.exp(-a * (height - z)) / full
            sinh, cosh = decay * (1.0 - math.exp(-2.0 * a * z)), decay * (1.0 + math.exp(-2.0 * a * z))
            b = a * start / 2.0
            c = -start - b * height * coth
            value += c * sinh + b * z * cosh
            curve += a * a * (c * sinh + b * z * cosh) + 2.0 * a * b * sinh
        deflection += value
        along += stiffness * (a * a * value - nu * curve)
        across += stiffness * (nu * a * a * value - curve)
    return deflection, along, across


def _formula(v, ctx):
    length, height, wall = v["panel_length"], v["panel_height"], v["wall_thickness"]
    nu, modulus = v["poisson_ratio"], 1000.0 * v["elastic_modulus"]
    slope = v["density"] * G * 1e-9  # N/mm² per mm
    top = v["air_pressure"] / 1e4 + slope * v["level_above_panel"]
    stiffness = modulus * wall**3 / (12.0 * (1.0 - nu * nu))
    rows = [_bending(length, height, top, slope, stiffness, nu, height * i / STEPS) for i in range(1, STEPS)]
    moment = max(max(row[1], row[2]) for row in rows)
    bend = max(row[0] for row in rows)
    stress = 6.0 * moment / wall**2
    out = {
        "bending_stress": stress,
        "deflection": bend,
        "bottom_pressure": 1e4 * (top + slope * height),
        "wall_force": (top + slope * height / 2.0) * length * height / 1000.0,
    }
    if v["allowable_stress"] is not None:
        out["thickness_for_stress"] = wall * math.sqrt(stress / v["allowable_stress"])
        out["utilization"] = stress / v["allowable_stress"]
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn(
                "wall_is_overstressed",
                "The bending stress is above the allowable one: add a stiffener or a thicker wall.",
            )
    if v["allowable_deflection"] is not None:
        out["thickness_for_deflection"] = wall * (bend / v["allowable_deflection"]) ** (1.0 / 3.0)
    if bend > wall / 2.0:
        ctx.warn(
            "deflection_is_large",
            "The wall gives by more than half its thickness: it then also carries like a membrane, and the real values are "
            "smaller.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic reservoir wall: bending stress and deflection of a flat panel",
        version="1.0.0",
        summary=(
            "Bending stress and bulge of the flat side wall of a rectangular oil reservoir, or of one panel "
            "between stiffeners, under the oil and an air pressure above it, with the thickness needed for an "
            "allowable stress or bulge."
        ),
        keywords=(
            "reservoir wall thickness",
            "oil tank side wall bending",
            "tank panel deflection",
            "stiffener spacing tank wall",
            "flat plate under liquid",
            "油箱壁厚",
            "油箱侧板变形",
            "油箱加强筋间距",
            "箱壁鼓肚",
            "矩形油箱强度",
        ),
        inputs=(
            positive("panel_length", "Length of the panel between corners or upright stiffeners.", "mm", "a"),
            positive("panel_height", "Height of the panel between bottom and lid or lying stiffeners.", "mm", "b"),
            positive("wall_thickness", "Thickness of the wall.", "mm", "t"),
            Param(
                "level_above_panel",
                "Oil level above the upper edge of the panel.",
                unit="mm",
                symbol="h_0",
                required=False,
                default=0.0,
                default_reason="oil up to the upper edge",
                hard_min=0.0,
            ),
            Param(
                "air_pressure",
                "Gauge pressure of the air above the oil, also from a leak test.",
                unit="mbar",
                symbol="p_L",
                required=False,
                default=0.0,
                default_reason="vented tank",
                hard_min=0.0,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
            positive(
                "elastic_modulus",
                "Elastic modulus of the wall.",
                "GPa",
                "E",
                required=False,
                default=206.0,
                default_reason="steel",
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the wall.",
                symbol="ν",
                required=False,
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "allowable_stress", "Allowable bending stress, to get the thickness.", "MPa", "σ_all", required=False
            ),
            positive("allowable_deflection", "Allowable bulge, to get the thickness.", "mm", "w_all", required=False),
        ),
        outputs=(
            Output("bending_stress", "Greatest bending stress in the panel.", "MPa", "σ_b"),
            Output("deflection", "Greatest bulge.", "mm", "w"),
            Output("thickness_for_stress", "Thickness at the allowable stress.", "mm", "t_σ"),
            Output("thickness_for_deflection", "Thickness at the allowable bulge.", "mm", "t_w"),
            Output("utilization", "Bending stress over the allowable one.", "1", "U"),
            Output("bottom_pressure", "Pressure at the lower edge.", "mbar", "p_u"),
            Output("wall_force", "Force of oil and air on the panel.", "kN", "F"),
        ),
        formulas=(
            "q(y) = p_L + ρ·g·(h_0 + y), p_u = q(b)",
            "D = E·t³/[12·(1 − ν²)]",
            "∂⁴w/∂x⁴ + 2·∂⁴w/∂x²∂y² + ∂⁴w/∂y⁴ = q/D, w = M = 0 at all four edges",
            "M_x = −D·(∂²w/∂x² + ν·∂²w/∂y²), M_y = −D·(∂²w/∂y² + ν·∂²w/∂x²)",
            "σ_b = 6·max(M_x, M_y)/t²",
            "t_σ = t·√(σ_b/σ_all), t_w = t·(w/w_all)^(1/3)",
            "F = [p_L + ρ·g·(h_0 + b/2)]·a·b",
        ),
        assumptions=(
            (
                "All four edges are held but free to turn: bottom, lid, corners or stiffeners do not bend "
                "outwards themselves."
            ),
            ("Thin plate with small deflection."),
        ),
        limitations=(
            ("An open tank without a rim or lid has a free upper edge: it bends more than this."),
            ("Welded corners hold the edge partly: the middle then carries less, but the corner itself is stressed."),
            ("A stiffener needs its own check as a beam."),
        ),
        sources=(PLATE,),
        related=(
            "mechanical/F-7002",
            "mechanical/F-7008",
            "mechanical/P-228",
        ),
        formula=_formula,
    )
)
