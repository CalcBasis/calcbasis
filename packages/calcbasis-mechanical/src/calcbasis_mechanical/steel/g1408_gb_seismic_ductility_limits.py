"""mechanical/G-1408 — GB 50017 17.3.4 to 17.3.6: limits for frame members by structural ductility grade."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1408"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_17_3 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准), 17.3.4 to 17.3.6",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="17.3.4, Tables 17.3.4-1 and 17.3.4-2; 17.3.5, Table 17.3.5; 17.3.6, Table 17.3.6",
    note="Frame beams, plastic zone at the beam end (Table 17.3.4-1): lowest width-to-thickness grade S5, S4, "
    "S3, S2, S1 for ductility grades V to I; axial force N_E2 ≤ 0.15A·f for grades IV and III and ≤ 0.15A·f_y "
    "for II and I; shear V_pb (webs without longitudinal stiffeners) ≤ 0.5h_w·t_w·f_v for IV and III and ≤ "
    "0.5h_w·t_w·f_vy for II and I; no limits for grade V; single-storey and top-storey beams need not meet the "
    "force limits. I-section beams with a slab on the top flange (Table 17.3.4-2, one of three options): "
    "λ_n,b ≤ 0.25 for I and II, 0.40 for III, 0.55 for IV, 0.80 for V. Frame columns (Table 17.3.5): for "
    "N_p/(A·f_y) ≤ 0.15 the slenderness is at most 180 (V), 150 (IV) and 120ε_k (I to III); above 0.15 it is "
    "at most 125[1 − N_p/(A·f_y)]ε_k. Panel zones of H and box columns with rigid joints (Table 17.3.6): "
    "λ_n,s ≤ 0.4 for I and II, 0.6 for III, 0.8 for IV, 1.2 for V. Method cited; text not reproduced. Checked "
    "against a public online copy of the text of GB 50017-2017 on 2026-12-20.",
)

GRADES = ("I", "II", "III", "IV", "V")
SECTION_CLASS = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}
BEAM_SLENDERNESS = {"I": 0.25, "II": 0.25, "III": 0.40, "IV": 0.55, "V": 0.80}
PANEL = {"I": 0.4, "II": 0.4, "III": 0.6, "IV": 0.8, "V": 1.2}


def column_limit(grade: str, axial_ratio: float, eps: float) -> float:
    """Table 17.3.5."""
    if axial_ratio > 0.15:
        return 125.0 * (1.0 - axial_ratio) * eps
    return {"V": 180.0, "IV": 150.0}.get(grade, 120.0 * eps)


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input", f"{what} needs " + ", ".join(missing) + ".", hint="Enter " + ", ".join(missing) + "."
        )


def _check(out, ctx, key, value, limit, label):
    out[key] = value / limit
    if value > limit * (1.0 + 1e-12):
        ctx.warn("limit_exceeded", f"{label} exceeds its limit for this ductility grade.")


def _formula(v, ctx):
    g = v["ductility_grade"]
    high = g in ("I", "II")
    out: dict[str, float] = {
        "min_section_class": float(SECTION_CLASS[g]),
        "beam_slenderness_limit": BEAM_SLENDERNESS[g],
        "panel_slenderness_limit": PANEL[g],
    }
    exempt = g == "V" or v["top_storey"] == "yes"
    if v["beam_axial_force"] is not None:
        if not exempt:
            strength = "yield_strength" if high else "design_strength"
            _need(v, ("area", strength), "The axial force limit")
            limit = 0.15 * v["area"] * v[strength] / 1000.0
            out["axial_force_limit"] = limit
            _check(out, ctx, "axial_utilisation", v["beam_axial_force"], limit, "N_E2")
    if v["beam_shear"] is not None:
        if not exempt:
            strength = "shear_yield_strength" if high else "shear_strength"
            _need(v, ("web_depth", "web_thickness", strength), "The shear limit")
            limit = 0.5 * v["web_depth"] * v["web_thickness"] * v[strength] / 1000.0
            out["shear_force_limit"] = limit
            _check(out, ctx, "shear_utilisation", v["beam_shear"], limit, "V_pb")
    if exempt and (v["beam_axial_force"] is not None or v["beam_shear"] is not None):
        ctx.warn(
            "force_limits_not_applicable", "Grade V, single-storey and top-storey beams have no N_E2 or V_pb limit."
        )
    if v["beam_flexural_slenderness"] is not None:
        _check(out, ctx, "beam_slenderness_utilisation", v["beam_flexural_slenderness"], BEAM_SLENDERNESS[g], "λ_n,b")
    if v["column_slenderness"] is not None:
        _need(v, ("column_axial_force", "area", "yield_strength"), "The column slenderness limit")
        ratio = v["column_axial_force"] * 1000.0 / (v["area"] * v["yield_strength"])
        if ratio >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"N_p/(A·f_y) = {ratio:.2f} ≥ 1: the column is beyond its squash load.",
                hint="Check the axial force, area and yield strength.",
            )
        eps = math.sqrt(235.0 / v["yield_strength"])
        limit = column_limit(g, ratio, eps)
        out["column_axial_ratio"] = ratio
        out["column_slenderness_limit"] = limit
        _check(out, ctx, "column_slenderness_utilisation", v["column_slenderness"], limit, "Column slenderness")
    if v["panel_shear_slenderness"] is not None:
        _check(out, ctx, "panel_utilisation", v["panel_shear_slenderness"], PANEL[g], "λ_n,s")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic limits for frame beams, columns and panel zones by ductility grade (GB 50017)",
        version="1.0.0",
        summary=(
            "Requirements of GB 50017 17.3.4 to 17.3.6 for performance-based seismic design of steel frames: "
            "the lowest width-to-thickness grade, axial force and shear limits of beam-end plastic zones, the "
            "λ_n,b limit of I-beams with a slab, column slenderness and the panel-zone λ_n,s, for ductility "
            "grades I to V."
        ),
        keywords=(
            "GB 50017 17.3 ductility grade width-to-thickness class",
            "seismic frame beam plastic zone axial force shear limit",
            "frame column slenderness ductility grade 120εk",
            "panel zone shear slenderness limit λn,s",
            "抗震性能化 延性等级 宽厚比等级",
            "框架梁 塑性耗能区 轴力 剪力限值",
            "框架柱长细比 延性等级",
            "节点域 受剪正则化宽厚比 限值",
        ),
        inputs=(
            Param(
                "ductility_grade", "Structural member ductility grade (Table 17.1.4-2).", kind="choice", choices=GRADES
            ),
            Param(
                "top_storey",
                "Beam in a single-storey building or the top storey (note to Table 17.3.4-1).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The force limits apply unless the beam is in a single-storey or top storey.",
            ),
            Param(
                "area", "Gross section area A of the beam or column.", unit="mm^2", symbol="A", required=False, **_POS
            ),
            Param("design_strength", "Design strength f.", unit="MPa", symbol="f", required=False, **_POS),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", required=False, **_POS),
            Param(
                "beam_axial_force",
                "Largest beam axial force N_E2 under the design earthquake combination.",
                unit="kN",
                symbol="N_E2",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "beam_shear", "Beam shear V_pb by (17.2.4-1).", unit="kN", symbol="V_pb", required=False, hard_min=0.0
            ),
            Param("web_depth", "Web depth h_w.", unit="mm", symbol="h_w", required=False, **_POS),
            Param("web_thickness", "Web thickness t_w.", unit="mm", symbol="t_w", required=False, **_POS),
            Param("shear_strength", "Shear design strength f_v.", unit="MPa", symbol="f_v", required=False, **_POS),
            Param(
                "shear_yield_strength",
                "Shear yield strength f_vy.",
                unit="MPa",
                symbol="f_vy",
                required=False,
                **_POS,
            ),
            Param(
                "beam_flexural_slenderness",
                "Normalised flexural slenderness λ_n,b of an I-beam with a slab on its top flange, by (6.2.7-3).",
                unit="1",
                symbol="λ_n,b",
                required=False,
                hard_min=0.0,
            ),
            Param("column_slenderness", "Column slenderness λ.", unit="1", symbol="λ", required=False, **_POS),
            Param(
                "column_axial_force",
                "Column axial force N_p for the slenderness limit.",
                unit="kN",
                symbol="N_p",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "panel_shear_slenderness",
                "Normalised shear slenderness λ_n,s of the panel zone, by (12.3.3-1) or (12.3.3-2).",
                unit="1",
                symbol="λ_n,s",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("min_section_class", "Lowest width-to-thickness grade at the beam end, S1 to S5 as 1 to 5.", "1"),
            Output("axial_force_limit", "Limit on N_E2.", "kN"),
            Output("axial_utilisation", "N_E2 divided by its limit.", "1"),
            Output("shear_force_limit", "Limit on V_pb.", "kN"),
            Output("shear_utilisation", "V_pb divided by its limit.", "1"),
            Output("beam_slenderness_limit", "Limit on λ_n,b for an I-beam with a slab.", "1"),
            Output("beam_slenderness_utilisation", "λ_n,b divided by its limit.", "1"),
            Output("column_axial_ratio", "N_p/(A·f_y).", "1"),
            Output("column_slenderness_limit", "Column slenderness limit.", "1"),
            Output("column_slenderness_utilisation", "Column slenderness divided by its limit.", "1"),
            Output("panel_slenderness_limit", "Limit on λ_n,s.", "1"),
            Output("panel_utilisation", "λ_n,s divided by its limit.", "1"),
        ),
        formulas=(
            "beam end: grades V to I need S5 to S1",
            "IV, III: N_E2 ≤ 0.15A·f, V_pb ≤ 0.5h_w·t_w·f_v; II, I: f_y and f_vy",
            "I-beam with slab: λ_n,b ≤ 0.25 (I, II), 0.40 (III), 0.55 (IV), 0.80 (V)",
            "columns: N_p/(A·f_y) ≤ 0.15: λ ≤ 180 (V), 150 (IV), 120ε_k (I to III)",
            "N_p/(A·f_y) > 0.15: λ ≤ 125[1 − N_p/(A·f_y)]ε_k",
            "panel zone: λ_n,s ≤ 0.4 (I, II), 0.6 (III), 0.8 (IV), 1.2 (V)",
        ),
        assumptions=(
            "The ductility grade comes from Table 17.1.4-2 and the structural analysis.",
            "ε_k = √(235/f_y).",
        ),
        limitations=(
            "The λ_n,b limit is only one of three options in 17.3.4 item 2 (stiffeners at most 2h apart with a slab, "
            "or lateral bracing of both flanges, also satisfy it).",
            "The width-to-thickness grade limits themselves are in Table 3.5.1 (mechanical/G-1405).",
            "Bracing members (17.3.12) and the remaining detailing rules of 17.3 are not covered.",
        ),
        sources=(GB_17_3,),
        related=("mechanical/G-1405", "mechanical/G-6107"),
        formula=_formula,
    )
)
