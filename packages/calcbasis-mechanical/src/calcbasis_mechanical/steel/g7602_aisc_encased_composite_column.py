"""mechanical/G-7602 — axially loaded encased composite column, AISC 360 section I2.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g5201_aisc_flange_local_bending import available

CALC_ID = "mechanical/G-7602"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
ES = 200000.0  # MPa, the value I2.1b states for E_s
PHI_C, OMEGA_C = 0.75, 2.00
PHI_T, OMEGA_T = 0.90, 1.67

AISC_I2_1 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter I, sections I1.3 and I2.1",
    publisher="AISC",
    license_status="method_cited",
    section="I1.3 (a) to (c); I2.1a, I2.1b, equations I2-1 to I2-7; I2.1c, equation I2-8",
    note="Limits: steel core at least 1 % of the gross area; continuous longitudinal bars with ρ_sr = "
    "A_sr/A_g ≥ 0.004; f'c from 21 to 69 MPa for normal weight and 21 to 41 MPa for lightweight "
    "concrete; F_y ≤ 525 MPa; F_ysr ≤ 550 MPa. Compression: φ_c = 0.75, Ω_c = 2.00; P_no = F_y·A_s + "
    "F_ysr·A_sr + 0.85·f'c·A_c; P_e = π²·EI_eff/L_c²; P_n = P_no·0.658^(P_no/P_e) when P_no/P_e ≤ 2.25, "
    "otherwise 0.877·P_e; EI_eff = E_s·I_s + E_s·I_sr + C1·E_c·I_c with C1 = 0.25 + 3(A_s + A_sr)/A_g ≤ "
    "0.7; E_c = 0.043·w_c^1.5·√f'c (MPa), 1500 ≤ w_c ≤ 2500 kg/m³; E_s = 200 000 MPa; the available "
    "strength need not be less than that of the bare steel member by chapter E. Tension: P_n = F_y·A_s "
    "+ F_ysr·A_sr, φ_t = 0.90, Ω_t = 1.67. Method cited; text not reproduced. Checked against the text "
    "of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def concrete_modulus(wc: float, fc: float) -> float:
    """E_c in MPa from w_c in kg/m³ and f'c in MPa (AISC 360 I2.1b)."""
    return 0.043 * wc**1.5 * math.sqrt(fc)


def buckling_strength(pno: float, eieff: float, lc: float) -> tuple[float, float, float]:
    """(P_e, P_no/P_e, P_n), loads in kN, EI_eff in N·mm², L_c in mm (equations I2-2 to I2-4)."""
    pe = math.pi**2 * eieff / lc**2 / 1000.0
    ratio = pno / pe
    pn = pno * 0.658**ratio if ratio <= 2.25 else 0.877 * pe
    return pe, ratio, pn


def check_materials(calc_id: str, v) -> None:
    """Refuse concrete strengths outside I1.3(a) for lightweight concrete (normal weight is limited by the input range)."""
    if v["concrete_type"] == "lightweight" and v["concrete_strength"] > 41.0:
        raise CalcError(
            "out_of_scope",
            f"{calc_id}: f'c = {v['concrete_strength']:g} MPa is above 41 MPa, the I1.3(a) limit for lightweight "
            "concrete. No result is returned.",
            hint="Use f'c ≤ 41 MPa for lightweight concrete; a higher strength needs testing or analysis.",
        )


def finish_axial(out: dict, v, ctx, pn_composite: float) -> dict:
    """Apply the bare-steel floor, the resistance factors and the optional required strengths."""
    basis = v["design_basis"]
    pn = pn_composite
    bare = v["bare_steel_strength"]
    if bare is not None and bare > pn_composite:
        pn = bare
        ctx.warn(
            "bare_steel_governs",
            f"The bare steel member strength {bare:.0f} kN is above the composite value {pn_composite:.0f} kN; "
            "the Specification lets the bare steel value be used.",
        )
    out["composite_strength"] = pn_composite
    out["nominal_strength"] = pn
    out["available_strength"] = available(pn, basis, PHI_C, OMEGA_C)
    out["available_tension"] = available(out["tensile_strength"], basis, PHI_T, OMEGA_T)
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required compression is {out['utilization']:.2f} times the available strength.",
            )
    if v["required_tension"] is not None:
        out["tension_utilization"] = v["required_tension"] / out["available_tension"]
        if out["tension_utilization"] > 1.0:
            ctx.warn(
                "tension_exceeded",
                f"The required tension is {out['tension_utilization']:.2f} times the available strength.",
            )
    return out


