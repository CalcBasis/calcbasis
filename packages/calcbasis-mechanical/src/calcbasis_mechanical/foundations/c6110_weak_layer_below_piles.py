"""mechanical/C-6110 — Weak layer below the tips of a pile group (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, not_negative, positive
from ._ground import _between as between
from ._piles import SCOPE, SOIL_VALUES, layers, side_sum

CALC_ID = "mechanical/C-6110"

_RATIO = 1.0, 3.0, 5.0, 10.0
_THIN = 4.0, 6.0, 10.0, 20.0
_THICK = 12.0, 23.0, 25.0, 30.0


def _formula(v, ctx):
    a, b = max(v["group_length"], v["group_width"]), min(v["group_length"], v["group_width"])
    t, ratio = v["bearing_thickness"], v["modulus_ratio"]
    if ratio < 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the lower layer is stiffer than the bearing layer.",
            hint="modulus_ratio is the modulus of the bearing layer over that of the weak layer.",
        )
    relative = t / b
    if relative < 0.25 * (1.0 - 1e-9):
        angle = 0.0
        ctx.warn(
            "thin_bearing_layer",
            "The bearing layer below the tips is thinner than a quarter of the group width. The load does not spread.",
        )
    else:
        angle = between(relative, (0.25, 0.5), (between(ratio, _RATIO, _THIN), between(ratio, _RATIO, _THICK)))
    friction = 1.5 * (a + b) * side_sum(v["layers"])
    load = v["load"] + v["cap_weight"]
    spread = 2.0 * t * math.tan(math.radians(angle))
    net = max(load - friction, 0.0) / ((a + spread) * (b + spread))
    if load <= friction:
        ctx.warn("friction_carries_all", "The friction on the block alone carries the load.")
    depth = sum(r["thickness"] for r in v["layers"]) + t
    own = v["mean_unit_weight"] * depth
    allowed = v["weak_capacity"] + v["depth_factor"] * v["mean_unit_weight"] * max(depth - 0.5, 0.0)
    use = 100.0 * (net + own) / allowed
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("overloaded", f"The pressure on the weak layer is {use:.4g} % of its capacity.")
    return {
        "utilization": use,
        "pressure": net + own,
        "allowed_pressure": allowed,
        "added_stress": net,
        "soil_stress": own,
        "spread_angle": angle,
        "block_friction": friction,
        "depth": depth,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Weak layer below the tips of a pile group (JGJ 94)",
        version="1.0.0",
        summary="Pressure on a weak layer below the bearing layer of a pile group, against its corrected bearing capacity, to JGJ 94-2008, 5.4.1.",
        keywords=(
            "桩端下面有软弱土层",
            "weak layer below piles",
            "punching through",
            "pile group bearing layer",
            "load spread angle",
            "soft layer below pile tip",
            "桩端软弱下卧层",
            "桩基软弱下卧层",
            "桩端压力扩散角",
            "持力层厚度",
            "群桩实体基础",
            "JGJ 94",
        ),
        inputs=(
            positive("load", "Load on the cap, characteristic value.", "kN", "F_k"),
            not_negative("cap_weight", "Weight of the cap and of the soil on it.", "kN", "G_k"),
            positive("group_length", "Long side of the rectangle around the outer edges of the piles.", "m", "A_0"),
            positive("group_width", "Short side of this rectangle.", "m", "B_0"),
            layers("Ultimate side resistance.", reach="along the pile, from the base of the cap down to the tip"),
            positive(
                "bearing_thickness",
                "Thickness of the bearing layer between the pile tips and the weak layer.",
                "m",
                "t",
            ),
            positive(
                "modulus_ratio", "Compression modulus of the bearing layer over that of the weak layer.", "1", "r_E"
            ),
            positive(
                "mean_unit_weight",
                "Mean unit weight of the soil from the base of the cap to the weak layer, buoyant below the water table.",
                "kN/m**3",
                "γ_m",
            ),
            positive(
                "weak_capacity",
                "Characteristic bearing capacity of the weak layer before the depth correction.",
                "kPa",
                "f_ak",
            ),
            Param(
                "depth_factor",
                "Factor of the depth correction. Give 0 when weak_capacity is already corrected.",
                unit="1",
                symbol="η_d",
                default=1.0,
                default_reason="JGJ 94, commentary on 5.4.1, for soft clay",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("utilization", "Pressure over the allowed pressure.", "percent", "η"),
            Output("pressure", "Pressure on the weak layer.", "kPa", "p_z"),
            Output("allowed_pressure", "Bearing capacity of the weak layer with the depth.", "kPa", "f_az"),
            Output("added_stress", "Added stress from the building.", "kPa", "σ_z"),
            Output("soil_stress", "Stress from the own weight of the soil.", "kPa", "p_cz"),
            Output("spread_angle", "Spread of the load in the bearing layer.", "deg", "θ"),
            Output("block_friction", "Friction on the sides of the block that counts.", "kN", "Q_f"),
            Output("depth", "Depth of the weak layer below the base of the cap.", "m", "z"),
        ),
        formulas=(
            "p_z = σ_z + p_cz, η = p_z/f_az",
            "σ_z = (F_k + G_k − Q_f)/((A_0 + 2·t·tan θ)·(B_0 + 2·t·tan θ))",
            "Q_f = 3/2·(A_0 + B_0)·Σ q_si·l_i",
            "p_cz = γ_m·z, z = Σ l_i + t",
            "f_az = f_ak + η_d·γ_m·(z − 0.5)",
        ),
        assumptions=(
            "θ comes from Table 5.4.1: straight lines between t = 0.25·B_0 and 0.50·B_0 and between the ratios 1, 3, 5 and 10. Below 0.25·B_0 it is 0.",
            "The depth for the correction runs from the base of the cap, because the soil may part from it (commentary on 5.4.1).",
        ),
        limitations=(
            SCOPE,
            SOIL_VALUES,
            "For groups with a spacing of up to 6 diameters. The code asks for the check when the weak layer has less than a third of the capacity of the bearing layer.",
            "The settlement of the weak layer needs its own check, see mechanical/C-6701.",
        ),
        sources=(jgj94("5.4.1, Table 5.4.1 and commentary", "Formula, spread angle and depth correction."),),
        related=(
            "mechanical/C-2105",
            "mechanical/C-6101",
            "mechanical/C-6701",
            "mechanical/C-6004",
        ),
        formula=_formula,
    )
)
