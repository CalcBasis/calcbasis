"""mechanical/C-2306 — Safe bearing pressure on rock (IS 12070)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is12070, not_negative, positive

CALC_ID = "mechanical/C-2306"
SCOPE = "Follows IS 12070:1987 with Amendment 1 of 2008. A newer edition may differ."
TONNE = 9.80665  # kPa for 1 t/m2
KINDS = {
    "massive_crystalline": 1000.0,
    "foliated": 400.0,
    "bedded_limestone": 400.0,
    "sedimentary": 250.0,
    "soft_or_broken": 100.0,
    "soft_shale": 30.0,
}
RMR = (
    (0.0, 30.0),
    (20.0, 45.0),
    (21.0, 48.0),
    (40.0, 135.0),
    (41.0, 141.0),
    (60.0, 280.0),
    (61.0, 288.0),
    (80.0, 440.0),
    (81.0, 448.0),
    (100.0, 600.0),
)
DEPTHS = ((0.0, 0.8), (1.0, 2.0), (4.0, 3.6), (10.0, 5.0))


def _line(x, points):
    for (x1, y1), (x2, y2) in zip(points, points[1:], strict=False):
        if x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return points[-1][1]


def _need(v, names, method):
    lost = [n for n in names if v[n] is None]
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: method {method} also needs {', '.join(lost)}.",
            hint="Give them, or choose another method.",
        )
    return [v[n] for n in names]


def _formula(v, ctx):
    method, factor = v["method"], v["condition_factor"]
    result = {}
    if method == "rock_kind":
        (kind,) = _need(v, ("rock_kind",), method)
        base = KINDS[kind] * TONNE
    elif method == "rmr":
        (rating,) = _need(v, ("rmr",), method)
        base = _line(rating, RMR) * TONNE
        if factor != 1.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the factor for water, cavities and slopes does not go with the RMR (9.1).",
                hint="The rating already holds these conditions. Leave condition_factor at 1.",
            )
    elif method == "core_strength":
        strength, spacing, opening, width = _need(
            v, ("core_strength", "joint_spacing", "joint_opening", "width"), method
        )
        most = 15.0 if v["joint_filling"] == "filled" else 10.0
        if spacing <= 0.3 or width <= 0.3 or opening >= most:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the formula needs joints more than 0.3 m apart and open less than {most:.0f} mm, and a footing wider than 0.3 m.",
                hint="Use the pressuremeter method or plate load tests for broken rock.",
            )
        joint = (3.0 + spacing / width) / (10.0 * math.sqrt(1.0 + 300.0 * opening / 1000.0 / spacing))
        base = 1000.0 * strength * joint
        result["joint_factor"] = joint
        if joint > 0.4:
            ctx.warn(
                "above_table",
                "The formula gives more than the 0.4 of Table 4. The value of the table for very wide joint spacing is used.",
            )
            base = 1000.0 * strength * 0.4
    else:
        limit, depth, width, gamma = _need(v, ("limit_pressure", "depth", "width", "unit_weight"), method)
        length = v["length"] if v["length"] is not None else width
        radius = math.sqrt(width * length / math.pi)
        kd = _line(depth / radius, DEPTHS)
        over = gamma * depth
        if limit <= over:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the limit pressure is not above the weight of the rock at this depth.",
                hint="Check the pressuremeter test.",
            )
        base = (over + kd * (limit - over)) / 3.0
        result["depth_factor"] = kd
    safe = factor * base
    pressure = v["pressure"]
    if pressure is not None:
        result["utilization"] = 100.0 * pressure / safe
        if pressure > safe * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", "The pressure below the foundation is above the safe value.")
    return {"safe_pressure": safe, "base_pressure": base, **result}


register(
    Calculation(
        id=CALC_ID,
        name="Safe bearing pressure on rock (IS 12070)",
        version="1.0.0",
        summary="Safe bearing pressure of a shallow foundation on rock from the kind of rock, the rock mass rating (RMR), the strength of cores with the joints, or pressuremeter tests.",
        keywords=(
            "IS 12070",
            "foundation on rock",
            "rock mass rating",
            "RMR",
            "core strength",
            "joint spacing",
            "pressuremeter",
            "safe bearing pressure rock",
            "岩石地基承载力",
            "岩体质量评分",
            "岩芯强度",
            "节理间距",
            "旁压试验",
            "印度规范岩石地基",
        ),
        inputs=(
            Param(
                "method",
                "Way to the pressure: rock_kind (Table 2), rmr (Table 3), core_strength (6.2) or pressuremeter (7.2).",
                kind="choice",
                choices=("rock_kind", "rmr", "core_strength", "pressuremeter"),
            ),
            Param(
                "rock_kind",
                "For rock_kind. massive_crystalline: granite, diorite, gneiss, trap; foliated: sound schist or slate; bedded_limestone: sound; sedimentary: hard shale and sandstone; soft_or_broken: rock except shale, and soft limestone; soft_shale.",
                kind="choice",
                choices=(
                    "massive_crystalline",
                    "foliated",
                    "bedded_limestone",
                    "sedimentary",
                    "soft_or_broken",
                    "soft_shale",
                ),
                required=False,
            ),
            Param(
                "rmr",
                "For rmr: rock mass rating, mean over a depth of one foundation width; of the upper part if it is poorer.",
                unit="1",
                symbol="R_m",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "core_strength",
                "For core_strength: mean uniaxial compressive strength of the cores.",
                "MPa",
                "q_o",
                False,
            ),
            positive("joint_spacing", "For core_strength: spacing of the joints.", "m", "S", False),
            not_negative("joint_opening", "For core_strength: opening of the joints.", "mm", "δ", False),
            Param(
                "joint_filling",
                "Joints open, or filled with soil or rock debris.",
                kind="choice",
                choices=("open", "filled"),
                default="open",
                default_reason="the tighter limit for the opening",
            ),
            positive("limit_pressure", "For pressuremeter: limit pressure of the test.", "kPa", "p_L", False),
            not_negative("depth", "For pressuremeter: depth of the foundation.", "m", "D_f", False),
            positive("unit_weight", "For pressuremeter: unit weight of the rock or soil above.", "kN/m**3", "γ", False),
            positive("width", "Width of the foundation, for core_strength and pressuremeter.", "m", "B_f", False),
            positive("length", "Length of the foundation, for pressuremeter; without it a square.", "m", "L_f", False),
            Param(
                "condition_factor",
                "Factor for water, cavities and slopes of clause 9.2, for example 0.75 below the water table with tight joints, 0.5 with major cavities.",
                unit="1",
                symbol="k_c",
                default=1.0,
                default_reason="dry, sound rock on level ground",
                hard_min=0.05,
                hard_max=1.0,
            ),
            positive("pressure", "Pressure below the foundation, to be compared.", "kPa", "p", False),
        ),
        outputs=(
            Output("safe_pressure", "Safe bearing pressure with the conditions.", "kPa", "q_s"),
            Output("base_pressure", "Pressure before the factor for the conditions.", "kPa", "q_b"),
            Output("joint_factor", "Factor for the joints, core_strength.", "1", "N_j"),
            Output("depth_factor", "Factor for the depth, pressuremeter.", "1", "K_d"),
            Output("utilization", "Pressure over the safe pressure.", "percent", "η"),
        ),
        formulas=(
            "q_s = k_c·q_b, η = p/q_s",
            "q_b: Table 2 by the kind of rock, or Table 3 linear in R_m",
            "q_b = q_o·N_j, N_j = (3 + S/B_f)/(10·√(1 + 300·δ/S)) ≤ 0.4",
            "q_b = (γ·D_f + K_d·(p_L − γ·D_f))/3",
            "K_d = 0.8, 2.0, 3.6, 5.0 at D_f/R = 0, 1, 4, 10, R = √(B_f·L_f/π)",
        ),
        assumptions=(
            "The surface of the rock is parallel to the base and the load has no sideways part.",
            "The factors of the standard already hold a safety factor of 3 for cores and pressuremeter tests.",
        ),
        limitations=(
            SCOPE,
            "Table 2 and Table 3 give net pressures, the core formula a gross pressure.",
            "The cap of 0.4 on N_j is the largest value of Table 4 and is used here on the safe side.",
            "The pressure must also stay below the strength of the lean concrete under the foundation (9.3).",
            "Joints that dip out of a slope need a much smaller factor; read it from clause 9.2 or make a slope analysis.",
        ),
        sources=(is12070("5.2, 5.3, 6.2, 7.2, 9.1 and 9.2, Tables 2 to 5", "Safe pressures and their factors."),),
        related=(
            "mechanical/C-2103",
            "mechanical/C-2209",
            "mechanical/C-1104",
            "mechanical/C-1107",
        ),
        formula=_formula,
    )
)
