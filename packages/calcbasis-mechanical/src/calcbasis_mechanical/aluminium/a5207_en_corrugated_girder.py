"""mechanical/A-5207 — girders with corrugated webs (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import EN_NOTE, EPS, GAMMA_1, RHO_O, YOUNG, bad, en1999, load, passes, positive

CALC_ID = "mechanical/A-5207"


def _formula(v, ctx):
    depth, web, proof = v["web_depth"], v["web_thickness"], v["web_strength"]
    first, second, slanted, wave = v["flat_1"], v["flat_2"], v["slanted"], v["corrugation_depth"]
    if wave >= slanted:
        raise bad("The sloping part is shorter than the corrugation depth.", "slanted is measured along the metal.")
    pitch = first + second + 2.0 * sqrt(slanted**2 - wave**2)
    metal = first + second + 2.0 * slanted
    level = (first + slanted) * wave / metal
    inertia = web * ((first + 2.0 * slanted / 3.0) * wave**2 - metal * level**2)
    soft = pitch / metal * YOUNG * web**3 / 10.9
    stiff = YOUNG * inertia / pitch
    critical = 32.4 / (web * depth**2) * (soft * stiff**3) ** 0.25
    local = 0.35 * max(first, second, slanted) / web * sqrt(proof / YOUNG)
    overall = sqrt(proof / (sqrt(3.0) * critical))
    factors = min(1.0, 1.15 / (0.9 + local)), min(1.0, 1.5 / (0.5 + overall**2))
    least = min(*factors, v["haz_proof_factor"])
    shear = least * web * depth * proof / (sqrt(3.0) * v["gamma_m1"]) / 1.0e3
    out = {
        "shear_resistance": shear,
        "shear_factor": least,
        "local_factor": factors[0],
        "overall_factor": factors[1],
        "local_slenderness": local,
        "overall_slenderness": overall,
        "critical_shear_stress": critical,
        "corrugation_inertia": inertia,
        "corrugation_length": pitch,
    }
    strength = v["flange_strength"] / v["gamma_m1"]
    if v["transverse_stress"] > strength * (1.0 + EPS):
        raise bad("The stress from sideways bending is above the strength.", "Use a larger flange.")
    factor = 1.0 - 0.4 * sqrt(v["transverse_stress"] / strength)
    arm = depth + (v["upper_thickness"] + v["lower_thickness"]) / 2.0
    pull = v["lower_width"] * v["lower_thickness"]
    push = v["upper_width"] * v["upper_thickness"] * v["lateral_factor"]
    moment = min(pull, push) * arm * factor * strength / 1.0e6
    out |= {"moment_resistance": moment, "transverse_factor": factor}
    uses = {"moment_utilization": v["moment"] / moment, "shear_utilization": v["shear"] / shear}
    use = max(uses.values())
    passes(ctx, use, "The girder")
    return {"utilization": use, **uses, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium girders with corrugated webs (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Bending and shear resistance of an aluminium plate girder with a trapezoidal corrugated web by "
            "Eurocode 9. The flanges carry the moment, the web carries the shear."
        ),
        keywords=(
            "corrugated web girder aluminium Eurocode 9",
            "trapezoidal corrugated web shear buckling aluminum",
            "EN 1999 6.8 corrugated web beam",
            "铝合金 波纹腹板梁",
            "欧标铝合金 波形腹板 受弯 受剪",
        ),
        inputs=(
            load("moment", "Design bending moment.", "kN*m", "M_Ed"),
            load("shear", "Design shear force.", "kN", "V_Ed"),
            positive("web_depth", "Depth of the web between the flanges.", "mm", "h_w"),
            positive("web_thickness", "Thickness of the web.", "mm", "t_w"),
            positive("flat_1", "Width of the flat part on one side.", "mm", "a_0"),
            positive("flat_2", "Width of the flat part on the other side.", "mm", "a_1"),
            positive("slanted", "Width of the sloping part, along the metal.", "mm", "a_2"),
            positive(
                "corrugation_depth", "Distance between the middles of the two flat parts, across the web.", "mm", "d"
            ),
            positive("upper_width", "Width of the compression flange.", "mm", "b_1"),
            positive("upper_thickness", "Thickness of the compression flange.", "mm", "t_1"),
            positive("lower_width", "Width of the tension flange.", "mm", "b_2"),
            positive("lower_thickness", "Thickness of the tension flange.", "mm", "t_2"),
            positive(
                "flange_strength", "Proof strength of the flanges, with ρ_o if welds soften them.", "MPa", "f_o,f"
            ),
            positive("web_strength", "Proof strength of the web.", "MPa", "f_o,w"),
            RHO_O,
            positive(
                "lateral_factor",
                "Reduction for buckling sideways (A-3102).",
                "1",
                "χ_LT",
                hard_max=1.0,
                default=1.0,
                default_reason="The compression flange is held sideways.",
            ),
            load(
                "transverse_stress",
                "Stress in the flange from its sideways bending by the shear flow of the web.",
                "MPa",
                "σ_x",
                default=0.0,
                default_reason="Section with small shear.",
            ),
            GAMMA_1,
        ),
        outputs=(
            Output("utilization", "Largest utilization; at most 1.", "1", "U"),
            Output("moment_resistance", "Bending resistance.", "kN*m", "M_Rd"),
            Output("shear_resistance", "Shear resistance.", "kN", "V_Rd"),
            Output("moment_utilization", "Moment over resistance.", "1", "U_M"),
            Output("shear_utilization", "Shear force over resistance.", "1", "U_V"),
            Output("shear_factor", "Smallest factor on the shear resistance.", "1", "ρ_c"),
            Output("local_factor", "Factor for buckling of one fold.", "1", "ρ_l"),
            Output("overall_factor", "Factor for buckling over several folds.", "1", "ρ_g"),
            Output("transverse_factor", "Factor for sideways bending of the flange.", "1", "ρ_z"),
            Output("critical_shear_stress", "Elastic buckling stress over several folds.", "MPa", "τ_cr"),
            Output("corrugation_inertia", "Second moment of area of one corrugation.", "mm**4", "I_x"),
            Output("corrugation_length", "Length of one corrugation.", "mm", "p"),
            Output("local_slenderness", "Slenderness of the widest fold.", "1", "λ_l"),
            Output("overall_slenderness", "Slenderness over several folds.", "1", "λ_g"),
        ),
        formulas=(
            "p = a_0 + a_1 + 2·√(a_2² − d²), s = a_0 + a_1 + 2·a_2",
            "z = (a_0 + a_2)·d/s, I_x = t_w·((a_0 + 2·a_2/3)·d² − s·z²)",
            "B_x = p/s·E·t_w³/10.9, B_z = E·I_x/p, τ_cr = 32.4/(t_w·h_w²)·(B_x·B_z³)^0.25",
            "λ_l = 0.35·a_max/t_w·√(f_o,w/E), ρ_l = 1.15/(0.9 + λ_l) ≤ 1",
            "λ_g = √(f_o,w/(√3·τ_cr)), ρ_g = 1.5/(0.5 + λ_g²) ≤ 1",
            "ρ_c = min(ρ_l; ρ_g; ρ_o), V_Rd = ρ_c·t_w·h_w·f_o,w/(√3·γ_M1)",
            "ρ_z = 1 − 0.4·√(σ_x·γ_M1/f_o,f), h_f = h_w + (t_1 + t_2)/2",
            "M_Rd = min(b_2·t_2; χ_LT·b_1·t_1)·h_f·ρ_z·f_o,f/γ_M1",
            "U = max(M_Ed/M_Rd; V_Ed/V_Rd)",
        ),
        assumptions=(
            "The web carries no lengthwise stress, because its folds open and close.",
            "The edges of the web are hinged at the flanges.",
            "The flanges are not weakened by local buckling: check the outstand with A-1503.",
        ),
        limitations=(
            EN_NOTE,
            "Openings in the web are not covered.",
            "For loads at the flange use the rules for flat webs (A-5204), which are safe here.",
            ("The second moment of area of the corrugation is an own derivation from the fold geometry."),
        ),
        sources=(en1999("6.8.1 and 6.8.2", "Members with corrugated webs."),),
        related=(
            "mechanical/A-5201",
            "mechanical/A-5203",
            "mechanical/G-5410",
        ),
        formula=_formula,
    )
)
