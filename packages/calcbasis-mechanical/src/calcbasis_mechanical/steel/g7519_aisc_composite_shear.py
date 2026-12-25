"""mechanical/G-7519 — available shear strength of composite members, AISC 360-22 section I4."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7519"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, section I4 and commentary; section G1, G2.1(a)",
    publisher="AISC",
    license_status="method_cited",
    section="I4.1(a) to (c); I4.2, equation I4-1; I4.3; I1.3; G1; G2.1(a)",
    note="Encased members: (a) the available shear strength of the steel section alone by chapter G; (b) the "
    "reinforced concrete portion alone by ACI 318 with φv = 0.75, Ωv = 2.00; (c) the nominal shear strength of the "
    "steel section by chapter G plus the nominal strength of the transverse reinforcement by ACI 318 with φv = 0.75, "
    "Ωv = 2.00. Filled members: V_n = 0.6·A_v·F_y + 0.06·K_c·A_c·√f'c (ksi), φv = 0.90, Ωv = 1.67; A_v is the area of "
    "the webs of a rectangular tube, or 2A_s/π for a round one; K_c = 1 for a shear span ratio (M_u/V_u)/d of 0.7 or "
    "more and for walls that are not compact composite, 10 (rectangular) or 9 (round) below 0.5, linear between. "
    "Composite beams with formed steel deck: the steel section alone by chapter G. Chapter G factors φv = 0.90, Ωv = "
    "1.67, except φv = 1.00, Ωv = 1.50 for webs of rolled I-shapes with h/t_w ≤ 2.24√(E/F_y) (G2.1(a)). The "
    "commentary gives no method that adds the steel section and the full reinforced concrete of encased members, for "
    "lack of research. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25.",
)
CONCRETE_MPA = 0.06 * 6.894757293**0.5  # 0.06·√f'c in ksi, written for MPa
FILLED = ("shape", "yield_strength", "steel_shear_area", "concrete_area", "concrete_strength")


def shear_span_factor(shape: str, compact: bool, ratio: float | None) -> float:
    """K_c of I4.2; 1 when the shear span ratio is not given."""
    if not compact or ratio is None or ratio >= 0.7:
        return 1.0
    top = 10.0 if shape == "rectangular" else 9.0
    return top if ratio <= 0.5 else top + (1.0 - top) * (ratio - 0.5) / 0.2


def _need(v, names, member):
    missing = [n for n in names if v.get(n) is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {member} needs {', '.join(missing)}. No result is returned.",
            hint="See the input descriptions for the member type.",
        )


def _finish(v, ctx, out):
    req = v.get("required_shear")
    if req is not None:
        out["utilization"] = req / out["available_shear"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "shear_exceeded",
                f"The required shear is {out['utilization']:.2f} times the available shear strength.",
            )
    return out


def _filled(v, ctx, lrfd):
    _need(v, FILLED, "a filled member")
    if any(v.get(n) is not None for n in ("steel_shear", "reinforced_concrete_shear", "reinforcement_shear")):
        ctx.warn(
            "inputs_ignored",
            "For filled members I4.2 gives the whole strength from the tube and the fill; steel_shear, "
            "reinforced_concrete_shear and reinforcement_shear were not used.",
        )
    kc = shear_span_factor(v["shape"], v["wall_class"] == "compact", v["shear_span_ratio"])
    steel = 0.6 * v["steel_shear_area"] * v["yield_strength"] / 1000.0
    concrete = CONCRETE_MPA * kc * v["concrete_area"] * v["concrete_strength"] ** 0.5 / 1000.0
    nominal = steel + concrete
    out = {
        "shear_span_factor": kc,
        "steel_contribution": steel,
        "concrete_contribution": concrete,
        "nominal_shear": nominal,
        "available_shear": 0.90 * nominal if lrfd else nominal / 1.67,
    }
    return _finish(v, ctx, out)


def _formula(v, ctx):
    lrfd = v["design_basis"] == "LRFD"
    member = v["member_type"]
    if member == "filled":
        return _filled(v, ctx, lrfd)
    _need(v, ("steel_shear", "steel_web_case"), "an encased member or a composite beam")
    vs = v["steel_shear"]
    rolled = v["steel_web_case"] == "rolled_i_g2_1a"
    phi_s, om_s = (1.00, 1.50) if rolled else (0.90, 1.67)
    a = phi_s * vs if lrfd else vs / om_s
    rc = v.get("reinforced_concrete_shear")
    rebar = v.get("reinforcement_shear")
    if rc is not None and rebar is not None and rebar > rc:
        raise CalcError(
            "invalid_value",
            "The strength of the reinforcing steel alone exceeds that of the whole reinforced concrete portion.",
            hint="reinforced_concrete_shear is concrete plus reinforcement; reinforcement_shear is the steel bars only.",
        )
    if any(v.get(n) is not None for n in FILLED):
        ctx.warn("inputs_ignored", "The inputs of the tube and its fill are for filled members only and were not used.")
    out = {"steel_available": a}
    options = {1: a}
    if member == "composite_beam_with_deck":
        if rc is not None or rebar is not None:
            ctx.warn(
                "concrete_ignored",
                "For composite beams with steel deck and anchors, I4.3 uses the steel section alone; the concrete "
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
    return _finish(v, ctx, out)


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of composite members: encased, filled, and beams with deck (AISC 360 I4)",
        version="2.0.0",
        summary=(
            "Available shear strength of composite members by AISC 360-22 section I4. Filled members: the tube and "
            "the concrete fill together, V_n = 0.6·A_v·F_y + 0.06·K_c·A_c·√f'c (I4-1). Encased members: the largest "
            "of three permitted options, the steel section alone by chapter G, the reinforced concrete alone by "
            "ACI 318, or the steel section plus the transverse reinforcement. Composite beams with deck use the "
            "steel section alone."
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
                "encased: steel shape encased in reinforced concrete (I4.1). filled: concrete-filled tube (I4.2). "
                "composite_beam_with_deck: composite beam with steel headed stud or channel anchors and formed steel "
                "deck (I4.3).",
                kind="choice",
                choices=("encased", "filled", "composite_beam_with_deck"),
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
                "Encased members and beams: nominal shear strength V_n of the steel section alone by chapter G (for "
                "example G-3401 to G-3405).",
                unit="kN",
                symbol="V_n,s",
                required=False,
                **_POS,
            ),
            Param(
                "steel_web_case",
                "Encased members and beams. rolled_i_g2_1a: web of a rolled I-shape with h/t_w ≤ 2.24√(E/F_y) (φv = 1.00, Ωv = 1.50). "
                "other: any other chapter G case (φv = 0.90, Ωv = 1.67).",
                kind="choice",
                choices=("rolled_i_g2_1a", "other"),
                required=False,
            ),
            Param(
                "reinforced_concrete_shear",
                "Encased members: nominal shear strength of the reinforced concrete portion (concrete plus reinforcement) by ACI 318, "
                "for option (b). Leave out to skip option (b).",
                unit="kN",
                symbol="V_n,rc",
                required=False,
                **_POS,
            ),
            Param(
                "reinforcement_shear",
                "Encased members: nominal shear strength of the transverse reinforcement alone by ACI 318, for option (c). Leave out to skip "
                "option (c).",
                unit="kN",
                symbol="V_n,sr",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "shape",
                "Filled members: shape of the tube, rectangular or round.",
                kind="choice",
                choices=("rectangular", "round"),
                required=False,
            ),
            Param(
                "wall_class",
                "Filled members: compact when the tube is a compact composite section by Table I1.1 (G-7601 gives the "
                "class for axial load), otherwise other. Only a compact section can have K_c above 1.",
                kind="choice",
                choices=("compact", "other"),
                default="other",
                default_reason="K_c = 1, on the safe side",
            ),
            Param(
                "yield_strength",
                "Filled members: minimum yield stress of the tube. I1.3 allows up to 525 MPa.",
                unit="MPa",
                symbol="F_y",
                required=False,
                hard_max=525.0,
                **_POS,
            ),
            Param(
                "steel_shear_area",
                "Filled members: shear area of the tube. Rectangular: area of the webs parallel to the shear. Round: "
                "2A_s/π.",
                unit="mm**2",
                symbol="A_v",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_area",
                "Filled members: area of the concrete fill.",
                unit="mm**2",
                symbol="A_c",
                required=False,
                **_POS,
            ),
            Param(
                "concrete_strength",
                "Filled members: specified compressive strength of the fill. I1.3 allows 21 to 69 MPa, and up to 41 "
                "MPa for lightweight concrete.",
                unit="MPa",
                symbol="f'_c",
                required=False,
                hard_min=21.0,
                hard_max=69.0,
            ),
            Param(
                "shear_span_ratio",
                "Filled members: shear span to depth ratio (M_u/V_u)/d from the largest moment and shear along the "
                "member. Leave out to use K_c = 1.",
                unit="1",
                symbol="(M_u/V_u)/d",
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
            Output(
                "available_shear",
                "Encased members and beams: the largest of the options used. Filled members: 0.90V_n or V_n/1.67.",
                "kN",
                "V_avail",
            ),
            Output("utilization", "Required over available shear strength.", "1", "V_r/V_avail"),
            Output("nominal_shear", "Filled members: nominal shear strength (I4-1).", "kN", "V_n"),
            Output("steel_contribution", "Filled members: 0.6·A_v·F_y.", "kN", intermediate=True),
            Output("concrete_contribution", "Filled members: concrete term of I4-1.", "kN", intermediate=True),
            Output("shear_span_factor", "Filled members: factor for the shear span.", "1", "K_c", intermediate=True),
        ),
        formulas=(
            "encased (a): φv·V_n,s or V_n,s/Ωv (φv = 0.90 or 1.00, Ωv = 1.67 or 1.50)",
            "encased (b): 0.75·V_n,rc or V_n,rc/2.00",
            "encased (c): 0.75·(V_n,s + V_n,sr) or (V_n,s + V_n,sr)/2.00",
            "encased: available = max of the options used",
            "deck beams (I4.3): (a) only",
            "filled: V_n = 0.6·A_v·F_y + 0.1575·K_c·A_c·√f'_c (MPa); 0.90·V_n or V_n/1.67",
            "K_c = 10 (rectangular) or 9 (round) for (M_u/V_u)/d ≤ 0.5, 1 for ≥ 0.7, linear between",
        ),
        assumptions=(
            "V_n,s, V_n,rc and V_n,sr are computed separately by chapter G and ACI 318; this calculation applies the "
            "factors and the choice of I4.",
            "Encased members: any one of the three options may be used; reporting the largest is the designer's choice.",
            "0.1575 is 0.06 changed from ksi to MPa. K_c is 1 when the shear span ratio is not given or the tube is "
            "not compact composite.",
        ),
        limitations=(
            "For encased members the steel section and the whole reinforced concrete portion are not added (commentary "
            "I4.1).",
            "Composite plate shear walls (I4.4) are not covered. Bars inside a filled tube are not counted.",
            "The ACI 318 shear strengths themselves are not computed.",
        ),
        sources=(AISC,),
        related=("mechanical/G-3401", "mechanical/G-3404", "mechanical/G-7505", "mechanical/G-7601"),
        formula=_formula,
    )
)
