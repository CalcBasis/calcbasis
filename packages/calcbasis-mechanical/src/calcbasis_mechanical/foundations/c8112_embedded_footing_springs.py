"""mechanical/C-8112 — Springs of a rectangular footing with embedment (Gazetas, FHWA GEC 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec3, positive, zero

CALC_ID = "mechanical/C-8112"
SCOPE = (
    "Static stiffness from elastic theory, as in FHWA GEC 3 (2011). Vibration at high frequency needs C-8111 or tests."
)


def _formula(v, ctx):
    b, length = v["width"], v["length"]
    if b > length * (1.0 + 1e-9):
        raise CalcError("invalid_value", f"{CALC_ID}: width must be the shorter side.", hint="Swap width and length.")
    nu = v["poisson_ratio"]
    deep, side = v["depth"], v["side_contact"]
    if side > deep * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: side_contact is larger than depth.",
            hint="It is the height of the side faces that touch good soil, at most the depth of the base.",
        )
    if side > b * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the factors end at a side contact equal to the width of the footing.",
            hint="A deeper block needs another method (GEC 3, 9.5.3).",
        )
    motion = v["ground_motion"]
    keep = 1.0
    if motion is not None:
        keep = min(max(0.5 - 0.25 * (motion - 0.3) / 0.2, 0.25), 0.5)
    g = v["shear_modulus"] * 1000.0 * keep
    r = b / length
    ix, iy = length * b**3 / 12.0, b * length**3 / 12.0
    slide = g * length / (2.0 - nu) * (2.0 + 2.5 * r**0.85)
    flat = {
        "vertical": g * length / (1.0 - nu) * (0.73 + 1.54 * r**0.75),
        "sliding_y": slide,
        "sliding_x": slide - g * length / (0.75 - nu) * 0.1 * (1.0 - r),
        "rocking_x": g / (1.0 - nu) * ix**0.75 * (1.0 / r) ** 0.25 * (2.4 + 0.5 * r),
        "rocking_y": g / (1.0 - nu) * iy**0.75 * 3.0 * (1.0 / r) ** 0.15,
    }
    factor = dict.fromkeys(flat, 1.0)
    if deep > 0.0:
        wall = 16.0 * (length + b) * side * (deep - side / 2.0)
        factor["vertical"] = (1.0 + 0.095 * deep / b * (1.0 + 1.3 * r)) * (
            1.0 + 0.2 * (2.0 * (length + b) * side / (length * b)) ** 0.67
        )
        factor["sliding_y"] = (1.0 + 0.15 * math.sqrt(2.0 * deep / b)) * (1.0 + 0.52 * (wall / (b * length**2)) ** 0.4)
        factor["sliding_x"] = (1.0 + 0.15 * math.sqrt(2.0 * deep / length)) * (
            1.0 + 0.52 * (wall / (length * b**2)) ** 0.4
        )
    if side > 0.0:
        factor["rocking_x"] = 1.0 + 2.52 * side / b * (1.0 + 2.0 * side / b * (side / deep) ** -0.2 * math.sqrt(r))
        factor["rocking_y"] = 1.0 + 0.92 * (2.0 * side / length) ** 0.6 * (
            1.5 + (2.0 * side / length) ** 1.9 * (side / deep) ** -0.6
        )
    layer = dict.fromkeys(flat, 1.0)
    thick = v["layer_thickness"]
    if thick is not None:
        radius = math.sqrt(b * length / math.pi)
        if thick < radius * (1.0 - 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the rock is closer than one radius ({radius:.3g} m) of the equal circle.",
                hint="Use a numerical model for such a thin layer.",
            )
        near = radius / thick
        layer = {
            "vertical": 1.0 + 1.3 * near,
            "sliding_y": 1.0 + 0.5 * near,
            "sliding_x": 1.0 + 0.5 * near,
            "rocking_x": 1.0 + 0.17 * near,
            "rocking_y": 1.0 + 0.17 * near,
        }
        if length > 3.0 * b * (1.0 + 1e-9):
            ctx.warn(
                "long_footing", "The factors for rock below come from a round base. For a long footing they are rough."
            )
    if motion is not None:
        ctx.warn(
            "vary_stiffness",
            "Repeat the analysis of the structure with half and with twice these stiffnesses (GEC 3, 9.5.4).",
        )
    result = {f"{k}_stiffness": x * factor[k] * layer[k] for k, x in flat.items()}
    result |= {f"{k}_factor": factor[k] for k in flat}
    return (
        result
        | {f"{k}_surface": x for k, x in flat.items()}
        | {"modulus_used": g / 1000.0, "modulus_factor": keep, "vertical_layer_factor": layer["vertical"]}
    )


register(
    Calculation(
        id=CALC_ID,
        name="Springs of a rectangular footing with embedment (Gazetas, FHWA GEC 3)",
        version="1.0.0",
        summary="Stiffness of a rigid rectangular footing on or in elastic soil for vertical movement, sliding both ways and rocking about both axes, with the effect of embedment, of strain in an earthquake and of rock below, to FHWA GEC 3, 9.5.",
        keywords=(
            "springs in place of the soil below a footing",
            "用弹簧代替基础下面的土",
            "弹簧代替地基土",
            "foundation stiffness",
            "footing springs",
            "elastic half-space",
            "embedment factor",
            "rocking stiffness",
            "soil-structure interaction",
            "Gazetas",
            "rectangular footing",
            "shear modulus reduction",
            "GEC 3",
            "基础刚度",
            "矩形基础",
            "埋深修正",
            "弹性半空间",
            "摇摆刚度",
            "土-结构相互作用",
            "地基弹簧",
            "剪切模量折减",
        ),
        inputs=(
            positive("width", "Shorter side of the footing, along y.", "m", "B"),
            positive("length", "Longer side of the footing, along x.", "m", "L"),
            positive(
                "shear_modulus",
                "Shear modulus of the soil. Give the value for small strain when ground_motion is given.",
                "MPa",
                "G_0",
            ),
            Param("poisson_ratio", "Poisson ratio of the soil.", unit="1", symbol="ν", hard_min=0.0, hard_max=0.5),
            zero("depth", "Depth of the base below the ground.", "m", "D", "the base lies on the surface"),
            zero(
                "side_contact",
                "Height of the side faces that touch good soil, usually the thickness of the footing.",
                "m",
                "d",
                "the sides do not help",
            ),
            Param(
                "ground_motion",
                "Design spectral acceleration at 1 s as a share of g, F_v·S_1. Leave out for no reduction of the modulus.",
                unit="1",
                symbol="F_vS_1",
                hard_min=0.0,
                required=False,
            ),
            positive("layer_thickness", "Thickness of the soil between the base and rock.", "m", "H", False),
        ),
        outputs=(
            Output("vertical_stiffness", "Vertical stiffness.", "kN/m", "K_z"),
            Output("sliding_y_stiffness", "Stiffness against sliding along y, across the footing.", "kN/m", "K_y"),
            Output("sliding_x_stiffness", "Stiffness against sliding along x, along the footing.", "kN/m", "K_x"),
            Output("rocking_x_stiffness", "Stiffness against rocking about x.", "kN*m/rad", "K_rx"),
            Output("rocking_y_stiffness", "Stiffness against rocking about y.", "kN*m/rad", "K_ry"),
            Output("vertical_factor", "Embedment factor, vertical.", "1", "e_z"),
            Output("sliding_y_factor", "Embedment factor, sliding along y.", "1", "e_y"),
            Output("sliding_x_factor", "Embedment factor, sliding along x.", "1", "e_x"),
            Output("rocking_x_factor", "Embedment factor, rocking about x.", "1", "e_rx"),
            Output("rocking_y_factor", "Embedment factor, rocking about y.", "1", "e_ry"),
            Output("vertical_surface", "Vertical stiffness at the surface.", "kN/m", "K_z0"),
            Output("sliding_y_surface", "Sliding stiffness along y at the surface.", "kN/m", "K_y0"),
            Output("sliding_x_surface", "Sliding stiffness along x at the surface.", "kN/m", "K_x0"),
            Output("rocking_x_surface", "Rocking stiffness about x at the surface.", "kN*m/rad", "K_rx0"),
            Output("rocking_y_surface", "Rocking stiffness about y at the surface.", "kN*m/rad", "K_ry0"),
            Output("modulus_used", "Shear modulus that was used.", "MPa", "G"),
            Output("modulus_factor", "Factor on the shear modulus.", "1", "k_G"),
            Output("vertical_layer_factor", "Factor for rock below, vertical.", "1", "λ_z"),
        ),
        formulas=(
            "K_z0 = G·L/(1 − ν)·(0.73 + 1.54·(B/L)^0.75)",
            "K_y0 = G·L/(2 − ν)·(2 + 2.5·(B/L)^0.85), K_x0 = K_y0 − G·L/(0.75 − ν)·0.1·(1 − B/L)",
            "K_rx0 = G/(1 − ν)·I_x^0.75·(L/B)^0.25·(2.4 + 0.5·B/L), I_x = L·B³/12",
            "K_ry0 = G/(1 − ν)·I_y^0.75·3·(L/B)^0.15, I_y = B·L³/12",
            "e_z = (1 + 0.095·D/B·(1 + 1.3·B/L))·(1 + 0.2·(2·(L + B)·d/(L·B))^0.67)",
            "e_y = (1 + 0.15·√(2·D/B))·(1 + 0.52·(16·(D − d/2)·(L + B)·d/(B·L²))^0.4)",
            "e_x = (1 + 0.15·√(2·D/L))·(1 + 0.52·(16·(D − d/2)·(L + B)·d/(L·B²))^0.4)",
            "e_rx = 1 + 2.52·d/B·(1 + 2·d/B·(d/D)^(−0.2)·√(B/L))",
            "e_ry = 1 + 0.92·(2·d/L)^0.6·(1.5 + (2·d/L)^1.9·(d/D)^(−0.6))",
            "λ = 1 + c·R/H, R = √(B·L/π), c = 1.3 vertical, 0.5 sliding, 0.17 rocking",
            "G = k_G·G_0, k_G = 0.5 for F_vS_1 ≤ 0.3, 0.25 for F_vS_1 ≥ 0.5, between them on a line",
            "K = K_0·e·λ",
        ),
        assumptions=(
            "The footing is rigid and the soil is uniform. Coupling between sliding and rocking is left out.",
            "The footing stays in full contact with the soil.",
        ),
        limitations=(
            SCOPE,
            "The copy of the manual prints 13·B/L in the factor for depth. It is read as 1.3·B/L: 13 would make a square base at a depth of one width 2.3 times as stiff, but even at great depth the gain without side walls is only about 2.",
            "The factors for rock below are those of a round base with the same area. The table for rectangles in the manual is not complete.",
            "For rocking the formulas are on the low side: a rigid plate calculated in small cells is up to 14 % stiffer when square.",
            "Embedment counts only where the soil at the sides is dense and stays in place.",
        ),
        sources=(
            gec3(
                "9.5.1 to 9.5.5, Figures 9-5, 9-6 and 9-8",
                "Stiffness of a rigid rectangular footing, embedment, modulus and rock below.",
            ),
        ),
        related=(
            "mechanical/C-8111",
            "mechanical/C-8002",
            "mechanical/C-1207",
            "mechanical/C-8103",
        ),
        formula=_formula,
    )
)