def _formula(v, ctx):
    check_materials(CALC_ID, v)
    a_s, a_sr, a_c = v["steel_area"], v["rebar_area"], v["concrete_area"]
    fy, fysr, fc = v["yield_strength"], v["rebar_yield_strength"], v["concrete_strength"]
    ag = a_s + a_sr + a_c
    steel_ratio, rebar_ratio = a_s / ag, a_sr / ag
    if steel_ratio < 0.01:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel core is {100 * steel_ratio:.2f} % of the gross area, below the 1 % that I2.1a "
            "requires. No result is returned.",
            hint="Design the member as reinforced concrete, or use a larger steel core.",
        )
    if rebar_ratio < 0.004:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: ρ_sr = A_sr/A_g = {rebar_ratio:.4f} is below 0.004, the I2.1a minimum for continuous "
            "longitudinal bars. No result is returned.",
            hint="Add longitudinal bars so that A_sr ≥ 0.004·A_g.",
        )
    ec = concrete_modulus(v["concrete_density"], fc)
    c1 = min(0.25 + 3.0 * (a_s + a_sr) / ag, 0.7)
    eieff = ES * v["steel_inertia"] + ES * v["rebar_inertia"] + c1 * ec * v["concrete_inertia"]
    pno = (fy * a_s + fysr * a_sr + 0.85 * fc * a_c) / 1000.0
    pe, ratio, pn = buckling_strength(pno, eieff, v["effective_length"])
    out = {
        "gross_area": ag,
        "steel_ratio": steel_ratio,
        "rebar_ratio": rebar_ratio,
        "concrete_modulus": ec,
        "stiffness_coefficient": c1,
        "effective_stiffness": eieff / 1e9,
        "squash_load": pno,
        "elastic_buckling_load": pe,
        "load_ratio": ratio,
        "tensile_strength": (fy * a_s + fysr * a_sr) / 1000.0,
    }
    return finish_axial(out, v, ctx, pn)


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


def material_inputs(steel_symbol_note: str) -> tuple[Param, ...]:
    """Material and design-basis inputs shared by G-7601 and G-7602."""
    return (
        Param(
            "yield_strength",
            f"Specified minimum yield stress of the {steel_symbol_note}. No default. I1.3(b) caps it at 525 MPa.",
            unit="MPa",
            symbol="F_y",
            hard_max=525.0,
            **_POS,
        ),
        Param(
            "concrete_strength",
            "Specified compressive strength of the concrete. I1.3(a): 21 to 69 MPa (normal weight), "
            "21 to 41 MPa (lightweight).",
            unit="MPa",
            symbol="f'_c",
            hard_min=21.0,
            hard_max=69.0,
        ),
        Param(
            "concrete_type",
            "normal: normal weight concrete. lightweight: lightweight concrete (f'c ≤ 41 MPa).",
            kind="choice",
            choices=("normal", "lightweight"),
            default="normal",
            default_reason="normal weight concrete is the usual case; choose lightweight when it applies",
        ),
        Param(
            "concrete_density",
            "Unit weight of the concrete, used for E_c. The Specification limits it to 1500 to 2500 kg/m³.",
            unit="kg/m**3",
            symbol="w_c",
            hard_min=1500.0,
            hard_max=2500.0,
            default=2320.0,
            default_reason="about 145 lb/ft³, a common normal weight concrete; give the actual value if known",
        ),
        Param(
            "design_basis",
            "LRFD: φ·P_n, to compare with factored loads. ASD: P_n/Ω, to compare with service loads. No "
            "default: it must match the loads.",
            kind="choice",
            choices=("LRFD", "ASD"),
        ),
    )


def load_inputs() -> tuple[Param, ...]:
    """Optional bare-steel strength and required strengths shared by G-7601 and G-7602."""
    return (
        _p(
            "bare_steel_strength",
            "Nominal compressive strength of the steel section alone by chapter E (for example from G-2101 or "
            "G-2105). Optional: when it is larger it is used, as the Specification allows.",
            "kN",
            "P_n,steel",
            required=False,
        ),
        _p(
            "required_strength",
            "Required axial compression, on the design basis chosen. Optional.",
            "kN",
            "P_r",
            required=False,
        ),
        _p(
            "required_tension",
            "Required axial tension, on the design basis chosen. Optional.",
            "kN",
            "T_r",
            required=False,
        ),
    )


def axial_outputs() -> tuple[Output, ...]:
    """Outputs shared by G-7601 and G-7602."""
    return (
        Output("available_strength", "φ_c·P_n (LRFD) or P_n/Ω_c (ASD) in compression.", "kN", "P_c"),
        Output("utilization", "P_r/P_c.", "1"),
        Output("available_tension", "φ_t·P_n (LRFD) or P_n/Ω_t (ASD) in tension.", "kN", "T_c"),
        Output("tension_utilization", "T_r/T_c.", "1"),
        Output(
            "nominal_strength",
            "Nominal compressive strength used (composite, or bare steel when larger).",
            "kN",
            "P_n",
            intermediate=True,
        ),
        Output(
            "composite_strength",
            "Nominal compressive strength of the composite member.",
            "kN",
            "P_n,comp",
            intermediate=True,
        ),
        Output(
            "squash_load",
            "Nominal axial strength of the section without length effects.",
            "kN",
            "P_no",
            intermediate=True,
        ),
        Output(
            "elastic_buckling_load", "Elastic critical buckling load π²·EI_eff/L_c².", "kN", "P_e", intermediate=True
        ),
        Output("load_ratio", "P_no/P_e.", "1", "P_no/P_e", intermediate=True),
        Output(
            "effective_stiffness",
            "Effective stiffness of the composite section.",
            "kN*m**2",
            "EI_eff",
            intermediate=True,
        ),
        Output("concrete_modulus", "Modulus of elasticity of the concrete.", "MPa", "E_c", intermediate=True),
        Output("tensile_strength", "Nominal tensile strength.", "kN", "P_n,t", intermediate=True),
        Output("gross_area", "Gross area A_s + A_sr + A_c.", "mm**2", "A_g", intermediate=True),
        Output("steel_ratio", "A_s/A_g.", "1", intermediate=True),
    )


