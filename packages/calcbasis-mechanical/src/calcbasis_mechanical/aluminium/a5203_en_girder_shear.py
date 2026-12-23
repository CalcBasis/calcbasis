"""mechanical/A-5203 — shear in aluminium plate girders (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    YOUNG,
    bad,
    choice,
    en1999,
    load,
    need,
    passes,
    positive,
    shear_coefficient,
    shear_reduction,
    web_eta,
)

CALC_ID = "mechanical/A-5203"


def _formula(v, ctx):
    depth, web = v["web_depth"], v["web_thickness"]
    straight, spacing = v["straight_depth"] or depth, v["stiffener_spacing"]
    if straight > depth * (1.0 + EPS):
        raise bad("The straight depth is above the depth of the web.", "Check straight_depth.")
    root = sqrt(v["web_strength"] / YOUNG)
    eta = web_eta(v["web_strength"], v["ultimate_strength"])
    count = v["lengthwise_stiffeners"]
    out = {}
    if spacing is None:
        if count:
            raise bad("Stiffeners along the web need stiffeners across it.", "Enter stiffener_spacing.")
        slenderness, limit = 0.35 * straight / web * root, 2.37 / (eta * root)
    else:
        factor, shape = shear_coefficient(spacing, straight), spacing / straight
        if count:
            stiff = need(v, "stiffener_inertia", "Stiffeners along the web") / 3.0  # 6.7.4.2(6)
            size = stiff / (web**3 * straight)
            if count <= 2 and shape < 3.0:
                factor = 4.1 + (6.3 + 0.18 * size) / shape**2 + 2.2 * size ** (1.0 / 3.0)
            else:
                factor += max(9.0 / shape**2 * size**0.75, 2.1 / web * (stiff / straight) ** (1.0 / 3.0))
        slenderness, limit = 0.81 / sqrt(factor) * straight / web * root, 1.02 / eta * sqrt(factor) / root
        if count:
            part = need(v, "subpanel_depth", "Stiffeners along the web")
            if part >= straight:
                raise bad("The largest sub-panel must be less deep than the web.", "Check subpanel_depth.")
            slenderness = max(slenderness, 0.81 / sqrt(shear_coefficient(spacing, part)) * part / web * root)
        out["shear_coefficient"] = factor
    share = shear_reduction(slenderness, eta, v["end_post"] == "rigid")
    from_web = share * web * depth * v["web_strength"] / sqrt(3.0) / v["gamma_m1"] / 1.0e3
    from_flange = 0.0
    if spacing is not None and v["flange_moment"] is not None:
        thick = need(v, "flange_thickness", "The part of the flanges")
        wide = min(need(v, "flange_width", "The part of the flanges"), 30.0 * thick + web)
        strength = v["flange_strength"] or v["web_strength"]
        most = v["flange_moment"]
        if v["axial_force"] > 0.0:
            squash = need(v, "flange_area", "An axial force") * strength / v["gamma_m1"] / 1.0e3
            most *= max(0.0, 1.0 - v["axial_force"] / squash)
        if v["moment"] < most:
            block = wide * thick**2 * strength
            anchor = spacing * (0.08 + 4.4 * block / (web * straight**2 * v["web_strength"]))
            from_flange = block / (anchor * v["gamma_m1"]) * (1.0 - (v["moment"] / most) ** 2) / 1.0e3
            out["anchor_length"] = anchor
    total = from_web + from_flange
    use = v["shear"] / total
    passes(ctx, use, "The girder")
    return {
        "utilization": use,
        "resistance": total,
        "web_resistance": from_web,
        "flange_resistance": from_flange,
        "shear_factor": share,
        "slenderness": slenderness,
        **out,
        "buckling_check_needed": 1.0 if depth / web > limit * (1.0 + EPS) else 0.0,
        "strength_factor": eta,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shear in aluminium plate girders (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Shear resistance of the slender web of an aluminium plate girder by Eurocode 9, with or "
            "without stiffeners across and along the web, and the share that stiff flanges add."
        ),
        keywords=(
            "aluminium plate girder shear buckling resistance",
            "tension field aluminum web stiffeners rho v",
            "EN 1999 6.7.4 web transverse stiffeners shear",
            "铝合金 板梁 受剪 横向加劲肋",
            "欧标 铝板梁 拉力场 抗剪",
        ),
        inputs=(
            load("shear", "Design shear force.", "kN", "V_Ed"),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "h_w"),
            positive(
                "straight_depth",
                "Straight depth between the welds or fillets; the full depth if left out.",
                "mm",
                "b_w",
                required=False,
            ),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            choice(
                "end_post",
                "rigid also for inner panels and at inner supports of continuous girders.",
                "rigid",
                "non_rigid",
            ),
            positive(
                "stiffener_spacing",
                ("Distance between rigid stiffeners across the web. Leave out if they are at the supports only."),
                "mm",
                "a",
                required=False,
            ),
            Param(
                "lengthwise_stiffeners",
                "Number of stiffeners along the web.",
                unit="1",
                symbol="n_st",
                hard_min=0,
                whole=True,
                default=0,
                default_reason="No stiffeners along the web.",
            ),
            positive(
                "stiffener_inertia",
                ("Second moment of area of all stiffeners along the web, each with 15·t_w of web on both sides."),
                "mm**4",
                "I_st",
                required=False,
            ),
            positive(
                "subpanel_depth",
                "Depth of the deepest sub-panel between these stiffeners.",
                "mm",
                "b_w1",
                required=False,
            ),
            positive("web_strength", "0.2 % proof strength of the web.", "MPa", "f_ow"),
            positive("ultimate_strength", "Tensile strength of the web.", "MPa", "f_uw"),
            positive(
                "flange_moment",
                "For the part of the flanges: design moment resistance of the two flanges alone.",
                "kN*m",
                "M_f,Rd",
                required=False,
            ),
            load(
                "moment",
                "Design moment in the panel.",
                "kN*m",
                "M_Ed",
                default=0.0,
                default_reason="Used only for the part of the flanges.",
            ),
            positive("flange_width", "Width of the weaker flange.", "mm", "b_f", required=False),
            positive("flange_thickness", "Thickness of the weaker flange.", "mm", "t_f", required=False),
            positive("flange_strength", "Proof strength of the flanges, if different.", "MPa", "f_of", required=False),
            load("axial_force", "Design axial force.", "kN", "N_Ed", default=0.0, default_reason="No axial force."),
            positive(
                "flange_area", "Area of both flanges; needed with an axial force.", "mm**2", "A_f", required=False
            ),
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Load over resistance; at most 1.", "1", "U"),
            Output("resistance", "Shear resistance.", "kN", "V_Rd"),
            Output("web_resistance", "Part of the web.", "kN", "V_w,Rd"),
            Output("flange_resistance", "Part of the flanges.", "kN", "V_f,Rd"),
            Output("shear_factor", "Factor for shear buckling.", "1", "ρ_v"),
            Output("slenderness", "Slenderness of the web.", "1", "λ_w"),
            Output("shear_coefficient", "Shear buckling coefficient.", "1", "k_τ"),
            Output("anchor_length", "Distance between the plastic hinges in the flange.", "mm", "c_f"),
            Output("buckling_check_needed", "1 if the code asks for the buckling check, otherwise 0.", "1", "s_b"),
            Output("strength_factor", "Factor for strain hardening.", "1", "η", intermediate=True),
        ),
        formulas=(
            ("supports only: λ_w = 0.35·b_w/t_w·√(f_ow/E); otherwise λ_w = 0.81/√k_τ·b_w/t_w·√(f_ow/E)"),
            "k_τ = 5.34 + 4·(b_w/a)² + k_st (a ≥ b_w), 4 + 5.34·(b_w/a)² + k_st (a < b_w)",
            "k_st = 9·(b_w/a)²·(I/(t_w³·b_w))^0.75 ≥ 2.1/t_w·(I/b_w)^(1/3), I = I_st/3",
            "n_st ≤ 2, α = a/b_w < 3: k_τ = 4.1 + (6.3 + 0.18·i)/α² + 2.2·i^(1/3), i = I/(t_w³·b_w)",
            "λ_w at least the value of the sub-panel b_w1 with k_st = 0",
            "η = 0.7 + 0.35·f_uw/f_ow ≤ 1.2; ρ_v = η for λ_w ≤ 0.83/η, otherwise 0.83/λ_w",
            "rigid end post and λ_w ≥ 0.937: ρ_v = 2.3/(1.66 + λ_w)",
            "V_w,Rd = ρ_v·t_w·h_w·f_ow/(√3·γ_M1), V_Rd = V_w,Rd + V_f,Rd",
            "V_f,Rd = b_f·t_f²·f_of/(c_f·γ_M1)·(1 − (M_Ed/M_f,Rd)²)",
            "c_f = a·(0.08 + 4.4·b_f·t_f²·f_of/(t_w·b_w²·f_ow))",
        ),
        assumptions=(
            ("The stiffeners across the web are rigid (A-5301). The girder has stiffeners at the supports."),
            "The flange counts with at most 15·t_f on each side of the web.",
        ),
        limitations=(
            EN_NOTE,
            (
                "The amendment takes only a third of the second moment of area of the stiffeners along the web. "
                "Enter the full value; the third is applied here."
            ),
            (
                "The code prints a² under the fraction of (6.129a). The value has no unit only with a/b_w, and "
                "that is used."
            ),
            ("Holes in the web up to 0.05·h_w only. With bending above the resistance of the flanges use A-5205."),
        ),
        sources=(en1999("6.7.4", "Resistance of plate girders to shear."),),
        related=(
            "mechanical/A-5201",
            "mechanical/A-5205",
            "mechanical/A-5301",
        ),
        formula=_formula,
    )
)
