"""mechanical/G-7671 — ductility capacity of a steel substructure member limited by local and member buckling, after FHWA-NHI-15-004, 6.5."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7671"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

# Multiples of √(E/F_y): ductile members, essentially elastic components
_FLAT = {
    "i_flange": (0.30, 0.56),
    "h_pile_flange": (0.45, 0.56),
    "angle_or_tee_flange": (0.30, 0.45),
    "tee_stem": (0.30, 0.75),
    "rectangular_tube_wall": (0.64, 1.40),
    "perforated_cover_plate": (0.88, 1.86),
    "laced_stiffened": (0.64, 1.49),
    "other_stiffened": (0.88, 1.49),
}


def _limits(element, fy, modulus, axial, factor):
    if element == "round_tube":
        return 0.044 * modulus / fy, 0.09 * modulus / fy
    root = sqrt(modulus / fy)
    if element == "web":
        elastic = 5.70 * root * (1.0 - 0.74 * axial)
        if axial <= 0.125:
            return 3.14 * root * (1.0 - 1.54 * axial), elastic
        return root * max(1.12 * (2.33 - axial), 1.49), elastic
    if element == "longitudinally_stiffened_plate":
        root *= sqrt(factor)
        return 0.44 * root, 0.66 * root
    ductile, elastic = _FLAT[element]
    return ductile * root, elastic * root


def _between(x, low, high, top):
    if x <= low:
        return top
    if x >= high:
        return 1.0
    return top - (top - 1.0) * (x - low) / (high - low)


def _formula(v, ctx):
    element, axial, factor = v["element"], v["axial_ratio"], v["buckling_coefficient"]
    if element == "web" and axial is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a web needs its axial load ratio. No result is returned.",
            hint="Give axial_ratio, or 0 for pure bending.",
        )
    if element == "longitudinally_stiffened_plate" and factor is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a stiffened plate needs its buckling coefficient. No result is returned.",
            hint="Give buckling_coefficient.",
        )
    fy, modulus = v["yield_strength"], v["elastic_modulus"]
    ratio = v["width"] / v["thickness"]
    ductile, elastic = _limits(element, fy, modulus, axial, factor)
    local = _between(ratio, ductile, elastic, 6.0)
    out = {
        "width_ratio": ratio,
        "ductile_limit": ductile,
        "elastic_limit": elastic,
        "limit_use": ratio / ductile,
        "local_ductility": local,
        "greatest_width": ductile * v["thickness"],
    }
    if ratio > elastic:
        ctx.warn("slender_element", "The element buckles before or as it yields. Take no ductility from it.")
    elif ratio > ductile:
        ctx.warn(
            "limited_ductility",
            "Above the limit for ductile members: the ductility comes from a straight line between the two limits.",
        )
    governing = local
    slender = v["member_slenderness"]
    if slender is not None:
        value = (slender / pi) ** 2 * fy / modulus
        member = _between(value, 1.0, 2.25, 3.0 if v["member_role"] == "essential" else 4.0)
        governing = min(local, member)
        out |= {"slenderness_parameter": value, "member_ductility": member}
        if value >= 2.25:
            ctx.warn(
                "elastic_member_buckling",
                "The member buckles in the elastic range and has no ductility in compression.",
            )
    out["governing_ductility"] = governing
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel bridge substructure: ductility capacity from local and member buckling",
        version="1.0.0",
        summary="Seismic width to thickness limits of a steel pier element and the ductility that local buckling and buckling of the whole member allow.",
        keywords=(
            "ductility capacity steel pier local buckling",
            "seismic width to thickness limit steel bridge column",
            "post-buckling ductility steel brace slenderness",
            "ductile member limit essentially elastic component",
            "钢桥墩 延性能力 局部屈曲",
            "桥梁抗震 钢构件 宽厚比限值 延性",
            "钢支撑 压屈后延性",
        ),
        inputs=(
            Param(
                "element",
                "Element: flange of an I-section, flange of an H-pile, leg of an angle or flange of a tee, stem of a tee, wall of a rectangular tube, perforated cover plate, other element held along two edges (laced or not), web in bending, plate with longitudinal stiffeners, or round tube.",
                kind="choice",
                choices=(
                    "i_flange",
                    "h_pile_flange",
                    "angle_or_tee_flange",
                    "tee_stem",
                    "rectangular_tube_wall",
                    "perforated_cover_plate",
                    "laced_stiffened",
                    "other_stiffened",
                    "web",
                    "longitudinally_stiffened_plate",
                    "round_tube",
                ),
            ),
            Param(
                "width",
                "Width of the element as the specification defines it, or the diameter of a round tube.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param("thickness", "Thickness of the element.", unit="mm", symbol="t", **_POS),
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="Structural steel.",
                **_POS,
            ),
            Param(
                "axial_ratio",
                "Web only: factored axial load over φ_b times the yield load of the section.",
                unit="1",
                symbol="p",
                required=False,
                hard_min=0.0,
                hard_max=0.9,
            ),
            Param(
                "buckling_coefficient",
                "Plate with longitudinal stiffeners only: plate buckling coefficient.",
                unit="1",
                symbol="k",
                required=False,
                hard_max=4.0,
                **_POS,
            ),
            Param(
                "member_slenderness",
                "Effective length over the radius of gyration of the member. Leave out for a member in bending only.",
                unit="1",
                symbol="λ_m",
                required=False,
                hard_max=300.0,
                **_POS,
            ),
            Param(
                "member_role",
                "'essential' for a member that the bridge cannot do without.",
                kind="choice",
                choices=("ordinary", "essential"),
                default="essential",
                default_reason="The lower ductility.",
            ),
        ),
        outputs=(
            Output("width_ratio", "Width to thickness ratio.", "1", "b/t"),
            Output("ductile_limit", "Limit for ductile members.", "1", "λ_p"),
            Output("elastic_limit", "Limit for essentially elastic components.", "1", "λ_r"),
            Output("limit_use", "Ratio over the limit for ductile members.", "1", "η"),
            Output("greatest_width", "Greatest width for a ductile member.", "mm", "b_max"),
            Output("local_ductility", "Ductility that local buckling allows.", "1", "μ_l"),
            Output("governing_ductility", "Lower of the two ductilities.", "1", "μ_g"),
            Output("member_ductility", "Post-buckling ductility of the member.", "1", "μ_m"),
            Output("slenderness_parameter", "Slenderness parameter of the member.", "1", "λ", intermediate=True),
        ),
        formulas=(
            "λ_p = k_p·√(E/F_y); λ_r = k_r·√(E/F_y)",
            "web, p ≤ 0.125: λ_p = 3.14·√(E/F_y)·(1 − 1.54·p)",
            "web, p > 0.125: λ_p = max(1.12·(2.33 − p); 1.49)·√(E/F_y)",
            "web: λ_r = 5.70·√(E/F_y)·(1 − 0.74·p)",
            "stiffened plate: λ_p = 0.44·√(k·E/F_y); λ_r = 0.66·√(k·E/F_y)",
            "round tube: λ_p = 0.044·E/F_y; λ_r = 0.09·E/F_y",
            "μ_l = 6 up to λ_p, 1 from λ_r on, linear between",
            "λ = λ_m²·F_y/(π²·E)",
            "μ_m = 3 (essential) or 4 up to λ = 1, 1 from 2.25 on, linear between",
            "μ_g = min(μ_l; μ_m)",
        ),
        assumptions=(
            "The connections are stronger than the member, so that no weld, bolt or net section breaks first.",
            "The ductility of a section and of a member is read directly from its slenderness.",
        ),
        limitations=(
            "The ductility of the member is not the displacement ductility of the pier. A pushover analysis links the two.",
            "Effects of axial load on the flanges, lateral torsional buckling and low cycle fatigue are not covered.",
            "The limits use the specified yield strength, without the factor for the expected strength of newer building codes.",
            "Based on limited test results. The manual states no pushover limits for steel, so use the result for screening and preliminary design.",
        ),
        sources=(
            fhwa(
                "bridge_seismic",
                "6.5.2 and 6.5.3",
                "Table 6-5 and Equations 6-30 to 6-32, with the ductilities stated in the text.",
            ),
        ),
        related=(
            "mechanical/G-1407",
            "mechanical/G-8507",
            "mechanical/G-7668",
        ),
        formula=_formula,
    )
)
