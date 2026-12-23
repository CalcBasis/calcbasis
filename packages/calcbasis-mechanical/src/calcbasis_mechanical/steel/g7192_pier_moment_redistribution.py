"""mechanical/G-7192 — moment redistribution from the pier sections of continuous girders, AASHTO LRFD Appendix B6 in the FHWA handbook."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._aashto_girder import flange_radius
from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7192"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, tw, b, t = v["web_depth"], v["web_thickness"], v["flange_width"], v["flange_thickness"]
    dc, dcp = v["web_compression_depth"], v["plastic_web_compression_depth"]
    fy, e = v["yield_strength"], v["elastic_modulus"]
    root = sqrt(e / fy)
    radius = flange_radius(b, t, dc, tw)
    length = (0.1 - 0.06 * v["moment_ratio"]) * radius * e / fy / 1000.0
    limits = (
        ("D/t_w", d / tw, 150.0),
        ("2·D_c/t_w", 2.0 * dc / tw, 6.8 * root),
        ("D_cp/D", dcp / d, 0.75),
        ("b_fc/(2·t_fc)", b / (2.0 * t), 0.38 * root),
        ("D/b_fc", d / b, 4.25),
        ("L_b", v["unbraced_length"], length),
    )
    for name, value, limit in limits:
        if value > limit:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {name} = {value:.3g} is above {limit:.3g}, so no moment may be moved. No result is returned.",
                hint="Change the section or the bracing, or design the pier for the full elastic moment.",
            )
    if v["shear_force"] is None or v["shear_buckling_resistance"] is None:
        ctx.warn(
            "shear_not_checked", "Check that the shear at the pier is at most φ_v·V_cr, without the tension field."
        )
    elif v["shear_force"] > v["shear_factor"] * v["shear_buckling_resistance"]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shear at the pier is above the shear buckling resistance. No result is returned.",
            hint="Use a thicker web or closer stiffeners at the pier.",
        )
    if 2.0 * dcp / tw <= 2.3 * root:
        ctx.warn(
            "ultracompact", "The web is ultracompact. The standard has another rule for it, which is not used here."
        )
    flange, ratio = b / t / root, d / b
    factor = 2.63 - 2.3 * flange - 0.35 * ratio + 0.39 * flange * ratio
    mpe = min(factor, 1.0) * v["nominal_resistance"]
    demand = v["elastic_moment"] + v["lateral_stress"] * v["section_modulus"] / 3000.0
    moved = max(demand - v["bending_factor"] * mpe, 0.0)
    allowed = 0.2 * v["elastic_moment"]
    if moved > allowed:
        ctx.warn("too_much_redistribution", "More than 20 % of the elastic moment would have to be moved.")
    return {
        "redistribution_moment": moved,
        "effective_plastic_moment": mpe,
        "redistribution_ratio": moved / v["elastic_moment"],
        "utilisation": moved / allowed,
        "redistribution_limit": allowed,
        "effective_factor": factor,
        "bracing_limit": length,
        "radius_of_gyration": radius,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Moment redistribution at the piers of a continuous bridge girder (AASHTO LRFD Appendix B6)",
        version="1.0.0",
        summary="Moment that a continuous straight girder may move from the pier to the spans at the strength limit state, with the effective plastic moment and the limits on web, flange and bracing.",
        keywords=(
            "AASHTO Appendix B6 moment redistribution",
            "effective plastic moment pier section",
            "continuous steel girder redistribution moment",
            "连续钢梁 支点 弯矩重分布",
            "连续梁桥 弯矩调幅 有效塑性弯矩",
            "中支点 负弯矩 调幅 20%",
        ),
        inputs=(
            Param("web_depth", "Web depth.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness at the pier.", unit="mm", symbol="t_w", **_POS),
            Param("flange_width", "Width of the compression flange.", unit="mm", symbol="b_fc", **_POS),
            Param("flange_thickness", "Thickness of the compression flange.", unit="mm", symbol="t_fc", **_POS),
            Param("web_compression_depth", "Elastic depth of the web in compression.", unit="mm", symbol="D_c", **_POS),
            Param(
                "plastic_web_compression_depth",
                "Depth of the web in compression at the plastic moment.",
                unit="mm",
                symbol="D_cp",
                **_POS,
            ),
            Param(
                "yield_strength",
                "Yield strength of the compression flange.",
                unit="MPa",
                symbol="F_yc",
                hard_max=485.0,
                **_POS,
            ),
            Param(
                "nominal_resistance",
                "Nominal moment resistance of the pier section, such as from mechanical/G-7191.",
                unit="kN*m",
                symbol="M_n",
                **_POS,
            ),
            Param(
                "elastic_moment",
                "Factored elastic moment at the pier, as a positive value.",
                unit="kN*m",
                symbol="M_e",
                **_POS,
            ),
            Param("unbraced_length", "Distance from the pier to the first brace.", unit="m", symbol="L_b", **_POS),
            Param(
                "moment_ratio",
                "Moment at that brace over the moment at the pier. Negative when the moment changes sign.",
                unit="1",
                symbol="M_1/M_2",
                hard_min=-1.0,
                hard_max=1.0,
            ),
            Param(
                "lateral_stress",
                "Lateral bending stress in the flange.",
                unit="MPa",
                symbol="f_l",
                default=0.0,
                default_reason="No lateral bending.",
                hard_min=0.0,
            ),
            Param(
                "section_modulus",
                "Larger elastic section modulus of the two flanges. Needed with a lateral stress.",
                unit="cm^3",
                symbol="S_x",
                default=0.0,
                default_reason="No lateral bending.",
                hard_min=0.0,
            ),
            Param("shear_force", "Factored shear at the pier.", unit="kN", symbol="V", required=False, hard_min=0.0),
            Param(
                "shear_buckling_resistance",
                "Shear buckling resistance, without the tension field.",
                unit="kN",
                symbol="V_cr",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Steel, 29,000 ksi rounded.",
                **_POS,
            ),
            Param(
                "bending_factor",
                "Resistance factor for bending.",
                unit="1",
                symbol="φ_f",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "shear_factor",
                "Resistance factor for shear.",
                unit="1",
                symbol="φ_v",
                default=1.0,
                default_reason="AASHTO LRFD value used in the examples.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("redistribution_moment", "Moment to move from the pier to the spans.", "kN*m", "M_rd"),
            Output("effective_plastic_moment", "Effective plastic moment of the pier section.", "kN*m", "M_pe"),
            Output("redistribution_ratio", "Moved moment over the elastic moment.", "1", "M_rd/M_e"),
            Output("utilisation", "Moved moment over the largest moment that may be moved.", "1", "U"),
            Output("redistribution_limit", "Largest moment that may be moved.", "kN*m", "M_rd,max", intermediate=True),
            Output(
                "effective_factor",
                "Factor of the effective plastic moment, before the limit of 1.",
                "1",
                "k_pe",
                intermediate=True,
            ),
            Output("bracing_limit", "Largest unbraced length next to the pier.", "m", "L_b,max", intermediate=True),
            Output(
                "radius_of_gyration",
                "Effective radius of gyration of the compression flange.",
                "mm",
                "r_t",
                intermediate=True,
            ),
        ),
        formulas=(
            "M_pe = k_pe·M_n ≤ M_n",
            "k_pe = 2.63 − 2.3·c − 0.35·D/b_fc + 0.39·c·D/b_fc, c = (b_fc/t_fc)·√(F_yc/E)",
            "M_rd = M_e + f_l·S_x/3 − φ_f·M_pe, 0 ≤ M_rd ≤ 0.2·M_e",
            "D/t_w ≤ 150, 2·D_c/t_w ≤ 6.8·√(E/F_yc), D_cp ≤ 0.75·D",
            "b_fc/(2·t_fc) ≤ 0.38·√(E/F_yc), b_fc ≥ D/4.25",
            "L_b ≤ [0.1 − 0.06·(M_1/M_2)]·r_t·E/F_yc",
            "V ≤ φ_v·V_cr",
        ),
        assumptions=(
            "The girder is a straight continuous I-section with a skew of at most 10° and no staggered cross-frames.",
            "There is no change of section within the unbraced length next to the pier.",
            "The moved moment is added to the spans, as a line from zero at the end supports to M_rd at the pier.",
        ),
        limitations=(
            "The higher rule for ultracompact webs and the rule for the service limit state are not included.",
            "The refined method of Article B6.6 is not included.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("wide_flange", "8.2.1.4 (Appendix B6)"),
            fhwa("two_span", "7.4.5 (Appendix B6)"),
        ),
        related=(
            "mechanical/G-7191",
            "mechanical/G-7182",
            "mechanical/G-7188",
        ),
        formula=_formula,
    )
)
