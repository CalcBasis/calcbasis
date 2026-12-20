"""mechanical/G-7402 — classification and effective width of stainless steel elements, EN 1993-1-4 5.2."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7402"
ELEMENTS = ("internal", "outstand", "angle", "tube")
LOADINGS = ("compression", "bending", "bending_and_compression", "tip_in_compression", "tip_in_tension")
FORMING = ("cold_formed", "welded")
# limits on c/t in units of ε (table 5.2)
INTERNAL = {"bending": (56.0, 58.2, 74.8), "compression": (25.7, 26.7, 30.7)}
OUTSTAND = {"cold_formed": (10.0, 10.4, 11.9, 18.1), "welded": (9.0, 9.4, 11.0, 16.7)}
TUBE = {"bending": (50.0, 70.0, 280.0), "compression": (50.0, 70.0, 90.0)}
# k_σ of EN 1993-1-5 tables 4.1 and 4.2 for the pure cases
K_SIGMA = {("internal", "compression"): 4.0, ("internal", "bending"): 23.9, ("outstand", "compression"): 0.43}
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_4 = Source(
    title="EN 1993-1-4, Eurocode 3: Design of steel structures — Part 1-4: Supplementary rules for stainless steels",
    publisher="CEN",
    license_status="method_cited",
    section="5.2.1 to 5.2.3, table 5.2 and expressions (5.1) to (5.3) (2006 edition)",
    note="ε = √(235/f_y · E/210000). Internal parts, class 1/2/3: bending c/t ≤ 56.0ε/58.2ε/74.8ε, compression "
    "25.7ε/26.7ε/30.7ε; bending and compression 308ε/(13α − 1) and 320ε/(13α − 1) for α > 0.5, 28ε/α and "
    "29.1ε/α for α ≤ 0.5, class 3 15.3ε√k_σ. Outstand flanges, cold-formed/welded: compression 10ε/9ε, "
    "10.4ε/9.4ε, 11.9ε/11ε; tip in compression divide by α, tip in tension by α√α; class 3 18.1ε√k_σ/16.7ε√k_σ. "
    "Angles class 3: h/t ≤ 11.9ε and (b + h)/2t ≤ 9.1ε. Tubes: bending d/t ≤ 50ε², 70ε², 280ε²; compression "
    "50ε², 70ε², 90ε². Overall b/t and h/t ≤ 400 (75 where visible distortion matters). Class 4 reduction: "
    "ρ = 0.772/λ̄_p − 0.125/λ̄_p² internal (5.1), 1/λ̄_p − 0.231/λ̄_p² cold-formed outstand (5.2), "
    "1/λ̄_p − 0.242/λ̄_p² welded outstand (5.3), ρ ≤ 1, λ̄_p = (b̄/t)/(28.4ε√k_σ). Method cited; text not "
    "reproduced. Checked against a public copy of EN 1993-1-4:2006 (PDF pages 14 to 19) on 2026-12-20.",
)
EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Part 1-5: Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="Tables 4.1 and 4.2 (2006 edition)",
    note="Default k_σ for the pure cases: 4.0 for an internal element in uniform compression (ψ = 1), 23.9 in "
    "pure bending (ψ = −1), 0.43 for an outstand in uniform compression. Same reading as G-5004 and G-5005.",
)


def _cls(ratio: float, limits: tuple[float, ...]) -> int:
    for i, lim in enumerate(limits):
        if ratio <= lim:
            return i + 1
    return 4


def _formula(v, ctx):
    element, loading, forming = v["element"], v["loading"], v["forming"]
    if element not in ELEMENTS or loading not in LOADINGS or forming not in FORMING:
        raise CalcError("invalid_value", "element, loading or forming is not one of the listed values.", hint="")
    fy, e, t, c = v["yield_strength"], v["elastic_modulus"], v["thickness"], v["width"]
    eps = math.sqrt(235.0 / fy * e / 210000.0)
    ratio = c / t
    if element != "tube" and ratio > 400.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: c/t = {ratio:.0f} exceeds the overall limit 400 of 5.2.1. "
            "No result is returned.",
            hint="Thicken the element or add a stiffener.",
        )
    if element != "tube" and ratio > 75.0:
        ctx.warn("visible_distortion", "b/t above 75: flat parts may show visible distortion in service (5.2.1(2)).")
    alpha, ks = v["compression_fraction"], v["buckling_factor"]
    out: dict[str, float] = {"epsilon": eps, "width_to_thickness": ratio}

    def need(name, value):
        if value is None:
            raise CalcError("missing_input", f"{element} under {loading} needs {name}.", hint="See table 5.2.")
        return value

    if element == "internal":
        if loading in INTERNAL:
            lims = tuple(k * eps for k in INTERNAL[loading])
            ks = ks if ks is not None else K_SIGMA[("internal", loading)]
        elif loading == "bending_and_compression":
            a = need("compression_fraction", alpha)
            k = need("buckling_factor", ks)
            l1 = 308.0 * eps / (13.0 * a - 1.0) if a > 0.5 else 28.0 * eps / a
            l2 = 320.0 * eps / (13.0 * a - 1.0) if a > 0.5 else 29.1 * eps / a
            lims = (l1, l2, 15.3 * eps * math.sqrt(k))
        else:
            raise CalcError("invalid_value", "Internal parts take compression, bending or bending_and_compression.",
                            hint="")  # fmt: skip
    elif element == "outstand":
        c1, c2, c3, c3k = OUTSTAND[forming]
        if loading == "compression":
            lims = (c1 * eps, c2 * eps, c3 * eps)
            ks = ks if ks is not None else K_SIGMA[("outstand", "compression")]
        elif loading in ("tip_in_compression", "tip_in_tension"):
            a = need("compression_fraction", alpha)
            k = need("buckling_factor", ks)
            div = a if loading == "tip_in_compression" else a * math.sqrt(a)
            lims = (c1 * eps / div, c2 * eps / div, c3k * eps * math.sqrt(k))
        else:
            raise CalcError("invalid_value", "Outstands take compression, tip_in_compression or tip_in_tension.",
                            hint="")  # fmt: skip
    elif element == "angle":
        if loading != "compression":
            raise CalcError("invalid_value", "Table 5.2 gives angle limits for compression only.", hint="")
        b = need("other_leg_width", v["other_leg_width"])
        both = (b + c) / (2.0 * t)
        out["mean_leg_ratio"] = both
        cls = 3 if (ratio <= 11.9 * eps and both <= 9.1 * eps) else 4
        out["section_class"] = float(cls)
        out["class_3_limit"] = 11.9 * eps
        ctx.warn("angle_class_3_only", "Table 5.2 gives only the class 3 limit for angles; see also outstand flanges.")
        return out
    else:
        if loading not in TUBE:
            raise CalcError("invalid_value", "Tubes take compression or bending.", hint="")
        lims = tuple(k * eps**2 for k in TUBE[loading])
        if loading == "bending" and c > 240.0 and ratio > 280.0 * eps**2:
            ctx.warn("see_en_1993_1_6", "d > 240 mm and d/t > 280ε²: see EN 1993-1-6.")
    cls = _cls(ratio, lims)
    out.update({"section_class": float(cls), "class_1_limit": lims[0], "class_2_limit": lims[1],
                "class_3_limit": lims[2]})  # fmt: skip
    if cls == 4 and element in ("internal", "outstand"):
        if ks is None:
            raise CalcError("missing_input", "A class 4 element needs buckling_factor k_σ for ρ.", hint="")
        lam = ratio / (28.4 * eps * math.sqrt(ks))
        if element == "internal":
            rho = 0.772 / lam - 0.125 / lam**2
        elif forming == "cold_formed":
            rho = 1.0 / lam - 0.231 / lam**2
        else:
            rho = 1.0 / lam - 0.242 / lam**2
        rho = min(rho, 1.0)
        out.update({"plate_slenderness": lam, "reduction_factor": rho, "effective_width": rho * c,
                    "buckling_factor": ks})  # fmt: skip
    elif cls == 4:
        ctx.warn("class_4_tube", "Class 4 tube: see EN 1993-1-6.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Classification and effective width of stainless steel elements (EN 1993-1-4 5.2)",
        version="1.0.0",
        summary=(
            "Class of a compression part of a stainless steel section by EN 1993-1-4 table 5.2, internal parts, "
            "cold-formed or welded outstands, angles and tubes, with ε = √(235/f_y · E/210000), and for class 4 "
            "internal and outstand elements the reduction factor ρ of expressions (5.1) to (5.3)."
        ),
        keywords=(
            "EN 1993-1-4",
            "stainless steel",
            "cross-section classification",
            "width-to-thickness ratio",
            "class 4",
            "effective width",
            "reduction factor rho",
            "local buckling",
            "table 5.2",
            "欧标",
            "不锈钢",
            "截面分类",
            "宽厚比",
            "有效宽度",
        ),
        inputs=(
            Param(
                "element",
                "internal, outstand, angle (equal or unequal leg, compression) or tube (CHS).",
                kind="choice",
                choices=ELEMENTS,
            ),
            Param(
                "loading",
                "compression or bending; bending_and_compression (internal); tip_in_compression or "
                "tip_in_tension (outstand).",
                kind="choice",
                choices=LOADINGS,
            ),
            Param(
                "forming",
                "cold_formed or welded (outstands).",
                kind="choice",
                choices=FORMING,
                default="cold_formed",
                default_reason="most stainless sections are cold-formed",
            ),
            Param(
                "width",
                "Width c (internal, outstand), leg h (angle) or diameter d (tube).",
                unit="mm",
                symbol="c",
                **_POS,
            ),
            Param("thickness", "Thickness t.", unit="mm", symbol="t", **_POS),
            Param(
                "yield_strength",
                "0.2% proof strength f_y.",
                unit="MPa",
                symbol="f_y",
                soft_min=170.0,
                soft_max=650.0,
                range_reason="Table 2.1 of EN 1993-1-4 runs from about 180 to 480 MPa.",
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity E (2.1.3).",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="EN 1993-1-4 2.1.3 value for austenitic and duplex grades",
                **_POS,
            ),
            Param(
                "compression_fraction",
                "α, the part of c in compression (combined loading).",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "buckling_factor",
                "k_σ from EN 1993-1-5 tables 4.1 and 4.2; defaults for pure compression or bending.",
                symbol="k_σ",
                required=False,
                **_POS,
            ),
            Param("other_leg_width", "Other leg b of an angle.", unit="mm", symbol="b", required=False, **_POS),
        ),  # fmt: skip
        outputs=(
            Output("section_class", "Class 1 to 4.", "1"),
            Output("reduction_factor", "ρ for a class 4 element.", "1", "ρ"),
            Output("effective_width", "ρ·c.", "mm", "c_eff"),
            Output("epsilon", "ε = √(235/f_y · E/210000).", "1", "ε", intermediate=True),
            Output("width_to_thickness", "c/t, h/t or d/t.", "1", intermediate=True),
            Output("class_1_limit", "Class 1 limit.", "1", intermediate=True),
            Output("class_2_limit", "Class 2 limit.", "1", intermediate=True),
            Output("class_3_limit", "Class 3 limit.", "1", intermediate=True),
            Output("plate_slenderness", "λ̄_p = (c/t)/(28.4ε√k_σ).", "1", "λ̄_p", intermediate=True),
            Output("buckling_factor", "k_σ used.", "1", "k_σ", intermediate=True),
            Output("mean_leg_ratio", "(b + h)/2t for angles.", "1", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "ε = √(235/f_y · E/210000)",
            "Internal: bending 56.0ε, 58.2ε, 74.8ε; compression 25.7ε, 26.7ε, 30.7ε",
            "Internal combined, α > 0.5: 308ε/(13α − 1), 320ε/(13α − 1)",
            "Internal combined, α ≤ 0.5: 28ε/α, 29.1ε/α; class 3: 15.3ε√k_σ",
            "Outstand compression, cold-formed: 10ε, 10.4ε, 11.9ε",
            "Outstand compression, welded: 9ε, 9.4ε, 11ε",
            "Outstand combined: tip in compression /α, tip in tension /(α√α)",
            "Outstand class 3 combined: 18.1ε√k_σ (cold-formed), 16.7ε√k_σ (welded)",
            "Angles class 3: h/t ≤ 11.9ε and (b + h)/2t ≤ 9.1ε",
            "Tubes: bending 50ε², 70ε², 280ε²; compression 50ε², 70ε², 90ε²",
            "λ̄_p = (b̄/t)/(28.4ε√k_σ)",
            "ρ = 0.772/λ̄_p − 0.125/λ̄_p² ≤ 1 (internal)   (5.1)",
            "ρ = 1/λ̄_p − 0.231/λ̄_p² ≤ 1 (cold-formed outstand)   (5.2)",
            "ρ = 1/λ̄_p − 0.242/λ̄_p² ≤ 1 (welded outstand)   (5.3)",
        ),
        assumptions=(
            "c is the flat width b̄ of 5.2.3 (h − 2t or b − 2t may be used for RHS).",
            "Default k_σ: 4.0 internal compression, 23.9 internal bending, 0.43 outstand compression.",
        ),
        limitations=(
            "The distribution of b_eff over the element (EN 1993-1-5 tables 4.1 and 4.2) is left to the user.",
            "Class 4 tubes are referred to EN 1993-1-6.",
        ),
        sources=(EN_1993_1_4, EN_1993_1_5),
        related=("mechanical/G-1401", "mechanical/G-7403", "mechanical/G-7404"),
        formula=_formula,
    )
)
