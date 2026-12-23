"""mechanical/G-7186 — transverse stiffener of a plate girder web, AASHTO LRFD 6.10.11.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7186"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    d, tw, spacing, bt, tp = (
        v["web_depth"],
        v["web_thickness"],
        v["stiffener_spacing"],
        v["stiffener_width"],
        v["stiffener_thickness"],
    )
    fyw, fys, e = v["web_yield_strength"], v["stiffener_yield_strength"], v["elastic_modulus"]
    given = [v[n] is not None for n in ("shear_force", "buckling_resistance", "shear_resistance")]
    if any(given) and not all(given):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: shear_force, buckling_resistance and shear_resistance go together. No result is returned.",
            hint="Take the resistances from mechanical/G-7182, or leave out all three for a web without tension field.",
        )
    min_width = max(50.8 + d / 30.0, v["flange_width"] / 4.0)
    j = max(2.5 / (spacing / d) ** 2 - 2.0, 0.5)
    first = min(spacing, d) * tw**3 * j
    fcrs = min(0.31 * e / (bt / tp) ** 2, fys)
    rho_t = max(fyw / fcrs, 1.0)
    second = d**4 * rho_t**1.3 / 40.0 * (fyw / e) ** 1.5
    weight = 0.0
    if all(given):
        vcr, vn = v["buckling_resistance"], v["shear_resistance"]
        if vn <= vcr:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: shear_resistance is not above buckling_resistance. No result is returned.",
                hint="Leave out the three shear values for a web without tension field.",
            )
        weight = max((v["shear_force"] - vcr) / (vn - vcr), 0.0)
        if weight > 1.0:
            ctx.warn("web_overstressed", "The shear is above the resistance of the web panel.")
            weight = 1.0
        required = first + (second - first) * weight if second > first else second
    else:
        required = min(first, second)
    if v["arrangement"] == "single":
        provided = tp * bt**3 / 3.0
    else:
        provided = tp * ((2.0 * bt + tw) ** 3 - tw**3) / 12.0
    use = max(min_width / bt, bt / (16.0 * tp), required / provided)
    if use > 1.0:
        ctx.warn("stiffener_too_small", "The width, the thickness or the stiffness of the stiffener is not enough.")
    return {
        "utilisation": use,
        "required_inertia": required / 1e4,
        "provided_inertia": provided / 1e4,
        "minimum_width": min_width,
        "minimum_thickness": bt / 16.0,
        "inertia_for_buckling": first / 1e4,
        "inertia_for_tension_field": second / 1e4,
        "tension_field_share": weight,
        "stiffness_parameter": j,
        "local_buckling_stress": fcrs,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Transverse web stiffener of a bridge girder (AASHTO LRFD)",
        version="1.0.0",
        summary="Width, thickness and moment of inertia of a transverse stiffener on the web of a steel plate girder, with or without tension field in the next panels.",
        keywords=(
            "AASHTO 6.10.11.1 transverse stiffener",
            "intermediate stiffener moment of inertia bridge girder",
            "web stiffener size plate girder tension field",
            "projecting width stiffener bridge",
            "桥梁钢板梁 横向加劲肋 惯性矩 AASHTO",
            "中间加劲肋 刚度 拉力场",
            "加劲肋 外伸宽度 桥梁",
        ),
        inputs=(
            Param("web_depth", "Web depth.", unit="mm", symbol="D", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="F_yw", **_POS),
            Param(
                "stiffener_spacing",
                "Smaller of the panel widths next to the stiffener.",
                unit="mm",
                symbol="d_o",
                **_POS,
            ),
            Param("stiffener_width", "Width of one projecting plate.", unit="mm", symbol="b_t", **_POS),
            Param("stiffener_thickness", "Thickness of the plate.", unit="mm", symbol="t_p", **_POS),
            Param(
                "arrangement",
                "single: plate on one side of the web. pair: plates on both sides.",
                kind="choice",
                choices=("single", "pair"),
            ),
            Param(
                "flange_width",
                "Width of the widest compression flange in the field section.",
                unit="mm",
                symbol="b_f",
                **_POS,
            ),
            Param("stiffener_yield_strength", "Yield strength of the stiffener.", unit="MPa", symbol="F_ys", **_POS),
            Param(
                "shear_force",
                "Factored shear in the panel with tension field.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
            Param(
                "buckling_resistance",
                "Factored shear buckling resistance of that panel.",
                unit="kN",
                symbol="φ_v·V_cr",
                required=False,
                **_POS,
            ),
            Param(
                "shear_resistance",
                "Factored shear resistance of that panel with tension field.",
                unit="kN",
                symbol="φ_v·V_n",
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
        ),
        outputs=(
            Output("utilisation", "Largest of the three checks: width, thickness, inertia.", "1", "U"),
            Output("required_inertia", "Required moment of inertia.", "cm^4", "I_t,req"),
            Output("provided_inertia", "Moment of inertia of the stiffener.", "cm^4", "I_t"),
            Output("minimum_width", "Smallest allowed width.", "mm", "b_t,min"),
            Output("minimum_thickness", "Smallest allowed thickness for this width.", "mm", "t_p,min"),
            Output(
                "inertia_for_buckling", "Inertia for the shear buckling resistance.", "cm^4", "I_t1", intermediate=True
            ),
            Output(
                "inertia_for_tension_field", "Inertia for the full tension field.", "cm^4", "I_t2", intermediate=True
            ),
            Output("tension_field_share", "Used share of the tension field.", "1", "ρ_w", intermediate=True),
            Output("stiffness_parameter", "Bending rigidity parameter.", "1", "J", intermediate=True),
            Output(
                "local_buckling_stress", "Local buckling stress of the stiffener.", "MPa", "F_crs", intermediate=True
            ),
        ),
        formulas=(
            "b_t ≥ 50.8 mm + D/30 and b_f/4, t_p ≥ b_t/16",
            "I_t1 = min(d_o, D)·t_w³·J, J = 2.5/(d_o/D)² − 2 ≥ 0.5",
            "I_t2 = D⁴·ρ_t^1.3/40·(F_yw/E)^1.5",
            "ρ_t = F_yw/F_crs ≥ 1, F_crs = 0.31·E/(b_t/t_p)² ≤ F_ys",
            "Without tension field: I_t,req = min(I_t1, I_t2)",
            "With tension field, I_t2 > I_t1: I_t,req = I_t1 + (I_t2 − I_t1)·ρ_w, otherwise I_t2",
            "ρ_w = (V_u − φ_v·V_cr)/(φ_v·V_n − φ_v·V_cr)",
            "Single: I_t = t_p·b_t³/3",
            "Pair: I_t = t_p·[(2·b_t + t_w)³ − t_w³]/12",
        ),
        assumptions=(
            "The inertia is taken about the face of the web for one plate, and about the middle of the web for a pair.",
            "With tension field in both panels, enter the panel that gives the larger ρ_w.",
            "The web has no longitudinal stiffener.",
        ),
        limitations=(
            "Stiffeners that connect cross-frames carry extra forces. Fatigue of their welds is not checked.",
            "The gap between the stiffener weld and the flange weld, 4 to 6 times t_w, is a detail to check on the drawing.",
            "The handbook follows the 2014 edition of AASHTO LRFD. Check the edition that your project uses.",
        ),
        sources=(fhwa("i_girder", "10.5.1 (AASHTO LRFD 6.10.11.1)"),),
        related=(
            "mechanical/G-7182",
            "mechanical/G-7187",
            "mechanical/G-5304",
        ),
        formula=_formula,
    )
)
