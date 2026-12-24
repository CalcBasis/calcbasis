"""mechanical/C-9512 — Stability of the base of an excavation: heave, uplift and seepage (JGJ 120)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50007, jgj120, not_negative, positive, zero

CALC_ID = "mechanical/C-9512"
SCOPE = "Follows JGJ 120-2012 and GB 50007-2011. Local rules for deep excavations come first."
_HEAVE = {"1": 1.8, "2": 1.6, "3": 1.4}
_SEEPAGE = {"1": 1.6, "2": 1.5, "3": 1.4}


def _formula(v, ctx):
    level, depth = v["safety_grade"], v["excavation_depth"]
    wall = v["embedded_depth"]
    result: dict[str, float] = {}

    def check(name: str, value: float, needed: float, text: str) -> None:
        result[f"{name}_safety"] = value
        result[f"{name}_needed"] = needed
        if value < needed * (1.0 - 1e-9):
            ctx.warn(f"{name}_too_low", f"{text}: the safety is {value:.4g}, needed is {needed:.4g}.")

    cohesion, friction = v["cohesion"], v["friction_angle"]
    if (cohesion is None) != (friction is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: heave needs cohesion and friction_angle.",
            hint="Enter 0 for the one that is missing.",
        )
    if cohesion is not None:
        inside, outside = v["unit_weight_inside"], v["unit_weight_outside"]
        if wall is None or inside is None or outside is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: heave needs embedded_depth and both unit weights.",
                hint="Natural unit weights of the soil down to the foot of the wall.",
            )
        below = wall if v["weak_layer_depth"] is None else v["weak_layer_depth"]
        if below < wall * (1.0 - 1e-9):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: weak_layer_depth is above the foot of the wall.",
                hint="It counts from the base of the excavation, like embedded_depth.",
            )
        friction = math.radians(friction)
        if friction == 0.0:
            n_q, n_c = 1.0, 5.14
        else:
            n_q = math.tan(math.pi / 4.0 + friction / 2.0) ** 2 * math.exp(math.pi * math.tan(friction))
            n_c = (n_q - 1.0) / math.tan(friction)
        load = outside * (depth + below) + v["surcharge"]
        clay = friction == 0.0
        needed = max(_HEAVE[level], 1.6) if clay else _HEAVE[level]
        check("heave", (inside * below * n_q + cohesion * n_c) / load, needed, "Heave of the base")
    head = v["confined_head"]
    if (head is None) != (v["cover_thickness"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: uplift needs confined_head and cover_thickness.",
            hint="Water head above the top of the aquifer, and soil between base and aquifer.",
        )
    if head is not None:
        if v["cover_unit_weight"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: uplift needs cover_unit_weight.",
                hint="Natural or saturated unit weight of the soil above the aquifer.",
            )
        weight = v["cover_thickness"] * v["cover_unit_weight"]
        check("uplift", weight / (head * 10.0), 1.1, "Uplift by confined water")
        result["allowed_head"] = weight / (1.1 * 10.0)
    if v["head_difference"] is not None:
        if v["cutoff_depth"] is None or v["aquifer_depth"] is None or v["effective_unit_weight"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: seepage needs cutoff_depth, aquifer_depth and effective_unit_weight.",
                hint="aquifer_depth runs from the water level or the top of the aquifer down to the base of the excavation.",
            )
        path = 2.0 * v["cutoff_depth"] + 0.8 * v["aquifer_depth"]
        needed = _SEEPAGE[level]
        flow = v["head_difference"] * 10.0
        check("seepage", path * v["effective_unit_weight"] / flow, needed, "Boiling of the base")
        result["least_cutoff_depth"] = max(
            (needed * flow / v["effective_unit_weight"] - 0.8 * v["aquifer_depth"]) / 2.0, 0.0
        )
    if not result:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: there is nothing to check.",
            hint="Give the values for heave, uplift or seepage.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stability of the base of an excavation: heave, uplift and seepage (JGJ 120)",
        version="1.0.0",
        summary="Safety against heave of the soil below a supported excavation, against break-up of the base by confined ground water, and against boiling below a hanging cut-off wall, to JGJ 120-2012, 4.2.4 and Appendix C, with the clay formula of GB 50007-2011.",
        keywords=(
            "bottom of an excavation",
            "基坑底顶破",
            "excavation",
            "base heave",
            "basal stability",
            "hydraulic uplift",
            "confined aquifer",
            "piping",
            "boiling",
            "cut-off wall",
            "embedded depth",
            "JGJ 120",
            "基坑",
            "坑底抗隆起",
            "抗突涌",
            "承压水",
            "流土稳定性",
            "悬挂式截水帷幕",
            "嵌固深度",
            "坑底隆起",
        ),
        inputs=(
            Param(
                "safety_grade",
                "Safety grade of the excavation: 1 very serious consequences, 2 serious, 3 not serious.",
                kind="choice",
                choices=("1", "2", "3"),
            ),
            positive("excavation_depth", "Depth of the excavation.", "m", "h"),
            positive(
                "embedded_depth", "Depth of the wall below the base of the excavation. For heave.", "m", "l_d", False
            ),
            not_negative(
                "cohesion", "Cohesion of the soil below the wall. For φ = 0 the undrained strength.", "kPa", "c", False
            ),
            not_negative("friction_angle", "Friction angle of the soil below the wall.", "deg", "φ", False),
            positive(
                "unit_weight_inside",
                "Natural unit weight of the soil from the base of the excavation to the foot of the wall.",
                "kN/m**3",
                "γ_m2",
                False,
            ),
            positive(
                "unit_weight_outside",
                "Natural unit weight of the soil outside down to the foot of the wall.",
                "kN/m**3",
                "γ_m1",
                False,
            ),
            positive(
                "weak_layer_depth",
                "Depth of the top of a weak layer below the base, when it lies below the foot of the wall. Cohesion and friction are then those of the weak layer.",
                "m",
                "D_w",
                False,
            ),
            zero(
                "surcharge",
                "Load on the ground beside the excavation.",
                "kPa",
                "q_0",
                "no load stands beside the excavation",
            ),
            positive("confined_head", "Head of the confined water above the top of its aquifer.", "m", "h_w", False),
            positive(
                "cover_thickness",
                "Soil between the base of the excavation and the top of the confined aquifer.",
                "m",
                "D",
                False,
            ),
            positive("cover_unit_weight", "Mean natural unit weight of this soil.", "kN/m**3", "γ_c", False),
            positive("head_difference", "Difference of the water levels outside and inside.", "m", "Δh", False),
            positive(
                "cutoff_depth", "Depth of the hanging cut-off wall below the base of the excavation.", "m", "l_c", False
            ),
            not_negative(
                "aquifer_depth",
                "Depth from the water table, or from the top of a confined aquifer, to the base of the excavation.",
                "m",
                "D_1",
                False,
            ),
            positive("effective_unit_weight", "Effective unit weight of the soil under water.", "kN/m**3", "γ'", False),
        ),
        outputs=(
            Output("heave_safety", "Safety against heave.", "1", "K_b"),
            Output("heave_needed", "Needed safety against heave.", "1", "K_bn"),
            Output("uplift_safety", "Safety against uplift by confined water.", "1", "K_h"),
            Output("uplift_needed", "Needed safety against uplift.", "1", "K_hn"),
            Output("allowed_head", "Largest head above the aquifer that keeps the base safe.", "m", "h_a"),
            Output("seepage_safety", "Safety against boiling.", "1", "K_f"),
            Output("seepage_needed", "Needed safety against boiling.", "1", "K_fn"),
            Output("least_cutoff_depth", "Least depth of the cut-off wall below the base.", "m", "l_min"),
        ),
        formulas=(
            "N_q = tan²(45° + φ/2)·exp(π·tan(φ)), N_c = (N_q − 1)/tan(φ), 5.14 for φ = 0",
            "K_b = (γ_m2·l_d·N_q + c·N_c)/(γ_m1·(h + l_d) + q_0), with D_w in place of l_d for a weak layer below",
            "K_h = D·γ_c/(h_w·γ_w)",
            "K_f = (2·l_c + 0.8·D_1)·γ'/(Δh·γ_w)",
            "K_bn = 1.8, 1.6, 1.4 for grades 1, 2, 3, at least 1.6 for φ = 0; K_hn = 1.1; K_fn = 1.6, 1.5, 1.4",
            "h_a = D·γ_c/(1.1·γ_w)",
            "l_min = (K_fn·Δh·γ_w/γ' − 0.8·D_1)/2",
        ),
        assumptions=(
            "Unit weight of water γ_w = 10 kN/m³.",
            "For clay with φ = 0 the formula is that of GB 50007, Appendix V, with its limit of 1.60.",
        ),
        limitations=(
            SCOPE,
            "The heave formula leaves out the shear strength beside the block and does not hold for very small embedded depths.",
            "A wall without supports or anchors needs no heave check.",
            "For soft clay the standard also asks for a check with a slip circle about the lowest support (4.2.5).",
            "The seepage formula holds for one even aquifer. Use a flow net or a numerical method for layers.",
            "Gravel and sand with gaps in the grading also need a check against washing out of the fines.",
        ),
        sources=(
            jgj120("4.2.4, C.0.1, C.0.2", "Heave, uplift by confined water, and boiling below a hanging cut-off wall."),
            gb50007("Appendices V and W", "Heave of soft clay and uplift by confined water."),
        ),
        related=(
            "mechanical/C-9404",
            "mechanical/C-2412",
            "mechanical/C-9501",
        ),
        formula=_formula,
    )
)
