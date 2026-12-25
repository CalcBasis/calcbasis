"""mechanical/G-7726 — slenderness, walls and net section of seismic braces, AISC 341-22 sections F1.5 and F2.5."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1407_aisc_seismic_slenderness import E_STEEL, FLAT, ROUND

CALC_ID = "mechanical/G-7726"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    fy, expected = v["yield_strength"], v["ry"] * v["yield_strength"]
    special, ratio = v["system"] == "SCBF", v["effective_length"] * 1e3 / v["radius_of_gyration"]
    place = 0 if special else 1
    out = {"slenderness": ratio}
    limit = 200.0 if special else 4.0 * sqrt(E_STEEL / fy) if v["system"] == "OCBF_V" else None
    if limit is not None:
        out |= {"slenderness_limit": limit, "slenderness_use": ratio / limit}
        if ratio > limit:
            ctx.warn("brace_too_slender", f"The slenderness {ratio:.0f} is above the limit {limit:.0f}.")
    root = sqrt(E_STEEL / expected)
    if v["section"] == "round_hss":
        first, second = ROUND["2022"]["round_hss_brace"][place] * root**2, None
    elif v["section"] == "rectangular_hss":
        first = second = FLAT["2022"]["hss_wall_brace"][place] * root
    else:
        first, second = FLAT["2022"]["flange"][place] * root, FLAT["2022"]["brace_web"][place] * root
    out |= {"flange_limit": first, "flange_use": v["flange_ratio"] / first}
    worst = out["flange_use"]
    if second is not None:
        out["web_limit"] = second
        if v["web_ratio"] is not None:
            out["web_use"] = v["web_ratio"] / second
            worst = max(worst, out["web_use"])
    if worst > 1.0:
        ctx.warn("wall_too_slender", "An element of the brace is too slender. It will buckle locally and break early.")
    if v["effective_net_area"] is not None:
        if v["gross_area"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the gross area is missing. No result is returned.",
                hint="Enter gross_area together with effective_net_area.",
            )
        out["area_ratio"] = v["effective_net_area"] / v["gross_area"]
        out["missing_area"] = max(v["gross_area"] - v["effective_net_area"], 0.0)
        if special and out["area_ratio"] < 1.0:
            ctx.warn(
                "reinforce_net_section",
                f"The effective net area is {out['missing_area']:.1f} cm² short. Reinforce the brace at the slot or the holes.",
            )
    if v["component_radius"] is not None:
        out["connector_spacing_limit"] = 0.4 * ratio * v["component_radius"]
        if v["connector_spacing"] is not None and special and v["connector_spacing"] > out["connector_spacing_limit"]:
            ctx.warn("connectors_too_far", "The connectors of the built-up brace are too far apart.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Seismic brace: slenderness, wall ratio, net section and connector spacing (AISC 341-22, SCBF and OCBF)",
        version="1.0.0",
        summary="Checks the member rules for diagonal braces of special and ordinary concentrically braced frames: slenderness, width-to-thickness ratio, effective net area and the spacing of connectors in built-up braces.",
        keywords=(
            "seismic brace slenderness AISC 341",
            "SCBF brace width-to-thickness",
            "OCBF V brace 4 sqrt(E/Fy)",
            "HSS brace seismic requirements",
            "brace net section reinforcement",
            "built-up brace connector spacing",
            "AISC 341 F2.5",
            "支撑 长细比 美标",
            "支撑 宽厚比 AISC 341",
            "中心支撑 净截面 加强",
        ),
        inputs=(
            Param(
                "system",
                "SCBF: special concentrically braced frame. OCBF_V: ordinary frame with V or inverted V braces. OCBF: other ordinary frames.",
                kind="choice",
                choices=("SCBF", "OCBF_V", "OCBF"),
            ),
            Param(
                "section",
                "i_shape: also channels, tees and angles, with their legs or stems as flanges. rectangular_hss: also boxes. round_hss: round hollow section.",
                kind="choice",
                choices=("rectangular_hss", "round_hss", "i_shape"),
            ),
            Param("effective_length", "Effective length of the brace.", unit="m", symbol="L_c", **_POS),
            Param("radius_of_gyration", "Radius of gyration for the same axis.", unit="mm", symbol="r", **_POS),
            Param(
                "flange_ratio",
                "b/t of the flange or wall. D/t for a round hollow section. Use the design wall thickness.",
                unit="1",
                symbol="b/t",
                **_POS,
            ),
            Param("web_ratio", "h/t of the web or the other wall.", unit="1", symbol="h/t", required=False, **_POS),
            Param("yield_strength", "Specified minimum yield stress of the brace.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "ry",
                "Expected over specified minimum yield stress of the brace, from table A3.2 of AISC 341.",
                unit="1",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param("gross_area", "Gross area of the brace.", unit="cm^2", symbol="A_g", required=False, **_POS),
            Param(
                "effective_net_area",
                "Effective net area at the slot or the holes, with its reinforcement.",
                unit="cm^2",
                symbol="A_e",
                required=False,
                **_POS,
            ),
            Param(
                "component_radius",
                "Least radius of gyration of one part of a built-up brace.",
                unit="mm",
                symbol="r_i",
                required=False,
                **_POS,
            ),
            Param(
                "connector_spacing",
                "Distance between the connectors of a built-up brace.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("slenderness", "Slenderness ratio of the brace.", "1", "L_c/r"),
            Output("slenderness_limit", "Limit of the slenderness ratio.", "1", "λ_max"),
            Output("slenderness_use", "Slenderness ratio over its limit.", "1", "U_1"),
            Output("flange_limit", "Limit of the flange or wall ratio.", "1", "λ_f"),
            Output("flange_use", "Flange or wall ratio over its limit.", "1", "U_2"),
            Output("web_limit", "Limit of the web ratio.", "1", "λ_w"),
            Output("web_use", "Web ratio over its limit.", "1", "U_3"),
            Output("area_ratio", "Effective net area over gross area. At least 1 in a special frame.", "1", "A_e/A_g"),
            Output("missing_area", "Effective area that the reinforcement must still add.", "cm^2", "ΔA"),
            Output("connector_spacing_limit", "Greatest distance between connectors.", "mm", "a_max"),
        ),
        formulas=(
            "SCBF: L_c/r ≤ 200",
            "OCBF_V: L_c/r ≤ 4·√(E/F_y)",
            "rectangular HSS: λ_f = λ_w = c·√(E/(R_y·F_y)), c = 0.65 (SCBF), 0.76 (OCBF)",
            "round HSS: λ_f = c·E/(R_y·F_y), c = 0.053 (SCBF), 0.062 (OCBF)",
            "I-shape: λ_f = c·√(E/(R_y·F_y)), c = 0.30 (SCBF), 0.38 (OCBF)",
            "I-shape: λ_w = 1.49·√(E/(R_y·F_y))",
            "ΔA = A_g − A_e ≥ 0",
            "a_max = 0.4·(L_c/r)·r_i",
        ),
        assumptions=(
            "E is 200 000 MPa (29 000 ksi).",
            "The governing slenderness ratio is the larger one of the two axes.",
        ),
        limitations=(
            "A built-up brace needs at least two connectors with equal spacing, and none in the middle quarter of the length. The connector rule is written for special frames.",
            "Reinforcement needs at least the yield strength of the brace and joints that develop it on each side of the weak section.",
            "Braces of tension-only ordinary frames with a slenderness above 200 need not meet the width-to-thickness limits.",
            "K-braces and tension-only braces are not allowed in special frames.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections F1.5a, F1.5b, F2.5a and F2.5b, table D1.1a",
                note="Slenderness, width-to-thickness limits, net area and connectors of braces. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-8503",
            "mechanical/G-1407",
            "mechanical/G-7727",
            "mechanical/G-8504",
        ),
        formula=_formula,
    )
)
