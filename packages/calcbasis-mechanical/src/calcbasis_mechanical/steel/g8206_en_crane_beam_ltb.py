"""mechanical/G-8206 — lateral-torsional buckling of crane runway beams, EN 1993-6 6.3.2.3 and Annex A."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2202_en_flexural_buckling import IMPERFECTION, reduction_factor

CALC_ID = "mechanical/G-8206"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
METHODS = ("flange_strut", "annex_a")

EN_6323 = Source(
    title="EN 1993-6:2007, Eurocode 3, Design of steel structures, Part 6: Crane supporting structures, 6.3.2",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.2.2, 6.3.2.3(1)",
    note="The lateral-torsional buckling resistance of a simply supported runway beam may be verified by "
    "checking the compression flange plus one fifth of the web as a compression member under an axial force "
    "equal to the moment from vertical actions divided by the depth between flange centroids; moments from "
    "lateral actions and torsion are also to be taken into account. 6.3.2.2 gives the level of application of "
    "wheel loads. Method cited; text not reproduced. Checked against a public copy of EN 1993-6:2007 (PDF page "
    "25) on 2026-12-20.",
)
EN_A = Source(
    title="EN 1993-6:2007, Annex A (informative), alternative assessment method for lateral-torsional buckling",
    publisher="CEN",
    license_status="method_cited",
    section="A.2 (A.1)",
    note="M_y,Ed/(χ_LT·M_y,Rk/γ_M1) + C_mz·M_z,Ed/(M_z,Rk/γ_M1) + k_w·k_zw·k_α·B_Ed/(B_Rk/γ_M1) ≤ 1, with "
    "k_w = 0.7 − 0.2B_Ed/(B_Rk/γ_M1), k_zw = 1 − M_z,Ed/(M_z,Rk/γ_M1), k_α = 1/(1 − M_y,Ed/M_y,cr). χ_LT from "
    "EN 1993-1-1 6.3.2.3 is allowed for unequal flanges with b of the compression flange if I_z,t/I_z,c ≥ 0.2. "
    "Method cited; text not reproduced. Checked against a public copy of EN 1993-6:2007 (PDF page 39) on "
    "2026-12-20.",
)
EN_11 = Source(
    title="EN 1993-1-1:2005, Eurocode 3, Design of steel structures, Part 1-1, 6.3.1 and Table 6.2",
    publisher="CEN",
    license_status="method_cited",
    section="6.3.1.2, 6.3.1.3, Table 6.2, 3.2.6, 6.1",
    note="χ = 1/(Φ + √(Φ² − λ̄²)) with Φ = 0.5[1 + α(λ̄ − 0.2) + λ̄²]; λ̄ = (L_cr/i)/λ_1, λ_1 = π√(E/f_y). Table "
    "6.2 assigns curve c to T-sections about any axis. E = 210000 N/mm² (3.2.6); recommended γ_M1 = 1.00 (6.1). "
    "Checked against a public copy of EN 1993-1-1:2005 (PDF pages 60 to 61).",
)
OWN = Source(
    title="CalcBasis note on the flange strut",
    publisher="CalcBasis",
    license_status="own_derivation",
    note="The strut is the compression flange b·t_f plus a web strip h_w/5 deep, with I_z = t_f·b³/12 + "
    "(h_w/5)·t_w³/12. Where a lateral moment on the flange is entered it is added linearly as "
    "M_z,f/(W_z·f_y/γ_M1), W_z = 2I_z/b; EN 1993-6 asks for it to be taken into account but gives no formula.",
)


def _need(v, names, method):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "missing_input",
            f"The {method} method needs: {', '.join(missing)}.",
            hint=f"Enter {', '.join(missing)}.",
        )


def _strut(v, ctx):
    _need(
        v,
        (
            "flange_width",
            "flange_thickness",
            "web_depth",
            "web_thickness",
            "flange_centroid_distance",
            "yield_strength",
            "lateral_buckling_length",
        ),
        "flange_strut",
    )
    b, tf, hw, tw = v["flange_width"], v["flange_thickness"], v["web_depth"], v["web_thickness"]
    fy, gm1 = v["yield_strength"], v["gamma_m1"]
    area = b * tf + hw * tw / 5.0
    iz = tf * b**3 / 12.0 + (hw / 5.0) * tw**3 / 12.0
    radius = math.sqrt(iz / area)
    lam = v["lateral_buckling_length"] / radius / (math.pi * math.sqrt(v["elastic_modulus"] / fy))
    _, chi = reduction_factor(lam, IMPERFECTION[v["buckling_curve"]])
    force = v["moment_y"] * 1000.0 / v["flange_centroid_distance"]
    resistance = chi * area * fy / gm1 / 1000.0
    ratio = force / resistance
    out = {
        "strut_area": area,
        "strut_inertia": iz,
        "slenderness": lam,
        "chi": chi,
        "flange_force": force,
        "strut_resistance": resistance,
        "strut_ratio": ratio,
    }
    total = ratio
    if v["flange_lateral_moment"] is not None:
        wz = 2.0 * iz / b
        bend = v["flange_lateral_moment"] * 1.0e6 / (wz * fy / gm1)
        out["lateral_ratio"] = bend
        total += bend
    out["utilization"] = total
    return out


def _annex(v, ctx):
    _need(
        v,
        ("moment_y_resistance", "moment_z_resistance", "chi_lt", "critical_moment"),
        "annex_a",
    )
    gm1 = v["gamma_m1"]
    my, mz, bed = v["moment_y"], v["moment_z"], v["bimoment"]
    mz_rd = v["moment_z_resistance"] / gm1
    if my >= v["critical_moment"]:
        raise CalcError(
            "invalid_value",
            "M_y,Ed reaches M_y,cr, so k_α is not defined.",
            hint="The beam is above its elastic critical moment; increase the section or restraint.",
        )
    k_alpha = 1.0 / (1.0 - my / v["critical_moment"])
    k_zw = 1.0 - mz / mz_rd
    t1 = my / (v["chi_lt"] * v["moment_y_resistance"] / gm1)
    t2 = v["cmz"] * mz / mz_rd
    out = {"k_alpha": k_alpha, "k_zw": k_zw, "term_y": t1, "term_z": t2}
    t3 = 0.0
    if bed > 0.0:
        if v["bimoment_resistance"] is None:
            raise CalcError(
                "missing_input",
                "A warping torsional moment B_Ed needs the resistance B_Rk.",
                hint="Enter bimoment_resistance.",
            )
        b_rd = v["bimoment_resistance"] / gm1
        k_w = 0.7 - 0.2 * bed / b_rd
        t3 = k_w * k_zw * k_alpha * bed / b_rd
        out.update(k_w=k_w, term_warping=t3)
    out["utilization"] = t1 + t2 + t3
    if v["flange_inertia_ratio"] is not None and v["flange_inertia_ratio"] < 0.2:
        ctx.warn("unequal_flanges", "I_z,t/I_z,c < 0.2: χ_LT from EN 1993-1-1 6.3.2.3 is not covered by A.2(2).")
    return out


def _formula(v, ctx):
    out = _strut(v, ctx) if v["method"] == "flange_strut" else _annex(v, ctx)
    if out["utilization"] > 1.0:
        ctx.warn("not_satisfied", "The lateral-torsional buckling check exceeds 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lateral-torsional buckling of crane runway beams (EN 1993-6)",
        version="1.0.0",
        summary=(
            "Checks a simply supported crane runway beam for lateral-torsional buckling either by the "
            "compression flange plus one fifth of the web as a strut (EN 1993-6 6.3.2.3) or by the Annex A "
            "interaction of major-axis bending, minor-axis bending and warping torsion."
        ),
        keywords=(
            "EN 1993-6 6.3.2.3 crane runway beam lateral torsional buckling",
            "compression flange plus one fifth of web strut",
            "EN 1993-6 Annex A interaction warping torsion bimoment",
            "crane girder LTB kw kzw kalpha",
            "欧标 吊车梁 整体稳定 受压翼缘 五分之一腹板",
            "吊车梁 侧扭屈曲 双力矩 附录 A",
        ),
        inputs=(
            Param("method", "Check method: flange strut (6.3.2.3) or Annex A.", kind="choice", choices=METHODS),
            Param(
                "moment_y", "Major-axis moment M_y,Ed from vertical actions.", unit="kN*m", symbol="M_{y,Ed}", **_POS
            ),
            Param(
                "moment_z",
                "Minor-axis moment M_z,Ed from lateral actions (Annex A).",
                unit="kN*m",
                symbol="M_{z,Ed}",
                default=0.0,
                default_reason="No lateral moment unless entered.",
                hard_min=0.0,
            ),
            Param(
                "bimoment",
                "Warping torsional moment B_Ed (Annex A).",
                unit="kN*m^2",
                symbol="B_{Ed}",
                default=0.0,
                default_reason="No warping torsion unless entered.",
                hard_min=0.0,
            ),
            Param("flange_width", "Compression flange width b.", unit="mm", symbol="b", required=False, **_POS),
            Param("flange_thickness", "Compression flange thickness t_f.", unit="mm", required=False, **_POS),
            Param("web_depth", "Web depth h_w.", unit="mm", symbol="h_w", required=False, **_POS),
            Param("web_thickness", "Web thickness t_w.", unit="mm", symbol="t_w", required=False, **_POS),
            Param(
                "flange_centroid_distance",
                "Depth between the flange centroids.",
                unit="mm",
                symbol="h_f",
                required=False,
                **_POS,
            ),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", required=False, **_POS),
            Param(
                "lateral_buckling_length",
                "Buckling length of the flange strut between lateral restraints.",
                unit="mm",
                symbol="L_cr",
                required=False,
                **_POS,
            ),
            Param(
                "flange_lateral_moment",
                "Lateral moment on the compression flange from horizontal actions and torsion (strut method).",
                unit="kN*m",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "buckling_curve",
                "Buckling curve of the T-shaped strut.",
                kind="choice",
                choices=tuple(IMPERFECTION),
                default="c",
                default_reason="EN 1993-1-1 Table 6.2 gives curve c for T-sections about any axis.",
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E.",
                unit="MPa",
                default=210000.0,
                default_reason="EN 1993-1-1 3.2.6.",
                **_POS,
            ),
            Param(
                "moment_y_resistance",
                "Characteristic major-axis resistance M_y,Rk (EN 1993-1-1 Table 6.7).",
                unit="kN*m",
                required=False,
                **_POS,
            ),
            Param(
                "moment_z_resistance",
                "Characteristic minor-axis resistance M_z,Rk.",
                unit="kN*m",
                required=False,
                **_POS,
            ),
            Param("bimoment_resistance", "Warping resistance B_Rk.", unit="kN*m^2", required=False, **_POS),
            Param("chi_lt", "Reduction factor χ_LT (EN 1993-1-1 6.3.2).", unit="1", required=False, **_POS),
            Param("critical_moment", "Elastic critical moment M_y,cr.", unit="kN*m", required=False, **_POS),
            Param(
                "cmz",
                "Equivalent uniform moment factor C_mz (EN 1993-1-1 Table B.3).",
                unit="1",
                default=1.0,
                default_reason="Conservative upper value of Table B.3.",
                **_POS,
            ),
            Param(
                "flange_inertia_ratio",
                "I_z,t/I_z,c of the tension and compression flanges, to check the χ_LT condition.",
                unit="1",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                unit="1",
                default=1.0,
                default_reason="Recommended value of EN 1993-1-1 6.1.",
                **_POS,
            ),
        ),
        outputs=(
            Output("strut_area", "Area of the flange plus h_w/5 of web.", "mm^2"),
            Output("strut_inertia", "I_z of the strut.", "mm^4"),
            Output("slenderness", "Non-dimensional slenderness λ̄ of the strut.", "1", "λ̄"),
            Output("chi", "Reduction factor χ of the strut.", "1", "χ"),
            Output("flange_force", "Flange force M_y,Ed/h_f.", "kN", "N_f"),
            Output("strut_resistance", "Buckling resistance χ·A·f_y/γ_M1.", "kN", "N_b,Rd"),
            Output("strut_ratio", "N_f/N_b,Rd.", "1"),
            Output("lateral_ratio", "M_z,f/(W_z·f_y/γ_M1).", "1"),
            Output("k_alpha", "Factor k_α.", "1", "k_α"),
            Output("k_zw", "Factor k_zw.", "1", "k_zw"),
            Output("k_w", "Factor k_w.", "1", "k_w"),
            Output("term_y", "Major-axis term of (A.1).", "1"),
            Output("term_z", "Minor-axis term of (A.1).", "1"),
            Output("term_warping", "Warping term of (A.1).", "1"),
            Output("utilization", "Total of the check.", "1"),
        ),
        formulas=(
            "strut: A = b·t_f + h_w·t_w/5; I_z = t_f·b³/12 + (h_w/5)·t_w³/12",
            "N_f = M_y,Ed/h_f; λ̄ = (L_cr/i_z)/(π√(E/f_y)); N_b,Rd = χ·A·f_y/γ_M1 (curve c)",
            "M_y,Ed/(χ_LT·M_y,Rk/γ_M1) + C_mz·M_z,Ed/(M_z,Rk/γ_M1) + k_w·k_zw·k_α·B_Ed/(B_Rk/γ_M1) ≤ 1",
            "k_w = 0.7 − 0.2B_Ed/(B_Rk/γ_M1); k_zw = 1 − M_z,Ed/(M_z,Rk/γ_M1)",
            "k_α = 1/(1 − M_y,Ed/M_y,cr)   (A.1)",
        ),
        assumptions=(
            "The runway beam is simply supported and of uniform cross-section.",
            "Loads are applied at the level given by 6.3.2.2; torsion is entered as B_Ed or a flange moment.",
        ),
        limitations=(
            "M_y,cr, χ_LT, B_Ed and B_Rk come from the user's analysis.",
            "The linear addition of a lateral flange moment in the strut method is a CalcBasis choice.",
            "GB 50017 biaxial beam stability is mechanical/G-3209.",
        ),
        sources=(EN_6323, EN_A, EN_11, OWN),
        related=("mechanical/G-3209", "mechanical/G-8208", "mechanical/G-3104"),
        formula=_formula,
    )
)
