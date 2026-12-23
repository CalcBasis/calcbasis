"""mechanical/G-2207 — section class, semi-compact bending and bow imperfections in the second generation of Eurocode 3."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2207"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

OLD = {"bending": (72.0, 83.0, 124.0), "compression": (33.0, 38.0, 42.0)}
NEW = {"bending": (72.0, 83.0, 121.0), "compression": (28.0, 34.0, 38.0)}
FLANGE = (9.0, 10.0, 14.0)
BOW = {"elastic": (1.0 / 110.0, 1.0 / 200.0), "plastic": (1.0 / 75.0, 1.0 / 68.0)}
TWIST = {
    ("rolled", False): (250.0, 200.0),
    ("rolled", True): (200.0, 150.0),
    ("welded", False): (200.0, 150.0),
    ("welded", True): (150.0, 100.0),
}


def grade(slim, limits):
    return next((i + 1.0 for i, limit in enumerate(limits) if slim <= limit + 1e-9), 4.0)


def _formula(v, ctx):
    eps = sqrt(235.0 / v["yield_strength"])
    web, flange, load = v["web_ratio"] / eps, v["flange_ratio"] / eps, v["web_stress"]
    old = max(grade(web, OLD[load]), grade(flange, FLANGE))
    new = max(grade(web, NEW[load]), grade(flange, FLANGE))
    out = {"section_class": new, "present_class": old, "material_factor": eps}
    if new > old:
        ctx.warn("class_changes", f"The section moves from class {old:.0f} to class {new:.0f}.")
    if load == "bending" and v["plastic_modulus"] is not None and v["elastic_section_modulus"] is not None:
        plastic, elastic = v["plastic_modulus"], v["elastic_section_modulus"]
        if elastic > plastic:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the elastic modulus is above the plastic one. No result is returned.",
                hint="Check the two section moduli.",
            )
        if new == 4.0:
            ctx.warn("class_4", "The section is in class 4. Use its effective section.")
        else:
            part = max(
                (web - NEW["bending"][1]) / (NEW["bending"][2] - NEW["bending"][1]),
                (flange - FLANGE[1]) / (FLANGE[2] - FLANGE[1]),
                0.0,
            )
            modulus = plastic - (plastic - elastic) * part
            out |= {
                "interpolation": part,
                "section_modulus": modulus,
                "bending_resistance": modulus * v["yield_strength"] / 1e3 / v["gamma_m0"],
                "gain": modulus / (plastic if old <= 2.0 else elastic) - 1.0,
            }
    pick = 1 if v["verification"] == "plastic" else 0
    if v["length"] is not None:
        about_y, about_z = BOW[v["verification"]]
        if v["imperfection_y"] is not None:
            out["bow_y"] = v["imperfection_y"] / eps * about_y * v["length"]
        if v["imperfection_z"] is not None:
            out["bow_z"] = v["imperfection_z"] / eps * about_z * v["length"]
        if v["depth_to_width"] is not None:
            out["bow_twist"] = v["length"] / eps / TWIST[(v["fabrication"], v["depth_to_width"] > 2.0)][pick]
    out["sway_imperfection"] = 1.0 / (200.0 if pick else 400.0)
    if v["member_factor"] is not None:
        out["member_check"] = v["member_factor"] / v["member_limit"]
        if out["member_check"] < 1.0:
            ctx.warn(
                "member_second_order",
                f"The member factor is below {v['member_limit']:.0f}. Member buckling needs a check or a second order analysis.",
            )
    if v["sway_factor"] is not None:
        out["sway_check"] = v["sway_factor"] / 10.0
        if out["sway_check"] < 1.0:
            ctx.warn("sway_second_order", "The sway factor is below 10. Second order sway effects count.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="What changes in EN 1993-1-1:2022: section class, class 3 bending, imperfections",
        version="1.0.0",
        summary="Section class by the present and by the new Eurocode 3, bending resistance of class 3 sections between plastic and elastic, equivalent bow and sway imperfections, and the limits for second order effects in the second generation of EN 1993-1-1.",
        keywords=(
            "EN 1993-1-1:2022 changes",
            "second generation Eurocode 3",
            "new section classification limits",
            "semi-compact class 3 bending resistance",
            "Annex B M_ep,Rd",
            "bow imperfection e0 new Eurocode",
            "alpha_cr,ns 25",
            "prEN 1993-1-1:2020",
            "欧标 2022 变化",
            "新版欧标 截面分类",
            "第二代欧洲规范 初弯曲缺陷",
            "3 类截面 弹塑性受弯",
        ),
        inputs=(
            Param("yield_strength", "Yield strength.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "web_ratio",
                "Width of the web between the root radii or welds over its thickness.",
                unit="1",
                symbol="c_w/t_w",
                **_POS,
            ),
            Param(
                "flange_ratio", "Width of the flange outstand over its thickness.", unit="1", symbol="c_f/t_f", **_POS
            ),
            Param(
                "web_stress",
                "bending: web of a beam in bending about the strong axis. compression: web under uniform compression.",
                kind="choice",
                choices=("bending", "compression"),
            ),
            Param(
                "plastic_modulus",
                "Plastic section modulus about the strong axis.",
                unit="cm**3",
                symbol="W_pl",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_section_modulus",
                "Elastic section modulus about the strong axis.",
                unit="cm**3",
                symbol="W_el",
                required=False,
                **_POS,
            ),
            Param(
                "gamma_m0",
                "Partial factor of the cross-section.",
                unit="1",
                symbol="γ_M0",
                default=1.0,
                default_reason="Recommended value of EN 1993-1-1.",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param("length", "Length of the member.", unit="mm", symbol="L", required=False, **_POS),
            Param(
                "imperfection_y",
                "Imperfection factor α of the buckling curve about the strong axis.",
                unit="1",
                symbol="α_y",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "imperfection_z",
                "Imperfection factor α of the buckling curve about the weak axis.",
                unit="1",
                symbol="α_z",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "verification",
                "How the cross-section is checked after the second order analysis.",
                kind="choice",
                choices=("elastic", "plastic"),
                default="elastic",
                default_reason="Elastic check of the cross-section.",
            ),
            Param(
                "fabrication",
                "Rolled or welded I-section, for the lateral-torsional bow.",
                kind="choice",
                choices=("rolled", "welded"),
                default="rolled",
                default_reason="Rolled section.",
            ),
            Param(
                "depth_to_width",
                "Depth over width of the section, for the lateral-torsional bow.",
                unit="1",
                symbol="h/b",
                required=False,
                **_POS,
            ),
            Param(
                "member_factor",
                "Load factor to elastic buckling of the member without sway.",
                unit="1",
                symbol="α_cr,ns",
                required=False,
                **_POS,
            ),
            Param(
                "member_limit",
                "Limit for this factor.",
                unit="1",
                symbol="k_0",
                default=25.0,
                default_reason="Recommended value. Countries may choose another.",
                **_POS,
            ),
            Param(
                "sway_factor",
                "Load factor to elastic sway buckling of the frame.",
                unit="1",
                symbol="α_cr,sw",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("section_class", "Section class, new limits.", "1", "class"),
            Output("present_class", "Section class, limits of EN 1993-1-1:2005.", "1", "class,2005"),
            Output("bending_resistance", "Bending resistance with the interpolated modulus.", "kN*m", "M_ep,Rd"),
            Output("section_modulus", "Interpolated section modulus.", "cm**3", "W_ep"),
            Output("gain", "Change of the bending resistance against the present rule.", "1", "g_M"),
            Output("bow_y", "Equivalent bow imperfection about the strong axis.", "mm", "e_0,y"),
            Output("bow_z", "Equivalent bow imperfection about the weak axis.", "mm", "e_0,z"),
            Output("bow_twist", "Sideways bow for lateral-torsional buckling.", "mm", "e_0,LT"),
            Output("sway_imperfection", "Basic value of the sway imperfection.", "1", "φ_0"),
            Output(
                "member_check", "Member factor over its limit. Below 1 the member effects count.", "1", "α_cr,ns/k_0"
            ),
            Output("sway_check", "Sway factor over 10. Below 1 the sway effects count.", "1", "α_cr,sw/10"),
            Output("interpolation", "Position between the limits of class 2 and class 3.", "1", "β", intermediate=True),
            Output("material_factor", "Material factor.", "1", "ε", intermediate=True),
        ),
        formulas=(
            "ε = √(235/f_y)",
            "web in bending: 72·ε, 83·ε, 121·ε (present 124·ε)",
            "web in compression: 28·ε, 34·ε, 38·ε (present 33·ε, 38·ε, 42·ε)",
            "flange outstand: 9·ε, 10·ε, 14·ε",
            "β = max((c_w/(t_w·ε) − 83)/38; (c_f/(t_f·ε) − 10)/4; 0)",
            "W_ep = W_pl − (W_pl − W_el)·β, M_ep,Rd = W_ep·f_y/γ_M0",
            "e_0 = α/ε·β_0·L",
            "β_0 = 1/110 (y), 1/200 (z) elastic; 1/75 (y), 1/68 (z) plastic",
            "e_0,LT = β_LT·L/ε, β_LT = 1/250 to 1/100",
            "φ_0 = 1/200 (plastic), 1/400 (elastic)",
            "first order analysis: α_cr,ns ≥ k_0 and α_cr,sw ≥ 10",
        ),
        assumptions=(
            "The bending resistance is about the strong axis without axial force. The interpolation is linear between the limits of class 2 and class 3, for the web and for the flange.",
            "The larger of the two positions governs.",
        ),
        limitations=(
            "The values were read in an article about prEN 1993-1-1:2020. Check them with the published standard and the National Annex.",
            "A web in bending with compression needs the full classification.",
            "The sway imperfection still needs the factors for height and number of columns.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="M. Knobloch, A. Bureau, U. Kuhlmann, L. S. da Silva, H. H. Snijder, A. Taras and others, Structural member stability verification in the new Part 1-1 of the second generation of Eurocode 3, part 1, Steel Construction 13 (2020), no. 2",
                publisher="Ernst & Sohn, open access",
                url="https://d-nb.info/1261557409/34",
                license_status="open_license",
                section="Tables 7 to 9, equations 1 to 6, figures 6 and 7",
                note="Class limits, semi-compact sections, imperfections and limits for second order effects. Open access article (Creative Commons Attribution). Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-2201",
            "mechanical/G-3110",
            "mechanical/G-3101",
        ),
        formula=_formula,
    )
)
