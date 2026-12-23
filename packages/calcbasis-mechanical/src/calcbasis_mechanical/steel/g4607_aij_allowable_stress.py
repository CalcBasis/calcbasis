"""mechanical/G-4607 — Japanese allowable stress design: H-section in compression, bending and shear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4607"
E, G = 205000.0, 79000.0
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
ELASTIC_LIMIT = 1.0 / math.sqrt(0.6)

AIJ = Source(
    title="鋼構造許容応力度設計規準 (Design standard for steel structures based on allowable stress concept)",
    publisher="Architectural Institute of Japan",
    license_status="method_cited",
    section="Chapter 5, (5.7) to (5.16)",
    note="The standard itself was not read. The rules come from the publications listed below, which quote it.",
)
FB_PAGE = Source(
    title="塑性限界細長比、許容曲げ応力度の補正係数 (comparison of the second and the current edition)",
    publisher="eonet.ne.jp/~bachimebaru",
    url="http://www.eonet.ne.jp/~bachimebaru/manyuaru/manyuaru43.html",
    license_status="method_cited",
    note="f_b with λ_b, the two limits, C and M_e, equations (5.7) to (5.16).",
)
NIHON_U = Source(
    title="許容曲げ応力度の新旧規準式の算出根拠および適応範囲の比較分析について",
    publisher="Nihon University, College of Science and Technology",
    url="https://www.cst.nihon-u.ac.jp/research/gakujutu/63/pdf/B-62.pdf",
    license_status="method_cited",
    note="Repeats the same bending equations and the sign of M_2/M_1: positive in double curvature.",
)
STEEL_PAGE = Source(
    title="鋼材の許容応力度等",
    publisher="kenchikuchishiki.com",
    url="https://kenchikuchishiki.com/kouzou/structuredesign/kyoyououryokudo/steel/",
    license_status="method_cited",
    note="Tension, shear and compression formulas, Λ, and the factor 1.5 for short-term loads.",
)
JFE = Source(
    title="鋼構造設計便覧, chapter 4, tables 2 and 5 of f_c",
    publisher="JFE Steel",
    url="https://www.jfe-steel.co.jp/products/building/assets/pdf/binran/binran_chapter04.pdf",
    license_status="method_cited",
    note="Six printed values of f_c are used as verification cases.",
)
APPS = Source(
    title="間柱の設計",
    publisher="structural-design-apps.com",
    url="https://structural-design-apps.com/stud/",
    license_status="method_cited",
    note="Sum of the stress ratios for compression with bending.",
)


def compression_stress(f: float, slenderness: float) -> float:
    """Long-term allowable compressive stress f_c."""
    limit = math.sqrt(math.pi**2 * E / (0.6 * f))
    r2 = (slenderness / limit) ** 2
    if slenderness <= limit:
        return f * (1.0 - 0.4 * r2) / (1.5 + 2.0 / 3.0 * r2)
    return f * 18.0 / 65.0 / r2


def bending_stress(f: float, slenderness: float, plastic_limit: float) -> float:
    """Long-term allowable bending stress f_b."""
    nu = 1.5 + 2.0 / 3.0 * (slenderness / ELASTIC_LIMIT) ** 2
    if slenderness <= plastic_limit:
        return f / nu
    if slenderness <= ELASTIC_LIMIT:
        return f / nu * (1.0 - 0.4 * (slenderness - plastic_limit) / (ELASTIC_LIMIT - plastic_limit))
    return f / (2.17 * slenderness**2)


def _formula(v, ctx):
    f, area = v["reference_strength"], v["area"]
    n, mx, my = v["axial_compression"] * 1e3, v["major_moment"] * 1e6, v["minor_moment"] * 1e6
    zx, zy = v["major_modulus"], v["minor_modulus"]
    if my > 0.0 and zy is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: a moment about the weak axis needs minor_modulus.", hint="Give Z_y."
        )
    if v["shear_force"] > 0.0 and v["web_area"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: a shear force needs web_area.", hint="Give the web area A_w.")
    slender = max(
        v["major_effective_length"] / v["major_gyration_radius"],
        v["minor_effective_length"] / v["minor_gyration_radius"],
    )
    ratio = v["end_moment_ratio"]
    if v["moment_shape"] == "linear":
        if ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a linear moment diagram needs end_moment_ratio.",
                hint="Give M_2/M_1, or choose moment_shape = largest_inside.",
            )
        plastic, c = 0.6 + 0.3 * ratio, min(2.3, 1.75 + 1.05 * ratio + 0.3 * ratio**2)
    else:
        if ratio is not None:
            ctx.warn("end_moment_ratio_not_used", "M_2/M_1 counts only for a linear moment diagram.")
        plastic, c = 0.3, 1.0
    lb = v["unbraced_length"]
    iy = area * v["minor_gyration_radius"] ** 2
    me = c * math.sqrt(
        math.pi**4 * E * iy * E * v["warping_constant"] / lb**4
        + math.pi**2 * E * iy * G * v["torsion_constant"] / lb**2
    )
    lam_b = math.sqrt(f * zx / me)
    k = 1.5 if v["duration"] == "short" else 1.0
    ft, fs = k * f / 1.5, k * f / (1.5 * math.sqrt(3.0))
    fc, fb = k * compression_stress(f, slender), k * bending_stress(f, lam_b, plastic)
    sc, sx = n / area, mx / zx
    sy = my / zy if my > 0.0 else 0.0
    tau = v["shear_force"] * 1e3 / v["web_area"] if v["shear_force"] > 0.0 else 0.0
    compression_side = sc / fc + sx / fb + sy / ft
    tension_side = max(0.0, sx + sy - sc) / ft
    use = max(compression_side, tension_side, tau / fs)
    if use > 1.0:
        ctx.warn("stress_exceeded", f"The largest stress ratio is {use:.2f}. The member is not strong enough.")
    return {
        "utilisation": use,
        "compression_side_ratio": compression_side,
        "tension_side_ratio": tension_side,
        "shear_ratio": tau / fs,
        "allowable_compression": fc,
        "allowable_bending": fb,
        "allowable_tension": ft,
        "allowable_shear": fs,
        "slenderness": slender,
        "limit_slenderness": math.sqrt(math.pi**2 * E / (0.6 * f)),
        "bending_slenderness": lam_b,
        "plastic_limit": plastic,
        "moment_factor": c,
        "elastic_moment": me / 1e6,
    }


def _mm(name, text, symbol):
    return Param(name, text, unit="mm", symbol=symbol, **_POS)


ZERO = {"default": 0.0, "default_reason": "No such action.", "hard_min": 0.0}

register(
    Calculation(
        id=CALC_ID,
        name="Japanese allowable stress design of a steel H-section (AIJ)",
        version="1.0.0",
        summary=(
            "Allowable compressive, bending and shear stress of an H-section for long-term and short-term loads by the "
            "Japanese allowable stress design, and the stress ratios under compression, bending and shear."
        ),
        keywords=(
            "Japanese steel design",
            "AIJ allowable stress design",
            "allowable compressive stress fc Japan F 235",
            "allowable bending stress fb lateral buckling AIJ",
            "long-term short-term allowable stress",
            "鋼構造 許容応力度",
            "許容圧縮応力度 許容曲げ応力度",
            "日本规范 钢结构 许用应力",
            "日标 H型钢 长期 短期 许用应力",
            "日本 钢构件 压弯 许用应力度",
        ),
        inputs=(
            Param(
                "reference_strength",
                "Reference strength F of the steel, for example 235 MPa for the 400 N class up to 40 mm.",
                unit="MPa",
                symbol="F",
                hard_min=150.0,
                hard_max=500.0,
            ),
            Param(
                "duration",
                "long: permanent loads. short: with wind, earthquake or snow, 1.5 times the long-term stresses.",
                kind="choice",
                choices=("long", "short"),
            ),
            Param("area", "Area of the section.", unit="mm^2", symbol="A", **_POS),
            Param("major_modulus", "Elastic modulus, strong axis.", unit="mm^3", symbol="Z_x", **_POS),
            Param(
                "minor_modulus",
                "Elastic modulus, weak axis, needed with a weak-axis moment.",
                unit="mm^3",
                symbol="Z_y",
                required=False,
                **_POS,
            ),
            _mm("major_gyration_radius", "Radius of gyration, strong axis.", "i_x"),
            _mm("minor_gyration_radius", "Radius of gyration, weak axis.", "i_y"),
            Param("torsion_constant", "Torsion constant.", unit="mm^4", symbol="J", **_POS),
            Param("warping_constant", "Warping constant.", unit="mm^6", symbol="I_w", hard_min=0.0),
            _mm("major_effective_length", "Buckling length about the strong axis.", "l_kx"),
            _mm("minor_effective_length", "Buckling length about the weak axis.", "l_ky"),
            _mm("unbraced_length", "Distance between lateral supports of the compression flange.", "l_b"),
            Param(
                "moment_shape",
                "Moment diagram between the lateral supports. linear: from end to end. largest_inside: the largest moment "
                "is not at an end.",
                kind="choice",
                choices=("largest_inside", "linear"),
                default="largest_inside",
                default_reason="C = 1, on the safe side.",
            ),
            Param(
                "end_moment_ratio",
                "Smaller over larger end moment, positive in double curvature.",
                unit="1",
                symbol="M_2/M_1",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param("axial_compression", "Axial compression.", unit="kN", symbol="N", **ZERO),
            Param("major_moment", "Bending moment about the strong axis.", unit="kN*m", symbol="M_x", **ZERO),
            Param("minor_moment", "Bending moment about the weak axis.", unit="kN*m", symbol="M_y", **ZERO),
            Param("shear_force", "Shear force in the web.", unit="kN", symbol="Q", **ZERO),
            Param("web_area", "Web area for the shear force.", unit="mm^2", symbol="A_w", required=False, **_POS),
        ),
        outputs=(
            Output("utilisation", "Largest stress ratio.", "1", "U"),
            Output("compression_side_ratio", "Stress ratio of the compression side.", "1", "U_c"),
            Output("tension_side_ratio", "Stress ratio of the tension side.", "1", "U_t"),
            Output("shear_ratio", "Shear stress ratio.", "1", "U_s"),
            Output("allowable_compression", "Allowable compressive stress.", "MPa", "f_c"),
            Output("allowable_bending", "Allowable bending stress, strong axis.", "MPa", "f_b"),
            Output(
                "allowable_tension", "Allowable tensile stress, also for bending about the weak axis.", "MPa", "f_t"
            ),
            Output("allowable_shear", "Allowable shear stress.", "MPa", "f_s"),
            Output("slenderness", "Larger slenderness.", "1", "λ", intermediate=True),
            Output("limit_slenderness", "Limit slenderness.", "1", "Λ", intermediate=True),
            Output("bending_slenderness", "Slenderness for lateral buckling.", "1", "λ_b", intermediate=True),
            Output("plastic_limit", "Plastic limit of the bending slenderness.", "1", "λ_p", intermediate=True),
            Output("moment_factor", "Factor for the moment diagram.", "1", "C", intermediate=True),
            Output("elastic_moment", "Elastic lateral buckling moment.", "kN*m", "M_e", intermediate=True),
        ),
        formulas=(
            "f_t = F/1.5, f_s = F/(1.5·√3)",
            "λ ≤ Λ: f_c = F·[1 − 0.4·(λ/Λ)²]/ν, ν = 3/2 + (2/3)·(λ/Λ)²",
            "λ > Λ: f_c = (18/65)·F/(λ/Λ)²",
            "Λ = √[π²·E/(0.6·F)]",
            "λ_b ≤ λ_p: f_b = F/ν_b, ν_b = 3/2 + (2/3)·(λ_b/λ_e)², λ_e = 1/√0.6",
            "λ_p < λ_b ≤ λ_e: f_b = [1 − 0.4·(λ_b − λ_p)/(λ_e − λ_p)]·F/ν_b",
            "λ_b > λ_e: f_b = F/(2.17·λ_b²)",
            "λ_b = √(F·Z_x/M_e)",
            "M_e = C·√[π⁴·E·I_y·E·I_w/l_b⁴ + π²·E·I_y·G·J/l_b²]",
            "linear: C = 1.75 + 1.05·(M_2/M_1) + 0.3·(M_2/M_1)² ≤ 2.3, λ_p = 0.6 + 0.3·(M_2/M_1)",
            "N/(A·f_c) + M_x/(Z_x·f_b) + M_y/(Z_y·f_t) ≤ 1",
            "(M_x/Z_x + M_y/Z_y − N/A)/f_t ≤ 1, Q/(A_w·f_s) ≤ 1",
        ),
        assumptions=(
            "E = 205 000 MPa, G = 79 000 MPa. The stresses f are the long-term values; short-term is 1.5 times as much.",
            "With the largest moment between the supports, C = 1 and λ_p = 0.3.",
        ),
        limitations=(
            "Doubly symmetric H-sections. Thin plates that need an effective width are not covered.",
            "The bending rule is that of the current AIJ standard, not the simpler rule of the building ministry notice.",
            "Holes, axial tension and the interaction of shear with bending are not covered.",
        ),
        sources=(AIJ, FB_PAGE, NIHON_U, STEEL_PAGE, JFE, APPS),
        related=("mechanical/G-1316", "mechanical/G-4606", "mechanical/G-4603"),
        formula=_formula,
    )
)
