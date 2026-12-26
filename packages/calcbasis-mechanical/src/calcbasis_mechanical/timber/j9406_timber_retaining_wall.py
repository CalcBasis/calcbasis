"""mechanical/J-9406 — timber retaining wall of posts and planks."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._common import TIMBER_STATICS, wrong

CALC_ID = "mechanical/J-9406"


_WATER = 9.81  # kN/m³


def _formula(v, ctx):
    high, apart, deep = v["height"], v["post_spacing"], v["post_depth"]
    weight, coefficient, water = v["soil_weight"], v["pressure_coefficient"], 0.0
    if v["water"] == "standing":
        if weight <= _WATER:
            raise wrong(CALC_ID, "soil under water must be heavier than water.", "Give the weight of the wet soil.")
        weight, water = weight - _WATER, _WATER
        ctx.warn("water", "Water behind the wall makes the pressure much larger. Drain it if you can.")
    # pressure = even + rising·z from the top, in kPa
    even = v["load_factor"] * coefficient * v["surcharge"]
    rising = v["load_factor"] * (coefficient * weight + water)
    shear = apart * (even * high + rising * high**2 / 2.0)
    moment = apart * (even * high**2 / 2.0 + rising * high**3 / 6.0)
    if v["post_shape"] == "round":
        modulus, top_shear = math.pi * deep**3 / 32.0, 16.0 / (3.0 * math.pi * deep**2)
    else:
        wide = v["post_width"] or deep
        modulus, top_shear = wide * deep**2 / 6.0, 1.5 / (wide * deep)
    largest = moment + shear * v["fixed_depth"]
    low = even + rising * high
    thick, span = v["plank_thickness"], 1000.0 * apart
    out = {
        "post_moment": largest,
        "post_shear": shear,
        "post_bending": 1e6 * largest / modulus,
        "post_shear_stress": 1000.0 * shear * top_shear,
        "plank_pressure": low,
        "plank_bending": 6.0 * low / 1000.0 * span**2 / 8.0 / thick**2,
        "plank_shear": 1.5 * low / 1000.0 * span / 2.0 / thick,
        "resultant_height": moment / shear,
    }
    out["least_thickness"] = thick * math.sqrt(out["plank_bending"] / v["bending_strength"])
    out["utilization"] = max(
        max(out["post_bending"], out["plank_bending"]) / v["bending_strength"],
        max(out["post_shear_stress"], out["plank_shear"]) / v["shear_strength"],
    )
    if out["utilization"] > 1.0:
        ctx.warn("overloaded", "Posts or planks are too weak.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Timber retaining wall of posts and planks",
        version="1.0.0",
        summary="Bending and shear of the planks and posts of a low timber retaining wall under earth pressure and a load on the ground behind it.",
        keywords=(
            "retaining wall",
            "soldier post",
            "lagging",
            "planks",
            "earth pressure",
            "sleeper wall",
            "木挡土墙",
            "木桩挡板",
            "横板",
            "土压力",
            "支护",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "height",
                "Height of ground that the wall holds.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "soil_weight",
                "Weight of the soil for each cubic metre.",
                unit="kN/m**3",
                symbol="γ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "pressure_coefficient",
                "Coefficient of earth pressure, for example the active one.",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "surcharge",
                "Load on the ground behind the wall.",
                unit="kPa",
                symbol="q",
                required=False,
                default=0.0,
                default_reason="no load",
                hard_min=0.0,
            ),
            Param(
                "load_factor",
                "Factor from this pressure to the design load.",
                symbol="γ_F",
                required=False,
                default=1.0,
                default_reason="permissible stresses",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "post_spacing",
                "Distance of the posts, centre to centre.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fixed_depth",
                "From the ground in front of the wall down to the largest moment of the post.",
                unit="m",
                symbol="f",
                required=False,
                default=0.0,
                default_reason="largest moment at the ground; low for soft soil",
                hard_min=0.0,
            ),
            Param(
                "post_shape",
                "Section of the posts.",
                kind="choice",
                choices=("round", "rectangle"),
                required=False,
                default="round",
                default_reason="usual",
            ),
            Param(
                "post_depth",
                "Diameter, or side in the direction of the pressure.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "post_width",
                "Side along the wall, for a rectangle.",
                unit="mm",
                symbol="b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plank_thickness",
                "Thickness of the planks.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending_strength",
                "Bending strength of wood that is wet and loaded for long.",
                unit="MPa",
                symbol="f_m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_strength",
                "Shear strength of that wood.",
                unit="MPa",
                symbol="f_v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water",
                "drained: water can run off. standing: water stands behind the wall up to its top.",
                kind="choice",
                choices=("drained", "standing"),
                required=False,
                default="drained",
                default_reason="gravel and gaps between the planks",
            ),
        ),
        outputs=(
            Output("utilization", "Utilization, the largest of the checks. Safe up to 1.", "1", "u"),
            Output("post_moment", "Largest moment of a post.", "kN*m", "M_p"),
            Output("post_shear", "Force of a post at the ground.", "kN", "V_p"),
            Output("post_bending", "Bending stress of a post.", "MPa", "σ_p"),
            Output("post_shear_stress", "Shear stress of a post.", "MPa", "τ_p"),
            Output("plank_pressure", "Pressure on the lowest plank.", "kPa", "p_b"),
            Output("plank_bending", "Bending stress of the lowest plank.", "MPa", "σ_b"),
            Output("plank_shear", "Shear stress of the lowest plank.", "MPa", "τ_b"),
            Output("least_thickness", "Least thickness of the planks for bending.", "mm", "t_min"),
            Output("resultant_height", "Height of the resultant above the ground.", "m", "z_r"),
        ),
        formulas=(
            "p_b = γ_F·K·(γ·H + q), V_p = γ_F·K·s·(γ·H²/2 + q·H)",
            "M_p = γ_F·K·s·(γ·H³/6 + q·H²/2) + V_p·f",
            "plank: σ_b = 6·p_b·s²/(8·t²), τ_b = 1.5·p_b·s/(2·t)",
        ),
        assumptions=(
            "Posts stand free above the ground. Planks span freely from post to post, and the lowest one takes the full pressure at the ground.",
            "Friction between soil and wall is left out of the moment.",
        ),
        limitations=(
            "Only statics of the wood, no code check. The depth of the posts in the ground and the safety against sliding and tipping need a soil calculation.",
            "A slope behind the wall, traffic, frost and compaction raise the pressure. Give them in the coefficient or the surcharge.",
            "Wood in the ground needs treatment for ground contact, and its strength is that of wet wood.",
        ),
        sources=(
            TIMBER_STATICS,
            Source(
                title="Structural mechanics, derived here",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Earth pressure",
                note="Pressure that rises on a straight line with the depth, times the distance of the posts.",
            ),
        ),
        related=(
            "mechanical/J-6601",
            "mechanical/J-9401",
            "mechanical/C-9401",
        ),
        formula=_formula,
    )
)
