"""mechanical/Q-2306 — Least efficiency of water pumps, MEI (EU 547/2012)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MEI, scope_error

CALC_ID = "mechanical/Q-2306"


C_VALUES = {  # pump type and speed: C for MEI 0.10 and 0.40
    ("ESOB", "1450"): (132.58, 128.07),
    ("ESOB", "2900"): (135.60, 130.27),
    ("ESCC", "1450"): (132.74, 128.46),
    ("ESCC", "2900"): (135.93, 130.77),
    ("ESCCi", "1450"): (136.67, 132.30),
    ("ESCCi", "2900"): (139.45, 133.69),
    ("MS-V", "2900"): (138.19, 133.95),
    ("MSS", "2900"): (134.31, 128.79),
}


def _formula(v, ctx):
    kind, speed, stages = v["pump_type"], v["nominal_speed"], v["stages"]
    if (kind, speed) not in C_VALUES:
        raise scope_error(
            CALC_ID, f"the regulation has no value for {kind} at {speed} rpm.", "Multistage pumps have 2900 rpm."
        )
    flow, head = v["flow"], v["head"]
    ns = float(speed) * math.sqrt(flow / 3600.0) / (head / stages) ** 0.75
    if kind.startswith("ES"):
        if stages != 1.0:
            raise CalcError("invalid_value", f"{CALC_ID}: an end suction pump has one stage.", hint="Leave stages out.")
        if not 6.0 <= ns <= 80.0:
            raise scope_error(
                CALC_ID, f"the specific speed {ns:.4g} is outside 6 to 80 rpm.", "The regulation leaves such pumps out."
            )
        if flow < 6.0:
            raise scope_error(
                CALC_ID, "the regulation starts at a rated flow of 6 m³/h.", "Smaller pumps are left out."
            )
        if head > (90.0 if speed == "1450" else 140.0):
            raise scope_error(
                CALC_ID,
                "the head is above 90 m at 1450 rpm or 140 m at 2900 rpm.",
                "The regulation leaves such pumps out.",
            )
    else:
        if stages < 2.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a multistage pump needs its stages.", hint="Give two or more."
            )
        if kind == "MS-V" and flow > 100.0:
            raise scope_error(
                CALC_ID, "vertical multistage pumps are covered up to 100 m³/h.", "Larger ones are left out."
            )
        if stages != (3.0 if kind == "MS-V" else 9.0):
            ctx.warn(
                "stages", "The test is made with 3 stages (MS-V) or 9 stages (MSS), or the next larger number on offer."
            )
    x, y = math.log(ns), math.log(flow)
    base = 88.59 * x + 13.46 * y - 11.48 * x * x - 0.85 * y * y - 0.38 * x * y
    first, second = C_VALUES[kind, speed]
    least = (base - second) / 100.0
    if base - first <= 0.0:
        raise scope_error(
            CALC_ID, "the formula gives no positive efficiency for this small pump.", "Check the flow and the head."
        )
    limits = {"efficiency": least, "part_load_efficiency": 0.947 * least, "overload_efficiency": 0.985 * least}
    out = {
        "least_efficiency": least,
        "least_part_load_efficiency": limits["part_load_efficiency"],
        "least_overload_efficiency": limits["overload_efficiency"],
        "least_efficiency_2013": (base - first) / 100.0,
        "specific_speed": ns,
        "c_value": second,
    }
    margins = [v[n] - limits[n] for n in limits if v[n] is not None]
    if margins:
        out["margin"] = min(margins)
        if out["margin"] < 0.0:
            ctx.warn("below_limit", "A measured efficiency is below the limit for MEI 0.4.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least efficiency of water pumps, MEI (EU 547/2012)",
        version="1.0.0",
        summary="Least hydraulic efficiency that Regulation (EU) No 547/2012 asks of a clean water pump at its best point, at part load and at overload, from flow, head, speed and design, and the check of measured efficiencies.",
        keywords=(
            "MEI",
            "minimum efficiency index",
            "547/2012",
            "ecodesign water pump",
            "ESOB ESCC ESCCi MS-V MSS",
            "最低效率指数",
            "欧盟水泵能效",
            "水泵生态设计",
        ),
        inputs=(
            Param(
                "pump_type",
                "Design: ESOB end suction with own bearings, ESCC close coupled, ESCCi close coupled inline, MS-V vertical multistage, MSS submersible multistage.",
                kind="choice",
                choices=("ESOB", "ESCC", "ESCCi", "MS-V", "MSS"),
            ),
            Param(
                "nominal_speed",
                "Nominal speed in rpm. Multistage pumps have 2900 only.",
                kind="choice",
                choices=("1450", "2900"),
            ),
            Param(
                "flow",
                "Flow at the best efficiency point, full impeller.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "head",
                "Head of the whole pump at this flow.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "stages",
                "Number of stages of the pump tested.",
                symbol="i",
                required=False,
                default=1,
                default_reason="single stage",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "efficiency",
                "Measured efficiency at the best point.",
                symbol="η_BEP",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "part_load_efficiency",
                "Measured efficiency at 75 % of the flow.",
                symbol="η_PL",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "overload_efficiency",
                "Measured efficiency at 110 % of the flow.",
                symbol="η_OL",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output(
                "least_efficiency", "Least efficiency at the best point for MEI 0.4, in force since 2015.", "1", "η_B"
            ),
            Output("least_part_load_efficiency", "Least efficiency at 75 % of the flow.", "1", "η_P"),
            Output("least_overload_efficiency", "Least efficiency at 110 % of the flow.", "1", "η_O"),
            Output(
                "least_efficiency_2013",
                "Least efficiency at the best point for MEI 0.1, the step of 2013.",
                "1",
                "η_B1",
            ),
            Output("specific_speed", "Specific speed of one stage with rpm, m³/s and m.", "1", "n_s"),
            Output("c_value", "Constant C for MEI 0.4.", "1", "C"),
            Output("margin", "Smallest measured efficiency less its limit.", "1", "Δη"),
        ),
        formulas=(
            "n_s = n·√Q/(H/i)^0.75, Q in m³/s",
            "η_B = 88.59·x + 13.46·y − 11.48·x² − 0.85·y² − 0.38·x·y − C in %, x = ln n_s, y = ln Q, Q in m³/h",
            "η_P = 0.947·η_B, η_O = 0.985·η_B",
        ),
        assumptions=(
            "The efficiencies belong to the full impeller and to clean cold water.",
            "The efficiency is the hydraulic one of the pump alone, without the motor.",
        ),
        limitations=(
            "Pumps for fire fighting only, self-priming and displacement pumps are left out of the regulation.",
            "End suction pumps are covered up to 16 bar and 150 kW, vertical multistage pumps up to 25 bar, submersible ones with 4 or 6 inch diameter; these limits are not checked.",
            "Market surveillance allows deviations that are not part of the design value.",
        ),
        sources=(MEI,),
        related=(
            "mechanical/P-338",
            "mechanical/P-340",
            "mechanical/Q-1105",
        ),
        formula=_formula,
    )
)
