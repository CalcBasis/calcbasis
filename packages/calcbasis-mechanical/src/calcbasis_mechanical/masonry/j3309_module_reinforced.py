"""mechanical/J-3309 — reinforced concrete module masonry: compression, bending and shear (CJJ/T 230)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import cjj230, missing, scope_error, wrong

CALC_ID = "mechanical/J-3309"


_STEEL = {
    "HPB300": (270.0, 2.1e5, 0.56),
    "HRB335": (300.0, 2.0e5, 0.54),
    "HRB400": (360.0, 2.0e5, 0.50),
}  # f_y, E_s, ξ_b


def _axial(v) -> dict:
    if v["force"] <= 0.0 or v["height"] is None:
        raise missing(CALC_ID, "axial needs a force above zero and the height.", "Give force and height.")
    slender = 1000.0 * v["height"] / v["depth"]
    factor = 1.0 / (1.0 + 0.001 * slender**2)
    steel = 0.7 * _STEEL[v["steel"]][0] * v["compression_bars"]
    capacity = factor * (v["strength"] * v["width"] * v["depth"] + steel) / 1000.0
    return {"utilization": v["force"] / capacity, "axial_capacity": capacity, "slenderness": slender, "factor": factor}


def _pure_bending(v, deep: float) -> dict:
    strength, modulus, _ = _STEEL[v["steel"]]
    push = v["strength"] * v["width"]
    x = 0.7 * strength * v["tension_bars"] / push
    limit = 0.8 / (1.0 + strength / (0.003 * modulus))
    if x > limit * deep * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the bars need {x:.4g} mm of masonry in compression, more than {limit * deep:.4g} mm.",
            "Use fewer bars or a thicker wall.",
        )
    capacity = push * x * (deep - x / 2.0) / 1e6
    return {
        "utilization": v["moment"] / capacity,
        "moment_capacity": capacity,
        "compression_depth": x,
        "bar_stress": 0.7 * strength,
    }


def _bending_with_force(v, deep: float) -> dict:
    if v["height"] is None:
        raise missing(CALC_ID, "bending with an axial load needs the height.", "Give height.")
    if v["force"] < 0.0:
        raise scope_error(CALC_ID, "bending with axial tension is not covered.", "Use a concrete section.")
    h, near = v["depth"], v["bar_distance"]
    strength, _, limit = _STEEL[v["steel"]]
    push, usable = v["strength"] * v["width"], 0.7 * strength
    slender = 1000.0 * v["height"] / h
    offset = max(1000.0 * v["moment"] / v["force"], 0.05 * h) + slender**2 * h / 2200.0 * max(
        1.0 - 0.022 * slender, 0.0
    )
    lever = offset + h / 2.0 - near
    held = usable * v["compression_bars"]

    def stress(x: float) -> float:
        return usable if x <= limit * deep else max(usable * (x / deep - 0.8) / (limit - 0.8), -usable)

    def force(x: float) -> float:
        return push * x + held - stress(x) * v["tension_bars"]

    def excess(x: float) -> float:
        return force(x) * lever - push * x * (deep - x / 2.0) - held * (deep - near)

    low, high = 0.0, h
    if excess(h) < 0.0:
        low = h
    for _ in range(80):
        middle = (low + high) / 2.0
        low, high = (middle, high) if excess(middle) < 0.0 else (low, middle)
    x = (low + high) / 2.0
    capacity = force(x)
    if held > 0.0 and x < 2.0 * near:  # 5.4.6-3: moments about the bars in compression
        arm = offset - h / 2.0 + near
        if arm > 0.0:
            capacity = usable * v["tension_bars"] * (deep - near) / arm
    return {
        "utilization": v["force"] * 1000.0 / capacity,
        "axial_capacity": capacity / 1000.0,
        "moment_capacity": capacity * max(1000.0 * v["moment"] / v["force"], 0.05 * h) / 1e6,
        "compression_depth": x,
        "bar_stress": stress(x),
        "slenderness": slender,
        "total_eccentricity": offset,
    }


def _shear(v, deep: float) -> dict:
    if v["shear_force"] is None or v["moment"] is None:
        raise missing(CALC_ID, "shear needs shear_force and the moment at the section.", "Give both.")
    strength, wide, h = v["strength"], v["width"], v["depth"]
    most = 0.25 * strength * wide * h
    ratio = min(max(1e6 * v["moment"] / (1000.0 * v["shear_force"] * deep), 1.5), 2.2)
    force = 1000.0 * v["force"]
    axial = 0.12 * min(force, most) if force >= 0.0 else 0.22 * force
    masonry = max(0.6 * 0.25 * strength**0.55 * wide * deep + axial, 0.0) / (ratio - 0.5)
    bars = 0.63 * _STEEL[v["steel"]][0] * v["shear_bars"] / v["shear_bar_spacing"] * deep
    capacity = min(masonry + bars, most) / 1000.0
    return {
        "utilization": v["shear_force"] / capacity,
        "shear_capacity": capacity,
        "span_ratio": ratio,
        "section_limit": most / 1000.0,
    }


def _formula(v, ctx):
    deep = v["depth"] - v["bar_distance"]
    if deep <= v["bar_distance"]:
        raise wrong(CALC_ID, "the bars of the two faces meet or pass each other.", "Check depth and bar_distance.")
    if v["check"] == "axial":
        out = _axial(v)
    elif v["check"] == "shear":
        out = _shear(v, deep)
    elif v["moment"] is None or v["tension_bars"] <= 0.0:
        raise missing(CALC_ID, "bending needs the moment and the bars in tension.", "Give moment and tension_bars.")
    else:
        out = _bending_with_force(v, deep) if v["force"] != 0.0 else _pure_bending(v, deep)
    if v["depth"] <= 240.0:
        ctx.warn("thin_module", "The code advises against modules of 240 mm or less for reinforced masonry (5.4.2).")
    if out["utilization"] > 1.0 + 1e-9:
        ctx.warn("overloaded", "The section carries less than the design forces.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reinforced concrete module masonry: compression, bending and shear (CJJ/T 230)",
        version="1.0.0",
        summary="Resistance of a wall of filled concrete modules with bars to axial load, to bending with or without axial load, and to shear, with the 0.7 on the steel that this code uses to limit cracks.",
        keywords=(
            "reinforced module masonry",
            "module wall",
            "moment capacity of a wall with bars",
            "water tank wall",
            "tank wall",
            "retaining wall",
            "bending with axial load",
            "shear",
            "配筋模块砌体",
            "受弯承载力",
            "偏心受压",
            "斜截面受剪",
            "水池",
            "挡墙",
            "concrete module masonry",
            "drainage works",
            "混凝土模块砌体",
            "排水工程",
            "CJJ/T 230",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param(
                "check",
                "axial: axial compression. bending: bending, with an axial load if there is one. shear: shear with axial compression or tension.",
                kind="choice",
                choices=("axial", "bending", "shear"),
            ),
            Param(
                "force",
                "Design axial force. Tension only for shear, with a minus sign.",
                unit="kN",
                symbol="N",
                required=False,
                default=0.0,
                default_reason="no axial load",
            ),
            Param(
                "moment", "Design moment. For bending and shear.", unit="kN*m", symbol="M", required=False, hard_min=0.0
            ),
            Param(
                "shear_force",
                "Design shear force.",
                unit="kN",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Width of the section.",
                unit="mm",
                symbol="b",
                required=False,
                default=1000.0,
                default_reason="one metre of wall",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the section in the direction of bending: the thickness of a wall.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength",
                "Design compressive strength of the module masonry, from mechanical/J-1010.",
                unit="MPa",
                symbol="f_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_distance",
                "From a face to the centre of the bars at that face. 90 mm for bars in the bed joints.",
                unit="mm",
                symbol="a_s",
                required=False,
                default=90.0,
                default_reason="level bars, 5.4.11",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension_bars",
                "Bars at the face in tension.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "compression_bars",
                "Bars in compression that are held by stirrups or level bars. For axial: all bars.",
                unit="mm**2",
                symbol="A_s'",
                required=False,
                default=0.0,
                default_reason="none that are held",
                hard_min=0.0,
            ),
            Param(
                "steel",
                "Steel of the bars.",
                kind="choice",
                choices=("HPB300", "HRB335", "HRB400"),
                required=False,
                default="HRB400",
                default_reason="common grade",
            ),
            Param(
                "height",
                "Height of the wall. For axial, and for bending with an axial load.",
                unit="m",
                symbol="H_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear_bars",
                "Shear bars in one layer.",
                unit="mm**2",
                symbol="A_sh",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "shear_bar_spacing",
                "Spacing of the layers of shear bars.",
                unit="mm",
                symbol="s",
                required=False,
                default=200.0,
                default_reason="one course",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Utilization. Safe up to 1.", "1", "u"),
            Output("axial_capacity", "Axial load that the section carries, at the given eccentricity.", "kN", "N_u"),
            Output("moment_capacity", "Moment that the section carries.", "kN*m", "M_u"),
            Output("shear_capacity", "Shear force that the section carries.", "kN", "V_u"),
            Output("compression_depth", "Depth of masonry in compression.", "mm", "x"),
            Output("bar_stress", "Stress in the bars at the far face, tension positive.", "MPa", "σ_s"),
            Output("slenderness", "Height over depth.", "1", "β"),
            Output("factor", "Factor φ_0 for slenderness.", "1", "φ_0"),
            Output("total_eccentricity", "Eccentricity with the additional one.", "mm", "e_t"),
            Output("span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("section_limit", "Most shear force for the section, whatever the bars.", "kN", "V_max"),
        ),
        formulas=(
            "axial: N ≤ φ_0·(f_g·A + 0.7·f_y·A_s'), φ_0 = 1/(1 + 0.001·β²)",
            "bending: f_g·b·x = 0.7·f_y·A_s, M ≤ f_g·b·x·(h_0 - x/2)",
            "with N: N = f_g·b·x + 0.7·f_y·A_s' - σ_s·A_s, N·e_N = f_g·b·x·(h_0 - x/2) + 0.7·f_y·A_s'·(h_0 - a_s)",
            "e_N = e + e_a + h/2 - a_s, e_a = β²·h/2200·(1 - 0.022·β)",
            "shear: V ≤ (0.6·f_vg·b·h_0 + 0.12·N)/(λ - 0.5) + 0.63·f_y·A_sh/s·h_0, V ≤ 0.25·f_g·b·h",
        ),
        assumptions=(
            "Rectangular section, all holes filled, holes in line: f_vg = 0.25·f_g^0.55.",
            "For bending with an axial load the capacity is found at the given eccentricity, so force and moment grow together.",
            "Without an axial load the bars in compression are not counted, as in 5.4.10.",
        ),
        limitations=(
            "Follows CJJ/T 230-2015, for buried channels, manholes and tanks of drainage works. Look for a later edition before you build.",
            "The code takes 0.7 of the steel strength because it has no check of the crack width. Do not add that factor to the inputs again.",
            "Water-tight structures need more: cracks, joints and the ends of the bars.",
        ),
        sources=(
            cjj230(
                "5.4.4, 5.4.6, 5.4.8, 5.4.10",
                "Equations 5.4.4-1 to 5.4.6-9, 5.4.8-1 to 5.4.8-4 and 5.4.10-1 to 5.4.10-4.",
            ),
        ),
        related=(
            "mechanical/J-1010",
            "mechanical/J-2008",
            "mechanical/J-3302",
            "mechanical/J-3304",
        ),
        formula=_formula,
    )
)
