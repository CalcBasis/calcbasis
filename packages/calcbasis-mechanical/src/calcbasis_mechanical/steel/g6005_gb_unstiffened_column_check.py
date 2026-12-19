"""mechanical/G-6005 — GB 50017 column web and flange at beam flanges without transverse stiffeners."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-6005"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="12.3.4, expressions (12.3.4-1) to (12.3.4-4)",
    note="Rigid joint of an I beam welded with full-penetration welds to the flange of an H column that has "
    "no horizontal stiffeners. At the beam compression flange the column web thickness satisfies both "
    "t_w ≥ A_fb·f_b/(b_e·f_c) and t_w ≥ h_c/(30·ε_k,c), with b_e = t_f + 5·h_y. At the beam tension flange "
    "the column flange thickness satisfies t_c ≥ 0.4·√(A_ft·f_b/f_c). Method cited; text not reproduced. "
    "Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)


def required_web(area_fb: float, f_b: float, f_c: float, t_f: float, h_y: float, h_c: float, epsilon: float):
    """(b_e, thickness for strength, thickness for stability) at the beam compression flange."""
    b_e = t_f + 5.0 * h_y
    return b_e, area_fb * f_b / (b_e * f_c), h_c / (30.0 * epsilon)


def required_flange(area_ft: float, f_b: float, f_c: float) -> float:
    """Column flange thickness at the beam tension flange."""
    return 0.4 * math.sqrt(area_ft * f_b / f_c)


def _formula(v, ctx):
    epsilon = math.sqrt(235.0 / v["column_yield_strength"])
    f_b, f_c = v["beam_strength"], v["column_strength"]
    b_e, t_strength, t_stability = required_web(
        v["compression_flange_area"], f_b, f_c, v["beam_flange_thickness"], v["edge_distance"], v["web_depth"], epsilon
    )
    t_web = max(t_strength, t_stability)
    t_flange = required_flange(v["tension_flange_area"], f_b, f_c)
    out = {
        "required_web_thickness": t_web,
        "required_flange_thickness": t_flange,
        "web_strength_thickness": t_strength,
        "web_stability_thickness": t_stability,
        "bearing_length": b_e,
    }
    fails = False
    if v["web_thickness"] is not None:
        out["web_utilisation"] = t_web / v["web_thickness"]
        fails = fails or out["web_utilisation"] > 1.0
    if v["flange_thickness"] is not None:
        out["flange_utilisation"] = t_flange / v["flange_thickness"]
        fails = fails or out["flange_utilisation"] > 1.0
    if fails:
        ctx.warn(
            "stiffeners_needed",
            "The column is too thin without stiffeners: fit transverse stiffeners at the beam flanges.",
        )
    return out


def _opt(name, description, unit, symbol):
    return Param(name, description, unit=unit, symbol=symbol, required=False, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Column without stiffeners at beam flanges (GB 50017)",
        version="1.0.0",
        summary=(
            "Least thickness of the web and flange of an H column that receives the flanges of a rigidly "
            "welded beam without transverse stiffeners, per GB 50017 clause 12.3.4: web strength and "
            "stability at the compression flange, and flange bending at the tension flange."
        ),
        keywords=(
            "GB 50017 column without stiffeners",
            "column web crippling beam flange force",
            "column flange bending beam tension flange",
            "unstiffened beam to column joint",
            "柱腹板厚度 不设横向加劲肋",
            "梁柱刚接 柱翼缘厚度",
            "柱腹板 梁受压翼缘",
            "水平加劲肋 是否需要",
        ),
        inputs=(
            Param(
                "compression_flange_area", "Area of the beam compression flange.", unit="mm**2", symbol="A_fb", **_POS
            ),
            Param("tension_flange_area", "Area of the beam tension flange.", unit="mm**2", symbol="A_ft", **_POS),
            Param("beam_strength", "Design strength of the beam steel.", unit="MPa", symbol="f_b", **_POS),
            Param("column_strength", "Design strength of the column steel.", unit="MPa", symbol="f_c", **_POS),
            Param(
                "beam_flange_thickness", "Thickness of the beam compression flange.", unit="mm", symbol="t_f", **_POS
            ),
            Param(
                "edge_distance",
                "Distance from the outer face of the column flange to the edge of the web's calculated depth: "
                "to the start of the root fillet for rolled columns, the flange thickness for welded columns.",
                unit="mm",
                symbol="h_y",
                **_POS,
            ),
            Param("web_depth", "Width of the column web.", unit="mm", symbol="h_c", **_POS),
            Param(
                "column_yield_strength",
                "Nominal yield strength of the column steel.",
                unit="MPa",
                symbol="f_yc",
                **_POS,
            ),
            _opt("web_thickness", "Thickness of the column web, to be checked.", "mm", "t_w"),
            _opt("flange_thickness", "Thickness of the column flange, to be checked.", "mm", "t_c"),
        ),
        outputs=(
            Output("required_web_thickness", "Least column web thickness.", "mm", "t_w,min"),
            Output("required_flange_thickness", "Least column flange thickness.", "mm", "t_c,min"),
            Output("web_utilisation", "Least web thickness over the thickness provided.", "1", "u_w"),
            Output("flange_utilisation", "Least flange thickness over the thickness provided.", "1", "u_c"),
            Output("web_strength_thickness", "Web thickness for strength.", "mm", "t_w1", intermediate=True),
            Output("web_stability_thickness", "Web thickness for stability.", "mm", "t_w2", intermediate=True),
            Output(
                "bearing_length", "Assumed length of the compressive stress in the web.", "mm", "b_e", intermediate=True
            ),
        ),
        formulas=(
            "t_w ≥ A_fb·f_b/(b_e·f_c), b_e = t_f + 5·h_y",
            "t_w ≥ h_c/(30·ε_k,c), ε_k,c = √(235/f_yc)",
            "t_c ≥ 0.4·√(A_ft·f_b/f_c)",
        ),
        assumptions=("The beam flanges develop their full design strength, as the expressions assume.",),
        limitations=(
            "For I beams joined by full-penetration welds to the flange of an H column.",
            "If either thickness is not met, transverse stiffeners are needed and the panel zone is checked "
            "by clause 12.3.3 (G-6004).",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-6004", "mechanical/G-5208", "mechanical/G-6506"),
        formula=_formula,
    )
)
