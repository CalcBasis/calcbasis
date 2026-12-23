"""mechanical/K-3007 — stresses in the box girder of a crane (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import INDIAN, STATICS, is807, optional_zero, positive

CALC_ID = "mechanical/K-3007"


def _formula(v, ctx):
    depth, web = v["web_depth"], v["web_thickness"]
    width, top, bottom = v["flange_width"], v["top_thickness"], v["bottom_thickness"]
    spacing = v["web_spacing"]
    if spacing + web > width * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the webs stand outside the flanges.",
            hint="web_spacing plus one web thickness can be at most flange_width.",
        )
    parts = (
        (width * bottom, bottom / 2.0, width * bottom**3 / 12.0),
        (2.0 * depth * web, bottom + depth / 2.0, 2.0 * web * depth**3 / 12.0),
        (width * top, bottom + depth + top / 2.0, width * top**3 / 12.0),
    )
    area = sum(a for a, _, _ in parts)
    axis = sum(a * y for a, y, _ in parts) / area
    inertia = sum(own + a * (y - axis) ** 2 for a, y, own in parts)
    side = (top + bottom) * width**3 / 12.0 + 2.0 * (depth * web**3 / 12.0 + depth * web * (spacing / 2.0) ** 2)
    upper = depth + top + bottom - axis
    vertical, horizontal = 1e6 * v["vertical_moment"], 1e6 * v["horizontal_moment"]
    across = horizontal * width / 2.0 / side
    compression = vertical * upper / inertia + across
    tension = (vertical * axis / inertia + across) / v["net_ratio"]
    enclosed = spacing * (depth + (top + bottom) / 2.0)
    torsion = 1e6 * v["torsion_moment"]
    thinnest = min(web, top, bottom)
    in_web = torsion / (2.0 * enclosed * web)
    shear = 1e3 * v["shear_force"] / (2.0 * depth * web)
    basic = v["allowable_stress"]
    limit_c, limit_s = basic / 1.15, basic / math.sqrt(3.0)
    worst = max(shear + in_web, torsion / (2.0 * enclosed * thinnest))
    uses = (tension / basic, compression / limit_c, worst / limit_s)
    use = max(uses)
    if use == 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the girder has no load.", hint="Enter a moment or a force.")
    if use > 1.0 + 1e-9:
        ctx.warn("overstressed", "A stress in the girder is above its allowable value.")
    perimeter = 2.0 * (depth + (top + bottom) / 2.0) / web + spacing / top + spacing / bottom
    twist = torsion * perimeter / (4.0 * enclosed**2 * 1e3 * v["shear_modulus"])
    return {
        "utilization": 100.0 * use,
        "governing": 1.0 + uses.index(use),
        "tension_stress": tension,
        "compression_stress": compression,
        "shear_stress": shear + in_web,
        "torsion_shear": torsion / (2.0 * enclosed * thinnest),
        "allowable_compression": limit_c,
        "allowable_shear": limit_s,
        "inertia_vertical": 1e-4 * inertia,
        "inertia_horizontal": 1e-4 * side,
        "axis_height": axis,
        "area": 1e-2 * area,
        "enclosed_area": 1e-2 * enclosed,
        "twist_rate": 1e3 * math.degrees(twist),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Stresses in the box girder of a crane",
        version="1.0.0",
        summary="Bending stress in both directions, shear and torsion stress in the welded box girder of a bridge or gantry crane from its plate sizes, checked by IS 807.",
        keywords=(
            "crane box girder stress",
            "biaxial bending box girder",
            "torsion shear stress box girder Bredt",
            "bridge crane main girder strength",
            "IS 807 clause 13",
            "箱形主梁 强度",
            "主梁 弯曲 扭转 剪应力",
            "桥式起重机 主梁 应力",
        ),
        inputs=(
            positive("web_depth", "Clear depth of the webs.", "mm", "h_w"),
            positive("web_thickness", "Thickness of one web.", "mm", "t_w"),
            positive("web_spacing", "Distance between the centres of the two webs.", "mm", "b_0"),
            positive("flange_width", "Width of both flanges.", "mm", "b"),
            positive("top_thickness", "Thickness of the top flange.", "mm", "t_1"),
            positive("bottom_thickness", "Thickness of the bottom flange.", "mm", "t_2"),
            optional_zero(
                "vertical_moment",
                "Moment from vertical loads, with impact and duty factor.",
                "kN*m",
                "M_x",
                "no vertical moment",
            ),
            optional_zero("horizontal_moment", "Moment from horizontal loads.", "kN*m", "M_y", "no horizontal moment"),
            optional_zero("shear_force", "Vertical shear force at the same section.", "kN", "V", "no shear force"),
            optional_zero("torsion_moment", "Torsion moment at the same section.", "kN*m", "M_t", "no torsion"),
            positive(
                "net_ratio",
                "Net over gross area of the tension flange, below 1 with bolt holes.",
                None,
                "ν",
                required=False,
                default=1.0,
                default_reason="no holes",
                hard_max=1.0,
            ),
            positive("allowable_stress", "Basic allowable stress of the load case.", "MPa", "σ_a"),
            positive(
                "shear_modulus", "Shear modulus.", "GPa", "G", required=False, default=79.0, default_reason="steel"
            ),
        ),
        outputs=(
            Output("utilization", "Worst of the three checks.", "percent", "η"),
            Output("governing", "Check that counts: 1 tension, 2 compression, 3 shear.", "1", "i"),
            Output("tension_stress", "Largest tension, at the bottom edge.", "MPa", "σ_t"),
            Output("compression_stress", "Largest compression, at the top edge.", "MPa", "σ_c"),
            Output("shear_stress", "Shear in the web from force and torsion.", "MPa", "τ"),
            Output("torsion_shear", "Largest shear from torsion, in the thinnest plate.", "MPa", "τ_t"),
            Output("allowable_compression", "Allowable compression.", "MPa", "σ_ca"),
            Output("allowable_shear", "Allowable shear.", "MPa", "τ_a"),
            Output("inertia_vertical", "Moment of inertia for vertical loads.", "cm**4", "I_x"),
            Output("inertia_horizontal", "Moment of inertia for horizontal loads.", "cm**4", "I_y"),
            Output("axis_height", "Height of the neutral axis above the bottom.", "mm", "y_0"),
            Output("area", "Area of the section.", "cm**2", "A"),
            Output("enclosed_area", "Area inside the centre lines of the plates.", "cm**2", "A_0"),
            Output("twist_rate", "Twist per metre.", "deg/m", "θ"),
        ),
        formulas=(
            "A, y_0, I_x and I_y from two webs h_w × t_w at distance b_0 and flanges b × t_1 and b × t_2",
            "σ_c = M_x·(h_w + t_1 + t_2 − y_0)/I_x + M_y·b/(2·I_y) ≤ σ_ca = σ_a/1.15",
            "σ_t = [M_x·y_0/I_x + M_y·b/(2·I_y)]/ν ≤ σ_a",
            "A_0 = b_0·(h_w + (t_1 + t_2)/2), τ_t = M_t/(2·A_0·min(t_w, t_1, t_2))",
            "τ = V/(2·h_w·t_w) + M_t/(2·A_0·t_w), larger one of τ and τ_t ≤ τ_a = σ_a/√3",
            "θ = M_t/(4·A_0²·G)·[2·(h_w + (t_1 + t_2)/2)/t_w + b_0/t_1 + b_0/t_2]",
            "η = max(σ_t/σ_a, σ_c/σ_ca, max(τ, τ_t)/τ_a)",
        ),
        assumptions=(
            "Elastic stresses, and a box that keeps its shape because diaphragms hold it.",
            "Both webs carry the shear force equally.",
        ),
        limitations=(
            INDIAN,
            "Plate buckling, the wheel load below the rail, fatigue and deflection are separate checks.",
            "IS 807 needs no check of sideways buckling as long as span over width is at most 40.",
            "The shear is the mean value over the web. The peak at the neutral axis is a little higher.",
            "Extra stress from warping at supports and at the wheel is not included.",
        ),
        sources=(
            is807("13.1, 13.2, table 16", "Bending, shear and torsion of box girders, and allowable stresses."),
            STATICS,
        ),
        related=(
            "mechanical/K-2309",
            "mechanical/K-2301",
            "mechanical/K-2501",
            "mechanical/K-3101",
        ),
        formula=_formula,
    )
)
