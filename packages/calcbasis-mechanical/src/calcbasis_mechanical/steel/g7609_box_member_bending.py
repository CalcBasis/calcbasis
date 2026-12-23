"""mechanical/G-7609 — bending of closed box members without a composite deck, and arch rib plate limits, AASHTO LRFD 6.12.2.2.2 and 6.14.4."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7609"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    b, d, tf, tw = v["flange_width"], v["web_depth"], v["flange_thickness"], v["web_thickness"]
    over, fy, e = v["flange_overhang"], v["yield_strength"], v["elastic_modulus"]
    outer = b + 2.0 * tw + 2.0 * over
    enclosed = (b + tw) * (d + tf)
    ratios = 2.0 * (b / tf + d / tw)
    inertia_x = (outer * (d + 2.0 * tf) ** 3 - (outer - 2.0 * tw) * d**3) / 12.0
    inertia_y = 2.0 * tf * outer**3 / 12.0 + 2.0 * (d * tw**3 / 12.0 + d * tw * (0.5 * (b + tw)) ** 2)
    modulus = inertia_x / (0.5 * d + tf)
    first = fy * modulus / 1e6
    length = v["unbraced_length"] * 1000.0
    loss = 0.064 * first * 1e6 * length / (enclosed * e) * sqrt(ratios / inertia_y)
    if loss >= 0.5:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the member buckles in the elastic range. No result is returned.",
            hint="Add lateral braces, or use a wider box.",
        )
    nominal = first * (1.0 - loss)
    fa = (v["compression"] or 0.0) * 1000.0 / (2.0 * outer * tf + 2.0 * d * tw)
    fb = (v["moment"] or 0.0) * 1e6 / modulus
    out = {
        "design_resistance": v["bending_factor"] * nominal,
        "nominal_resistance": nominal,
        "yield_moment": first,
        "buckling_loss": loss,
        "enclosed_area": enclosed / 100.0,
        "torsion_constant": 4.0 * enclosed**2 / ratios / 1e4,
        "inertia_y": inertia_y / 1e4,
        "section_modulus": modulus / 1000.0,
        "axial_stress": fa,
        "bending_stress": fb,
    }
    if v["moment"] is not None:
        out["utilisation"] = v["moment"] / out["design_resistance"]
        if out["utilisation"] > 1.0:
            ctx.warn("overstressed", "The moment is above the design resistance.")
    plates = {}
    if fa > 0.0:
        plates["web_plate_ratio"] = d / tw / (1.25 * sqrt(e / fa))
    if fa + fb > 0.0:
        plates["flange_plate_ratio"] = b / tf / (1.06 * sqrt(e / (fa + fb)))
        plates["overhang_ratio"] = over / tf / min(0.41 * sqrt(e / (fa + fb)), 12.0)
    out |= plates
    if any(value > 1.0 for value in plates.values()):
        ctx.warn("slender_plate", "A plate is above the limit for arch ribs: local buckling is not ruled out.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bending of a closed box member or arch rib (AASHTO LRFD)",
        version="1.0.0",
        summary="Moment resistance of a doubly symmetric steel box member without a concrete deck, such as an arch rib or a truss chord, with lateral torsional buckling and plate slenderness limits.",
        keywords=(
            "noncomposite box section bending AASHTO",
            "arch rib plate slenderness limit",
            "box member lateral torsional buckling",
            "steel box chord moment resistance",
            "箱形构件 受弯承载力 桥梁",
            "拱肋 板件 宽厚比 限值",
            "箱形截面 侧扭屈曲 钢拱",
        ),
        inputs=(
            Param("web_depth", "Clear depth of the webs between the flanges.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Thickness of each web.", unit="mm", symbol="t_w", **_POS),
            Param("flange_width", "Clear width of the flanges between the webs.", unit="mm", symbol="b", **_POS),
            Param("flange_thickness", "Thickness of each flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "flange_overhang",
                "Overhang of the flanges outside the webs.",
                unit="mm",
                symbol="b_o",
                default=0.0,
                default_reason="No overhang.",
                hard_min=0.0,
            ),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param("unbraced_length", "Distance between the lateral braces.", unit="m", symbol="L_b", **_POS),
            Param(
                "moment",
                "Factored moment about the horizontal axis, with second-order effects.",
                unit="kN*m",
                symbol="M_u",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "compression",
                "Factored compression. For the plate limits.",
                unit="kN",
                symbol="P_u",
                required=False,
                hard_min=0.0,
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
        ),
        outputs=(
            Output("design_resistance", "Design moment resistance.", "kN*m", "φ_f·M_n"),
            Output("nominal_resistance", "Nominal moment resistance.", "kN*m", "M_n"),
            Output("utilisation", "Moment over the design resistance.", "1", "U"),
            Output("web_plate_ratio", "D/t_w over its limit.", "1", "U_w"),
            Output("flange_plate_ratio", "b/t_f over its limit.", "1", "U_f"),
            Output("overhang_ratio", "b_o/t_f over its limit.", "1", "U_o"),
            Output("yield_moment", "Yield moment.", "kN*m", "M_yc", intermediate=True),
            Output(
                "buckling_loss",
                "Part of the yield moment lost by lateral torsional buckling.",
                "1",
                "δ",
                intermediate=True,
            ),
            Output("enclosed_area", "Area within the centre lines of the plates.", "cm^2", "A_o", intermediate=True),
            Output("torsion_constant", "Torsion constant.", "cm^4", "J", intermediate=True),
            Output("inertia_y", "Moment of inertia about the vertical axis.", "cm^4", "I_y", intermediate=True),
            Output("section_modulus", "Section modulus.", "cm^3", "S_x", intermediate=True),
            Output("axial_stress", "Axial stress.", "MPa", "f_a", intermediate=True),
            Output("bending_stress", "Bending stress.", "MPa", "f_b", intermediate=True),
        ),
        formulas=(
            "M_n = M_yc·(1 − δ), M_yc = F_y·S_x",
            "δ = 0.064·M_yc·L_b/(A_o·E)·√(Σ(b/t)/I_y)",
            "A_o = (b + t_w)·(D + t_f), Σ(b/t) = 2·(b/t_f + D/t_w), J = 4·A_o²/Σ(b/t)",
            "D/t_w ≤ 1.25·√(E/f_a)",
            "b/t_f ≤ 1.06·√(E/(f_a + f_b))",
            "b_o/t_f ≤ 0.41·√(E/(f_a + f_b)) ≤ 12",
        ),
        assumptions=(
            "The box is doubly symmetric and of one steel, without longitudinal stiffeners.",
            "The moment is uniform between the braces.",
            "Local buckling of the plates does not govern. The arch rib limits show whether that holds.",
        ),
        limitations=(
            "Box girders of bridges during construction need other rules. See mechanical/G-5405.",
            "The method is stopped where more than half of the yield moment is lost, because the formula then leaves the inelastic range.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(
            fhwa("behavior", "5.5.3 (equations 5.5.3-1 to 5.5.3-4) and 5.2.4.6 (equations 5.2.4-18 to 5.2.4-21)"),
        ),
        related=(
            "mechanical/G-7199",
            "mechanical/G-5405",
        ),
        formula=_formula,
    )
)
