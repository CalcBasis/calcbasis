"""mechanical/D-2405 — tubes, downtake and tube sheet of a calandria."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import CALANDRIA, positive, share

CALC_ID = "mechanical/D-2405"


def _formula(v, ctx):
    do, length = v["tube_outside_diameter"] / 1000.0, v["tube_length"]
    count = math.ceil(v["area"] * (1.0 + v["area_margin"]) / (math.pi * do * length) - 1e-9)
    pitch = v["pitch_ratio"] * do
    field = count * math.sqrt(3.0) / 2.0 * pitch**2 / v["field_use"]
    tubes = count * math.pi / 4.0 * do**2
    share = v["downtake_share"]
    if not 0.4 <= share <= 0.7:
        ctx.warn("downtake", "The downtake is usually 40 to 70 % of the cross section of the tubes.")
    down = share * tubes
    if not 1.2 <= length <= 3.1:
        ctx.warn("tube_length", "Short tube evaporators usually have tubes of about 1.2 to 3 m.")
    return {
        "tubes": count,
        "tube_pitch": 1000.0 * pitch,
        "tube_field_area": field,
        "downtake_area": down,
        "downtake_diameter": 1000.0 * math.sqrt(4.0 * down / math.pi),
        "tube_sheet_diameter": 1000.0 * math.sqrt(4.0 * (field + down) / math.pi),
        "installed_area": count * math.pi * do * length,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Calandria evaporator: tubes, downtake and tube sheet",
        version="1.0.0",
        summary=(
            "Number of tubes, diameter of the central downtake and diameter of the tube sheet of a short tube "
            "vertical evaporator with a triangular pitch."
        ),
        keywords=(
            "calandria",
            "standard evaporator",
            "Robert evaporator",
            "central downcomer",
            "short tube vertical evaporator",
            "tube sheet diameter",
            "中央循环管蒸发器",
            "标准式蒸发器",
            "降液管",
            "管板直径",
            "加热管数",
        ),
        inputs=(
            positive("area", "Heating surface needed, on the outside of the tubes.", "m**2", "A"),
            share(
                "area_margin",
                "Additional surface.",
                "y_A",
                required=False,
                default=0.1,
                default_reason="about 10 % is common",
            ),
            positive("tube_outside_diameter", "Outside diameter of the tubes.", "mm", "d_o"),
            positive("tube_length", "Length of the tubes.", "m", "l"),
            Param(
                "pitch_ratio",
                "Distance of the tubes over their outside diameter, on a triangular pitch.",
                unit="1",
                symbol="R_p",
                required=False,
                default=1.25,
                default_reason="common for tube bundles",
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "field_use",
                "Part of the tube field that can be used near its edges. Between 0.8 and 1.",
                unit="1",
                symbol="z_f",
                required=False,
                default=0.9,
                default_reason="middle of the usual range",
                hard_min=0.5,
                hard_max=1.0,
            ),
            positive(
                "downtake_share",
                "Area of the downtake over the cross section of all tubes.",
                "1",
                "y_d",
                required=False,
                default=0.5,
                default_reason="within the usual 0.4 to 0.7",
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("tubes", "Number of tubes.", "1", "n_t"),
            Output("tube_sheet_diameter", "Diameter of the tube sheet.", "mm", "D_s"),
            Output("downtake_diameter", "Inside diameter of the central downtake.", "mm", "D_d"),
            Output("tube_pitch", "Distance between the tubes.", "mm", "p_t"),
            Output("tube_field_area", "Area of the tube sheet for the tubes.", "m**2", "A_t"),
            Output("downtake_area", "Area of the downtake.", "m**2", "A_d"),
            Output("installed_area", "Heating surface of these tubes.", "m**2", "A_i"),
        ),
        formulas=(
            "n_t = A·(1 + y_A)/(π·(d_o/1000)·l), rounded up",
            "p_t = R_p·d_o",
            "A_t = n_t·(√3/2)·(p_t/1000)²/z_f",
            "A_d = y_d·n_t·(π/4)·(d_o/1000)²",
            "D_d = 1000·(4·A_d/π)^½, D_s = 1000·[4·(A_t + A_d)/π]^½",
            "A_i = n_t·π·(d_o/1000)·l",
        ),
        assumptions=(
            ("Triangular pitch, on which each tube takes the area of two triangles."),
            ("The cross section of the tubes is counted with their outside diameter, as in the source."),
        ),
        limitations=(
            ("The wall of the downtake and the rim of the tube sheet with its flange come on top."),
            ("The real number of tubes follows from a drawing of the layout."),
        ),
        sources=(CALANDRIA,),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2408",
            "mechanical/D-2009",
            "mechanical/V-9308",
        ),
        formula=_formula,
    )
)
