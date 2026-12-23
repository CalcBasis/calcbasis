"""mechanical/S-4110 — pressure loss of structured packing below loading."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STRUCTURED_PACKING, G, positive, share

CALC_ID = "mechanical/S-4110"


def _formula(v, ctx):
    area = math.pi * (v["column_diameter"] / 1000.0) ** 2 / 4.0
    gas, liquid = v["gas_flow"] / 3600.0 / area, v["liquid_flow"] / 3600.0 / area
    slope = math.sin(math.radians(v["channel_angle"]))
    side, void = v["channel_side"] / 1000.0, v["void_share"]
    film = (3.0 * v["liquid_viscosity"] / 1000.0 * liquid / (v["liquid_density"] * v["packing_area"] * G * slope)) ** (
        1.0 / 3.0
    )
    held = v["packing_area"] * film
    if held >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid film fills the channels. No result is returned.",
            hint="Take a wider column or a coarser packing.",
        )
    friction = 0.44 * (math.sin(math.radians(45.0)) / slope) ** 1.2
    root = math.sqrt(v["gas_density"])
    up = gas / ((1.0 - held) * void * slope)
    down = liquid / (held * void * slope)
    wet = friction * (up + down) ** 2 * v["gas_density"] / (2.0 * side)
    dry = friction * (gas / (void * slope)) ** 2 * v["gas_density"] / (2.0 * side)
    out = {
        "f_factor": gas * root,
        "liquid_load": liquid * 3600.0,
        "film_thickness": film * 1000.0,
        "holdup": held,
        "relative_f_factor": (up + down) * root,
        "friction_factor": friction,
        "dry_pressure_drop": dry,
        "pressure_drop": wet,
    }
    if v["bed_height"] is not None:
        out["bed_pressure_drop"] = wet * v["bed_height"] / 1000.0
    if wet > 125.0:
        ctx.warn("loading", "Above about 125 Pa/m loading may start; the real pressure loss is then higher.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Structured packing: pressure loss and liquid hold-up",
        version="1.0.0",
        summary=(
            "Pressure loss of corrugated sheet packing with liquid below the loading point, from the size and "
            "angle of its channels, with the liquid film and hold-up. Shows if the packing comes close to "
            "loading."
        ),
        keywords=(
            "structured packing pressure drop",
            "corrugated sheet packing",
            "structured packing hold-up",
            "packing F-factor",
            "liquid film structured packing",
            "规整填料",
            "波纹板填料",
            "规整填料压降",
            "填料持液量",
            "F因子",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the conditions in the column.", "m**3/h", "Q_g"),
            positive("gas_density", "Density of the gas.", "kg/m**3", "ρ_g"),
            positive("liquid_flow", "Liquid flow.", "m**3/h", "Q_l"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_l"),
            positive("column_diameter", "Inside diameter of the column.", "mm", "D"),
            positive("packing_area", "Surface of the packing per volume, from the maker.", "m**2/m**3", "a_p"),
            positive("channel_side", "Length of the sloping side of a channel, from the maker.", "mm", "s"),
            Param(
                "channel_angle",
                "Angle of the channels to the horizontal.",
                unit="deg",
                symbol="θ",
                hard_min=20.0,
                hard_max=80.0,
                required=False,
                default=45.0,
                default_reason="usual angle",
            ),
            share("void_share", "Free volume of the dry packing over the whole volume, from the maker.", "ε"),
            positive("bed_height", "Height of the packing, for the whole pressure loss.", "m", "H", required=False),
        ),
        outputs=(
            Output("f_factor", "F-factor over the empty column.", "kg**0.5/(m**0.5*s)", "F_s"),
            Output("liquid_load", "Liquid per cross-section.", "m/h", "B"),
            Output("film_thickness", "Thickness of the liquid film.", "mm", "δ"),
            Output("holdup", "Liquid in the free volume.", "1", "h_L"),
            Output("relative_f_factor", "F-factor in the channels, relative to the film.", "kg**0.5/(m**0.5*s)", "F_r"),
            Output("friction_factor", "Friction factor.", "1", "f"),
            Output("dry_pressure_drop", "Pressure loss of the dry packing per metre.", "Pa/m", "p_d"),
            Output("pressure_drop", "Pressure loss with liquid per metre.", "Pa/m", "p_w"),
            Output("bed_pressure_drop", "Pressure loss of the bed.", "kPa", "p_b"),
        ),
        formulas=(
            "u_g = 4·Q_g/(π·D²), u_l = 4·Q_l/(π·D²)",
            "δ = [3·μ_l·u_l/(ρ_l·a_p·g·sin θ)]^(1/3), h_L = a_p·δ",
            "F_s = u_g·ρ_g^0.5",
            "F_r = {u_g/[(1 − h_L)·ε·sin θ] + u_l/(h_L·ε·sin θ)}·ρ_g^0.5",
            "f = 0.44·(sin 45°/sin θ)^1.2",
            "p_w = f·F_r²/(2·s), p_d = f·[F_s/(ε·sin θ)]²/(2·s)",
            "p_b = p_w·H",
        ),
        assumptions=(("The liquid runs down as a smooth film that wets the whole packing."),),
        limitations=(
            (
                "The model holds below the loading point. Its authors saw loading start at 125 to 200 Pa/m; above "
                "that the calculation gives too little."
            ),
            (
                "It was fitted in a column of 0.4 m. Narrow columns have more loss at the wall: 0.5 instead of "
                "0.44 at 0.1 m."
            ),
            ("Flooding is not calculated. Take the limit of the maker, or mechanical/S-4102 for an estimate."),
        ),
        sources=(STRUCTURED_PACKING,),
        related=(
            "mechanical/S-4102",
            "mechanical/S-4103",
            "mechanical/S-4106",
        ),
        formula=_formula,
    )
)
