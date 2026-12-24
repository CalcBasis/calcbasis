"""mechanical/K-3104 — diaphragm of a box girder under a wheel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, positive

CALC_ID = "mechanical/K-3104"


def _formula(v, ctx):
    width, place, depth, plate = v["box_width"], v["rail_place"], v["depth"], v["thickness"]
    if place > width:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rail is outside the box.",
            hint="Measure the place of the rail from the left web, between 0 and the distance of the webs.",
        )
    load = v["load_factor"] * v["wheel_load"]
    spread = v["rail_foot"] + 2.0 * v["cover"] * math.tan(math.radians(v["spread_angle"]))
    spread = min(spread, width)
    right = load * place / width
    left = load - right
    most = max(left, right)
    moment = load * place * (width - place) / width / 1000.0
    result = {
        "bearing_width": spread,
        "bearing_stress": load * 1000.0 / (spread * plate),
        "web_force": most,
        "plate_shear": most * 1000.0 / (depth * plate),
        "weld_shear": most * 1000.0 / (2.0 * v["weld_throat"] * depth),
        "bending_moment": moment,
        "bending_stress": 6e6 * moment / (plate * depth**2),
    }
    opening, strip = v["opening_width"], v["strip_height"]
    if (opening is None) != (strip is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: an opening needs its width and the height of the strip above it.",
            hint="Give both opening_width and strip_height, or neither.",
        )
    if opening is not None:
        if opening >= width or strip >= depth:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the opening does not fit into the diaphragm.",
                hint="The opening must be narrower than the box, and the strip lower than the diaphragm.",
            )
        result["strip_stress"] = 6.0 * (load * 1000.0 * opening / 8.0) / (plate * strip**2)
        result["strip_shear"] = load * 1000.0 / (2.0 * plate * strip)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Diaphragm of a box girder below the rail",
        version="1.0.0",
        summary="Bearing, shear, bending and weld stress of a diaphragm that takes a trolley wheel load from the rail to the webs of a box girder, also with an opening.",
        keywords=(
            "box girder diaphragm wheel load bearing stress",
            "crane girder diaphragm weld shear",
            "diaphragm with opening strip bending",
            "箱形梁 横隔板 承压 焊缝",
            "大隔板 小隔板 轮压 应力",
            "隔板开孔 应力",
        ),
        inputs=(
            positive("wheel_load", "Wheel load on the rail above the diaphragm.", "kN", "P"),
            Param(
                "load_factor",
                "Dynamic factor on the load.",
                symbol="φ",
                default=1.0,
                default_reason="load at rest",
                hard_min=1.0,
                hard_max=3.0,
            ),
            positive("rail_foot", "Width of the rail foot.", "mm", "f"),
            positive("cover", "Thickness of the top flange with any plate below the rail.", "mm", "t_f"),
            Param(
                "spread_angle",
                "Angle at which the load spreads in the flange, from the vertical.",
                unit="deg",
                symbol="α",
                default=45.0,
                default_reason="usual spread in steel",
                hard_min=0.0,
                hard_max=70.0,
            ),
            positive("box_width", "Distance between the webs.", "mm", "b"),
            Param("rail_place", "Place of the rail from the left web.", unit="mm", symbol="x", hard_min=0.0),
            positive("depth", "Height of the diaphragm.", "mm", "d"),
            positive("thickness", "Thickness of the diaphragm.", "mm", "t"),
            positive("weld_throat", "Throat of each of the two fillet welds to a web.", "mm", "a"),
            positive("opening_width", "Width of an opening in the diaphragm.", "mm", "b_o", required=False),
            positive("strip_height", "Height of the plate above the opening.", "mm", "h_s", required=False),
        ),
        outputs=(
            Output("bearing_width", "Width on which the load reaches the diaphragm.", "mm", "s"),
            Output("bearing_stress", "Bearing stress at the top edge.", "MPa", "σ_b"),
            Output("web_force", "Larger force that goes to a web.", "kN", "R"),
            Output("plate_shear", "Mean shear stress beside the web.", "MPa", "τ"),
            Output("weld_shear", "Mean shear stress in the welds to this web.", "MPa", "τ_w"),
            Output("bending_moment", "Moment of the diaphragm between the webs.", "kN*m", "M"),
            Output("bending_stress", "Bending stress of the diaphragm.", "MPa", "σ_1"),
            Output("strip_stress", "Bending stress of the strip above the opening.", "MPa", "σ_2"),
            Output("strip_shear", "Mean shear stress in the strip above the opening.", "MPa", "τ_2"),
        ),
        formulas=(
            "s = min(f + 2·t_f·tan α, b), σ_b = φ·P/(s·t)",
            "R = φ·P·max(x, b − x)/b, τ = R/(d·t), τ_w = R/(2·a·d)",
            "M = φ·P·x·(b − x)/b, σ_1 = 6·M/(t·d²)",
            "σ_2 = 6·φ·P·b_o/(8·t·h_s²), τ_2 = φ·P/(2·t·h_s)",
        ),
        assumptions=(
            "The diaphragm fits tightly below the top flange and takes the whole wheel load.",
            "The webs hold it like two supports. The moment counts the load at one point.",
            "The strip above an opening is fixed at both ends, with the wheel over its middle.",
        ),
        limitations=(
            "A diaphragm that is high compared with its width does not bend like a slender beam. The bending stress is then only a guide.",
            "Check that the plate below the rail does not buckle, and check welds and opening corners for fatigue.",
            "Forces from twisting of the box come on top.",
        ),
        sources=(STATICS,),
        related=("mechanical/K-3102", "mechanical/K-3101", "mechanical/K-3007", "mechanical/K-2101"),
        formula=_formula,
    )
)
