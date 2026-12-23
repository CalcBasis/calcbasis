"""mechanical/D-2408 — diameter and height of the vapour space."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import (
    CALANDRIA,
    IF97,
    one_of,
    positive,
    region2,
    saturation_temperature,
    scope_error,
)

CALC_ID = "mechanical/D-2408"

VELOCITY_CONSTANT = 0.0172  # m/s


def _formula(v, ctx):
    liquid = v["liquid_density"]
    if one_of(CALC_ID, v, ("vapor_density", "absolute_pressure")) == "vapor_density":
        vapor = v["vapor_density"]
    else:
        p = v["absolute_pressure"] / 1000.0
        vapor = 1.0 / region2(saturation_temperature(p), p)["v"]
    if vapor >= liquid:
        raise scope_error(CALC_ID, "the vapour must be lighter than the liquid.", "Check the two densities.")
    root = math.sqrt((liquid - vapor) / vapor)
    speed = v["entrainment_ratio"] * VELOCITY_CONSTANT * root
    flow = v["vapor_flow"] / vapor / 3600.0
    area = flow / speed
    diameter = math.sqrt(4.0 * area / math.pi)
    out = {
        "diameter": 1000.0 * diameter,
        "allowed_velocity": speed,
        "vapor_volume_flow": flow,
        "area": area,
        "vapor_density_used": vapor,
    }
    if v["tube_sheet_diameter"] is not None:
        out["height"] = v["height_ratio"] * v["tube_sheet_diameter"] / 1000.0
    if v["chosen_diameter"] is not None:
        real = flow / (math.pi / 4.0 * (v["chosen_diameter"] / 1000.0) ** 2)
        out["chosen_velocity"] = real
        out["chosen_ratio"] = real / (VELOCITY_CONSTANT * root)
        if real > speed * (1.0 + 1e-9):
            ctx.warn("too_narrow", "In the chosen drum the vapour is faster than allowed and carries drops along.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Vapour space of an evaporator: diameter and height",
        version="1.0.0",
        summary=(
            "Diameter of the evaporator drum in which the vapour rises slowly enough to drop its liquid, with its "
            "height over the tube sheet."
        ),
        keywords=(
            "evaporator body diameter",
            "vapor head",
            "flash chamber size",
            "entrainment velocity",
            "disengagement space",
            "蒸发室直径",
            "分离室高度",
            "蒸发器分离空间",
            "雾沫夹带",
            "二次蒸汽流速",
        ),
        inputs=(
            positive("vapor_flow", "Vapour that leaves the drum.", "kg/h", "V"),
            positive("liquid_density", "Density of the boiling liquid.", "kg/m**3", "ρ_l"),
            positive(
                "vapor_density", "Density of the vapour. Give this or the pressure.", "kg/m**3", "ρ_v", required=False
            ),
            Param(
                "absolute_pressure",
                "Absolute pressure in the drum, for saturated steam.",
                unit="kPa",
                symbol="p",
                required=False,
                hard_min=1.0,
                hard_max=20000.0,
            ),
            positive(
                "entrainment_ratio",
                "Velocity over the one that the relation takes as unit. 1.3 belongs to a drum with a wire mesh.",
                "1",
                "R_d",
                required=False,
                default=1.3,
                default_reason="drum with a wire mesh",
                hard_max=5.0,
            ),
            positive("tube_sheet_diameter", "Diameter of the tube sheet, for the height.", "mm", "D_s", required=False),
            positive(
                "height_ratio",
                "Height over the diameter of the tube sheet, usually 2 to 5.",
                "1",
                "R_h",
                required=False,
                default=4.0,
                default_reason="value of the example in the source",
                hard_max=20.0,
            ),
            positive("chosen_diameter", "Diameter of a drum to check.", "mm", "D_c", required=False),
        ),
        outputs=(
            Output("diameter", "Smallest diameter of the drum.", "mm", "D"),
            Output("height", "Height of the vapour space.", "m", "h_v"),
            Output("allowed_velocity", "Vapour velocity allowed.", "m/s", "u_a"),
            Output("vapor_volume_flow", "Volume flow of the vapour.", "m**3/s", "Q_v"),
            Output("area", "Cross section needed.", "m**2", "A"),
            Output("vapor_density_used", "Density of the vapour.", "kg/m**3", "ρ_s"),
            Output("chosen_velocity", "Velocity in the chosen drum.", "m/s", "u_c"),
            Output("chosen_ratio", "Its velocity ratio.", "1", "R_c"),
        ),
        formulas=(
            "u_a = 0.0172·R_d·[(ρ_l − ρ_s)/ρ_s]^½",
            "Q_v = V/(3600·ρ_s), A = Q_v/u_a, D = 1000·(4·A/π)^½",
            "h_v = R_h·D_s/1000",
            "u_c = Q_v/[(π/4)·(D_c/1000)²], R_c = u_c/{0.0172·[(ρ_l − ρ_s)/ρ_s]^½}",
        ),
        assumptions=(
            ("The vapour fills the cross section evenly."),
            ("The pressure stands for saturated steam; superheat by the boiling point rise is neglected."),
        ),
        limitations=(
            ("Liquids that foam need much more space."),
            ("The ratio without a mesh is not given by the source; take it from a test or from mechanical/S-1003."),
        ),
        sources=(
            CALANDRIA,
            IF97,
        ),
        related=(
            "mechanical/D-2405",
            "mechanical/D-2409",
            "mechanical/D-2001",
            "mechanical/S-1003",
        ),
        formula=_formula,
    )
)
