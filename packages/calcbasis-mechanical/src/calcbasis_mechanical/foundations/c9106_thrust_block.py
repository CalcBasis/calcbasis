"""mechanical/C-9106 — Thrust block of a pipeline: sliding, overturning and soil pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import base_pressure, not_negative, positive, statics

CALC_ID = "mechanical/C-9106"


def _formula(v, ctx):
    length, width, height, deep = v["length"], v["width"], v["height"], v["base_depth"]
    top = max(deep - height, 0.0)
    if v["thrust_height"] > height * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the thrust acts above the top of the block.",
            hint="thrust_height counts from the underside of the block.",
        )
    gamma, phi = v["soil_unit_weight"], math.radians(v["friction_angle"])
    block = length * width * height * v["concrete_unit_weight"]
    cover = length * width * top * gamma * v["cover_share"]
    normal = block + cover - v["uplift"]
    if normal <= 0.0:
        raise CalcError(
            "out_of_scope", f"{CALC_ID}: the pipe lifts the block off the ground.", hint="Make the block heavier."
        )
    turn = math.tan(math.pi / 4.0 + phi / 2.0) ** 2
    span = deep - top
    force = 0.5 * gamma * (deep**2 - top**2) * width
    arm = span / 3.0 * (2.0 * top + deep) / (top + deep) if deep > 0.0 else 0.0
    active, passive = force / turn, force * turn * v["passive_share"]
    push = v["thrust"] + active
    sliding = (v["friction"] * normal + passive) / push
    resisting = normal * length / 2.0 + passive * arm
    tipping = v["thrust"] * v["thrust_height"] + active * arm
    overturning = resisting / tipping if tipping > 0.0 else None
    result = {
        "sliding_safety": sliding,
        "vertical_load": normal,
        "block_weight": block,
        "cover_weight": cover,
        "active_force": active,
        "passive_force": passive,
    }
    if overturning is not None:
        result["overturning_safety"] = overturning
    missing = (v["required_sliding"] * push - passive) / v["friction"] - normal
    result["extra_weight"] = max(missing, 0.0)
    if sliding < v["required_sliding"] * (1.0 - 1e-9):
        ctx.warn("slides", f"The safety against sliding is {sliding:.3g}, less than {v['required_sliding']:g}.")
    if overturning is not None and overturning < v["required_overturning"] * (1.0 - 1e-9):
        ctx.warn(
            "tips", f"The safety against overturning is {overturning:.3g}, less than {v['required_overturning']:g}."
        )
    moment = max(tipping - passive * arm, 0.0)
    if moment / normal < length / 2.0 * (1.0 - 1e-9):
        ground = base_pressure(normal, moment, length, width, CALC_ID)
        result |= {
            "mean_pressure": ground["mean"],
            "max_pressure": ground["max"],
            "eccentricity": ground["e"],
            "contact_length": ground["contact"],
        }
        if ground["contact"] < length * (1.0 - 1e-9):
            ctx.warn("gap", f"Only {ground['contact']:.4g} m of the base stays on the soil.")
    else:
        ctx.warn("falls_over", "The block tips over, so there is no soil pressure to report.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Thrust block of a pipeline: sliding, overturning and soil pressure",
        version="1.0.0",
        summary="Safety of a concrete block that holds the thrust of a pipe at a bend, a tee, a dead end or an expansion joint, against sliding and overturning, with the pressure on the soil, from statics.",
        keywords=(
            "水管弯头",
            "弯头后面的混凝土墩",
            "水管混凝土墩",
            "thrust block",
            "anchor block",
            "pipe bend",
            "pipe thrust",
            "pipeline",
            "sliding",
            "overturning",
            "passive pressure",
            "anchor point",
            "止推墩",
            "镇墩",
            "管道固定墩",
            "弯头推力",
            "抗滑移",
            "抗倾覆",
            "被动土压力",
            "支墩",
        ),
        inputs=(
            positive("thrust", "Horizontal thrust of the pipe on the block.", "kN", "T"),
            positive("thrust_height", "Height of the thrust above the underside of the block.", "m", "z_T"),
            Param(
                "uplift",
                "Vertical force of the pipe on the block, up positive, down negative. A bend that turns down pulls the block up.",
                unit="kN",
                symbol="U",
                default=0.0,
                default_reason="the bend lies flat",
            ),
            positive("length", "Length of the block along the thrust.", "m", "L"),
            positive("width", "Width of the block across the thrust.", "m", "B"),
            positive("height", "Height of the block.", "m", "h"),
            not_negative("base_depth", "Depth of the underside of the block below the ground.", "m", "d"),
            positive("friction", "Friction factor between the underside and the soil.", "1", "μ"),
            positive("soil_unit_weight", "Unit weight of the soil, the buoyant one below water.", "kN/m**3", "γ"),
            Param(
                "friction_angle",
                "Friction angle of the soil at the sides of the block.",
                unit="deg",
                symbol="φ",
                hard_min=0.0,
                hard_max=45.0,
            ),
            Param(
                "passive_share",
                "Share of the full passive pressure in front of the block that counts, 0 to 1.",
                unit="1",
                symbol="k_p",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="the soil in front may be dug away",
            ),
            Param(
                "cover_share",
                "Share of the soil above the block that counts as weight, 0 to 1.",
                unit="1",
                symbol="k_c",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="the soil above may be dug away",
            ),
            positive(
                "concrete_unit_weight",
                "Unit weight of the concrete, the buoyant one below water.",
                "kN/m**3",
                "γ_c",
                default=24.0,
                default_reason="plain concrete, a little on the light side",
            ),
            positive(
                "required_sliding",
                "Safety against sliding that you ask for.",
                "1",
                "F_s",
                default=1.5,
                default_reason="a usual value; your code or client may ask for more",
            ),
            positive(
                "required_overturning",
                "Safety against overturning that you ask for.",
                "1",
                "F_o",
                default=2.0,
                default_reason="a usual value; your code or client may ask for more",
            ),
        ),
        outputs=(
            Output("sliding_safety", "Safety against sliding.", "1", "K_s"),
            Output("overturning_safety", "Safety against overturning about the front edge.", "1", "K_o"),
            Output("extra_weight", "Weight that is missing for the safety against sliding.", "kN", "ΔW"),
            Output("max_pressure", "Largest pressure on the soil.", "kPa", "p_max"),
            Output("mean_pressure", "Mean pressure on the soil.", "kPa", "p_m"),
            Output("eccentricity", "Distance of the resultant from the middle of the base.", "m", "e"),
            Output("contact_length", "Length of the base that stays on the soil.", "m", "L_c"),
            Output("vertical_load", "Vertical load on the base.", "kN", "N"),
            Output("block_weight", "Weight of the block.", "kN", "W_c"),
            Output("cover_weight", "Weight of the soil above that counts.", "kN", "W_s"),
            Output("active_force", "Active soil force behind the block.", "kN", "E_a"),
            Output("passive_force", "Passive soil force in front that counts.", "kN", "E_p"),
        ),
        formulas=(
            "N = L·B·h·γ_c + k_c·L·B·t·γ − U, t = d − h",
            "K = tan²(45° + φ/2), E = 1/2·γ·(d² − t²)·B, E_a = E/K, E_p = k_p·K·E",
            "K_s = (μ·N + E_p)/(T + E_a)",
            "z_e = (d − t)·(2·t + d)/(3·(t + d))",
            "K_o = (N·L/2 + E_p·z_e)/(T·z_T + E_a·z_e)",
            "ΔW = (F_s·(T + E_a) − E_p)/μ − N, at least 0",
            "e = (T·z_T + E_a·z_e − E_p·z_e)/N",
        ),
        assumptions=(
            "The block is stiff, and the thrust acts in the middle of its width.",
            "The soil has no cohesion. Its pressure on the sides follows Rankine.",
            "Friction on the two long sides is left out, which is on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The full passive pressure needs a movement of the block that few pipes can bear. Use a share of it, and only for soil that stays in place.",
            "Take the thrust at the test pressure, not only at the working pressure.",
            "Ground water also pushes the block up: use buoyant unit weights.",
            "The concrete around the pipe and the steel in the block need their own checks.",
            "For blocks on slopes this calculation is not enough.",
        ),
        sources=(statics,),
        related=(
            "mechanical/C-9401",
            "mechanical/C-2101",
            "mechanical/C-2409",
        ),
        formula=_formula,
    )
)
