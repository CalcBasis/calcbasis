"""mechanical/A-5301 — stiffeners across the web of aluminium girders (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, choice, en1999, load, need, passes, positive, web_eta

CALC_ID = "mechanical/A-5301"


def _formula(v, ctx):
    depth, web, shear = v["web_depth"], v["web_thickness"], v["shear"]
    strength = v["web_strength"] / sqrt(3.0) / v["gamma_m1"]  # MPa
    held = v["shear_factor"] * depth * web * strength / 1.0e3
    eta = web_eta(v["web_strength"], v["ultimate_strength"])
    out = {"weld_flow": shear * 1.0e3 / depth if shear <= held * (1.0 + EPS) else eta * web * strength}
    uses = []
    if v["kind"] == "intermediate":
        spacing = need(v, "spacing", "An intermediate stiffener")
        inertia = need(v, "inertia", "An intermediate stiffener")
        least = 1.5 * depth**3 * web**3 / spacing**2 if spacing / depth < sqrt(2.0) else 0.75 * depth * web**3
        out["inertia_needed"] = least
        out["axial_force"] = max(0.0, shear - held)
        uses.append(least / inertia)
    else:
        gap, high = need(v, "post_width", "A rigid end post"), need(v, "flange_distance", "A rigid end post")
        least = 4.0 * high * web**2 / gap
        out["area_needed"], out["width_needed"] = least, 0.1 * high
        uses += [least / need(v, "stiffener_area", "A rigid end post"), 0.1 * high / gap]
    use = max(uses)
    passes(ctx, use, "The stiffener")
    return {"utilization": use, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Stiffeners across the web of aluminium plate girders (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Stiffness that an intermediate stiffener of an aluminium plate girder needs to count as rigid, "
            "its axial force, the size of a rigid end post and the shear flow in the welds between web and "
            "flange, by Eurocode 9."
        ),
        keywords=(
            "rigid transverse stiffener aluminium girder inertia",
            "rigid end post aluminum plate girder size",
            "EN 1999 6.7.8 web stiffeners",
            "铝合金 板梁 刚性横向加劲肋",
            "欧标 铝板梁 端部加劲肋 端柱",
        ),
        inputs=(
            choice(
                "kind",
                "intermediate stiffener or rigid end post made of two double-sided stiffeners.",
                "intermediate",
                "end_post",
            ),
            load(
                "shear",
                (
                    "Design shear force; for an intermediate stiffener at 0.5·h_w from the edge of the panel with "
                    "the larger shear."
                ),
                "kN",
                "V_Ed",
            ),
            positive("web_depth", "Depth of the web.", "mm", "h_w"),
            positive("web_thickness", "Web thickness.", "mm", "t_w"),
            positive(
                "shear_factor",
                (
                    "Factor for shear buckling of the web between two stiffeners, with this stiffener taken away "
                    "(A-5203); for the weld flow of an end post that of the end panel."
                ),
                "1",
                "ρ_v",
                hard_max=1.2,
            ),
            positive("web_strength", "0.2 % proof strength of the web.", "MPa", "f_ow"),
            positive("ultimate_strength", "Tensile strength of the web.", "MPa", "f_uw"),
            positive("spacing", "intermediate: distance between the stiffeners.", "mm", "a", required=False),
            positive(
                "inertia",
                "intermediate: second moment of area of the stiffener with 15·t_w of web on both sides.",
                "mm**4",
                "I_st",
                required=False,
            ),
            positive(
                "post_width", "end_post: distance between the centres of the two stiffeners.", "mm", "e", required=False
            ),
            positive(
                "flange_distance", "end_post: distance between the centres of the flanges.", "mm", "h_f", required=False
            ),
            positive(
                "stiffener_area", "end_post: area of each double-sided stiffener.", "mm**2", "A_ep", required=False
            ),
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Needed over given size; at most 1.", "1", "U"),
            Output("inertia_needed", "Least second moment of area.", "mm**4", "I_min"),
            Output("axial_force", "Axial force in the intermediate stiffener from the tension field.", "kN", "N_st"),
            Output("area_needed", "Least area of each stiffener of the end post.", "mm**2", "A_min"),
            Output("width_needed", "Least distance between the two stiffeners.", "mm", "e_min"),
            Output("weld_flow", "Shear flow for the welds between web and flange.", "N/mm", "v_w"),
        ),
        formulas=(
            "a/h_w < √2: I_min = 1.5·h_w³·t_w³/a²; otherwise I_min = 0.75·h_w·t_w³",
            "N_st = V_Ed − ρ_v·h_w·t_w·f_ow/(√3·γ_M1) ≥ 0",
            "A_min = 4·h_f·t_w²/e, e_min = 0.1·h_f",
            "v_w = V_Ed/h_w if V_Ed ≤ ρ_v·h_w·t_w·f_ow/(√3·γ_M1)",
            "otherwise v_w = η·t_w·f_ow/(√3·γ_M1), η as in A-5203",
            "U = needed over given",
        ),
        assumptions=("The two stiffeners of an end post are alike.",),
        limitations=(
            EN_NOTE,
            ("Check the stiffener as a column out of the plane of the web for N_st and any point load (A-2202)."),
            "With a point load on the end post or an anchor in tension, add that force.",
        ),
        sources=(en1999("6.7.8", "Web stiffeners."),),
        related=(
            "mechanical/A-5203",
            "mechanical/A-5201",
            "mechanical/A-2202",
        ),
        formula=_formula,
    )
)
