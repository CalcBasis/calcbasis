"""mechanical/Y-5306 — tube hydroforming: yield, burst and corner pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import TUBE_PRESSURE, need, scope_error

CALC_ID = "mechanical/Y-5306"


CORNER = ("corner_radius", "corner_flow_stress")


def _formula(v, ctx):
    wall, outer = v["thickness"], v["outer_diameter"]
    if wall > outer / 10.0:
        raise scope_error(CALC_ID, "the wall is thicker than a tenth of the diameter.", "Use a thick-wall model.")
    thin = 2.0 * wall / (outer - wall)
    if v["tensile_strength"] < v["yield_strength"]:
        raise scope_error(CALC_ID, "the tensile strength is below the yield strength.", "Swap the two values.")
    out = {"yield_pressure": thin * v["yield_strength"], "burst_pressure": thin * v["tensile_strength"]}
    if any(v[k] is not None for k in CORNER):
        need(CALC_ID, v, CORNER, "the corner pressure")
        gauge = wall if v["corner_thickness"] is None else v["corner_thickness"]
        radius = v["corner_radius"]
        if gauge >= radius:
            raise scope_error(CALC_ID, "the inside of the corner would be sharp.", "Give a radius above the thickness.")
        plane = 2.0 / math.sqrt(3.0) * v["corner_flow_stress"]
        out["corner_pressure"] = plane * math.log(radius / (radius - gauge))
        out["corner_estimate"] = plane * gauge / (radius - gauge / 2.0)
        if radius < 2.0 * gauge:
            ctx.warn(
                "tight_corner", "A radius below twice the wall needs very high pressure and tends to split; open it up."
            )
    if v["part_perimeter"] is not None:
        growth_ = v["part_perimeter"] / (math.pi * outer) - 1.0
        if growth_ < 0.0:
            ctx.warn("tube_too_large", "The tube is larger than the part and will fold in the die.")
        out["expansion"] = 100.0 * growth_
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tube hydroforming: yield, burst and corner pressure",
        version="1.0.0",
        summary="Pressure at which a tube starts to bulge, pressure at which it bursts when it is free, and pressure to fill the corner radius of the die, with the hoop strain up to the die wall.",
        keywords=(
            "tube hydroforming",
            "internal pressure",
            "calibration pressure",
            "corner radius",
            "burst",
            "内高压成形",
            "液压胀形",
            "整形压力",
            "圆角半径",
            "爆破压力",
        ),
        inputs=(
            Param(
                "outer_diameter",
                "Outside diameter of the tube.",
                unit="mm",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("thickness", "Wall thickness.", unit="mm", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "yield_strength",
                "Yield strength of the tube.",
                unit="MPa",
                symbol="σ_y",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tensile_strength",
                "Tensile strength of the tube.",
                unit="MPa",
                symbol="σ_u",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corner_radius",
                "Outside radius of the tightest corner of the part.",
                unit="mm",
                symbol="r_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corner_thickness",
                "Wall thickness at the corner.",
                unit="mm",
                symbol="t_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corner_flow_stress",
                "Flow stress of the wall at the corner at the end.",
                unit="MPa",
                symbol="σ_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "part_perimeter",
                "Outside perimeter of the part.",
                unit="mm",
                symbol="U",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("yield_pressure", "Pressure at which the free tube starts to bulge.", "MPa", "p_y"),
            Output("burst_pressure", "Pressure at which the free tube bursts.", "MPa", "p_b"),
            Output("corner_pressure", "Pressure to form the corner radius.", "MPa", "p_c"),
            Output("corner_estimate", "The same with the thin wall formula.", "MPa", "p_t"),
            Output("expansion", "Growth of the perimeter.", "percent", "ε_h"),
        ),
        formulas=(
            "p_y = 2·t·σ_y/(D − t), p_b = 2·t·σ_u/(D − t)",
            "p_c = (2/√3)·σ_c·ln(r_c/(r_c − t_c))",
            "ε_h = U/(π·D) − 1",
        ),
        assumptions=(
            "Thin tube with free ends and no axial force for the start of bulging and the burst.",
            "In the corner the wall flows in plane strain and does not slide on the die.",
        ),
        limitations=(
            "Axial feed lowers the pressure to start bulging and delays the burst.",
            "The burst uses the first wall and the tensile strength; a tube that has already grown bursts at a lower pressure, a die wall holds it higher.",
        ),
        sources=(TUBE_PRESSURE,),
        related=(
            "mechanical/Y-5308",
            "mechanical/Y-5402",
            "mechanical/Y-5505",
        ),
        formula=_formula,
    )
)
