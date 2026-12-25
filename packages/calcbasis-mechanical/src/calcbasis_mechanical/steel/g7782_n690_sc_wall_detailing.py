"""mechanical/G-7782 — faceplates, studs and ties of a steel-plate composite wall, ANSI/AISC N690-24 section N9.1."""

from __future__ import annotations

from math import pi, sqrt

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


CALC_ID = "mechanical/G-7782"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    core, share = _core(v)
    wall, plate, fy = v["wall_thickness"], v["faceplate_thickness"], v["yield_strength"]
    modulus = MODULI[v["faceplate_steel"]][0]
    exterior = v["location"] == "exterior"
    out = {
        "steel_ratio": share,
        "least_wall_thickness": 380.0 if exterior else 250.0,
        "least_concrete_strength": max(28.0, (0.04 + 0.80 * share) * fy),
    }
    if wall < out["least_wall_thickness"]:
        ctx.warn("wall_too_thin", f"The wall must be at least {out['least_wall_thickness']:.0f} mm thick.")
    if v["concrete_strength"] < out["least_concrete_strength"] - 1e-9:
        ctx.warn("concrete_too_weak", "The concrete is too weak for these faceplates.")
    if v["tensile_strength"] < 1.20 * fy:
        ctx.warn(
            "steel_not_ductile", "The tensile strength of the faceplates must be at least 1.20 times the yield stress."
        )
    if v["net_area_ratio"] is not None and v["tensile_strength"] * v["net_area_ratio"] <= 1.10 * fy:
        ctx.warn("holes_too_large", "With these holes the net section can break before the faceplate yields.")
    out["slenderness"] = v["largest_width"] / plate
    out["slenderness_limit"] = (1.0 if v["region"] == "connection" else 1.20) * sqrt(modulus / fy)
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    ductile = 1.0 if v["connector_type"] == "yielding" else 0.7
    develop = 3.0 * wall if v["development_length"] is None else v["development_length"]
    if develop > 3.0 * wall * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the development length is above three times the wall thickness. No result is returned.",
            hint="Use at most 3 t_sc.",
        )
    strength = v["connector_strength"] * 1e3
    out["spacing_development"] = ductile * sqrt(strength * develop * level / (fy * plate))
    out["spacing_shear"] = ductile * sqrt(2.5 * strength * wall / (fy * plate))
    out["connector_spacing_limit"] = min(out["spacing_development"], out["spacing_shear"])
    diameter = sqrt(4.0 * v["tie_area"] / pi)
    alpha = 1.7 * (wall / plate - 2.0) * (plate / diameter) ** 4
    out["tie_factor"] = alpha
    out["tie_spacing_limit"] = min(0.38 * plate * sqrt(modulus / (2.0 * alpha + 1.0)), wall)
    yields = v["tie_yield_force"] <= 0.85 * v["tie_rupture_force"]
    out["tie_yield_ratio"] = v["tie_yield_force"] / v["tie_rupture_force"]
    if not yields:
        ctx.warn(
            "nonyielding_ties",
            "The ties break or lose their joint before they yield enough. Count them as nonyielding shear reinforcement.",
        )
    uses = {
        "slender_faceplate": (
            out["slenderness"] / out["slenderness_limit"],
            "The faceplate can buckle between its connectors before it yields. Set studs or ties closer.",
        )
    }
    if v["connector_spacing"] is not None:
        uses["connectors_too_far"] = (
            v["connector_spacing"] / out["connector_spacing_limit"],
            "The studs are too far apart.",
        )
    if v["tie_spacing"] is not None:
        uses["ties_too_far"] = (v["tie_spacing"] / out["tie_spacing_limit"], "The ties are too far apart.")
    for code, (value, text) in uses.items():
        if value > 1.0 + 1e-9:
            ctx.warn(code, text)
    out["use"] = max(value for value, _ in uses.values())
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel-plate composite wall: faceplates, stud spacing and tie spacing (AISC N690-24)",
        version="1.0.0",
        summary="Detailing of a steel-plate composite (SC) wall in a nuclear facility: thickness and steel ratio, buckling limit of the faceplates, largest spacing of studs and ties, and whether the ties yield before they break.",
        keywords=(
            "AISC N690",
            "nuclear facility steel structure",
            "核设施 钢结构 AISC N690",
            "steel-plate composite wall",
            "SC wall",
            "钢板混凝土 SC 墙",
            "SC wall faceplate slenderness",
            "shear stud spacing SC wall",
            "tie spacing steel-plate composite",
            "tie bar yielding or nonyielding",
            "faceplate reinforcement ratio",
            "钢板混凝土墙 栓钉间距",
            "SC 墙 拉结筋间距",
            "SC 墙 面板 宽厚比",
            "核岛 模块墙 构造",
        ),
        inputs=(
            Param(
                "location",
                "exterior: exterior wall. interior: wall inside the building, connected to other structure.",
                kind="choice",
                choices=("exterior", "interior"),
            ),
            Param(
                "region",
                "interior: middle part of the wall. connection: strip next to a joint, 1 to 2 wall thicknesses wide.",
                kind="choice",
                choices=("interior", "connection"),
                default="interior",
                default_reason="Middle of the wall.",
            ),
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
                "tensile_strength",
                "Specified minimum tensile strength of the faceplates.",
                unit="MPa",
                symbol="F_u",
                **_POS,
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
                "largest_width",
                "Largest distance between studs, ties or ribs that hold the faceplate.",
                unit="mm",
                symbol="b",
                **_POS,
            ),
            Param(
                "connector_type",
                "yielding: steel headed studs. nonyielding: other connectors, or a mix of both.",
                kind="choice",
                choices=("yielding", "nonyielding"),
                default="yielding",
                default_reason="Headed studs.",
            ),
            Param(
                "connector_strength",
                "Available shear strength of one connector, design value for LRFD or allowable value for ASD. For different connectors the weighted mean.",
                unit="kN",
                symbol="Q_cv",
                **_POS,
            ),
            Param(
                "connector_spacing",
                "Spacing of the connectors, to check it.",
                unit="mm",
                symbol="s",
                required=False,
                **_POS,
            ),
            Param(
                "development_length",
                "Length over which the faceplate reaches its yield strength, up to three wall thicknesses. Leave out for this largest value.",
                unit="mm",
                symbol="L_d",
                required=False,
                **_POS,
            ),
            Param("tie_area", "Cross-section area of one tie.", unit="mm^2", symbol="A_tie", **_POS),
            Param("tie_yield_force", "Nominal yield strength of one tie.", unit="kN", symbol="F_ny", **_POS),
            Param(
                "tie_rupture_force",
                "Nominal rupture strength of the tie or of its joint, the smaller one.",
                unit="kN",
                symbol="F_nr",
                **_POS,
            ),
            Param(
                "tie_spacing",
                "Larger spacing of the ties, to check it.",
                unit="mm",
                symbol="s_t",
                required=False,
                **_POS,
            ),
            Param(
                "net_area_ratio",
                "Net over gross area of a faceplate with holes.",
                unit="1",
                symbol="A_n/A_g",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "design_method",
                "LRFD or ASD. The forces must be of this method.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Common in new designs.",
            ),
        ),
        outputs=(
            Output("use", "Largest of all entered widths and spacings over their limits.", "1", "U"),
            Output("steel_ratio", "Steel over wall thickness.", "1", "ρ"),
            Output("slenderness", "Width-to-thickness ratio of the faceplate.", "1", "b/t_p"),
            Output("slenderness_limit", "Its limit.", "1", "λ_max"),
            Output("connector_spacing_limit", "Largest spacing of the connectors.", "mm", "s_max"),
            Output("tie_spacing_limit", "Largest spacing of the ties.", "mm", "s_t,max"),
            Output(
                "tie_yield_ratio",
                "Yield over rupture strength of the tie. Up to 0.85 the tie counts as yielding.",
                "1",
                "F_ny/F_nr",
            ),
            Output("least_wall_thickness", "Least wall thickness.", "mm", "t_min"),
            Output("least_concrete_strength", "Least concrete strength.", "MPa", "f_c,min"),
            Output(
                "spacing_development",
                "Spacing for the yield strength of the faceplate.",
                "mm",
                "s_1",
                intermediate=True,
            ),
            Output("spacing_shear", "Spacing for shear between plate and concrete.", "mm", "s_2", intermediate=True),
            Output("tie_factor", "Factor for the stiffness of the ties.", "1", "α", intermediate=True),
        ),
        formulas=(
            "ρ = 2·t_p/t_sc, 0.015 ≤ ρ ≤ 0.10",
            "f_c,min = max(28 MPa, (0.04 + 0.80·ρ)·F_y)",
            "λ_max = 1.20·√(E_s/F_y), 1.0·√(E_s/F_y) next to joints",
            "s_1 = c_1·√(Q_cv·L_d/T_p), T_p = F_y·t_p (LRFD), F_y·t_p/1.5 (ASD)",
            "s_2 = c_1·√(2.5·Q_cv·t_sc/(F_y·t_p))",
            "c_1 = 1.0 (yielding), 0.7 (nonyielding), s_max = min(s_1, s_2)",
            "α = 1.7·(t_sc/t_p − 2)·(t_p/D_tie)⁴, D_tie = √(4·A_tie/π)",
            "s_t,max = min(0.38·t_p·√(E_s/(2·α + 1)), t_sc)",
            "tie yields: F_ny ≤ 0.85·F_nr",
        ),
        assumptions=(
            "Both faceplates have the same thickness and the same steel, and the wall has two faceplates with ties through the concrete.",
            "Values per metre of wall are for a strip 1 m wide.",
            "s_2 is equation A-N9-4 with the plastic moment F_y·t_p·t_sc of the wall.",
        ),
        limitations=(
            "Appendix N9 covers walls with two faceplates in safety-related nuclear structures. Other composite walls have other rules, see mechanical/G-7763.",
            "Openings, corners, splices of the faceplates and corrosion have their own rules.",
            "The faceplates also need at least 15 % elongation.",
            "The ties must hold the plates when the concrete is poured. That is a separate check.",
            "Spacing for the combined forces comes from G-7785.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC N690-24, Specification for Safety-Related Steel Structures for Nuclear Facilities, October 4, 2024",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections N9.1.1 to N9.1.5, equations A-N9-1 to A-N9-7",
                note="Limits of thickness, steel ratio and materials, faceplate slenderness, spacing of connectors and ties, type of ties. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="Statics and plane geometry of this calculation",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Derived for this calculation",
                note="Short form of equation A-N9-4 for equal faceplates.",
            ),
        ),
        related=(
            "mechanical/G-7784",
            "mechanical/G-7785",
            "mechanical/G-7762",
        ),
        formula=_formula,
    )
)
