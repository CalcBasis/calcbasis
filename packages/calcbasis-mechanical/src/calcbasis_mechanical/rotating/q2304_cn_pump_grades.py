"""mechanical/Q-2304 — Energy efficiency grades of centrifugal pumps in China (GB 19762-2025)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CN_PUMP_GRADES, scope_error

CALC_ID = "mechanical/Q-2304"


# table 3: largest flow of the row, C1, C2, C3
CLEAR = {
    "end_suction": ((300.0, 161.33, 163.33, 168.33), (10000.0, 162.33, 163.33, 168.33)),
    "double": ((600.0, 161.33, 163.33, 168.33), (20000.0, 162.33, 163.33, 168.33)),
    "inline": ((300.0, 163.33, 165.33, 171.33), (3000.0, 164.33, 165.33, 171.33)),
    "multistage": ((100.0, 139.33, 142.33, 150.33), (3000.0, 140.33, 142.33, 150.33)),
    "light_multistage_vertical": ((300.0, 137.33, 139.33, 144.33),),
    "light_multistage_horizontal": ((300.0, 140.33, 142.33, 147.33),),
}
SINGLE_TERMS = (-8.44, -0.48, 0.09, 84.63, 8.5)
MULTI_TERMS = (-6.93, -0.19, -0.4, 72.67, 8.73)
# equations (4) to (7), highest power first
BASE_SINGLE = (4.7057338e-5, -6.6320555e-3, 1.5115754e-1, -1.4023278, 5.5234828, -8.3298912e-1, 4.1951745e1)
BASE_MULTI = (5.5836234e-4, -1.2499816e-2, 9.9576648e-2, -4.6811292e-1, 1.9459872, 1.4371144, 4.1467097e1)
SLOW = (3.7873403e-10, -1.7898913e-7, 3.4269717e-5, -3.4148047e-3, 1.9050630e-1, -6.0391904, 9.8970658e1)
FAST = (-1.1111111e-10, 1.6769231e-7, -1.0507265e-4, 3.4987040e-2, -6.5298720, 6.4773909e2, -2.6684155e4)
# table 2: steps of grades 1 to 3 below a specific speed of 60, below 120, up to 210, up to 300
STEPS = {
    ("petrochemical_single_stage", False): ((10, 5, -4), (4, 1, -6), (3, 1, -6), (3, 1, -6)),
    ("petrochemical_single_stage", True): ((11, 5, -5), (5, 1, -5), (3, 2, -5), (3, 2, -5)),
    ("petrochemical_multistage", False): ((5, 3, -5), (6, 4, -4), (1, -1, -5), (1, -1, -5)),
    ("petrochemical_multistage", True): ((3, 1, -4), (3, 1, -4), (1, -1, -5), (1, -1, -5)),
}


def _poly(terms, x):
    total = 0.0
    for term in terms:
        total = total * x + term
    return total


def _formula(v, ctx):
    kind, flow, stages = v["pump_type"], v["flow"], v["stages"]
    several = "multistage" in kind
    double = v["suction"] == "double"
    if several != (stages > 1):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the number of stages does not fit {kind}.",
            hint="Give 2 or more stages for multistage pumps and 1 for the others.",
        )
    if double and kind not in ("end_suction", "petrochemical_single_stage"):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: double suction does not go with {kind}.",
            hint="Use end_suction or petrochemical_single_stage.",
        )
    number = 3.65 * v["speed"] * math.sqrt(flow / 3600.0 / (2.0 if double else 1.0)) / (v["head"] / stages) ** 0.75
    out = {"specific_speed": number}
    if kind.startswith("petrochemical"):
        if not 20.0 <= number <= 300.0 or flow <= 5.0:
            raise scope_error(
                CALC_ID,
                f"the standard covers flows above 5 m³/h and specific speeds from 20 to 300, not {number:.4g}.",
                "Check flow, head, speed and stages.",
            )
        base = _poly(BASE_MULTI if several else BASE_SINGLE, math.log(min(flow, 3000.0)))
        change = _poly(SLOW, number) if number < 120.0 else _poly(FAST, number) if number > 210.0 else 0.0
        row = 0 if number < 60.0 else 1 if number < 120.0 else 2 if number <= 210.0 else 3
        limits = [base - change + step for step in STEPS[kind, flow > 300.0][row]]
        out["baseline"], out["correction"] = base / 100.0, change / 100.0
    else:
        rows = CLEAR["double" if double else kind]
        least = 50.0 if double else 5.0
        if not least <= flow <= rows[-1][0]:
            raise scope_error(
                CALC_ID,
                f"the standard covers {least:g} to {rows[-1][0]:g} m³/h for this kind of pump.",
                "Check flow and pump_type.",
            )
        constants = next(row for row in rows if flow <= row[0])[1:]
        a, b = math.log(number), math.log(flow)
        p, q, r, s, t = MULTI_TERMS if several else SINGLE_TERMS
        value = p * a * a + q * b * b + r * a * b + s * a + t * b
        limits = [value - c for c in constants]
        if not 20.0 <= number <= 300.0:
            ctx.warn(
                "specific_speed",
                f"The specific speed of {number:.4g} lies outside 20 to 300, the range the standard gives for petrochemical "
                "pumps; it gives none for clear water pumps.",
            )
    if not 0.0 < limits[2] < limits[0] < 100.0:
        raise scope_error(
            CALC_ID, "the formulas give no sensible efficiency here.", "Check flow, head, speed and stages."
        )
    for i, limit in enumerate(limits, 1):
        out[f"grade_{i}"] = limit / 100.0
    tested = v["measured_efficiency"]
    if tested is not None:
        out["grade"] = next((i for i, x in enumerate(limits, 1) if 100.0 * tested >= x - 1e-9), 0)
        out["margin"] = tested - limits[2] / 100.0
        if out["grade"] == 0:
            ctx.warn("below_limit", "The pump misses the lowest efficiency allowed in China.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Energy efficiency grades of centrifugal pumps in China (GB 19762-2025)",
        version="1.0.0",
        summary="Efficiency that a clear water or petrochemical centrifugal pump must reach at its best point for grades 1, 2 and 3 of GB 19762-2025, where grade 3 is the least allowed on the Chinese market, with the specific speed and the grade of a tested pump.",
        keywords=(
            "GB 19762-2025",
            "pump efficiency grade",
            "minimum allowable efficiency",
            "China energy label",
            "clear water pump",
            "petrochemical pump",
            "离心泵能效等级",
            "能效限定值",
            "清水离心泵",
            "石油化工离心泵",
            "节能水泵",
            "比转数",
        ),
        inputs=(
            Param(
                "pump_type",
                "Kind of pump. The first five are clear water pumps.",
                kind="choice",
                choices=(
                    "end_suction",
                    "inline",
                    "multistage",
                    "light_multistage_vertical",
                    "light_multistage_horizontal",
                    "petrochemical_single_stage",
                    "petrochemical_multistage",
                ),
            ),
            Param(
                "suction",
                "Single or double suction. Double suction is for end_suction and petrochemical_single_stage only.",
                kind="choice",
                choices=("single", "double"),
                required=False,
                default="single",
                default_reason="one eye takes the whole flow",
            ),
            Param(
                "flow",
                "Flow at the best efficiency point with the largest impeller, for the whole pump.",
                unit="m**3/h",
                symbol="Q",
                hard_min=5.0,
                hard_max=20000.0,
            ),
            Param(
                "head",
                "Head of the whole pump at that point.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("speed", "Speed.", unit="rpm", symbol="n", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "stages",
                "Number of stages.",
                symbol="N",
                required=False,
                default=1,
                default_reason="single stage pump",
                hard_min=1.0,
                whole=True,
                hard_max=100.0,
            ),
            Param(
                "measured_efficiency",
                "Efficiency found in the test at that point.",
                symbol="η",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "specific_speed",
                "Specific speed 3.65·n·√q/h^0.75 with rpm, m³/s for one eye and m for one stage.",
                "1",
                "n_s",
            ),
            Output("baseline", "Base value of a petrochemical pump.", "1", "η_b"),
            Output("correction", "Its correction for the specific speed.", "1", "Δη"),
            Output("grade_1", "Least efficiency for grade 1.", "1", "η_1"),
            Output("grade_2", "Least efficiency for grade 2.", "1", "η_2"),
            Output("grade_3", "Least efficiency for grade 3, the lowest value allowed.", "1", "η_3"),
            Output("grade", "Grade of the tested pump; 0 when it misses grade 3.", "1", "N_g"),
            Output("margin", "Tested efficiency less the lowest value allowed.", "1", "m"),
        ),
        formulas=(
            "n_s = 3.65·n·√q/(H/N)^0.75, q = Q in m³/s, half of it for double suction",
            "100·η_i = −8.44·a² − 0.48·b² + 0.09·a·b + 84.63·a + 8.5·b − C_i for one stage, a = ln n_s, b = ln Q",
            "100·η_i = −6.93·a² − 0.19·b² − 0.4·a·b + 72.67·a + 8.73·b − C_i for several stages",
            "η_i = η_b − Δη + c_i for petrochemical pumps, η_b a polynomial in ln Q, Δη one in n_s",
        ),
        assumptions=(
            "The point is the best efficiency point with the largest impeller at the basic design speed.",
            "The efficiency comes from a test of grade 2 after GB/T 3216.",
        ),
        limitations=(
            "Pumps without a shaft seal and pumps of non-metallic material are not covered, nor are petrochemical pumps with open impellers or for dirty liquids.",
            "The efficiency is that of the pump alone, without motor and drive.",
            "In force since 1 March 2026; it replaces GB 19762-2007 and GB 32284-2015.",
        ),
        sources=(CN_PUMP_GRADES,),
        related=(
            "mechanical/Q-1005",
            "mechanical/Q-2306",
            "mechanical/Q-1102",
        ),
        formula=_formula,
    )
)
