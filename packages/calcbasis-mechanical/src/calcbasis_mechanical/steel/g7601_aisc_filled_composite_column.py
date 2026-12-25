"""mechanical/G-7601 — axially loaded filled composite column (concrete-filled HSS), AISC 360 section I2.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g7602_aisc_encased_composite_column import (
    ES,
    axial_outputs,
    buckling_strength,
    check_materials,
    concrete_modulus,
    finish_axial,
    load_inputs,
    material_inputs,
)

CALC_ID = "mechanical/G-7601"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
CLASSES = {1: "compact", 2: "noncompact", 3: "slender"}

AISC_I2_2 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter I, sections I1.3, I1.4 and I2.2",
    publisher="AISC",
    license_status="method_cited",
    section="I1.3; I1.4 and Table I1.1a; I2.2a, I2.2b, equations I2-9a to I2-13; I2.2c, equation I2-14",
    note="Table I1.1a (axial compression): walls of rectangular HSS and box sections b/t with λ_p = "
    "2.26√(E/F_y), λ_r = 3.00√(E/F_y), maximum 5.00√(E/F_y); round HSS D/t with λ_p = 0.15E/F_y, λ_r = "
    "0.19E/F_y, maximum 0.31E/F_y. Compact: P_no = P_p = F_y·A_s + C2·f'c·(A_c + A_sr·E_s/E_c), C2 = "
    "0.85 rectangular, 0.95 round. Noncompact: P_no = P_p − (P_p − P_y)/(λ_r − λ_p)²·(λ − λ_p)², P_y = "
    "F_y·A_s + 0.7·f'c·(A_c + A_sr·E_s/E_c). Slender: P_no = F_cr·A_s + 0.7·f'c·(A_c + A_sr·E_s/E_c), "
    "F_cr = 9E_s/(b/t)² rectangular, 0.72F_y/((D/t)·F_y/E_s)^0.2 round (F_n in the 2022 edition). "
    "EI_eff = E_s·I_s + E_s·I_sr + C3·E_c·I_c, C3 = 0.45 + 3(A_s + A_sr)/A_g ≤ 0.9. Column curve, φ_c, "
    "Ω_c and E_c as in I2.1b; steel at least 1 % of the gross area; the bare steel strength may be used "
    "when larger. Tension: P_n = A_s·F_y + A_sr·F_ysr, φ_t = 0.90, Ω_t = 1.67. Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January "
    "2025) on 2026-12-25.",
)


def limits(shape: str, fy: float) -> tuple[float, float, float]:
    """(λ_p, λ_r, maximum) of Table I1.1a, with E = E_s = 200 000 MPa."""
    if shape == "rectangular":
        root = math.sqrt(ES / fy)
        return 2.26 * root, 3.00 * root, 5.00 * root
    return 0.15 * ES / fy, 0.19 * ES / fy, 0.31 * ES / fy


def slender_stress(shape: str, ratio: float, fy: float) -> float:
    """F_cr of a slender wall, equations I2-10 and I2-11."""
    if shape == "rectangular":
        return 9.0 * ES / ratio**2
    return 0.72 * fy / (ratio * fy / ES) ** 0.2


def _formula(v, ctx):
    check_materials(CALC_ID, v)
    shape, lam = v["shape"], v["slenderness_ratio"]
    a_s, a_sr, a_c = v["steel_area"], v["rebar_area"], v["concrete_area"]
    fy, fc = v["yield_strength"], v["concrete_strength"]
    lam_p, lam_r, lam_max = limits(shape, fy)
    name = "b/t" if shape == "rectangular" else "D/t"
    if lam > lam_max + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: {name} = {lam:g} is above the maximum {lam_max:.1f} permitted by Table I1.1a. No result "
            "is returned.",
            hint="Use a thicker wall.",
        )
    if a_sr > 0.0 and v["rebar_yield_strength"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: bars are given (A_sr > 0) but rebar_yield_strength is missing; it is needed for the "
            "tensile strength. No result is returned.",
            hint="Give F_ysr, or set rebar_area to 0.",
        )
    ag = a_s + a_sr + a_c
    steel_ratio = a_s / ag
    if steel_ratio < 0.01:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel tube is {100 * steel_ratio:.2f} % of the gross area, below the 1 % that I2.2a "
            "requires. No result is returned.",
            hint="Use a thicker or larger tube.",
        )
    ec = concrete_modulus(v["concrete_density"], fc)
    concrete = a_c + a_sr * ES / ec
    c2 = 0.85 if shape == "rectangular" else 0.95
    pp = (fy * a_s + c2 * fc * concrete) / 1000.0
    py = (fy * a_s + 0.7 * fc * concrete) / 1000.0
    out = {"lambda_p": lam_p, "lambda_r": lam_r, "lambda_max": lam_max, "plastic_load": pp}
    if lam <= lam_p:
        cls, pno = 1, pp
    elif lam <= lam_r:
        cls = 2
        pno = pp - (pp - py) / (lam_r - lam_p) ** 2 * (lam - lam_p) ** 2
        out["yield_load"] = py
    else:
        cls = 3
        fcr = slender_stress(shape, lam, fy)
        out["wall_critical_stress"] = fcr
        pno = (fcr * a_s + 0.7 * fc * concrete) / 1000.0
        ctx.warn("slender_wall", f"{name} = {lam:g} is above λ_r = {lam_r:.1f}: the section is slender.")
    out["section_class"] = float(cls)
    c3 = min(0.45 + 3.0 * (a_s + a_sr) / ag, 0.9)
    eieff = ES * v["steel_inertia"] + ES * v["rebar_inertia"] + c3 * ec * v["concrete_inertia"]
    pe, ratio, pn = buckling_strength(pno, eieff, v["effective_length"])
    fysr = v["rebar_yield_strength"] or 0.0
    out.update(
        {
            "gross_area": ag,
            "steel_ratio": steel_ratio,
            "concrete_modulus": ec,
            "stiffness_coefficient": c3,
            "effective_stiffness": eieff / 1e9,
            "squash_load": pno,
            "elastic_buckling_load": pe,
            "load_ratio": ratio,
            "tensile_strength": (fy * a_s + fysr * a_sr) / 1000.0,
        }
    )
    return finish_axial(out, v, ctx, pn)


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


def _zero(name, description, unit, symbol):
    return Param(
        name,
        description,
        unit=unit,
        symbol=symbol,
        hard_min=0.0,
        default=0.0,
        default_reason="filled members need no longitudinal bars (I2.2a(c)); give the bars if there are any",
    )


register(
    Calculation(
        id=CALC_ID,
        name="Filled composite column (concrete-filled HSS), axial strength (AISC 360 I2.2)",
        version="1.1.0",
        summary=(
            "Axial compressive and tensile strength of a concrete-filled rectangular or round HSS or box "
            "section by AISC 360 section I2.2: local buckling class by Table I1.1a, P_no for compact, noncompact "
            "and slender walls, effective stiffness EI_eff and the column curve of I2.1b. Section properties "
            "are inputs, taken about the axis that governs buckling."
        ),
        keywords=(
            "AISC 360",
            "I2.2",
            "concrete-filled steel tube",
            "CFT column",
            "filled composite column",
            "concrete filled HSS",
            "composite column axial strength",
            "Table I1.1a",
            "LRFD",
            "ASD",
            "美标",
            "钢管混凝土柱",
            "填充式组合柱",
            "组合柱轴压承载力",
        ),
        inputs=(
            Param(
                "shape",
                "rectangular: rectangular or square HSS, or box section of uniform thickness (b/t). round: round "
                "HSS (D/t).",
                kind="choice",
                choices=("rectangular", "round"),
            ),
            _p(
                "slenderness_ratio",
                "Largest wall width-to-thickness ratio b/t (rectangular, b by section B4.1b, e.g. the flat "
                "width) or diameter-to-thickness ratio D/t (round).",
                "1",
                "λ",
            ),
            _p("steel_area", "Cross-sectional area of the steel tube.", "mm**2", "A_s"),
            _p("concrete_area", "Area of the concrete infill, net of any bars.", "mm**2", "A_c"),
            _p(
                "steel_inertia",
                "Moment of inertia of the tube about the elastic neutral axis of the composite "
                "section, for the buckling axis.",
                "mm**4",
                "I_s",
            ),
            _p("concrete_inertia", "Moment of inertia of the concrete about the same axis.", "mm**4", "I_c"),
            _p("effective_length", "Effective length L_c = K·L for the buckling axis.", "mm", "L_c"),
            *material_inputs("steel tube"),
            _zero("rebar_area", "Area of longitudinal bars in the infill, if any.", "mm**2", "A_sr"),
            _zero("rebar_inertia", "Moment of inertia of the bars about the buckling axis, if any.", "mm**4", "I_sr"),
            Param(
                "rebar_yield_strength",
                "Specified minimum yield stress of the bars, needed when there are bars. I1.3(c) caps it at 550 MPa.",
                unit="MPa",
                symbol="F_ysr",
                hard_max=550.0,
                required=False,
                **_POS,
            ),
            *load_inputs(),
        ),
        outputs=(
            *axial_outputs(),
            Output("section_class", "1 compact, 2 noncompact, 3 slender (Table I1.1a).", "1"),
            Output("plastic_load", "P_p = F_y·A_s + C_2·f'_c·(A_c + A_sr·E_s/E_c).", "kN", "P_p", intermediate=True),
            Output(
                "yield_load",
                "P_y = F_y·A_s + 0.7·f'_c·(A_c + A_sr·E_s/E_c) (noncompact).",
                "kN",
                "P_y",
                intermediate=True,
            ),
            Output("wall_critical_stress", "F_cr of a slender wall.", "MPa", "F_cr", intermediate=True),
            Output("lambda_p", "Compact limit λ_p.", "1", "λ_p", intermediate=True),
            Output("lambda_r", "Noncompact limit λ_r.", "1", "λ_r", intermediate=True),
            Output("lambda_max", "Maximum permitted ratio.", "1", "λ_max", intermediate=True),
            Output("stiffness_coefficient", "C3 = 0.45 + 3(A_s + A_sr)/A_g ≤ 0.9.", "1", "C_3", intermediate=True),
        ),
        formulas=(
            "rectangular: λ_p = 2.26√(E_s/F_y), λ_r = 3.00√(E_s/F_y)",
            "round: λ_p = 0.15E_s/F_y, λ_r = 0.19E_s/F_y",
            "λ_max = 5.00√(E_s/F_y) (rectangular), 0.31E_s/F_y (round)",
            "P_p = F_y·A_s + C_2·f'_c·(A_c + A_sr·E_s/E_c)",
            "C_2 = 0.85 (rectangular), 0.95 (round)",
            "P_y = F_y·A_s + 0.7·f'_c·(A_c + A_sr·E_s/E_c)",
            "compact: P_no = P_p",
            "noncompact: P_no = P_p − (P_p − P_y)·(λ − λ_p)²/(λ_r − λ_p)²",
            "slender: P_no = F_cr·A_s + 0.7·f'_c·(A_c + A_sr·E_s/E_c)",
            "rectangular: F_cr = 9E_s/(b/t)²",
            "round: F_cr = 0.72F_y/((D/t)·F_y/E_s)^0.2",
            "C_3 = 0.45 + 3·(A_s + A_sr)/A_g ≤ 0.9",
            "EI_eff = E_s·I_s + E_s·I_sr + C_3·E_c·I_c",
            "P_e = π²·EI_eff/L_c², E_c = 0.043·w_c^1.5·√f'_c (MPa)",
            "P_no/P_e ≤ 2.25: P_n = P_no·0.658^(P_no/P_e)",
            "P_no/P_e > 2.25: P_n = 0.877·P_e",
            "compression: φ_c = 0.75, Ω_c = 2.00",
            "tension: P_n = A_s·F_y + A_sr·F_ysr, φ_t = 0.90, Ω_t = 1.67",
        ),
        assumptions=(
            "The member is doubly symmetric and axially loaded; the section properties are about the axis that "
            "governs buckling. For a rectangular tube that is usually the minor axis.",
            "A_g = A_s + A_sr + A_c, with A_c net of the bars.",
            "E_s = 200 000 MPa is used for E in Table I1.1a and in equations I2-9 to I2-12.",
            "Equations I2-10 and I2-11 are applied as written; for round tubes I2-11 gives F_cr about 0.3 % above "
            "F_y just past λ_r.",
        ),
        limitations=(
            "Width-to-thickness ratios follow section B4.1b; for HSS with unknown corner radius b is taken "
            "as the outside dimension less three times the wall thickness. This is the user's input.",
            "Load transfer (I6), combined axial force and flexure (I5) and shear (I4) are not covered.",
            "The bare steel strength by chapter E (E7 for slender walls) is not computed here; give it if you "
            "want it considered.",
            "Stronger materials than I1.3 allows (Appendix 2 of the 2022 edition) are not covered.",
        ),
        sources=(AISC_I2_2,),
        related=("mechanical/G-7602", "mechanical/G-2105"),
        formula=_formula,
    )
)
