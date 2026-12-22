"""mechanical/T-6004 — seismic base shear and overturning moment of a tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import DIAMETER, GRAVITY_INPUT, OTHER_EDITIONS, api650, optional_zero, positive
from ._seismic import CONVECTIVE, IMPULSIVE, LEVEL, effective

CALC_ID = "mechanical/T-6004"


def _formula(v, ctx):
    e = effective(v["diameter"], v["liquid_level"], v["specific_gravity"])
    a_i, a_c = v["impulsive_acceleration"], v["convective_acceleration"]
    structure = v["shell_weight"] * v["shell_centroid"] + v["roof_weight"] * v["roof_centroid"]
    shear_i = a_i * (v["shell_weight"] + v["roof_weight"] + v["bottom_weight"] + e["impulsive"])
    shear_c = a_c * e["convective"]
    shear = math.hypot(shear_i, shear_c)
    if v["roof_weight"] > 0.0 and v["roof_centroid"] == 0.0:
        ctx.warn("roof_height_missing", "The roof has a weight but no height, so it adds nothing to the moment.")
    return {
        "base_shear": shear,
        "ringwall_moment": math.hypot(
            a_i * (e["impulsive"] * e["impulsive_arm"] + structure), a_c * e["convective"] * e["convective_arm"]
        ),
        "slab_moment": math.hypot(
            a_i * (e["impulsive"] * e["impulsive_slab_arm"] + structure),
            a_c * e["convective"] * e["convective_slab_arm"],
        ),
        "impulsive_shear": shear_i,
        "convective_shear": shear_c,
        "local_shear": 2.0 * shear / (math.pi * v["diameter"]),
        "impulsive_weight": e["impulsive"],
        "convective_weight": e["convective"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic base shear and overturning moment of a tank",
        version="1.0.0",
        summary=(
            "Horizontal earthquake force on a storage tank and its overturning moment, at the shell and on the whole slab, by "
            "Appendix E of API 650."
        ),
        keywords=(
            "tank seismic base shear",
            "ringwall moment",
            "slab moment",
            "tank earthquake overturning moment",
            "储罐地震力",
            "储罐基底剪力",
            "储罐倾覆力矩",
            "环墙力矩",
        ),
        inputs=(
            DIAMETER,
            LEVEL,
            GRAVITY_INPUT,
            IMPULSIVE,
            CONVECTIVE,
            positive("shell_weight", "Weight of the shell and what is fixed to it.", "kN", "W_s"),
            positive("shell_centroid", "Height of the centre of gravity of the shell.", "m", "X_s"),
            optional_zero(
                "roof_weight",
                "Weight of the roof with 10 % of the snow load.",
                "kN",
                "W_r",
                "tank without a fixed roof",
            ),
            optional_zero(
                "roof_centroid",
                "Height of the centre of gravity of the roof above the tank bottom.",
                "m",
                "X_r",
                "tank without a fixed roof",
            ),
            optional_zero("bottom_weight", "Weight of the tank bottom.", "kN", "W_f", "not counted"),
        ),
        outputs=(
            Output("base_shear", "Horizontal force at the base.", "kN", "V"),
            Output(
                "ringwall_moment", "Moment at the base of the shell, for shell, anchors and ringwall.", "kN*m", "M_rw"
            ),
            Output("slab_moment", "Moment on the whole base, for slab and piles.", "kN*m", "M_s"),
            Output("impulsive_shear", "Impulsive part of the force.", "kN", "V_i"),
            Output("convective_shear", "Convective part of the force.", "kN", "V_c"),
            Output("local_shear", "Largest shear along the shell.", "kN/m", "V_max"),
            Output("impulsive_weight", "Liquid that moves with the tank.", "kN", "W_i"),
            Output("convective_weight", "Liquid that sloshes.", "kN", "W_c"),
        ),
        formulas=(
            "V = √(V_i² + V_c²), V_i = A_i·(W_s + W_r + W_f + W_i), V_c = A_c·W_c",
            "M_rw = √((A_i·(W_i·X_i + W_s·X_s + W_r·X_r))² + (A_c·W_c·X_c)²)",
            "M_s = √((A_i·(W_i·X_is + W_s·X_s + W_r·X_r))² + (A_c·W_c·X_cs)²)",
            "V_max = 2·V/(π·D)",
            "W_i, W_c and the heights X from mechanical/T-6003",
        ),
        assumptions=(
            "The impulsive and the convective part do not peak together, so their squares are added.",
            "The tank stands on the ground on a flat bottom.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "Some national rules ask for the plain sum of the two parts.",
            "Interaction with the soil is not counted.",
        ),
        sources=(
            api650("Appendix E, E.6.1, E.6.1.5 and E.7.7", "Base shear, both moments and the shear along the shell."),
        ),
        related=("mechanical/T-6001", "mechanical/T-6003", "mechanical/T-6006", "mechanical/T-6010"),
        formula=_formula,
    )
)
