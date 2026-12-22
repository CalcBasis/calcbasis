"""mechanical/G-3108 — section class and moment capacity with the effective plastic modulus, Hong Kong steel code 7.5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g1202_box_section_properties import properties as box_properties
from .g1311_european_hollow_sections import corner_radii

CALC_ID = "mechanical/G-3108"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SECTIONS = ("rolled_i", "welded_i", "hot_finished_rhs", "cold_formed_rhs", "chs")

HK = Source(
    title="Code of Practice for the Structural Use of Steel 2011 (2023 Edition), Buildings Department, Hong Kong",
    publisher="Buildings Department, HKSAR Government",
    license_status="method_cited",
    section="figure 7.1; tables 7.1 and 7.2; 7.5 (7.7) to (7.12); 7.7 (7.13); 8.2.2.1 (8.2) to (8.6)",
    note="Read from the PDF of the Buildings Department on 2026-12-22, formulas checked on the page images. Method "
    "cited; text not reproduced.",
)
GEOMETRY = Source(
    title="Section moduli of I shapes, rounded rectangular tubes and circular tubes, own derivation",
    license_status="own_derivation",
    note="Exact geometry with circular fillets. Tube corner radii as in mechanical/G-1311.",
)

# fillet between a web and a flange: area/r², centroid from the corner/r, own second moment/r⁴
_AREA = 1.0 - math.pi / 4.0
_CENTROID = (10.0 - 3.0 * math.pi) / (12.0 - 3.0 * math.pi)
_INERTIA = 1.0 / 3.0 - math.pi / 16.0 - 1.0 / (9.0 * (4.0 - math.pi))


def _i_moduli(h, b, tf, tw, r, major):
    """(Z, S) of an I shape with fillets."""
    clear = h - 2.0 * tf
    a, c, own = _AREA * r * r, _CENTROID * r, _INERTIA * r**4
    if major:
        arm = clear / 2.0 - c
        inertia = (b * h**3 - (b - tw) * clear**3) / 12.0 + 4.0 * (own + a * arm * arm)
        return 2.0 * inertia / h, b * tf * (h - tf) + tw * clear * clear / 4.0 + 4.0 * a * arm
    arm = tw / 2.0 + c
    inertia = (2.0 * tf * b**3 + clear * tw**3) / 12.0 + 4.0 * (own + a * arm * arm)
    return 2.0 * inertia / b, tf * b * b / 2.0 + clear * tw * tw / 4.0 + 4.0 * a * arm


def _share(ratio, compact, semi, power=1.0):
    """Part of S − Z that may be used; 1 at the class 2 limit and 0 at the class 3 limit."""
    value = ((semi / ratio) ** power - 1.0) / ((semi / compact) ** power - 1.0)
    return min(1.0, max(0.0, value))


def _class(ratio, limits):
    return 1.0 + sum(ratio > limit * (1.0 + 1e-12) for limit in limits)


def _refuse(text, hint):
    raise CalcError("out_of_scope", f"{CALC_ID}: {text} No result is returned.", hint=hint)


def _formula(v, ctx):
    kind, d, t, py = v["section"], v["depth"], v["web_thickness"], v["design_strength"]
    eps = math.sqrt(275.0 / py)
    major = v["axis"] == "major"
    missing = [k for k in (("width",) if kind != "chs" else ()) if v[k] is None]
    if kind.endswith("_i") and v["flange_thickness"] is None:
        missing.append("flange_thickness")
    if missing:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: this section needs {' and '.join(missing)}. No result is returned.",
            hint="Only a circular tube is described by depth and web_thickness alone.",
        )
    parts = []  # (ratio, limits of classes 1 to 3)
    if kind == "chs":
        if 2.0 * t >= d:
            _refuse("The wall leaves no bore.", "Check the diameter and the wall thickness.")
        inside = d - 2.0 * t
        z, s = math.pi * (d**4 - inside**4) / (32.0 * d), (d**3 - inside**3) / 6.0
        parts.append((d / t, tuple(k * eps**2 for k in (40.0, 50.0, 140.0))))
        share = min(1.0, max(0.0, 1.45 * (math.sqrt(140.0 * t / d) * eps - 1.0)))
    elif kind.endswith("_i"):
        b, tf, rolled = v["width"], v["flange_thickness"], kind == "rolled_i"
        r = v["root_radius"] or 0.0
        if r > 0.0 and not rolled:
            _refuse("A welded section has no rolled fillets.", "Leave root_radius out, or choose rolled_i.")
        web = d - 2.0 * tf - 2.0 * r
        if web <= 0.0 or t + 2.0 * r >= b:
            _refuse("The flanges, web and fillets do not fit together.", "Check the dimensions.")
        z, s = _i_moduli(d, b, tf, t, r, major)
        flange = (b if rolled else b - t) / (2.0 * tf)
        limits = tuple(k * eps for k in ((9.0, 10.0, 15.0) if rolled else (8.0, 9.0, 13.0)))
        parts.append((flange, limits))
        share = _share(flange, *limits[1:])
        if major:
            webs = tuple(k * eps for k in (80.0, 100.0, 120.0))
            parts.append((web / t, webs))
            share = min(share, _share(web / t, *webs[1:], power=2.0))
            if web / t > (70.0 if rolled else 62.0) * eps:
                ctx.warn("web_shear_buckling", "The web is slender enough that shear buckling must be checked (8.4.6).")
    else:
        hot = kind == "hot_finished_rhs"
        # the sides parallel to the load are the webs
        deep, wide = (d, v["width"]) if major else (v["width"], d)
        ro, ri = corner_radii("hot_finished" if hot else "cold_formed", t)
        n = 3.0 if hot else 5.0
        flange, web = wide / t - n, deep / t - n
        if min(flange, web) <= 0.0 or 2.0 * ro > min(deep, wide):
            _refuse("The wall is too thick for this tube.", "Check the dimensions and the wall thickness.")
        p = box_properties(deep, wide, t, t, ro, ri)
        z, s = 2.0 * p["moment_of_inertia_x"] / deep, p["plastic_modulus_x"]
        f1, f2, f3, c1, c2 = (28.0, 32.0, 40.0, 80.0, 62.0) if hot else (26.0, 28.0, 35.0, 72.0, 54.0)
        limits = (min(f1 * eps, c1 * eps - web), min(f2 * eps, c2 * eps - 0.5 * web), f3 * eps)
        webs = tuple(k * eps for k in ((64.0, 80.0, 120.0) if hot else (56.0, 70.0, 105.0)))
        parts += [(flange, limits), (web, webs)]
        if _class(web, webs) == 4.0:
            share = 0.0
        else:
            share = min(_share(flange, *limits[1:]), _share(web, *webs[1:]))
    classes = [_class(*part) for part in parts]
    section_class = max(classes)
    out = {
        "section_class": section_class,
        "flange_slenderness": parts[0][0],
        "flange_class": classes[0],
        "elastic_modulus": z / 1e3,
        "plastic_modulus": s / 1e3,
        "strength_parameter": eps,
        "elastic_capacity": py * z / 1e6,
    }
    if len(parts) > 1:
        out["web_slenderness"], out["web_class"] = parts[1][0], classes[1]
    if section_class <= 2.0:
        modulus = min(s, 1.2 * z)
        if s > 1.2 * z:
            ctx.warn("limit_1_2", "The capacity is limited to 1.2·p_y·Z.")
    elif section_class == 3.0:
        modulus = min(z + (s - z) * share, 1.2 * z)
        out["plastic_share"] = share
    else:
        if py > 460.0:
            _refuse(
                "The code does not allow a class 4 section in steel above 460 MPa.",
                "Use thicker plates or a steel of lower strength.",
            )
        factor = min((limits3[2] / ratio) ** 2 for ratio, limits3 in parts if ratio > limits3[2])
        modulus = z * factor
        out["reduced_strength"] = factor * py
        ctx.warn("slender_section", "Class 4: the design strength is reduced by (7.13), which can be conservative.")
    out["effective_modulus"] = modulus / 1e3
    out["moment_capacity"] = py * modulus / 1e6
    out["gain_over_elastic"] = modulus / z
    if v["design_moment"] is not None:
        out["utilization"] = v["design_moment"] / out["moment_capacity"]
        if out["utilization"] > 1.0:
            ctx.warn("capacity_exceeded", f"The moment is {out['utilization']:.2f} times the capacity.")
    return out


def _mm(name, text, symbol, required=False):
    return Param(name, text, unit="mm", symbol=symbol, required=required, **_POS)


register(
    Calculation(
        id=CALC_ID,
        name="Moment capacity of semi-compact sections with effective plastic modulus (Hong Kong steel code)",
        version="1.0.0",
        summary=(
            "Classifies an I section, rectangular or circular tube in bending by the Hong Kong steel code and gives the "
            "moment capacity. For class 3 it uses the effective plastic modulus between the elastic and plastic modulus."
        ),
        keywords=(
            "effective plastic modulus",
            "semi-compact section moment capacity",
            "class 3 section elasto-plastic bending",
            "Seff section classification Hong Kong",
            "BS 5950 style section class",
            "半厚实截面 有效塑性模量",
            "3 类截面 弹塑性 受弯承载力",
            "香港钢结构守则 截面分类",
        ),
        inputs=(
            Param("section", "Type of section.", kind="choice", choices=SECTIONS),
            Param(
                "axis",
                "Axis of bending: major (load along the depth) or minor. No effect for a circular tube.",
                kind="choice",
                choices=("major", "minor"),
                default="major",
                default_reason="Beams are normally bent about the strong axis.",
            ),
            _mm("depth", "Overall depth, or outside diameter.", "D", True),
            _mm("width", "Overall width.", "B"),
            _mm("web_thickness", "Web thickness, or wall thickness of a tube.", "t", True),
            _mm("flange_thickness", "Flange thickness of an I section.", "T"),
            _mm("root_radius", "Fillet radius of a rolled I section. Left out: no fillet.", "r"),
            Param(
                "design_strength",
                "Design strength of the steel, for example 355 MPa for S355 up to 16 mm (table 3.2).",
                unit="MPa",
                symbol="p_y",
                hard_max=690.0,
                **_POS,
            ),
            Param("design_moment", "Design moment.", unit="kN*m", symbol="M", required=False, **_POS),
        ),
        outputs=(
            Output("moment_capacity", "Moment capacity for low shear.", "kN*m", "M_c"),
            Output("utilization", "Design moment over capacity.", "1", "U"),
            Output("section_class", "Class of the section, 1 to 4.", "1"),
            Output("effective_modulus", "Modulus used with p_y.", "cm^3", "S_eff"),
            Output("elastic_modulus", "Elastic modulus.", "cm^3", "Z"),
            Output("plastic_modulus", "Plastic modulus.", "cm^3", "S"),
            Output("elastic_capacity", "p_y·Z, the simple value for class 3.", "kN*m", "M_el"),
            Output("gain_over_elastic", "Capacity over p_y·Z.", "1"),
            Output("reduced_strength", "Reduced design strength of a class 4 section.", "MPa", "p_yr"),
            Output("flange_slenderness", "b/T, b/t or D/t.", "1", "b/T"),
            Output("flange_class", "Class of the flange, or of the circular wall.", "1"),
            Output("web_slenderness", "d/t of the web.", "1", "d/t"),
            Output("web_class", "Class of the web.", "1"),
            Output("strength_parameter", "√(275/p_y).", "1", "ε", intermediate=True),
            Output("plastic_share", "Part of S − Z that a class 3 section may use.", "1", "k", intermediate=True),
        ),
        formulas=(
            "M_c = p_y·S ≤ 1.2·p_y·Z (class 1, 2)",
            "M_c = p_y·S_eff, S_eff = Z + k·(S − Z) (class 3)",
            "k = min(((β_3w/(d/t))² − 1)/((β_3w/β_2w)² − 1), (β_3f/(b/T) − 1)/(β_3f/β_2f − 1)) (I, major axis)",
            "k = min((β_3w/(d/t) − 1)/(β_3w/β_2w − 1), (β_3f/(b/t) − 1)/(β_3f/β_2f − 1)) (rectangular tube)",
            "k = 1.45·(ε·√(140/(D/t)) − 1) (circular tube)",
            "M_c = (β_3/β)²·p_y·Z (class 4)",
        ),
        assumptions=(
            "Fully restrained beam, no axial force, shear not above 0.6 of the shear capacity.",
            "k is kept between 0 and 1. For an I section about the minor axis only the flange counts.",
        ),
        limitations=(
            "I sections with equal flanges only.",
            "The limit 1.2·p_y·Z is written in the code for class 1 and 2. It is applied to class 3 as well.",
            "Not a Eurocode method. EN 1993-1-1:2022 has its own rule for class 3, which was not read.",
            "Lateral-torsional buckling is not included; see mechanical/G-4609.",
        ),
        sources=(HK, GEOMETRY),
        related=("mechanical/G-3101", "mechanical/G-4609", "mechanical/G-1311", "mechanical/G-1403"),
        formula=_formula,
    )
)
