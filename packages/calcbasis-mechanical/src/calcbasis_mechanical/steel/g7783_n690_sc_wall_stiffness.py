"""mechanical/G-7783 — effective stiffness of a steel-plate composite wall, ANSI/AISC N690-24 section N9.2."""

from __future__ import annotations

from math import sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

MODULI = {"carbon_or_duplex": (200000.0, 77200.0), "austenitic": (193000.0, 74500.0)}


def _core(v):
    core = v["wall_thickness"] - 2.0 * v["faceplate_thickness"]
    if core <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the faceplates fill the wall. No result is returned.",
            hint="Check the two thicknesses.",
        )
    share = 2.0 * v["faceplate_thickness"] / v["wall_thickness"]
    if not 0.015 - 1e-12 <= share <= 0.10 + 1e-12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the steel is {share:.3f} of the wall thickness. Appendix N9 covers 0.015 to 0.10. No result is returned.",
            hint="Change the faceplate or the wall thickness.",
        )
    return core, share


CALC_ID = "mechanical/G-7783"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    core, share = _core(v)
    wall, plate, root = v["wall_thickness"], v["faceplate_thickness"], sqrt(v["concrete_strength"])
    steel, shear = MODULI[v["faceplate_steel"]]
    concrete = 0.043 * v["concrete_density"] ** 1.5 * root
    # per millimetre of wall width: N*mm and N/mm
    steel_i, concrete_i = plate * (wall - plate) ** 2 / 2.0, core**3 / 12.0
    ratio = share * steel / concrete
    factor = 0.48 * ratio + 0.10
    heat = v["surface_heating"]
    bare = steel * steel_i
    bending = max((bare + factor * concrete * concrete_i) * (1.0 - heat / 83.0), bare)
    plate_shear, concrete_shear = shear * 2.0 * plate, 2000.0 * root * core
    whole = plate_shear + concrete_shear
    cracking = 0.17 * root / (2000.0 * root) * whole
    strong = 2.0 * plate * v["yield_strength"] / (83.0 * core * root)
    cracked = 0.5 * strong**-0.42 * plate_shear
    force = v["membrane_shear"]
    if v["accident_heat"] == "yes" or heat > 0.0 or force > 2.0 * cracking:
        used = cracked
    elif force <= cracking:
        used = whole
    else:
        used = whole - (whole - cracked) / cracking * (force - cracking)
    poisson = 0.2 if v["poisson_ratio"] is None else v["poisson_ratio"]
    model = sqrt(6.0 * bending / ((1.0 + poisson) * used))
    out = {
        "bending_stiffness": bending / 1e6,
        "shear_stiffness": used / 1e3,
        "model_thickness": model,
        "model_modulus": 12.0 * bending / model**3,
        "model_density": (2.0 * plate * 7850.0 + core * v["concrete_density"]) / model,
        "cracking_shear": cracking,
        "uncracked_shear_stiffness": whole / 1e3,
        "cracked_shear_stiffness": cracked / 1e3,
        "steel_bending_stiffness": bare / 1e6,
        "calibration_factor": factor,
        "concrete_modulus": concrete,
        "strength_ratio": strong,
    }
    if v["temperature_difference"] is not None:
        out["thermal_moment"] = bending * v["expansion_coefficient"] * v["temperature_difference"] / wall / 1e3
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel-plate composite wall: effective stiffness for the analysis (AISC N690-24)",
        version="1.0.0",
        summary="Effective bending and in-plane shear stiffness of a steel-plate composite (SC) wall per metre, with cracking and accident heat, and the thickness, modulus and density of an equivalent wall for an elastic finite element model.",
        keywords=(
            "AISC N690",
            "nuclear facility steel structure",
            "核设施 钢结构 AISC N690",
            "steel-plate composite wall",
            "SC wall",
            "钢板混凝土 SC 墙",
            "SC wall effective stiffness",
            "cracked stiffness steel-plate composite",
            "in-plane shear stiffness SC wall",
            "equivalent thickness finite element SC wall",
            "accident thermal stiffness reduction",
            "SC 墙 有效刚度",
            "钢板混凝土墙 抗剪刚度",
            "SC 墙 等效厚度 弹性模量",
            "事故温度 刚度",
        ),
        inputs=(
            Param(
                "wall_thickness", "Total thickness of the wall, with both faceplates.", unit="mm", symbol="t_sc", **_POS
            ),
            Param(
                "faceplate_thickness",
                "Thickness of one faceplate.",
                unit="mm",
                symbol="t_p",
                hard_min=6.0,
                hard_max=38.0,
            ),
            Param(
                "faceplate_steel",
                "carbon_or_duplex: E = 200,000 MPa. austenitic: austenitic stainless steel, E = 193,000 MPa.",
                kind="choice",
                choices=("carbon_or_duplex", "austenitic"),
                default="carbon_or_duplex",
                default_reason="Carbon steel faceplates.",
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the faceplates.",
                unit="MPa",
                symbol="F_y",
                hard_min=345.0,
                hard_max=550.0,
            ),
            Param(
                "concrete_strength",
                "Specified compressive strength of the concrete.",
                unit="MPa",
                symbol="f'_c",
                hard_min=28.0,
                hard_max=70.0,
            ),
            Param(
                "concrete_density",
                "Density of the concrete.",
                unit="kg/m^3",
                symbol="w_c",
                hard_min=1500.0,
                hard_max=2500.0,
            ),
            Param(
                "membrane_shear",
                "Required in-plane shear per metre in this load combination.",
                unit="kN/m",
                symbol="S_rxy",
                hard_min=0.0,
                default=0.0,
                default_reason="Uncracked wall.",
            ),
            Param(
                "accident_heat",
                "yes for load combinations with accident temperatures. The shear stiffness is then the cracked one.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Operating condition.",
            ),
            Param(
                "surface_heating",
                "Mean of the largest temperature rises of the two faceplates in the accident. Zero in operation.",
                unit="K",
                symbol="ΔT_avg",
                hard_min=0.0,
                default=0.0,
                default_reason="Operating condition.",
            ),
            Param(
                "temperature_difference",
                "Temperature difference between the faceplates, for the moment of a wall that cannot bend freely.",
                unit="K",
                symbol="ΔT_g",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "expansion_coefficient",
                "Coefficient of thermal expansion of the faceplates.",
                unit="1/K",
                symbol="α_s",
                default=1.17e-05,
                default_reason="Carbon steel.",
                **_POS,
            ),
            Param(
                "poisson_ratio",
                "Poisson ratio of the finite element model, that of the concrete.",
                unit="1",
                symbol="ν",
                required=False,
                hard_max=0.49,
                **_POS,
            ),
        ),
        outputs=(
            Output("bending_stiffness", "Effective bending stiffness per metre.", "kN*m^2/m", "EI_eff"),
            Output("shear_stiffness", "Effective in-plane shear stiffness per metre.", "MN/m", "GA_eff"),
            Output("model_thickness", "Thickness of the equivalent wall.", "mm", "t_m"),
            Output("model_modulus", "Modulus of elasticity of the equivalent wall.", "MPa", "E_m"),
            Output("model_density", "Density of the equivalent wall with the same mass.", "kg/m^3", "γ_m"),
            Output("thermal_moment", "Moment per metre of a wall that is held straight.", "kN*m/m", "M_th"),
            Output("cracking_shear", "In-plane shear at first cracking, per metre.", "kN/m", "S_cr"),
            Output("uncracked_shear_stiffness", "Shear stiffness before cracking.", "MN/m", "GA_un"),
            Output("cracked_shear_stiffness", "Shear stiffness after cracking.", "MN/m", "GA_cr"),
            Output(
                "steel_bending_stiffness",
                "Bending stiffness of the faceplates alone.",
                "kN*m^2/m",
                "E_s·I_s",
                intermediate=True,
            ),
            Output("calibration_factor", "Factor for the cracked concrete.", "1", "c_2", intermediate=True),
            Output("concrete_modulus", "Modulus of elasticity of the concrete.", "MPa", "E_c", intermediate=True),
            Output("strength_ratio", "Strength-adjusted steel ratio.", "1", "ρ_s", intermediate=True),
        ),
        formulas=(
            "E_c = 0.043·w_c^1.5·√f'_c, t_c = t_sc − 2·t_p",
            "I_s = t_p·(t_sc − t_p)²/2, I_c = t_c³/12",
            "c_2 = 0.48·ρ·E_s/E_c + 0.10, ρ = 2·t_p/t_sc",
            "EI_eff = (E_s·I_s + c_2·E_c·I_c)·(1 − ΔT_avg/83) ≥ E_s·I_s",
            "GA_un = G_s·A_s + G_c·A_c, G_c = 2000·√f'_c, A_s = 2·t_p, A_c = t_c",
            "S_cr = 0.17·√f'_c/G_c·GA_un",
            "GA_cr = 0.5·ρ_s^(−0.42)·G_s·A_s, ρ_s = A_s·F_y/(83·A_c·√f'_c)",
            "S_rxy ≤ S_cr: GA_eff = GA_un; S_rxy > 2·S_cr or accident heat: GA_eff = GA_cr",
            "between: GA_eff = GA_un − (GA_un − GA_cr)·(S_rxy − S_cr)/S_cr",
            "t_m = √(6·EI_eff/((1 + ν)·GA_eff)), E_m = 12·EI_eff/t_m³",
            "γ_m = (7850·2·t_p + w_c·t_c)/t_m",
            "M_th = EI_eff·α_s·ΔT_g/t_sc",
        ),
        assumptions=(
            "Both faceplates have the same thickness and the same steel, and the wall has two faceplates with ties through the concrete.",
            "Values per metre of wall are for a strip 1 m wide.",
            "G_s = 77200 MPa, or 74500 MPa for austenitic steel. The default Poisson ratio of the model is 0.2.",
            "The equivalent wall has the same E·t³/12 and G·t as the real wall.",
        ),
        limitations=(
            "Appendix N9 covers walls with two faceplates in safety-related nuclear structures. Other composite walls have other rules, see mechanical/G-7763.",
            "The damping ratio for the safe shutdown earthquake is at most 5 %.",
            "In operation the steel must stay below 82 °C, and 110 °C at local spots. In an accident the limits are 300 °C and 430 °C.",
            "The thermal moment does not hold at supports that also prevent expansion.",
            "The specific heat of the model must be adjusted too, so that it stores the same heat.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC N690-24, Specification for Safety-Related Steel Structures for Nuclear Facilities, October 4, 2024",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections N9.2.2 to N9.2.5, equations A-N9-8 to A-N9-15",
                note="Effective bending and shear stiffness, accident heat, temperature limits, moment from a temperature difference. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Thickness, modulus and density of the equivalent wall from equal bending stiffness, shear stiffness and mass.",
            ),
        ),
        related=(
            "mechanical/G-7784",
            "mechanical/G-7785",
            "mechanical/G-7763",
        ),
        formula=_formula,
    )
)
