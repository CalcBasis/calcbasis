"""mechanical/C-6813 — Allowed pile stress and least steel (IS 2911, Hong Kong)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import hk_foundations, is2911, is2911_precast, positive

CALC_ID = "mechanical/C-6813"
SCOPE = "Follows IS 2911 (Part 1/Sec 2 and 3):2010 or the Hong Kong Code of Practice for Foundations 2017."


def _formula(v, ctx):
    rule, load = v["rule"], v["load"]
    steel_pile = rule in ("hk_steel_driven", "hk_steel_bored")
    if v["wind"] == "yes" and not rule.startswith("hk"):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: only the Hong Kong code raises the stress by 25 % for wind here.",
            hint="Set wind to no.",
        )
    raised = 1.25 if v["wind"] == "yes" else 1.0
    result = {}
    if steel_pile:
        if v["section_area"] is None or v["yield_strength"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a steel pile needs section_area and yield_strength.",
                hint="section_area is the area of the steel.",
            )
        stress = (0.3 if rule == "hk_steel_driven" else 0.5) * v["yield_strength"] * raised
        result = {"allowed_stress": stress, "allowed_load": stress * v["section_area"] / 1000.0}
        if rule == "hk_steel_bored":
            wet, studs = v["under_water"] == "yes", v["shear_studs"] == "yes"
            bond = (480.0 if wet else 600.0) if studs else (320.0 if wet else 400.0)
            result["allowed_bond"] = bond
            if v["bond_perimeter"] is not None:
                result["bond_length"] = load / (bond * v["bond_perimeter"])
    else:
        cube = v["concrete_strength"]
        if cube is None or (v["pile_size"] is None and v["section_area"] is None):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a concrete pile needs concrete_strength and pile_size or section_area.",
                hint="concrete_strength is the cube strength.",
            )
        area = v["section_area"]
        if area is None:
            area = v["pile_size"] ** 2 * (math.pi / 4.0 if v["shape"] == "round" else 1.0)
        if rule in ("is2911_bored", "hk_cast_in_place") and cube < (25.0 if rule == "is2911_bored" else 0.0) * (
            1.0 - 1e-9
        ):
            ctx.warn("weak_concrete", "Bored piles need at least M25 (IS 2911 Part 1/Sec 2, 7.3.3).")
        if rule == "is2911_bored":
            result = {"allowed_stress": 0.25 * cube, "least_steel": 0.004 * area, "steel_ratio": 0.4}
        elif rule == "hk_precast":
            result = {"allowed_stress": 0.2 * cube * raised}
        elif rule == "hk_cast_in_place":
            result = {"design_cube_strength": 0.8 * cube if v["under_water"] == "yes" else cube}
        else:
            if v["pile_length"] is None or v["pile_size"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: {rule} needs pile_length and pile_size.",
                    hint="The steel and the prestress follow from length over least width.",
                )
            slender = v["pile_length"] * 1000.0 / v["pile_size"]
            result["slenderness"] = slender
            if slender > 50.0 * (1.0 + 1e-9):
                ctx.warn(
                    "long_pile", f"The pile is {slender:.3g} times as long as wide. IS 2911 advises at most 50 times."
                )
            if rule == "is2911_prestressed":
                kept = v["prestress"]
                if kept is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: is2911_prestressed needs prestress.",
                        hint="Prestress in the concrete after all losses.",
                    )
                if kept >= 0.25 * cube:
                    raise CalcError(
                        "out_of_scope",
                        f"{CALC_ID}: the prestress uses the whole 25 % of the cube strength.",
                        hint="Lower the prestress or use stronger concrete.",
                    )
                result |= {"allowed_stress": 0.25 * cube - kept, "least_prestress": 0.07 * slender}
                if kept < 0.07 * slender * (1.0 - 1e-9):
                    ctx.warn(
                        "little_prestress",
                        f"The prestress should be at least {0.07 * slender:.3g} MPa for this length (9.3.1).",
                    )
            else:
                share = 1.25 if slender < 30.0 * (1.0 - 1e-9) else 1.5
                result |= {"least_steel": share / 100.0 * area, "steel_ratio": share}
        if "allowed_stress" in result:
            result["allowed_load"] = result["allowed_stress"] * area / 1000.0
        result["working_stress"] = load * 1000.0 / area
        result["section"] = area
    if "allowed_load" in result:
        use = 100.0 * load / result["allowed_load"]
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the allowed load of the section.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Allowed pile stress and least steel (IS 2911, Hong Kong)",
        version="1.0.0",
        summary="Allowed stress and load of the section of a concrete or steel pile under working loads and the least reinforcement, to IS 2911 (Part 1):2010 and the Hong Kong foundation code of 2017.",
        keywords=(
            "load the concrete of a pile can take",
            "桩身混凝土能承受多大的力",
            "allowable stress of pile",
            "structural capacity of pile",
            "minimum reinforcement of pile",
            "bored pile",
            "precast pile",
            "steel H-pile",
            "concrete under water",
            "IS 2911",
            "Hong Kong",
            "桩身容许应力",
            "桩身强度",
            "桩身最小配筋率",
            "预制桩",
            "钢桩",
            "香港地基守则",
            "印度桩基规范",
        ),
        inputs=(
            Param(
                "rule",
                "is2911_bored: bored concrete pile. is2911_precast: driven precast pile, least steel only. is2911_prestressed: driven prestressed pile. hk_precast: driven precast concrete. hk_cast_in_place: only the strength to design with. hk_steel_driven and hk_steel_bored: steel piles that are driven, or set in a bored hole or jacked.",
                kind="choice",
                choices=(
                    "is2911_bored",
                    "is2911_precast",
                    "is2911_prestressed",
                    "hk_precast",
                    "hk_cast_in_place",
                    "hk_steel_driven",
                    "hk_steel_bored",
                ),
            ),
            positive("load", "Working load of the pile.", "kN", "N"),
            Param(
                "shape",
                "Section of the concrete pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="most piles are round",
            ),
            positive("pile_size", "Diameter, or side of a square pile.", "mm", "d", False),
            positive(
                "section_area",
                "Area of the section: steel of a steel pile, or concrete of a hollow pile.",
                "mm**2",
                "A",
                False,
            ),
            positive("concrete_strength", "Cube strength of the concrete at 28 days.", "MPa", "f_cu", False),
            positive("yield_strength", "Yield strength of a steel pile.", "MPa", "f_y", False),
            positive("pile_length", "Length of a precast pile.", "m", "L", False),
            positive("prestress", "Prestress of the concrete after losses.", "MPa", "σ_cp", False),
            Param(
                "under_water",
                "Hong Kong: is concrete or grout placed under water, or may groundwater come in?",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the lower strength",
            ),
            Param(
                "shear_studs",
                "Hong Kong: are shear studs welded to the steel pile?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the lower bond",
            ),
            positive("bond_perimeter", "Perimeter of the steel pile in the grout.", "m", "U_s", False),
            Param(
                "wind",
                "Hong Kong: is the load above the normal working load only because of wind? The stress may then be 25 % higher.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the lower stress",
            ),
        ),
        outputs=(
            Output("allowed_stress", "Allowed mean stress of the section.", "MPa", "σ_a"),
            Output("allowed_load", "Allowed load of the section.", "kN", "N_a"),
            Output("utilization", "Load over the allowed load.", "percent", "η"),
            Output("working_stress", "Mean stress in the concrete under the load.", "MPa", "σ_w"),
            Output("section", "Area that was used.", "mm**2", "A_c"),
            Output("least_steel", "Least area of the main bars.", "mm**2", "A_s"),
            Output("steel_ratio", "Least steel ratio.", "percent", "ρ_min"),
            Output("slenderness", "Length over least width.", "1", "λ_d"),
            Output("least_prestress", "Least prestress after losses for this length.", "MPa", "σ_min"),
            Output("design_cube_strength", "Cube strength to design with.", "MPa", "f_cd"),
            Output("allowed_bond", "Allowed bond between steel and grout.", "kPa", "τ_a"),
            Output("bond_length", "Length in the grout that passes on the load.", "m", "L_b"),
        ),
        formulas=(
            "IS 2911 bored: σ_a = 0.25·f_cu, A_s = 0.4 %·A",
            "IS 2911 precast: A_s = 1.25 %·A for L/d < 30, else 1.5 %",
            "IS 2911 prestressed: σ_a = 0.25·f_cu − σ_cp, σ_min = 0.07·L/d",
            "Hong Kong precast, driven: σ_a = 0.2·f_cu",
            "Hong Kong under water: f_cd = 0.8·f_cu",
            "Hong Kong steel: σ_a = 0.3·f_y driven, 0.5·f_y bored or jacked",
            "L_b = N/(τ_a·U_s), τ_a = 400, 320, with studs 600, 480 kPa",
        ),
        assumptions=(
            "The load acts in the middle and the ground holds the pile, so it does not buckle.",
            "The stress is the load over the whole section.",
        ),
        limitations=(
            SCOPE,
            "This is the strength of the pile itself. The ground may carry less.",
            "IS 2911 also asks for at least 6 bars, links of 8 mm or more and 50 mm of cover. A permanent casing may allow a higher stress.",
            "IS 2911 (Part 1/Sec 3) prints 1.5 percent both for 30 to 40 times and for more than 40 times the least width.",
            "IS 2911 can also be read as 25 percent of the cube strength after the prestress is taken off. The lower reading is used.",
            "For concrete in the sea, Hong Kong counts concrete placed under water as grade C25.",
        ),
        sources=(
            is2911("6.11 and 7.3", "Stress and reinforcement of bored piles."),
            is2911_precast("6.11.4, 6.12.1 and 9.2 to 9.3", "Reinforcement and prestress of precast piles."),
            hk_foundations("2.5.5", "Stresses of concrete, steel and bond."),
        ),
        related=(
            "mechanical/C-6801",
            "mechanical/C-6812",
            "mechanical/C-6210",
            "mechanical/C-6809",
        ),
        formula=_formula,
    )
)
