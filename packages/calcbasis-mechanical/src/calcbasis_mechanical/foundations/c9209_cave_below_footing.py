"""mechanical/C-9209 — Footing above caves in limestone or above soil caves (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, positive, statics

CALC_ID = "mechanical/C-9209"
SCOPE = "Follows GB 50007-2011, 6.6. It needs a site investigation that has found the caves."


def _formula(v, ctx):
    kind, light, rock = v["case"], v["design_grade"] == "C", v["rock"] == "hard"
    soil, wide = v["soil_thickness"], v["footing_width"]
    result = {}
    passed = 0.0

    def need(*names):
        missing = [n for n in names if v[n] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the case {kind} needs {' and '.join(missing)}.",
                hint="See the text of these inputs.",
            )

    if kind == "cave_in_rock":
        need("cave_span", "roof_thickness")
        ratio = v["roof_thickness"] / v["cave_span"]
        result["roof_ratio"] = ratio
        if rock and ratio >= 1.0 - 1e-9:
            passed = 1.0
        elif rock and v["footing_over_cave"] == "yes":
            passed = 2.0
        if v["roof_load"] is not None:
            result["roof_stress"] = stress = (
                v["roof_load"] * v["cave_span"] ** 2 / (2.0 * v["roof_thickness"] ** 2) / 1000.0
            )
            result["roof_shear"] = 0.75 * v["roof_load"] * v["cave_span"] / v["roof_thickness"] / 1000.0
            if v["rock_tension"] is not None:
                result["roof_utilization"] = use = 100.0 * stress / v["rock_tension"]
                if use > 100.0 * (1.0 + 1e-9):
                    ctx.warn(
                        "roof_too_thin", f"As a beam the roof uses {use:.4g} % of the tensile strength of the rock."
                    )
    elif kind == "soil_above_rock":
        need("soil_thickness", "footing_width")
        limit = (3.0 if v["footing"] == "pad" else 6.0) * wide
        result |= {"soil_ratio": soil / wide, "needed_soil": limit}
        if soil > limit * (1.0 + 1e-9):
            if light and v["soil_caves"] == "no":
                passed = 3.0
        elif (
            light
            and v["fill_capacity"] is not None
            and v["fill_capacity"] > 150.0 * (1.0 + 1e-9)
            and v["washed_out"] == "no"
        ):
            passed = 4.0
    else:
        need("void_share")
        result["rock_share"] = 100.0 - v["void_share"]
        if v["rock_pressure"] is not None:
            result["pressure_on_rock"] = v["rock_pressure"] / (1.0 - v["void_share"] / 100.0)
        if light and v["void_share"] < 25.0 * (1.0 - 1e-9):
            need("rock_pressure", "rock_capacity")
            if result["pressure_on_rock"] <= v["rock_capacity"] * (1.0 + 1e-9):
                passed = 5.0
    if v["beam_height"] is not None:
        result["support_length"] = 1.5 * v["beam_height"]
        if v["cave_span"] is not None:
            result["beam_length"] = v["cave_span"] + 3.0 * v["beam_height"]
    if passed == 0.0:
        ctx.warn(
            "check_the_cave",
            "None of the rules lets you leave the cave out. Check the stability of the cave (6.6.7), then fill it, span it or go below it (6.6.9).",
        )
    return {"negligible": 1.0 if passed else 0.0, "rule": passed, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Footing above caves in limestone or above soil caves (GB 50007)",
        version="1.0.0",
        summary="Rules of GB 50007, 6.6, when a cave below a footing may be left out of account, the roof of the cave as a rock beam, and the support length of a beam that spans the hole.",
        keywords=(
            "房子下面有溶洞",
            "build a house above a cave",
            "karst",
            "cave",
            "cavity",
            "limestone",
            "sinkhole",
            "soil cave",
            "roof thickness",
            "spanning beam",
            "ground stability",
            "岩溶",
            "溶洞",
            "土洞",
            "顶板厚度",
            "洞跨",
            "岩溶地基",
            "跨越结构",
            "支承长度",
            "地基稳定性",
            "GB 50007",
        ),
        inputs=(
            Param(
                "case",
                "cave_in_rock for a cave with a roof of rock, soil_above_rock for a footing on soil above rock with holes, holes_in_base for upright holes in the rock right below the footing.",
                kind="choice",
                choices=("cave_in_rock", "soil_above_rock", "holes_in_base"),
            ),
            Param(
                "design_grade",
                "Design grade of the foundation (GB 50007, 3.0.1): C (丙级) with small loads, or A and B.",
                kind="choice",
                choices=("A_or_B", "C"),
                default="A_or_B",
                default_reason="the rules for grade C do not help then",
            ),
            Param(
                "rock",
                "hard for intact or fairly intact rock that is hard or fairly hard, other for the rest.",
                kind="choice",
                choices=("hard", "other"),
                default="other",
                default_reason="the rules for hard rock do not help then",
            ),
            positive("cave_span", "Span of the cave or of the hole.", "m", "l_c", False),
            positive("roof_thickness", "Thickness of the rock above the cave.", "m", "h_r", False),
            Param(
                "footing_over_cave",
                "Is the footing larger than the cave in plan, with enough support on sound rock all around?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="not shown yet",
            ),
            positive(
                "roof_load",
                "Load on the roof with its own weight and the pressure of the footing.",
                "kPa",
                "q_r",
                False,
            ),
            positive("rock_tension", "Tensile strength of the rock that you allow, with safety.", "MPa", "f_rt", False),
            Param(
                "footing",
                "pad for single footings, strip for strip footings.",
                kind="choice",
                choices=("pad", "strip"),
                default="strip",
                default_reason="the stricter of the two rules",
            ),
            positive("footing_width", "Width of the footing.", "m", "b", False),
            positive(
                "soil_thickness",
                "Thickness of the soil between the footing and the rock or the roof of the cave.",
                "m",
                "h_s",
                False,
            ),
            Param(
                "soil_caves",
                "Can caves form in this soil, for example by moving ground water?",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the safe side, unless the investigation rules it out",
            ),
            positive("fill_capacity", "Characteristic bearing capacity of the fill in the hole.", "kPa", "f_ak", False),
            Param(
                "washed_out",
                "Can water wash the fill out?",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="the safe side, unless the investigation rules it out",
            ),
            Param(
                "void_share",
                "Area of upright holes over the area of the base.",
                unit="percent",
                symbol="ω",
                required=False,
                hard_min=0.0,
                hard_max=99.0,
            ),
            positive("rock_pressure", "Mean pressure below the whole base.", "kPa", "p_k", False),
            positive("rock_capacity", "Characteristic bearing capacity of the rock.", "kPa", "f_a", False),
            positive("beam_height", "Height of a beam that spans the hole.", "m", "h_b", False),
        ),
        outputs=(
            Output("negligible", "1 when a rule lets you leave the cave out, 0 when not.", "1", "k_0"),
            Output(
                "rule",
                "Rule that holds: 1 roof as thick as the span, 2 footing larger than the cave, 3 thick soil, 4 filled hole, 5 small holes, 0 none.",
                "1",
                "n_r",
            ),
            Output("roof_ratio", "Roof thickness over span.", "1", "r_h"),
            Output("roof_stress", "Bending stress of the roof as a beam with fixed ends.", "MPa", "σ_r"),
            Output("roof_shear", "Shear stress of the roof at its ends.", "MPa", "τ_r"),
            Output("roof_utilization", "Bending stress over the strength.", "percent", "η_r"),
            Output("soil_ratio", "Soil thickness over the width of the footing.", "1", "r_s"),
            Output("needed_soil", "Soil thickness from which the hole does not matter.", "m", "h_s0"),
            Output("rock_share", "Part of the base that stands on rock.", "percent", "ω_r"),
            Output("pressure_on_rock", "Pressure on the rest of the rock.", "kPa", "p_r"),
            Output(
                "support_length", "Least support of the spanning beam on sound rock at each end, to exceed.", "m", "a_b"
            ),
            Output("beam_length", "Length of the spanning beam with both supports.", "m", "L_b"),
        ),
        formulas=(
            "h_r ≥ l_c, or a footing larger than the cave with enough support (hard rock, 6.6.5)",
            "h_s > 3·b (pad) or 6·b (strip), no soil caves (grade C, 6.6.6)",
            "h_s below that: hole filled, f_ak > 150 kPa, no washing out (grade C)",
            "ω < 25 % and p_k/(1 − ω) ≤ f_a (grade C)",
            "σ_r = q_r·l_c²/(2·h_r²), τ_r = 0.75·q_r·l_c/h_r (beam with fixed ends)",
            "a_b > 1.5·h_b (6.6.9)",
        ),
        assumptions=(
            "The rules look at one cave at a time.",
            "The roof is a strip of even thickness without joints, fixed at both ends.",
        ),
        limitations=(
            SCOPE,
            "The rock beam is our own statics, not part of the code. Joints in the roof can make it worthless.",
            "The code gives rules only for hard rock (all grades) and for grade C with small loads.",
            "Near a free face also check tipping and sliding along the joints (6.6.7).",
            "Places with many shallow, unstable caves, soil caves or poor drainage must not carry a building without treatment (6.6.4).",
        ),
        sources=(
            gb50007("6.6.4 to 6.6.9", "When caves count, and how to span them."),
            statics,
        ),
        related=(
            "mechanical/C-2103",
            "mechanical/C-4304",
            "mechanical/C-6105",
        ),
        formula=_formula,
    )
)
