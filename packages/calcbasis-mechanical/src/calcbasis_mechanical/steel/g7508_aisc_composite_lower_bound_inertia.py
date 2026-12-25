"""mechanical/G-7508 — lower bound and equivalent moments of inertia of composite beams, AISC 360 commentary I3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7508"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_C_I3 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, commentary I3.2",
    publisher="AISC",
    license_status="method_cited",
    section="Commentary I3.2, equations C-I3-1 to C-I3-4",
    note="Lower bound moment of inertia I_LB = I_s + A_s(Y_ENA − d_3)² + (ΣQ_n/F_y)(2d_3 + d_1 − Y_ENA)² "
    "(C-I3-1), Y_ENA = [A_s·d_3 + (ΣQ_n/F_y)(2d_3 + d_1)]/[A_s + ΣQ_n/F_y] (C-I3-2); d_1 from the "
    "concrete compression force and d_3 from the resultant steel tension force for full yield, both to "
    "the top of the steel. I_LB is conservative, about the mean plus one standard deviation of 120 "
    "tests. Equivalent moment of inertia I_equiv = I_s + √(ΣQ_n/C_f)(I_tr − I_s) (C-I3-3), effective "
    "section modulus S_eff = S_s + √(ΣQ_n/C_f)(S_tr − S_s) (C-I3-4), C_f the smaller of A_s·F_y and "
    "0.85f'_c·A_c; C-I3-3 and C-I3-4 should not be used for ΣQ_n/C_f < 0.25. The former 0.75 factor on "
    "I_equiv was removed. Method cited; text not reproduced. Checked against the text of ANSI/AISC "
    "360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)
OWN = Source(
    title="CalcBasis note on the reference axis of Y_ENA",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="The commentary does not name the axis Y_ENA is measured from. Reading C-I3-1 and C-I3-2, the steel "
    "force acts at d_3 and the anchor force ΣQ_n/F_y at 2d_3 + d_1, which is the bottom of the steel when "
    "2d_3 equals the steel depth, as for a doubly symmetric shape. Y_ENA is reported from the bottom of the "
    "steel on that reading.",
)


def lower_bound_inertia(area: float, inertia: float, d1: float, d3: float, anchor_area: float) -> tuple[float, float]:
    """Return (Y_ENA, I_LB); anchor_area = ΣQ_n/F_y."""
    y = (area * d3 + anchor_area * (2.0 * d3 + d1)) / (area + anchor_area)
    i_lb = inertia + area * (y - d3) ** 2 + anchor_area * (2.0 * d3 + d1 - y) ** 2
    return y, i_lb


def _formula(v, ctx):
    a_s, i_s, fy = v["steel_area"], v["steel_inertia"], v["yield_strength"]
    q = v["anchor_strength_sum"]
    anchor_area = q * 1000.0 / fy
    y, i_lb = lower_bound_inertia(a_s, i_s, v["concrete_force_distance"], v["steel_force_distance"], anchor_area)
    out = {"anchor_equivalent_area": anchor_area, "neutral_axis_height": y, "lower_bound_inertia": i_lb}
    cf = v["full_composite_force"]
    if cf is None and v["concrete_strength"] is not None and v["slab_area"] is not None:
        cf = min(a_s * fy, 0.85 * v["concrete_strength"] * v["slab_area"]) / 1000.0
    if cf is not None:
        out["full_composite_force"] = cf
        ratio = q / cf
        if ratio > 1.0:
            ctx.warn("full_composite", "ΣQ_n exceeds C_f; the beam is fully composite and the ratio is taken as 1.")
            ratio = 1.0
        out["composite_ratio"] = ratio
        if ratio < 0.25:
            ctx.warn(
                "low_composite_ratio",
                f"ΣQ_n/C_f = {ratio:.2f} < 0.25; C-I3-3 and C-I3-4 should not be used, so I_equiv and S_eff are not given.",
            )
        else:
            root = ratio**0.5
            if v["transformed_inertia"] is not None:
                if v["transformed_inertia"] < i_s:
                    raise CalcError(
                        "invalid_value",
                        "I_tr is less than I_s.",
                        hint="I_tr is the fully composite uncracked transformed section, larger than the steel alone.",
                    )
                out["equivalent_inertia"] = i_s + root * (v["transformed_inertia"] - i_s)
            if v["transformed_modulus"] is not None:
                if v["steel_modulus"] is None:
                    raise CalcError(
                        "missing_input",
                        "S_eff needs the steel section modulus S_s as well as S_tr.",
                        hint="Enter steel_modulus, referred to the tension flange.",
                    )
                out["effective_modulus"] = v["steel_modulus"] + root * (v["transformed_modulus"] - v["steel_modulus"])
    elif any(v[n] is not None for n in ("transformed_inertia", "transformed_modulus")):
        raise CalcError(
            "missing_input",
            "I_equiv and S_eff need C_f.",
            hint="Enter full_composite_force, or concrete_strength and slab_area to find it.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lower bound and equivalent moment of inertia of composite beams (AISC 360)",
        version="1.1.0",
        summary=(
            "Lower bound moment of inertia I_LB of a composite beam with steel anchors, and the equivalent "
            "moment of inertia and effective section modulus of a partially composite beam, per the AISC 360 "
            "commentary to I3.2, for deflection checks."
        ),
        keywords=(
            "composite beam lower bound moment of inertia ILB",
            "AISC equivalent moment of inertia Iequiv partial composite",
            "effective section modulus Seff composite beam",
            "composite beam deflection stiffness AISC commentary I3",
            "组合梁 下限惯性矩",
            "部分抗剪连接 组合梁 等效惯性矩",
            "组合梁 挠度 美标",
            "组合梁 有效截面模量",
        ),
        inputs=(
            Param("steel_area", "Area of the steel section A_s.", unit="mm^2", symbol="A_s", **_POS),
            Param("steel_inertia", "Moment of inertia of the steel section I_s.", unit="mm^4", symbol="I_s", **_POS),
            Param("yield_strength", "Specified yield stress of the steel F_y.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "anchor_strength_sum",
                "Sum of anchor nominal strengths ΣQ_n between maximum positive moment and zero moment.",
                unit="kN",
                symbol="ΣQ_n",
                **_POS,
            ),
            Param(
                "concrete_force_distance",
                "Distance d_1 from the concrete compression force to the top of the steel.",
                unit="mm",
                symbol="d_1",
                hard_min=0.0,
            ),
            Param(
                "steel_force_distance",
                "Distance d_3 from the steel tension resultant at full yield to the top of the steel (d/2 for a "
                "doubly symmetric shape).",
                unit="mm",
                symbol="d_3",
                **_POS,
            ),
            Param(
                "full_composite_force",
                "Concrete compression force C_f for full composite action.",
                unit="kN",
                symbol="C_f",
                required=False,
                **_POS,
            ),
            Param("concrete_strength", "Concrete strength f'_c (to find C_f).", unit="MPa", required=False, **_POS),
            Param(
                "slab_area",
                "Slab area A_c within the effective width (to find C_f).",
                unit="mm^2",
                required=False,
                **_POS,
            ),
            Param(
                "transformed_inertia",
                "Moment of inertia I_tr of the fully composite uncracked transformed section.",
                unit="mm^4",
                symbol="I_tr",
                required=False,
                **_POS,
            ),
            Param(
                "steel_modulus",
                "Section modulus S_s of the steel, referred to the tension flange.",
                unit="mm^3",
                symbol="S_s",
                required=False,
                **_POS,
            ),
            Param(
                "transformed_modulus",
                "Section modulus S_tr of the fully composite uncracked transformed section, referred to the "
                "tension flange of the steel.",
                unit="mm^3",
                symbol="S_tr",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("anchor_equivalent_area", "ΣQ_n/F_y, the steel-equivalent area of the anchor force.", "mm^2"),
            Output("neutral_axis_height", "Y_ENA, from the bottom of the steel.", "mm", "Y_ENA"),
            Output("lower_bound_inertia", "Lower bound moment of inertia I_LB.", "mm^4", "I_LB"),
            Output("full_composite_force", "C_f used.", "kN", "C_f"),
            Output("composite_ratio", "ΣQ_n/C_f (at most 1).", "1"),
            Output("equivalent_inertia", "Equivalent moment of inertia I_equiv.", "mm^4", "I_equiv"),
            Output("effective_modulus", "Effective section modulus S_eff.", "mm^3", "S_eff"),
        ),
        formulas=(
            "Y_ENA = [A_s·d_3 + (ΣQ_n/F_y)(2d_3 + d_1)] / [A_s + ΣQ_n/F_y]   (C-I3-2)",
            "I_LB = I_s + A_s(Y_ENA − d_3)² + (ΣQ_n/F_y)(2d_3 + d_1 − Y_ENA)²   (C-I3-1)",
            "C_f = min(A_s·F_y, 0.85·f'_c·A_c)",
            "I_equiv = I_s + √(ΣQ_n/C_f)·(I_tr − I_s)   (C-I3-3)",
            "S_eff = S_s + √(ΣQ_n/C_f)·(S_tr − S_s)   (C-I3-4), not for ΣQ_n/C_f < 0.25",
        ),
        assumptions=(
            "Y_ENA is measured from the bottom of the steel, which matches C-I3-2 when 2d_3 is the steel depth "
            "(doubly symmetric shapes); see the source note.",
            "The concrete is uncracked and loads are at service level, as for short-term deflection.",
        ),
        limitations=(
            "Long-term effects of creep and shrinkage are not included.",
            "I_tr and S_tr must be found separately with the modular ratio.",
            "The GB 50017 14.4 slip-reduced stiffness is not covered: expression (14.4.3-1) is missing from the "
            "public copy that was read.",
        ),
        sources=(AISC_C_I3, OWN),
        related=("mechanical/G-7505", "mechanical/G-7503"),
        formula=_formula,
    )
)
