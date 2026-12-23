"""mechanical/G-5016 — patch loading of a girder web by the 2024 edition of EN 1993-1-5, next to the 2006 edition."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5016"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    depth, web, wide, flange = v["web_depth"], v["web_thickness"], v["flange_width"], v["flange_thickness"]
    panel, modulus, fyw, fyf = (
        v["stiffener_spacing"],
        v["elastic_modulus"],
        v["web_yield_strength"],
        v["flange_yield_strength"],
    )
    loaded = min(v["loaded_length"], depth)
    place, inertia = v["stiffener_position"], v["stiffener_inertia"]
    if (place is None) != (inertia is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a longitudinal stiffener needs its position and its second moment of area. No result is returned.",
            hint="Enter stiffener_position and stiffener_inertia, or neither.",
        )
    factor, ratio = 6.0, 0.0
    if panel is not None:
        factor += 2.0 * (depth / panel) ** 2
    if place is not None:
        if panel is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a web with a longitudinal stiffener needs the spacing of the transverse stiffeners. No result is returned.",
                hint="Enter stiffener_spacing.",
            )
        if not 0.05 <= place / panel <= 0.3 or place / depth > 0.3:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the stiffener must be 0.05 to 0.3 times the panel length and at most 0.3 times the web depth from the loaded flange. No result is returned.",
                hint="Leave out the stiffener, or change its position.",
            )
        ratio = min(
            10.9 * inertia * 1e4 / (depth * web**3), 13.0 * (panel / depth) ** 3 + 210.0 * (0.3 - place / panel)
        )
        factor += (5.44 * place / panel - 0.21) * sqrt(ratio)
    critical = 0.9 * factor * modulus * web**3 / depth
    first = fyf * wide / (fyw * web)

    def slender(extra):
        length = loaded + 2.0 * flange * (1.0 + sqrt(first + extra))
        length = length if panel is None else min(length, panel)
        return length, sqrt(length * web * fyw / critical)

    length, lam = slender(0.0)
    phi = 0.5 * (1.0 + 0.75 * (lam - 0.5) + lam)
    chi = min(1.0, 1.0 / (phi + sqrt(phi**2 - lam)))
    gamma = v["partial_factor"]
    resist = chi * length * fyw * web / gamma / 1e3
    old_length, old_lam = slender(0.02 * (depth / flange) ** 2)
    if old_lam <= 0.5:
        old_length, old_lam = length, lam
    old = min(1.0, 0.5 / old_lam) * old_length * fyw * web / gamma / 1e3
    out = {
        "resistance": resist,
        "resistance_2006": old,
        "change": resist / old - 1.0,
        "reduction_factor": chi,
        "slenderness": lam,
        "loaded_length_effective": length,
    }
    out |= {"critical_force": critical / 1e3, "buckling_coefficient": factor, "slenderness_2006": old_lam}
    if place is not None:
        out["stiffener_ratio"] = ratio
    if v["loaded_length"] > depth:
        ctx.warn("bearing_length_limited", f"The loaded length counts only up to the web depth of {depth:.0f} mm.")
    if v["design_force"] is not None:
        out["use"] = v["design_force"] / resist
        if out["use"] > 1.0:
            ctx.warn("resistance_exceeded", "The force is above the resistance of the web.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Patch loading of a girder web: new Eurocode 3 rule (EN 1993-1-5:2024)",
        version="1.0.0",
        summary="Resistance of a girder web to a force on one flange by the new reduction curve of EN 1993-1-5:2024, with or without one longitudinal stiffener, and the change against the 2006 edition.",
        keywords=(
            "EN 1993-1-5:2024",
            "second generation Eurocode plated structures",
            "new Eurocode patch loading",
            "web crippling new Eurocode 3",
            "launching of bridge girder patch load",
            "longitudinally stiffened web patch loading",
            "新版欧标 板结构",
            "新版欧标 局部承压",
            "腹板 局部承压 屈曲",
            "顶推 腹板 局部承压",
            "欧标 2024 变化",
        ),
        inputs=(
            Param("design_force", "Design force on the flange.", unit="kN", symbol="F_Ed", required=False, **_POS),
            Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param("flange_width", "Width of the loaded flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the loaded flange.", unit="mm", symbol="t_f", **_POS),
            Param("flange_yield_strength", "Yield strength of the flange.", unit="MPa", symbol="f_yf", **_POS),
            Param("loaded_length", "Length of stiff bearing on the flange.", unit="mm", symbol="s_s", **_POS),
            Param(
                "stiffener_spacing",
                "Distance between transverse stiffeners. Leave out when there are none near the load.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_position",
                "Clear distance from the loaded flange to the longitudinal stiffener.",
                unit="mm",
                symbol="b_1",
                required=False,
                **_POS,
            ),
            Param(
                "stiffener_inertia",
                "Second moment of area of the stiffener with the parts of the web that act with it, for bending out of the web.",
                unit="cm^4",
                symbol="I_sl",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="Steel.",
                **_POS,
            ),
            Param(
                "partial_factor",
                "Partial factor for buckling. The constants of the new curve belong to 1.10.",
                unit="1",
                symbol="γ_M1",
                default=1.1,
                default_reason="Value that goes with the new curve.",
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("resistance", "Resistance of the web by the 2024 edition.", "kN", "F_Rd"),
            Output("use", "Force over resistance.", "1", "U"),
            Output(
                "resistance_2006", "Resistance by the 2006 edition with the same partial factor.", "kN", "F_Rd,2006"
            ),
            Output("change", "Change of the resistance from the 2006 to the 2024 edition.", "1", "g_F"),
            Output("reduction_factor", "Reduction factor for local buckling.", "1", "χ_F"),
            Output("slenderness", "Slenderness of the web.", "1", "λ_F"),
            Output("loaded_length_effective", "Effective loaded length.", "mm", "l_y", intermediate=True),
            Output("critical_force", "Elastic critical force.", "kN", "F_cr", intermediate=True),
            Output("buckling_coefficient", "Buckling coefficient.", "1", "k_F", intermediate=True),
            Output("slenderness_2006", "Slenderness by the 2006 edition.", "1", "λ_F,2006", intermediate=True),
            Output(
                "stiffener_ratio",
                "Relative stiffness of the longitudinal stiffener, up to its limit.",
                "1",
                "γ_s",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_cr = 0.9·k_F·E·t_w³/h_w, k_F = 6 + 2·(h_w/a)²",
            "with stiffener: k_F = 6 + 2·(h_w/a)² + (5.44·b_1/a − 0.21)·√γ_s",
            "γ_s = 10.9·I_sl/(h_w·t_w³) ≤ 13·(a/h_w)³ + 210·(0.3 − b_1/a)",
            "l_y = s_s + 2·t_f·(1 + √(f_yf·b_f/(f_yw·t_w))) ≤ a",
            "λ_F = √(l_y·t_w·f_yw/F_cr)",
            "φ_F = 0.5·(1 + 0.75·(λ_F − 0.5) + λ_F)",
            "χ_F = 1/(φ_F + √(φ_F² − λ_F)) ≤ 1",
            "F_Rd = χ_F·l_y·f_yw·t_w/γ_M1",
            "2006: 0.02·(h_w/t_f)² added under the root of l_y, χ_F = 0.5/λ_F",
        ),
        assumptions=(
            "The force acts on one flange, in the plane of the web, away from the end of the girder, and is resisted by shear in the web.",
            "The 2024 rule is taken from a paper by members of the research group, which prints it from the text before publication. Compare it with the standard before you use it in a design.",
            "The paper prints the effective length for equal strengths of web and flange. The ratio of the strengths is kept as in the 2006 edition.",
            "For a box girder, enter a flange width of at most 15·ε·t_f on each side of the web.",
        ),
        limitations=(
            "Forces on both flanges and forces near an unstiffened end are not covered.",
            "Bending or shear that acts together with the force is not checked. See G-5207 for the 2006 edition.",
            "The other changes of the 2024 edition are not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="Patch loading resistance of slender plate girders with multiple longitudinal stiffeners",
                publisher="B. Kövesdi and L. Dunai, SDSS 2022, Ernst & Sohn; repository of the Hungarian Academy of Sciences",
                url="https://real.mtak.hu/180079/1/15SDSSConferencepaper-PatchloadingresistanceKB_v2.pdf",
                license_status="method_cited",
                section="Equations (1) to (9), after EN 1993-1-5:2024 before publication",
                note="Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
            Source(
                title="EN 1993-1-5:2006, Eurocode 3: Design of steel structures, Plated structural elements",
                publisher="CEN",
                license_status="method_cited",
                section="Sections 6.4 and 6.5",
                note="The 2006 rule and the limits for a longitudinal stiffener. Method cited; text not reproduced.",
            ),
        ),
        related=(
            "mechanical/G-5206",
            "mechanical/G-5207",
            "mechanical/G-2207",
        ),
        formula=_formula,
    )
)
