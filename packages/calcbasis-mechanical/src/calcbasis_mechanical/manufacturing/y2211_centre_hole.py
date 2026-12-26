"""mechanical/Y-2211 — centre hole: depth, mouth and pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import SHAPE, STATICS, one_of, scope_error

CALC_ID = "mechanical/Y-2211"


def _formula(v, ctx):
    slope = math.tan(math.radians(v["cone_angle"] / 2.0))
    pilot = v["pilot_diameter"]
    if one_of(CALC_ID, v, ("mouth_diameter", "depth")) == "depth":
        cone = v["depth"] - v["pilot_length"]
        mouth = pilot + 2.0 * cone * slope
    else:
        mouth = v["mouth_diameter"]
        cone = (mouth - pilot) / (2.0 * slope)
    if cone <= 1e-9 * pilot:
        raise scope_error(CALC_ID, "there is no cone for the centre.", "Drill deeper than the pilot.")
    ring = math.pi / 4.0 * (mouth**2 - pilot**2)
    back = v["radial_force"] * slope
    if v["axial_force"] > 0.0 and back > v["axial_force"]:
        ctx.warn("centre_pushed_back", "Without friction the load across the axis drives the centre back: push harder.")
    return {
        "plunge_depth": v["pilot_length"] + cone,
        "mouth": mouth,
        "cone_depth": cone,
        "seat_area": ring / math.sin(math.radians(v["cone_angle"] / 2.0)),
        "axial_pressure": v["axial_force"] / ring,
        "radial_pressure": 2.0 * v["radial_force"] / ((mouth + pilot) * cone),
        "lifting_force": back,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Centre hole: depth, mouth and pressure",
        version="1.0.0",
        summary="Plunge depth of a centre drill for a wanted mouth diameter, or the mouth for a depth, with the seat of the centre and the pressure on it from the push of the tailstock and the weight.",
        keywords=(
            "centre hole",
            "center drill",
            "60 degree centre",
            "tailstock force",
            "seat pressure",
            "中心孔",
            "中心钻",
            "顶尖",
            "尾座顶紧力",
        ),
        inputs=(
            Param(
                "pilot_diameter", "Diameter of the pilot.", unit="mm", symbol="d", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "pilot_length",
                "Length of the pilot with its point.",
                unit="mm",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cone_angle",
                "Full angle of the cone.",
                unit="deg",
                symbol="θ",
                required=False,
                default=60.0,
                default_reason="usual centre",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=170.0,
            ),
            Param(
                "mouth_diameter",
                "Diameter at the face, to get the depth.",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Plunge depth, to get the mouth.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axial_force",
                "Push of the centre.",
                unit="N",
                symbol="F_a",
                required=False,
                default=0.0,
                default_reason="not checked",
                hard_min=0.0,
            ),
            Param(
                "radial_force",
                "Load across the axis: part of the weight and the cutting force.",
                unit="N",
                symbol="F_r",
                required=False,
                default=0.0,
                default_reason="not checked",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("plunge_depth", "Plunge depth of the drill.", "mm", "t_r"),
            Output("mouth", "Diameter at the face.", "mm", "D_r"),
            Output("cone_depth", "Depth of the cone.", "mm", "t_k"),
            Output("seat_area", "Surface of the cone.", "mm**2", "A_k"),
            Output("axial_pressure", "Pressure from the push.", "MPa", "p_a"),
            Output(
                "radial_pressure", "Mean pressure from the load across the axis, over the projected seat.", "MPa", "p_r"
            ),
            Output(
                "lifting_force", "Push that the load across the axis tries to drive the centre back with.", "N", "F_b"
            ),
        ),
        formulas=(
            "t_k = (D − d)/(2·tan(θ/2)), t_r = l + t_k",
            "A_k = π·(D² − d²)/(4·sin(θ/2))",
            "p_a = 4·F_a/(π·(D² − d²))",
            "p_r = 2·F_r/((D + d)·t_k)",
            "F_b = F_r·tan(θ/2)",
        ),
        assumptions=("The centre fits the cone over its whole length.",),
        limitations=(
            "The pressures are means; a centre with another angle touches only one edge.",
            "The forces of the cut at the centre come from the balance of the part; see mechanical/Y-2004.",
        ),
        sources=(
            SHAPE,
            STATICS,
        ),
        related=(
            "mechanical/Y-2004",
            "mechanical/Y-2210",
            "mechanical/Y-2205",
        ),
        formula=_formula,
    )
)
