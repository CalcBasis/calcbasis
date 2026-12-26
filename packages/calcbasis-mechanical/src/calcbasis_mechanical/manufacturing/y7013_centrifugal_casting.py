"""mechanical/Y-7013 — centrifugal casting speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GRAVITY, ROTATION, round_area, scope_error

CALC_ID = "mechanical/Y-7013"


def _formula(v, ctx):
    outside, bore, length = v["outside_diameter"] / 1000.0, v["bore_diameter"] / 1000.0, v["length"] / 1000.0
    if bore >= outside:
        raise scope_error(CALC_ID, "the bore is not smaller than the outside.", "Check the diameters.")
    radius = {"outside": outside, "middle": 0.5 * (outside + bore), "bore": bore}[v["counted_at"]] / 2.0
    omega = math.sqrt(v["g_number"] * GRAVITY / radius)
    section = round_area(outside) - round_area(bore)
    volume, top = section * length, bore
    if v["axis"] == "upright":
        grow = 8.0 * GRAVITY * length / omega**2
        top = math.sqrt(bore**2 + grow)
        if top >= outside:
            raise scope_error(CALC_ID, "the metal does not reach the upper end.", "Turn faster or cast shorter.")
        volume -= math.pi / 8.0 * grow * length
    inner_g = omega**2 * 0.5 * bore / GRAVITY
    if v["axis"] == "level" and inner_g < 3.0:
        ctx.warn("metal_may_rain", "With only a few g at the bore the metal can slip or fall from the top.")
    return {
        "speed": 30.0 * omega / math.pi,
        "surface_speed": 0.5 * omega * outside,
        "wall_pressure": v["metal_density"] * omega**2 * (outside**2 - bore**2) / 8000.0,
        "bore_g": inner_g,
        "top_bore": 1000.0 * top,
        "mass": v["metal_density"] * volume,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Centrifugal casting speed",
        version="1.0.0",
        summary="Speed of a rotating mould for a wanted number of g at the bore, the middle or the outside, the pressure of the metal on the mould, the mass to pour and the change of bore over the length when the axis is upright.",
        keywords=(
            "centrifugal casting",
            "G factor",
            "mould speed",
            "pipe casting",
            "离心铸造",
            "离心转速",
            "重力系数",
            "重力倍数",
        ),
        inputs=(
            Param(
                "outside_diameter",
                "Outside diameter of the casting.",
                unit="mm",
                symbol="D_o",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bore_diameter",
                "Diameter of the bore, at the lower end if the axis is upright.",
                unit="mm",
                symbol="D_i",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the casting.", unit="mm", symbol="L", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "g_number", "Centrifugal acceleration over gravity.", symbol="G", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "counted_at",
                "Place where the number of g is counted.",
                kind="choice",
                choices=("outside", "middle", "bore"),
            ),
            Param(
                "metal_density",
                "Density of the liquid metal.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "axis",
                "Direction of the axis.",
                kind="choice",
                choices=("level", "upright"),
                required=False,
                default="level",
                default_reason="usual for pipes",
            ),
        ),
        outputs=(
            Output("speed", "Speed of the mould.", "rpm", "N"),
            Output("surface_speed", "Speed of the outside of the casting.", "m/s", "v"),
            Output("wall_pressure", "Pressure of the liquid metal on the mould.", "kPa", "p"),
            Output("bore_g", "Number of g at the bore.", "1", "G_i"),
            Output("top_bore", "Bore at the upper end; the same bore if the axis is level.", "mm", "D_t"),
            Output("mass", "Metal to pour.", "kg", "m"),
        ),
        formulas=(
            "ω = √(G·g/r), N = 60·ω/(2·π)",
            "p = ρ·ω²·(D_o² − D_i²)/8",
            "D_t² = D_i² + 8·g·L/ω² (upright)",
        ),
        assumptions=(
            "The metal turns with the mould and is still liquid.",
            "The free surface of an upright casting is a paraboloid.",
        ),
        limitations=(
            "The number of g to choose depends on metal, wall and mould coating.",
            "The pressure at the lower end of an upright casting is higher by its liquid head.",
            "Stresses in the mould and its rollers are not checked.",
        ),
        sources=(ROTATION,),
        related=(
            "mechanical/Y-7001",
            "mechanical/Y-7012",
        ),
        formula=_formula,
    )
)
