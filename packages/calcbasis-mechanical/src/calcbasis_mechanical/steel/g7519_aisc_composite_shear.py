"""mechanical/G-7519 — available shear strength of composite members, AISC 360-16 section I4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7519"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-16, Specification for Structural Steel Buildings, section I4 and commentary; section G1, G2.1(a)",
    publisher="AISC",
    license_status="method_cited",
    section="I4.1(a) to (c), I4.2; G1; G2.1(a)",
    note="Filled and encased members: (a) the available shear strength of the steel section alone by chapter G; "
    "(b) the reinforced concrete portion alone by ACI 318 with φv = 0.75, Ωv = 2.00; (c) the nominal shear "
    "strength of the steel section by chapter G plus the nominal strength of the reinforcing steel by ACI 318 with "
    "φv = 0.75, Ωv = 2.00. Composite beams with formed steel deck: the steel section alone by chapter G. Chapter G "
    "factors φv = 0.90, Ωv = 1.67, except φv = 1.00, Ωv = 1.50 for webs of rolled I-shapes with h/t_w ≤ "
    "2.24√(E/F_y) (G2.1(a)). The commentary states that superposing the steel section and the full reinforced "
    "concrete is not permitted for lack of research. Checked against the text of AISC 360-16 (June 2019 print "
    "with commentary) on 2026-12-20.",
)


def _formula(v, ctx):
    lrfd = v["design_basis"] == "LRFD"
    vs = v["steel_shear"]
    rolled = v["steel_web_case"] == "rolled_i_g2_1a"
    phi_s, om_s = (1.00, 1.50) if rolled else (0.90, 1.67)
    a = phi_s * vs if lrfd else vs / om_s
    rc = v.get("reinforced_concrete_shear")
    rebar = v.get("reinforcement_shear")
    out = {"steel_available": a}
    options = {1: a}
    if v["member_type"] == "composite_beam_with_deck":
        if rc is not None or rebar is not None:
            ctx.warn(
                "concrete_ignored",
                "For composite beams with steel deck and anchors, I4.2 uses the steel section alone; the concrete "
                "and reinforcement values were not used.",
            )
        out.update({"concrete_available": 0.0, "combined_available": 0.0})
    else:
        b = (0.75 * rc if lrfd else rc / 2.00) if rc is not None else 0.0
        c = (0.75 * (vs + rebar) if lrfd else (vs + rebar) / 2.00) if rebar is not None else 0.0
        out.update({"concrete_available": b, "combined_available": c})
        if rc is not None:
            options[2] = b
        if rebar is not None:
            options[3] = c
            if c < a:
                ctx.warn(
                    "combined_below_steel",
                    "Option (c) gives less than the steel section alone, because its factor 0.75 (2.00) is lower; "
                    "option (a) governs.",
                )
    best = max(options, key=options.get)
    out["governing_option"] = best
    out["available_shear"] = options[best]
    req = v.get("required_shear")
    if req is not None:
        out["utilization"] = req / options[best]
        if out["utilization"] > 1.0:
            ctx.warn(
                "shear_exceeded",
                f"The required shear is {out['utilization']:.2f} times the available shear strength.",
            )
    if rc is not None and rebar is not None and rebar > rc:
        raise CalcError(
            "invalid_value",
            "The strength of the reinforcing steel alone exceeds that of the whole reinforced concrete portion.",
            hint="reinforced_concrete_shear is concrete plus reinforcement; reinforcement_shear is the steel bars only.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of composite members: steel section, reinforced concrete or both (AISC 360 I4)",
        version="1.0.0",
        summary=(
            "Available shear strength of filled and encased composite members and of composite beams with steel "
            "deck by AISC 360-16 section I4. For filled and encased members it compares the three permitted "
            "options: the steel section alone by chapter G, the reinforced concrete alone by ACI 318 with φv = 0.75 "
            "(Ωv = 2.00), and the steel section plus the reinforcing steel with the same factor, and reports the "
            "largest. Composite beams with deck use the steel section alone."
        ),
        keywords=(
            "AISC 360 I4",
            "composite member shear",
            "encased composite column shear",
            "filled composite shear",
            "composite beam shear",
            "steel section alone",
            "美标",
            "组合构件受剪",
            "钢管混凝土受剪",
            "型钢混凝土受剪",
            "组合梁受剪",
        ),
        inputs=(
            Param(
                "member_type",
                "filled_or_encased: filled or encased composite member (I4.1). composite_beam_with_deck: composite "
                "beam with steel headed stud or channel anchors and formed steel deck (I4.2).",
                kind="choice",
                choices=("filled_or_encased", "composite_beam_with_deck"),
            ),
            Param(
                "design_basis",
                "LRFD: design strength, to compare with factored loads. ASD: allowable strength, to compare with "
                "service loads. No default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "steel_shear",
                "Nominal shear strength V_n of the steel section alone by chapter G (for example G-3401 to G-3405).",
                unit="kN",
                symbol="V_n,s",
                **_POS,
            ),
            Param(
                "steel_web_case",
                "rolled_i_g2_1a: web of a rolled I-shape with h/t_w ≤ 2.24√(E/F_y) (φv = 1.00, Ωv = 1.50). "
                "other: any other chapter G case (φv = 0.90, Ωv = 1.67).",
                kind="choice",
                choices=("rolled_i_g2_1a", "other"),
            ),
            Param(
                "reinforced_concrete_shear",
                "Nominal shear strength of the reinforced concrete portion (concrete plus reinforcement) by ACI 318, "
                "for option (b). Leave out to skip option (b).",
                unit="kN",
                symbol="V_n,rc",
                required=False,
                **_POS,
            ),
            Param(
                "reinforcement_shear",
                "Nominal shear strength of the reinforcing steel alone by ACI 318, for option (c). Leave out to skip "
                "option (c).",
                unit="kN",
                symbol="V_n,sr",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "required_shear",
                "Required shear strength on the same basis. Optional.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("steel_available", "Option (a): steel section alone with the chapter G factor.", "kN", "V_a"),
            Output(
                "concrete_available",
                "Option (b): reinforced concrete alone, 0.75V_n,rc or V_n,rc/2.00 (0 if not used).",
                "kN",
                "V_b",
            ),
            Output(
                "combined_available",
                "Option (c): 0.75(V_n,s + V_n,sr) or (V_n,s + V_n,sr)/2.00 (0 if not used).",
                "kN",
                "V_c",
            ),
            Output("governing_option", "1 = (a), 2 = (b), 3 = (c): the option giving the largest strength.", "1"),
            Output("available_shear", "The largest of the options used.", "kN", "V_avail"),
            Output("utilization", "Required over available shear strength.", "1", "V_r/V_avail"),
        ),
        formulas=(
            "(a) φv·V_n,s or V_n,s/Ωv (φv = 0.90 or 1.00, Ωv = 1.67 or 1.50)",
            "(b) 0.75·V_n,rc or V_n,rc/2.00",
            "(c) 0.75·(V_n,s + V_n,sr) or (V_n,s + V_n,sr)/2.00",
            "available = max of the options used",
            "deck beams (I4.2): (a) only",
        ),
        assumptions=(
            "V_n,s, V_n,rc and V_n,sr are computed separately by chapter G and ACI 318; this calculation applies the "
            "factors and the choice of I4.",
            "Any one of the three options may be used; reporting the largest is the designer's choice.",
        ),
        limitations=(
            "The steel section and the whole reinforced concrete portion may not be added (commentary I4.1).",
            "The ACI 318 shear strengths themselves are not computed.",
        ),
        sources=(AISC,),
        related=("mechanical/G-3401", "mechanical/G-3404", "mechanical/G-7505"),
        formula=_formula,
    )
)
