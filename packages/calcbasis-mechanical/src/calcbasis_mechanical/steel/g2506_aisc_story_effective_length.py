"""mechanical/G-2506 — story effective length factor K2 by the story stiffness, story buckling or LeMessurier approach."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2506"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, Commentary",
    publisher="AISC",
    license_status="method_cited",
    section="Commentary appendix 7.2 (C-A-7-5) to (C-A-7-11); appendix 8 (A-8-8)",
    note="Story stiffness: K_2 = √[(P_story/(R_M·P_r))(π²EI/L²)(Δ_H/(HL))] ≥ √[(π²EI/L²)(Δ_H/(1.7H_col·L))], "
    "R_M = 1 − 0.15P_mf/P_story; P_e2 = (HL/Δ_H)(P_r/P_story)R_M ≤ 1.7H_col·L/Δ_H. Story buckling: K_2 "
    "= √[(π²EI/L²)/P_r · P_story/Σπ²EI/(K_n2·L)²] ≥ √(5/8)K_n2; P_e2 = (P_r/P_story)Σπ²EI/(K_n2·L)² ≤ "
    "1.6π²EI/(K_n2·L)². LeMessurier: K_2 = [1 + (1 − M_1/M_2)⁴]√[1 + (5/6)(P_story − P_mf)/P_mf], error "
    "under 3% when (ΣP_ymf/(HL/Δ_H))(P_story/P_mf) ≤ 0.45. P_story includes leaning columns. Method "
    "cited; text not reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as "
    "revised in January 2025) on 2026-12-25.",
)


def _need(v, names, what):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {what} needs {', '.join(missing)}. No result is returned.",
            hint="See Commentary appendix 7.2, effective length for story stability.",
        )


def _formula(v, ctx):
    method = v["method"]
    pstory = v["story_load"]
    out = {}
    if method in ("story_stiffness", "story_buckling"):
        _need(v, ["inertia", "column_length", "column_load"], f"the {method.replace('_', ' ')} approach")
        length = v["column_length"] * 1000.0
        pe = math.pi**2 * v["elastic_modulus"] * v["inertia"] / length**2 / 1000.0
        pr = v["column_load"]
        if pr > pstory:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: P_r = {pr:g} kN exceeds P_story = {pstory:g} kN. No result is returned.",
                hint="P_story is the total vertical load on all columns of the story.",
            )
        out["euler_load"] = pe
    if method == "story_stiffness":
        _need(v, ["story_shear", "story_drift", "column_shear", "moment_frame_load"], "the story stiffness approach")
        if v["moment_frame_load"] > pstory:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: P_mf exceeds P_story. No result is returned.",
                hint="P_mf is the part of P_story carried by moment-frame columns.",
            )
        rm = 1.0 - 0.15 * v["moment_frame_load"] / pstory
        drift_ratio = v["story_drift"] / (v["story_shear"] * length)  # mm/(kN·mm)
        k_main = math.sqrt(pstory / (rm * pr) * pe * drift_ratio)
        k_min = math.sqrt(pe * v["story_drift"] / (1.7 * v["column_shear"] * length))
        out["k2"] = max(k_main, k_min)
        out["k2_minimum"] = k_min
        out["moment_frame_factor"] = rm
        pe2 = v["story_shear"] * length / v["story_drift"] * pr / pstory * rm
        out["buckling_load"] = min(pe2, 1.7 * v["column_shear"] * length / v["story_drift"])
    elif method == "story_buckling":
        _need(v, ["story_buckling_sum", "chart_k"], "the story buckling approach")
        kn2 = v["chart_k"]
        total = v["story_buckling_sum"]
        k_main = math.sqrt(pe / pr * pstory / total)
        k_min = math.sqrt(5.0 / 8.0) * kn2
        out["k2"] = max(k_main, k_min)
        out["k2_minimum"] = k_min
        pe2 = pr / pstory * total
        out["buckling_load"] = min(pe2, 1.6 * pe / kn2**2)
    else:
        _need(v, ["end_moment_ratio", "moment_frame_load"], "the LeMessurier approach")
        pmf = v["moment_frame_load"]
        if pmf > pstory:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: P_mf exceeds P_story. No result is returned.",
                hint="P_mf is the part of P_story carried by moment-frame columns.",
            )
        ratio = v["end_moment_ratio"]
        out["k2"] = (1.0 + (1.0 - ratio) ** 4) * math.sqrt(1.0 + 5.0 / 6.0 * (pstory - pmf) / pmf)
        if v["yield_sum"] is not None:
            _need(v, ["story_shear", "story_drift", "column_length"], "the LeMessurier accuracy check")
            stiffness = v["story_shear"] * v["column_length"] * 1000.0 / v["story_drift"]
            check = v["yield_sum"] / stiffness * pstory / pmf
            out["accuracy_index"] = check
            if check > 0.45:
                ctx.warn(
                    "lemessurier_error",
                    f"(ΣP_ymf/(HL/Δ_H))(P_story/P_mf) = {check:.3f} > 0.45: P_c may be unconservative by over 3%.",
                )
    if v["column_length"] is not None and "k2" in out:
        out["effective_length"] = out["k2"] * v["column_length"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Story effective length factor K2 with leaning columns: story stiffness, story buckling, LeMessurier (AISC 360 appendix 7)",
        version="1.1.0",
        summary=(
            "Effective length factor K_2 of a moment-frame column that also stabilises leaning columns, by "
            "the three approaches of the AISC 360-22 Commentary to appendix 7.2: story stiffness (C-A-7-5) "
            "with its lower limit, story buckling (C-A-7-8) and LeMessurier (C-A-7-10), with the buckling "
            "load P_e2 and its cap."
        ),
        keywords=(
            "AISC 360 appendix 7 commentary",
            "K2 story stability",
            "leaning column",
            "story stiffness approach",
            "story buckling approach",
            "LeMessurier",
            "美标",
            "层刚度法",
            "层屈曲法",
            "摇摆柱",
        ),
        inputs=(
            Param(
                "method",
                "story_stiffness, story_buckling or lemessurier.",
                kind="choice",
                choices=("story_stiffness", "story_buckling", "lemessurier"),
            ),
            Param(
                "story_load",
                "P_story, total vertical load on all columns of the story.",
                unit="kN",
                symbol="P_story",
                **_POS,
            ),
            Param("column_load", "P_r of the column considered.", unit="kN", symbol="P_r", required=False, **_POS),
            Param("inertia", "I of the column in the plane of sway.", unit="mm**4", symbol="I", required=False, **_POS),
            Param("column_length", "Story height L.", unit="m", symbol="L", required=False, **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param("story_shear", "H, total story shear used for Δ_H.", unit="kN", symbol="H", required=False, **_POS),
            Param(
                "story_drift",
                "Δ_H, first-order interstory drift under H.",
                unit="mm",
                symbol="Δ_H",
                required=False,
                **_POS,
            ),
            Param(
                "column_shear",
                "H_col, shear in the column considered under H.",
                unit="kN",
                symbol="H_col",
                required=False,
                **_POS,
            ),
            Param(
                "moment_frame_load",
                "P_mf, vertical load on the moment-frame columns of the story.",
                unit="kN",
                symbol="P_mf",
                required=False,
                **_POS,
            ),
            Param(
                "story_buckling_sum",
                "Σπ²EI/(K_n2·L)² over the moment-frame columns of the story.",
                unit="kN",
                symbol="ΣP_e,n2",
                required=False,
                **_POS,
            ),
            Param(
                "chart_k",
                "K_n2 of the column from the sway alignment chart.",
                symbol="K_n2",
                required=False,
                hard_min=1.0,
            ),
            Param(
                "end_moment_ratio",
                "M_1/M_2 from a first-order lateral analysis, as magnitudes (0 for a pinned base, 1 for equal end moments).",
                symbol="M_1/M_2",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "yield_sum",
                "ΣP_ymf, axial yield strength of the moment-frame columns, for (C-A-7-11).",
                unit="kN",
                symbol="ΣP_ymf",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("k2", "Effective length factor K_2.", "1", "K_2"),
            Output("effective_length", "K_2·L.", "m", "L_c"),
            Output("buckling_load", "P_e2 with its cap (C-A-7-7 or C-A-7-9).", "kN", "P_e2"),
            Output("k2_minimum", "Lower limit of K_2.", "1", "K_2,min"),
            Output("moment_frame_factor", "R_M = 1 − 0.15P_mf/P_story.", "1", "R_M"),
            Output("accuracy_index", "(ΣP_ymf/(HL/Δ_H))(P_story/P_mf), at most 0.45.", "1"),
            Output("euler_load", "π²EI/L².", "kN", "P_e", intermediate=True),
        ),
        formulas=(
            "story stiffness: K_2 = √[(P_story/(R_M·P_r))(π²EI/L²)(Δ_H/(HL))]",
            "K_2 ≥ √[(π²EI/L²)·Δ_H/(1.7H_col·L)],   R_M = 1 − 0.15P_mf/P_story",
            "P_e2 = (HL/Δ_H)(P_r/P_story)R_M ≤ 1.7H_col·L/Δ_H",
            "story buckling: K_2 = √[(π²EI/L²)/P_r · P_story/Σπ²EI/(K_n2·L)²] ≥ √(5/8)·K_n2",
            "P_e2 = (P_r/P_story)Σπ²EI/(K_n2·L)² ≤ 1.6π²EI/(K_n2·L)²",
            "LeMessurier: K_2 = [1 + (1 − M_1/M_2)⁴]·√[1 + (5/6)(P_story − P_mf)/P_mf]",
            "(ΣP_ymf/(HL/Δ_H))(P_story/P_mf) ≤ 0.45",
        ),
        assumptions=(
            "P_story includes the leaning (gravity-only) columns; P_r is the load on the column considered.",
            "M_1/M_2 is entered as a magnitude ratio from 0 to 1 (own reading of the Commentary: it gives K_2 = 2 for a "
            "pinned base and K_2 = 1 for equal end moments without leaning load).",
        ),
        limitations=(
            "P_c from K_2 may not exceed P_c for sidesway-inhibited buckling (Commentary appendix 7.2); check that separately.",
            "K_2 is not to be used to sum π²EI/(K_2L)² for the story buckling load.",
        ),
        sources=(AISC,),
        related=("mechanical/G-2505", "mechanical/G-2502", "mechanical/G-2508"),
        formula=_formula,
    )
)
