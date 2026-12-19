"""mechanical/G-5304 — intermediate transverse stiffeners of I-shaped members, AISC 360 section G2.3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5304"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_G2_3 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter G, section G2.3 "
    "(transverse stiffeners)",
    publisher="AISC",
    license_status="method_cited",
    section="G2.3, equations G2-12 to G2-15",
    note="Stiffeners are not required where h/t_w ≤ 2.46·√(E/F_y). (b/t)_st ≤ 0.56·√(E/F_yst). "
    "I_st ≥ I_st2 + (I_st1 − I_st2)·ρ_w, with I_st1 = h⁴·ρ_st^1.3/40·(F_yw/E)^1.5 and "
    "I_st2 = [2.5/(a/h)² − 2]·b_p·t_w³ ≥ 0.5·b_p·t_w³; ρ_st = larger of F_yw/F_yst and 1.0; "
    "ρ_w = largest (V_r − V_c2)/(V_c1 − V_c2) ≥ 0 in the panels on each side; b_p = smaller of a and h. "
    "I_st may conservatively be taken as I_st1. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the 2022 "
    "edition was not read.",
)


def inertia_limits(h, tw, a, fyw, fyst, e):
    """(I_st1, I_st2, ρ_st)."""
    rho_st = max(fyw / fyst, 1.0)
    ist1 = h**4 * rho_st**1.3 / 40.0 * (fyw / e) ** 1.5
    bp = min(a, h)
    ist2 = max(2.5 / (a / h) ** 2 - 2.0, 0.5) * bp * tw**3
    return ist1, ist2, rho_st


def _formula(v, ctx):
    h, tw, a, e = v["web_depth"], v["web_thickness"], v["panel_width"], v["elastic_modulus"]
    fyw, fyst = v["web_yield_strength"], v["stiffener_yield_strength"]
    ist1, ist2, rho_st = inertia_limits(h, tw, a, fyw, fyst, e)
    out = {
        "web_slenderness": h / tw,
        "unstiffened_limit": 2.46 * math.sqrt(e / fyw),
        "ist1": ist1,
        "ist2": ist2,
        "strength_ratio": rho_st,
        "width_thickness_limit": 0.56 * math.sqrt(e / fyst),
    }
    out["stiffeners_not_required"] = 1.0 if h / tw <= out["unstiffened_limit"] else 0.0
    if out["stiffeners_not_required"]:
        ctx.warn("not_required", "h/t_w ≤ 2.46·√(E/F_y): the web needs no transverse stiffeners for shear.")
    shears = [v[n] is not None for n in ("required_shear", "postbuckling_shear", "buckling_shear")]
    if any(shears):
        if not all(shears):
            raise CalcError(
                "invalid_value",
                "The interpolation needs V_r, V_c1 and V_c2 together.",
                hint="Enter all three shears, or none to use I_st1 (conservative).",
            )
        vr, vc1, vc2 = v["required_shear"], v["postbuckling_shear"], v["buckling_shear"]
        if vc1 <= vc2:
            raise CalcError(
                "invalid_value",
                "V_c1 must exceed V_c2: the post-buckling strength is the larger one.",
                hint="Take V_c1 from section G2.1 or G2.2 and V_c2 from V_n = 0.6·F_y·A_w·C_v2.",
            )
        rho_w = max((vr - vc2) / (vc1 - vc2), 0.0)
        if vr > vc1:
            ctx.warn("shear_exceeded", "V_r exceeds V_c1: the panel itself is overstressed in shear.")
    else:
        rho_w = 1.0
        ctx.warn("conservative_ist1", "No shears given: ρ_w = 1, so the required inertia is I_st1 (conservative).")
    out["shear_ratio"] = rho_w
    out["required_inertia"] = ist2 + (ist1 - ist2) * rho_w
    if v["provided_inertia"] is not None:
        out["inertia_utilization"] = out["required_inertia"] / v["provided_inertia"]
        if out["inertia_utilization"] > 1.0 + 1e-12:
            ctx.warn("inertia_too_small", "The stiffener moment of inertia is below the required value.")
    if v["stiffener_width_thickness"] is not None:
        out["width_thickness_utilization"] = v["stiffener_width_thickness"] / out["width_thickness_limit"]
        if out["width_thickness_utilization"] > 1.0 + 1e-12:
            ctx.warn("stiffener_too_slender", "(b/t)_st exceeds 0.56·√(E/F_yst).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Intermediate transverse stiffeners, AISC 360 G2.3",
        version="1.0.0",
        summary=(
            "Requirements for intermediate transverse stiffeners on the web of an I-shaped member by AISC 360 "
            "section G2.3: whether stiffeners are needed at all, the width-to-thickness limit of the stiffener, "
            "and its minimum moment of inertia, interpolated between that for web shear buckling (I_st2) and "
            "that for full post-buckling strength (I_st1)."
        ),
        keywords=(
            "AISC 360 G2.3",
            "intermediate transverse stiffener",
            "stiffener moment of inertia Ist1 Ist2",
            "plate girder web stiffener sizing",
            "tension field stiffener",
            "2.46 sqrt E/Fy",
            "美标",
            "中间横向加劲肋",
            "加劲肋惯性矩",
            "板梁腹板",
        ),
        inputs=(
            Param("web_depth", "Clear web depth h.", unit="mm", symbol="h", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("panel_width", "Clear distance between transverse stiffeners.", unit="mm", symbol="a", **_POS),
            Param(
                "web_yield_strength",
                "Specified minimum yield stress of the web. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_yw",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "stiffener_yield_strength",
                "Specified minimum yield stress of the stiffener. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_yst",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "required_shear",
                "Required shear in the panel considered (the larger of the two panels beside the stiffener). "
                "Optional, with V_c1 and V_c2.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "postbuckling_shear",
                "V_c1: available shear strength from section G2.1 or G2.2 (G-3401 or G-3402). Optional.",
                unit="kN",
                symbol="V_c1",
                required=False,
                **_POS,
            ),
            Param(
                "buckling_shear",
                "V_c2: available shear strength with V_n = 0.6·F_y·A_w·C_v2. Optional.",
                unit="kN",
                symbol="V_c2",
                required=False,
                **_POS,
            ),
            Param(
                "provided_inertia",
                "Moment of inertia of the stiffeners: about the web centre for a pair, about the face in contact "
                "with the web for a single stiffener. Optional.",
                unit="mm**4",
                symbol="I_st",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_width_thickness",
                "Width-to-thickness ratio of the stiffener. Optional.",
                symbol="(b/t)_st",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("required_inertia", "Minimum moment of inertia of the stiffener.", "mm**4", "I_st,req"),
            Output("stiffeners_not_required", "1 when h/t_w ≤ 2.46·√(E/F_y).", "1"),
            Output("inertia_utilization", "I_st,req/I_st, when I_st is given.", "1"),
            Output("width_thickness_utilization", "(b/t)_st over its limit, when given.", "1"),
            Output("ist1", "Inertia for full post-buckling strength.", "mm**4", "I_st1", intermediate=True),
            Output("ist2", "Inertia for web shear buckling strength.", "mm**4", "I_st2", intermediate=True),
            Output("shear_ratio", "ρ_w.", "1", "ρ_w", intermediate=True),
            Output("strength_ratio", "ρ_st.", "1", "ρ_st", intermediate=True),
            Output("web_slenderness", "h/t_w.", "1", "h/t_w", intermediate=True),
            Output("unstiffened_limit", "2.46·√(E/F_yw).", "1", intermediate=True),
            Output("width_thickness_limit", "0.56·√(E/F_yst).", "1", intermediate=True),
        ),
        formulas=(
            "No stiffeners needed when h/t_w ≤ 2.46·√(E/F_y)",
            "(b/t)_st ≤ 0.56·√(E/F_yst)",
            "I_st,req = I_st2 + (I_st1 − I_st2)·ρ_w",
            "I_st1 = h⁴·ρ_st^1.3/40·(F_yw/E)^1.5",
            "I_st2 = [2.5/(a/h)² − 2]·b_p·t_w³ ≥ 0.5·b_p·t_w³, b_p = min(a, h)",
            "ρ_st = max(F_yw/F_yst, 1)",
            "ρ_w = max((V_r − V_c2)/(V_c1 − V_c2), 0)",
        ),
        assumptions=("Intermediate stiffeners that do not carry a concentrated load; bearing stiffeners are G-5301.",),
        limitations=(
            "The alternative exemption, that the shear strength with k_v = 5.34 already exceeds the required "
            "shear, is checked with G-3401.",
            "V_c1 and V_c2 are inputs; they are not calculated here.",
            "Detailing rules on weld termination, bolt and intermittent weld spacing are not checked.",
        ),
        sources=(AISC_G2_3,),
        related=("mechanical/G-3401", "mechanical/G-3402", "mechanical/G-5301"),
        formula=_formula,
    )
)
