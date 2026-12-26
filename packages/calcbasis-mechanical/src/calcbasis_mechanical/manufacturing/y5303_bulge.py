"""mechanical/Y-5303 — bulging a sheet into a dome."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MEMBRANE, scope_error

CALC_ID = "mechanical/Y-5303"


def _formula(v, ctx):
    a, h = v["opening_radius"], v["height"]
    if h > a * (1.0 + 1e-12):
        raise scope_error(
            CALC_ID, "the dome is higher than a half ball.", "Use a height up to the radius of the opening."
        )
    slope = (h / a) ** 2
    strain = 2.0 * math.log1p(slope)
    radius = (a**2 + h**2) / (2.0 * h)
    thick = v["thickness"] * math.exp(-strain)
    pressure = 2.0 * v["strength_coefficient"] * strain ** v["hardening_exponent"] * thick / radius
    out = {
        "dome_radius": radius,
        "top_strain": strain,
        "top_thickness": thick,
        "pressure": pressure,
        "force": math.pi * a**2 * pressure / 1000.0,
        "mean_thickness": v["thickness"] / (1.0 + slope),
    }
    if v["strain_limit"] is not None:
        out["largest_height"] = a * math.sqrt(math.expm1(0.5 * v["strain_limit"]))
        if strain > v["strain_limit"] * (1.0 + 1e-9):
            ctx.warn("sheet_tears", "The top is thinned past the strain limit: form in steps or let sheet flow in.")
    if v["thickness"] > 0.1 * a:
        ctx.warn("thick_sheet", "The sheet is thick for a membrane: bending adds to the pressure.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bulging a sheet into a dome",
        version="1.0.0",
        summary="Pressure and force to bulge a clamped round sheet to a given height, thinning at the top, and the height at which the strain limit of the sheet is reached.",
        keywords=(
            "bulging",
            "dome height",
            "hydraulic bulge",
            "stretch forming",
            "胀形",
            "胀形力",
            "胀形高度",
            "液压胀形",
        ),
        inputs=(
            Param(
                "opening_radius",
                "Radius of the clamped opening.",
                unit="mm",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("height", "Height of the dome.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "thickness", "Thickness of the sheet.", unit="mm", symbol="t_0", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "strength_coefficient",
                "Strength coefficient K of the hardening curve.",
                unit="MPa",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("hardening_exponent", "Hardening exponent n.", symbol="n", hard_min=0.0, hard_max=1.0),
            Param(
                "strain_limit",
                "Thickness strain at which the sheet tears, as a positive number.",
                symbol="ε_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("dome_radius", "Radius of the dome.", "mm", "R"),
            Output("top_strain", "Thickness strain at the top.", "1", "ε"),
            Output("top_thickness", "Thickness at the top.", "mm", "t"),
            Output("pressure", "Pressure at this height.", "MPa", "p"),
            Output("force", "Force on the opening.", "kN", "F"),
            Output("largest_height", "Height at the strain limit.", "mm", "h_x"),
            Output("mean_thickness", "Mean thickness of the dome.", "mm", "t_m"),
        ),
        formulas=(
            "R = (a² + h²)/(2·h)",
            "ε = 2·ln(1 + h²/a²), t = t_0·exp(−ε)",
            "p = 2·K·εⁿ·t/R, F = π·a²·p",
            "h_x = a·√(exp(ε_x/2) − 1)",
        ),
        assumptions=(
            "The rim is clamped, and the dome is part of a ball.",
            "The top moves square to its own surface and is stretched the same in all directions.",
        ),
        limitations=(
            "With a solid punch friction moves the thinnest place away from the top.",
            "A sheet that is drawn in from the rim reaches a larger height.",
        ),
        sources=(MEMBRANE,),
        related=(
            "mechanical/Y-5403",
            "mechanical/Y-5309",
            "mechanical/Y-5401",
        ),
        formula=_formula,
    )
)
