"""mechanical/K-5009 — sideways movement of a free standing tower crane mast."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import optional_zero, positive

CALC_ID = "mechanical/K-5009"


def _formula(v, ctx):
    height, width = v["mast_height"], v["mast_width"]
    young = v["elastic_modulus"] * 1e6  # kN/m²
    inertia = v["chord_area"] * 1e-4 * width**2
    stiffness = young * inertia
    top, moment, wind = v["top_force"], v["top_moment"], v["wind_load"]
    bend = top * height**3 / 3.0 + moment * height**2 / 2.0 + wind * height**4 / 8.0
    sway = bend / stiffness
    critical = math.pi**2 * stiffness / (4.0 * height**2)
    shear = 0.0
    if v["diagonal_area"] is not None:
        if v["panel_height"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: diagonal_area needs panel_height.",
                hint="Enter the height that one diagonal covers.",
            )
        panel = v["panel_height"]
        diagonal = math.hypot(width, panel)
        rigidity = 2.0 * young * v["diagonal_area"] * 1e-4 * width**2 * panel / diagonal**3
        shear = (top * height + wind * height**2 / 2.0) / rigidity
        critical = 1.0 / (1.0 / critical + 1.0 / rigidity)
    weight = v["mast_weight"] * height
    axial = v["top_weight"] + 0.315 * weight
    if axial >= critical:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the weight is above the buckling load of the free mast.",
            hint="Use a stiffer mast, a lower height or ties to the building.",
        )
    first = sway + shear
    factor = 1.0 / (1.0 - axial / critical)
    total = first * factor
    base = top * height + moment + wind * height**2 / 2.0
    base_total = base + (v["top_weight"] + weight / 2.0) * total
    ratio = 1000.0 * total / height
    if factor > 1.25:
        ctx.warn("soft_mast", "The weight adds more than a quarter to the sway. Use an exact second order analysis.")
    out = {
        "top_sway": 1000.0 * total,
        "first_order_sway": 1000.0 * first,
        "shear_sway": 1000.0 * shear,
        "amplification": factor,
        "sway_ratio": ratio,
        "buckling_load": critical,
        "base_moment": base,
        "base_moment_second": base_total,
    }
    if v["sway_limit"] is not None:
        out["utilization"] = ratio / v["sway_limit"]
        if out["utilization"] > 1.0:
            ctx.warn("above_limit", "The sway is above the limit you entered.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tower crane mast: sideways movement at the top",
        version="1.0.0",
        summary="Sway of a free standing tower crane mast from the force and moment at its top and the wind, with the shear of the lattice and the effect of the weight.",
        keywords=(
            "tower crane mast deflection",
            "tower crane sway",
            "mast top displacement second order",
            "free standing tower crane stiffness",
            "塔身 水平位移",
            "塔吊 塔顶位移",
            "塔身 侧向刚度 二阶",
        ),
        inputs=(
            positive("mast_height", "From the clamped foot to the slewing ring.", "m", "H"),
            positive("mast_width", "Distance of the chord centres.", "m", "a"),
            positive("chord_area", "Area of one of the four chords.", "cm**2", "A_c"),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of the steel.",
                unit="GPa",
                symbol="E",
                default=206.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            optional_zero("top_force", "Horizontal force at the top.", "kN", "F", "no force"),
            optional_zero("top_moment", "Moment at the top, in the sense of the force.", "kN*m", "M", "no moment"),
            optional_zero("wind_load", "Wind on the mast per metre.", "kN/m", "q", "no wind"),
            optional_zero("top_weight", "Weight above the mast with the load.", "kN", "N", "not counted"),
            optional_zero("mast_weight", "Weight of the mast per metre.", "kN/m", "g_m", "not counted"),
            positive(
                "diagonal_area",
                "Area of one diagonal. Empty: the lattice is taken as stiff in shear.",
                "cm**2",
                "A_d",
                required=False,
            ),
            positive("panel_height", "Height that one diagonal covers.", "m", "p", required=False),
            positive(
                "sway_limit",
                "Allowed sway in millimetres per metre of height, from your crane code.",
                "mm/m",
                "s_lim",
                required=False,
            ),
        ),
        outputs=(
            Output("top_sway", "Sway at the top with the effect of the weight.", "mm", "Δ"),
            Output("first_order_sway", "Sway without the effect of the weight.", "mm", "Δ_0"),
            Output("shear_sway", "Part of it from the shear of the lattice.", "mm", "Δ_V"),
            Output("amplification", "Factor from the weight.", "1", "κ"),
            Output("sway_ratio", "Sway per metre of height.", "mm/m", "s"),
            Output("buckling_load", "Buckling load of the free mast for a weight at the top.", "kN", "N_cr"),
            Output("base_moment", "Moment at the foot without the effect of the weight.", "kN*m", "M_0"),
            Output("base_moment_second", "Moment at the foot with this effect.", "kN*m", "M_II"),
            Output("utilization", "Sway over the limit.", "1", "U"),
        ),
        formulas=(
            "I = A_c·a²",
            "S_V = 2·E·A_d·a²·p/(a² + p²)^(3/2), Δ_V = (F·H + q·H²/2)/S_V",
            "Δ_0 = (F·H³/3 + M·H²/2 + q·H⁴/8)/(E·I) + Δ_V",
            "1/N_cr = 4·H²/(π²·E·I) + 1/S_V",
            "κ = 1/(1 − (N + 0.315·g_m·H)/N_cr), Δ = κ·Δ_0, s = Δ/H, U = s/s_lim",
            "M_0 = F·H + M + q·H²/2, M_II = M_0 + (N + g_m·H/2)·Δ",
        ),
        assumptions=(
            "The foot is clamped, and the mast has the same section over its height.",
            "The square mast bends parallel to a face. In each of the two faces one diagonal per panel carries the shear.",
            "0.315 of the own weight acts like a weight at the top. This is the ratio of the buckling loads of a clamped column under both kinds of load.",
        ),
        limitations=(
            "The factor for the weight is an approximation, good to about 2 percent while it is below 1.25.",
            "Play in the joints of the sections and the turning of the foundation add sway and are not included.",
            "The limit for the sway comes from your crane code. This page does not contain one.",
        ),
        sources=(
            Source(
                title="Elastic cantilever with axial load",
                license_status="own_derivation",
                note="Beam theory with the amplification factor 1/(1 − N/N_cr), compared with the exact column formula.",
            ),
        ),
        related=("mechanical/K-5003", "mechanical/K-5201", "mechanical/K-7002"),
        formula=_formula,
    )
)
