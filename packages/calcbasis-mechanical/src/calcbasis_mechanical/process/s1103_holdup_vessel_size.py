"""mechanical/S-1103 — vessel size for a liquid residence time."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import MECHANICS, positive, share

CALC_ID = "mechanical/S-1103"


def _formula(v, ctx):
    volume = v["liquid_flow"] / 60.0 * v["residence_time"]
    shell = volume / v["fill_share"]
    d = v["vessel_diameter"]
    if d is None:
        d = (4.0 * shell / (math.pi * v["length_ratio"])) ** (1.0 / 3.0)
    length = 4.0 * shell / (math.pi * d**2)
    ratio = length / d
    if not 1.5 <= ratio <= 6.0:
        ctx.warn("unusual_shape", f"The length is {ratio:.3g} times the diameter; 3 to 5 is common.")
    return {
        "liquid_volume": volume,
        "shell_volume": shell,
        "diameter": d * 1000.0,
        "length": length * 1000.0,
        "shape_ratio": ratio,
        "minute_height": 4.0 * v["liquid_flow"] / 60.0 / (math.pi * d**2) * 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vessel size for a liquid residence time",
        version="1.0.0",
        summary=(
            "Liquid volume that a residence or hold-up time asks for, and the diameter and length of the "
            "cylindrical shell that holds it at the chosen filling. Give a length-to-diameter ratio, or a "
            "diameter to get the length."
        ),
        keywords=(
            "residence time vessel",
            "hold-up time",
            "holdup volume",
            "retention time drum size",
            "length to diameter ratio",
            "停留时间",
            "持液量",
            "缓冲时间",
            "容器尺寸",
            "长径比",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow through the vessel.", "m**3/h", "Q_l"),
            positive("residence_time", "Time the liquid has to stay in the vessel.", "min", "t"),
            share(
                "fill_share",
                "Share of the shell volume that is filled with liquid at the level the time counts for.",
                "f",
                required=False,
                default=0.5,
                default_reason="half full, a common normal level",
            ),
            positive(
                "length_ratio",
                "Length of the shell over its diameter. Not used if the diameter is given.",
                "1",
                "λ",
                required=False,
                default=3.0,
                default_reason="common range 3 to 5",
            ),
            positive("vessel_diameter", "Inside diameter, if it is fixed.", "m", "D_g", required=False),
        ),
        outputs=(
            Output("liquid_volume", "Liquid held at the chosen filling.", "m**3", "V_l"),
            Output("shell_volume", "Volume of the cylindrical shell.", "m**3", "V_s"),
            Output("diameter", "Inside diameter of the shell.", "mm", "D"),
            Output("length", "Length or height of the shell between the tangent lines.", "mm", "L"),
            Output("shape_ratio", "Length over diameter.", "1", "x_L"),
            Output("minute_height", "Height one minute of flow takes up in an upright vessel.", "mm", "h_1"),
        ),
        formulas=(
            "V_l = Q_l·t, V_s = V_l/f",
            "D = [4·V_s/(π·λ)]^(1/3), or D = D_g",
            "L = 4·V_s/(π·D²), x_L = L/D",
            "h_1 = 4·Q_l·(1 min)/(π·D²)",
        ),
        assumptions=(
            ("Only the cylindrical shell counts; the heads are a reserve."),
            ("All of the liquid takes part in the flow."),
        ),
        limitations=(
            ("The time itself comes from your process or company standard."),
            (
                "In a horizontal vessel the filling is a share of the cross-section, not of the height; "
                "mechanical/S-2102 links the two."
            ),
            ("Dead corners shorten the real residence time."),
        ),
        sources=(MECHANICS,),
        related=(
            "mechanical/S-2102",
            "mechanical/S-7001",
            "mechanical/V-1012",
            "mechanical/V-1013",
        ),
        formula=_formula,
    )
)
