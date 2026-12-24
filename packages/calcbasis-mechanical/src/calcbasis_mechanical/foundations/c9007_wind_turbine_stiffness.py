"""mechanical/C-9007 — Rotational stiffness of a wind turbine foundation."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import gec3, llnl_soil_structure, not_negative, positive

CALC_ID = "mechanical/C-9007"
SCOPE = "Elastic half-space. The least stiffness comes from the maker of the turbine."


def _formula(v, ctx):
    radius, nu = v["radius"], v["poisson_ratio"]
    soft = v["modulus_factor"] * v["shear_modulus"]  # MPa
    unit = 8.0 / (3.0 * (1.0 - nu))
    stiff = unit * soft * radius**3
    result = {
        "rotational_stiffness": stiff,
        "modulus_used": soft,
        "horizontal_stiffness": 32.0 * (1.0 - nu) * soft * radius / (7.0 - 8.0 * nu),
        "vertical_stiffness": 4.0 * soft * radius / (1.0 - nu),
        "low_estimate": stiff / 2.0,
        "high_estimate": 2.0 * stiff,
    }
    least = v["required_stiffness"]
    if least is not None:
        result["utilization"] = 100.0 * least / stiff
        result["modulus_needed"] = least / (unit * radius**3)
        result["radius_needed"] = (least / (unit * soft)) ** (1.0 / 3.0)
        if stiff < least * (1.0 - 1e-9):
            ctx.warn(
                "too_soft", f"The foundation has {100.0 * stiff / least:.4g} % of the stiffness that is asked for."
            )
    if v["moment"] is not None:
        angle = v["moment"] / 1000.0 / stiff
        result["rotation"] = 1000.0 * angle
        if v["hub_height"] is not None:
            result["hub_movement"] = 1000.0 * angle * v["hub_height"]
    if v["modulus_factor"] > 0.5:
        ctx.warn(
            "small_strain_modulus",
            "This modulus is close to the value at very small strain. Loads that move the foundation soften the soil more.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Rotational stiffness of a wind turbine foundation",
        version="1.0.0",
        summary="Stiffness against tilting of a round foundation on deep soil with softened shear modulus, checked against the least value that the maker of the turbine asks for, with the radius and modulus that would be needed.",
        keywords=(
            "风力发电机基础",
            "风机基础刚度",
            "foundation stiff enough",
            "wind turbine foundation",
            "rotational stiffness",
            "rocking stiffness",
            "foundation stiffness",
            "tilt",
            "shear modulus",
            "half-space",
            "风机基础",
            "转动刚度",
            "动态刚度",
            "地基刚度",
            "塔筒倾斜",
            "剪切模量",
            "弹性半空间",
        ),
        inputs=(
            positive("radius", "Radius of the base. For an octagon take the circle with the same area.", "m", "R"),
            positive(
                "shear_modulus",
                "Shear modulus of the soil at very small strain, from the shear wave speed: ρ·v_s².",
                "MPa",
                "G_0",
            ),
            Param(
                "modulus_factor",
                "Share of G_0 that is left at the strain of the load. FHWA GEC 3 uses 0.5 for weak and 0.25 for strong earthquakes.",
                unit="1",
                symbol="k_G",
                hard_min=0.02,
                hard_max=1.0,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio of the soil, about 0.3 to 0.35 for drained soil and near 0.5 for wet clay.",
                unit="1",
                symbol="ν",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "required_stiffness",
                "Least rotational stiffness that the maker of the turbine asks for.",
                "MN*m/rad",
                "K_min",
                False,
            ),
            not_negative("moment", "Moment at the base, for the rotation.", "kN*m", "M", False),
            positive("hub_height", "Height from the base to the hub.", "m", "H", False),
        ),
        outputs=(
            Output("rotational_stiffness", "Stiffness against tilting.", "MN*m/rad", "K_φ"),
            Output("utilization", "Least stiffness over the stiffness.", "percent", "η"),
            Output("modulus_used", "Softened shear modulus.", "MPa", "G"),
            Output("modulus_needed", "Softened shear modulus that gives the least stiffness.", "MPa", "G_n"),
            Output("radius_needed", "Radius that gives the least stiffness.", "m", "R_n"),
            Output("horizontal_stiffness", "Stiffness against sliding.", "MN/m", "K_h"),
            Output("vertical_stiffness", "Vertical stiffness.", "MN/m", "K_v"),
            Output("low_estimate", "Stiffness with half the modulus.", "MN*m/rad", "K_1"),
            Output("high_estimate", "Stiffness with twice the modulus.", "MN*m/rad", "K_2"),
            Output("rotation", "Rotation of the base from the moment.", "mrad", "φ"),
            Output("hub_movement", "Movement of the hub from this rotation.", "mm", "u_h"),
        ),
        formulas=(
            "G = k_G·G_0",
            "K_φ = 8·G·R³/(3·(1 − ν))",
            "K_h = 32·(1 − ν)·G·R/(7 − 8·ν), K_v = 4·G·R/(1 − ν)",
            "G_n = 3·(1 − ν)·K_min/(8·R³), R_n = (3·(1 − ν)·K_min/(8·G))^(1/3)",
            "φ = M/K_φ, u_h = φ·H",
            "K_1 = K_φ/2, K_2 = 2·K_φ",
        ),
        assumptions=(
            "The base is stiff, lies on the surface and stays fully pressed on the soil. Embedment would add stiffness.",
            "The soil is even to a great depth.",
        ),
        limitations=(
            SCOPE,
            "Makers ask for a stiffness under small moving loads and often a lower one under the extreme load. Check each with its own modulus.",
            "When the base lifts on one side the stiffness drops. Up to e = R/4 a round base stays pressed.",
            "Rock or a stiff layer at small depth adds stiffness, a soft layer below takes it away (C-8112 has the factor for a hard layer).",
            "FHWA GEC 3 advises to try half and twice the best estimate of the stiffness, since the modulus is uncertain.",
            "The thickness of the foundation must keep it stiff; piles need another method (C-8113).",
        ),
        sources=(
            llnl_soil_structure("Stiffness of a circular base", "Stiffness constants of a round base on a half-space."),
            gec3("9.5", "Use of the static stiffness, reduction of the modulus, and range of values to try."),
        ),
        related=(
            "mechanical/C-8111",
            "mechanical/C-8112",
            "mechanical/C-2403",
            "mechanical/C-1208",
        ),
        formula=_formula,
    )
)
