"""mechanical/U-9202 — SCR reactor cross-section and height."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, positive
from ._treatment import FOOT, SCR_MANUAL

CALC_ID = "mechanical/U-9202"


def _formula(v, ctx):
    face = v["gas_flow"] / 3600.0 / v["face_velocity"]
    layers = max(2, math.floor(v["volume"] / (v["nominal_height"] * face) + 0.5))
    height = v["volume"] / (layers * face) + FOOT
    total = layers + v["spare_layers"]
    if not 2.5 * FOOT * (1 - 1e-9) <= height <= 5.0 * FOOT * (1 + 1e-9):
        ctx.warn("layer_height", "The layer height is outside the usual 0.76 to 1.52 m. Change nominal_height.")
    return {
        "catalyst_area": face,
        "reactor_area": 1.15 * face,
        "side": math.sqrt(1.15 * face),
        "layers": layers,
        "layer_height": height,
        "layers_total": total,
        "height": total * (v["layer_space"] + height) + v["end_space"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Cross-section, layers and height of an SCR reactor",
        version="1.0.0",
        summary=(
            "Cross-section of an SCR reactor from the gas flow and the face velocity, number and height of the "
            "catalyst layers with spare layers, and the total height, after the EPA cost manual."
        ),
        keywords=(
            "SCR reactor dimensions",
            "catalyst layers",
            "face velocity catalyst",
            "SCR reactor height",
            "spare catalyst layer",
            "DeNOx reactor cross section",
            "SCR反应器尺寸",
            "催化剂层数",
            "备用层",
            "迎面风速",
            "脱硝反应器高度",
        ),
        inputs=(
            positive("gas_flow", "Gas flow at the temperature of the reactor.", "m**3/h", "q"),
            positive("volume", "Catalyst volume of the reactor.", "m**3", "V_c"),
            positive(
                "face_velocity",
                "Velocity on the open face of the catalyst.",
                "m/s",
                "w",
                required=False,
                default=4.8768,
                default_reason="16 ft/s, the typical value of the manual",
            ),
            positive(
                "nominal_height",
                "Height of catalyst per layer for the first estimate.",
                "m",
                "h_0",
                required=False,
                default=0.94488,
                default_reason="3.1 ft, the nominal value of the manual",
            ),
            Param(
                "spare_layers",
                "Empty layers for later catalyst.",
                unit="1",
                symbol="n_e",
                hard_min=0.0,
                hard_max=10.0,
                whole=True,
                required=False,
                default=1.0,
                default_reason="one, as in the example of the manual",
            ),
            nonnegative(
                "layer_space",
                "Height between the layers for soot blowers and loading.",
                "m",
                "c_1",
                required=False,
                default=2.1336,
                default_reason="7 ft",
            ),
            nonnegative(
                "end_space",
                "Height for the flow rectifier and above the first layer.",
                "m",
                "c_2",
                required=False,
                default=2.7432,
                default_reason="9 ft",
            ),
        ),
        outputs=(
            Output("catalyst_area", "Face area of the catalyst.", "m**2", "A_c"),
            Output("reactor_area", "Cross-section of the reactor.", "m**2", "A_R"),
            Output("side", "Side of a square reactor.", "m", "b"),
            Output("layers", "Layers with catalyst.", "1", "n_l"),
            Output("layer_height", "Height of one layer with its frame.", "m", "h_l"),
            Output("layers_total", "Layers with the spare ones.", "1", "n_t"),
            Output("height", "Height of the reactor without ducts and hoppers.", "m", "H"),
        ),
        formulas=(
            "A_c = q/(3600·w), A_R = 1.15·A_c, b = √A_R",
            "n_l = V_c/(h_0·A_c), rounded to the nearest whole number, at least 2",
            "h_l = V_c/(n_l·A_c) + 1 ft",
            "n_t = n_l + n_e, H = n_t·(c_1 + h_l) + c_2",
        ),
        assumptions=("The frames of the modules take 15 % of the cross-section.",),
        limitations=(
            "The real plan is a multiple of the modules, about 1 m by 2 m.",
            "The manual asks for layers between 2.5 and 5 ft (0.76 to 1.52 m) high with their frame.",
        ),
        sources=(SCR_MANUAL,),
        related=(
            "mechanical/U-9201",
            "mechanical/U-9204",
        ),
        formula=_formula,
    )
)