register(
    Calculation(
        id=CALC_ID,
        name="Encased composite column, axial strength (AISC 360 I2.1)",
        version="1.1.0",
        summary=(
            "Axial compressive and tensile strength of a steel shape encased in reinforced concrete by AISC 360 "
            "section I2.1: squash load P_no, effective stiffness EI_eff, elastic buckling load and the column "
            "curve, with the I1.3 material limits and the I2.1a minimum steel and bar ratios. Section properties "
            "are inputs, taken about the axis that governs buckling."
        ),
        keywords=(
            "AISC 360",
            "I2.1",
            "encased composite column",
            "steel reinforced concrete column",
            "SRC column",
            "composite column axial strength",
            "EIeff",
            "LRFD",
            "ASD",
            "美标",
            "型钢混凝土柱",
            "外包式组合柱",
            "组合柱轴压承载力",
        ),
        inputs=(
            _p("steel_area", "Cross-sectional area of the steel shape.", "mm**2", "A_s"),
            _p("rebar_area", "Area of the continuous longitudinal reinforcing bars.", "mm**2", "A_sr"),
            _p("concrete_area", "Area of concrete, net of the steel shape and the bars.", "mm**2", "A_c"),
            _p(
                "steel_inertia",
                "Moment of inertia of the steel shape about the elastic neutral axis of the "
                "composite section, for the buckling axis.",
                "mm**4",
                "I_s",
            ),
            _p("rebar_inertia", "Moment of inertia of the bars about the same axis.", "mm**4", "I_sr"),
            _p("concrete_inertia", "Moment of inertia of the concrete about the same axis.", "mm**4", "I_c"),
            _p("effective_length", "Effective length L_c = K·L for the buckling axis.", "mm", "L_c"),
            *material_inputs("steel shape"),
            Param(
                "rebar_yield_strength",
                "Specified minimum yield stress of the bars. No default. I1.3(c) caps it at 550 MPa.",
                unit="MPa",
                symbol="F_ysr",
                hard_max=550.0,
                **_POS,
            ),
            *load_inputs(),
        ),
        outputs=(
            *axial_outputs(),
            Output("rebar_ratio", "ρ_sr = A_sr/A_g.", "1", "ρ_sr", intermediate=True),
            Output("stiffness_coefficient", "C1 = 0.25 + 3(A_s + A_sr)/A_g ≤ 0.7.", "1", "C_1", intermediate=True),
        ),
        formulas=(
            "A_g = A_s + A_sr + A_c; A_s/A_g ≥ 0.01; ρ_sr = A_sr/A_g ≥ 0.004",
            "P_no = F_y·A_s + F_ysr·A_sr + 0.85·f'_c·A_c",
            "E_c = 0.043·w_c^1.5·√f'_c (MPa)",
            "C_1 = 0.25 + 3·(A_s + A_sr)/A_g ≤ 0.7",
            "EI_eff = E_s·I_s + E_s·I_sr + C_1·E_c·I_c, E_s = 200 000 MPa",
            "P_e = π²·EI_eff/L_c²",
            "P_no/P_e ≤ 2.25: P_n = P_no·0.658^(P_no/P_e)",
            "P_no/P_e > 2.25: P_n = 0.877·P_e",
            "compression: φ_c = 0.75, Ω_c = 2.00",
            "tension: P_n = F_y·A_s + F_ysr·A_sr, φ_t = 0.90, Ω_t = 1.67",
        ),
        assumptions=(
            "The member is doubly symmetric and axially loaded; the section properties are about the axis that "
            "governs buckling (usually the minor axis). Check both axes when it is not obvious.",
            "A_c is the concrete area net of the steel shape and the bars, so A_g = A_s + A_sr + A_c.",
            "E_s = 200 000 MPa as stated in I2.1b, independent of the E used elsewhere.",
        ),
        limitations=(
            "Lateral ties, bar spacing and clear cover (I2.1a(b), I2.1e and ACI 318) are not checked.",
            "Load transfer (I6), combined axial force and flexure (I5) and shear (I4) are not covered.",
            "The bare steel strength by chapter E is not computed here; give it if you want it considered.",
            "The largest longitudinal bar ratio follows ACI 318 (I2.1a(d)) and is not checked. Stronger "
            "materials than I1.3 allows (Appendix 2 of the 2022 edition) are not covered.",
        ),
        sources=(AISC_I2_1,),
        related=("mechanical/G-7601", "mechanical/G-2101"),
        formula=_formula,
    )
)
