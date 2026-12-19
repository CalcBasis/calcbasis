"""mechanical/G-1109 — GB 50017 lowest quality grade of structural steel by working temperature."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1109"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.3.3, 4.3.4",
    note="Grade A only above 0 °C in structures without a fatigue check, and Q235A preferably not in welded "
    "structures. Welded structures with a fatigue check: above 0 °C not below grade B; from 0 °C down to "
    "above −20 °C grade C for Q235 and Q345, grade D for Q390, Q420 and Q460; at −20 °C or below grade D "
    "for Q235 and Q345, grade E for Q390, Q420 and Q460. Non-welded structures with a fatigue check: one "
    "grade lower than welded, not below B. Tension members and tension plates of load-bearing members at "
    "−20 °C or below: preferably not thicker than 40 mm and not below grade C; not below grade D when the "
    "thickness or diameter is 40 mm or more. Method cited; text not reproduced. Checked against a public "
    "online copy of the text of GB 50017-2017 on 2026-12-19.",
)

GRADES = ("A", "B", "C", "D", "E")
STEELS = ("Q235", "Q345", "Q390", "Q420", "Q460")
STRUCTURES = ("no_fatigue", "fatigue_welded", "fatigue_non_welded")


def fatigue_welded_grade(steel: str, temperature: float) -> int:
    """Index into GRADES for a welded structure with a fatigue check."""
    lower = steel in ("Q235", "Q345")
    if temperature > 0.0:
        return 1
    if temperature > -20.0:
        return 2 if lower else 3
    return 3 if lower else 4


def lowest_grade(steel: str, structure: str, temperature: float, tension: bool, thickness: float | None) -> int:
    if structure == "fatigue_welded":
        grade = fatigue_welded_grade(steel, temperature)
    elif structure == "fatigue_non_welded":
        grade = max(1, fatigue_welded_grade(steel, temperature) - 1)
    else:
        grade = 0 if temperature > 0.0 else 1
    if tension and temperature <= -20.0:
        grade = max(grade, 3 if thickness is not None and thickness >= 40.0 else 2)
    return grade


def _formula(v, ctx):
    tension = v["tension_part"] == "yes"
    grade = lowest_grade(v["steel"], v["structure"], v["temperature"], tension, v["thickness"])
    out = {"grade_index": float(grade)}
    if grade == 0 and v["steel"] == "Q235":
        ctx.warn("q235a_not_for_welding", "Q235A is preferably not used in welded structures.")
    if tension and v["temperature"] <= -20.0 and v["thickness"] is not None and v["thickness"] > 40.0:
        ctx.warn("thick_tension_plate", "Tension parts at −20 °C or below are preferably not thicker than 40 mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Lowest quality grade of structural steel by working temperature (GB 50017)",
        version="1.0.0",
        summary=(
            "Lowest quality grade (A to E) of Q235 to Q460 steel for the working temperature, whether the "
            "structure is welded and needs a fatigue check, and for tension parts in the cold, per GB 50017 "
            "clauses 4.3.3 and 4.3.4."
        ),
        keywords=(
            "GB 50017 steel quality grade selection",
            "Q345 grade B C D E working temperature",
            "impact toughness requirement fatigue welded structure",
            "low temperature steel grade tension member",
            "钢材质量等级选用",
            "工作温度 冲击韧性 Q345C Q345D",
            "需验算疲劳 焊接结构 钢材等级",
            "低温 受拉构件 质量等级",
        ),
        inputs=(
            Param("steel", "Steel designation.", kind="choice", choices=STEELS),
            Param(
                "structure",
                "No fatigue check, welded with a fatigue check, or non-welded with a fatigue check.",
                kind="choice",
                choices=STRUCTURES,
            ),
            Param(
                "temperature",
                "Working temperature of the structure.",
                unit="degC",
                symbol="T",
                hard_min=-60.0,
                hard_max=150.0,
            ),
            Param(
                "tension_part",
                "The part is a tension member or a tension plate of a load-bearing member.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="The extra rule of clause 4.3.4 applies to tension parts only.",
            ),
            Param(
                "thickness",
                "Thickness or diameter of the tension part.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("grade_index", "Lowest quality grade as a number: 0 = A, 1 = B, 2 = C, 3 = D, 4 = E.", "1", "g"),
        ),
        formulas=(
            "fatigue, welded, T > 0 °C: B",
            "fatigue, welded, −20 °C < T ≤ 0 °C: C (Q235, Q345) or D (Q390 to Q460)",
            "fatigue, welded, T ≤ −20 °C: D (Q235, Q345) or E (Q390 to Q460)",
            "fatigue, non-welded: one grade lower, not below B",
            "no fatigue: A above 0 °C",
            "tension parts at T ≤ −20 °C: C, or D for t ≥ 40 mm",
        ),
        assumptions=(
            "Without a fatigue check and at 0 °C or below the lowest grade is taken as B, since grade A is "
            "allowed above 0 °C only.",
            "Medium-duty crane girders for cranes of 50 t or more are entered as structures with a fatigue check.",
        ),
        limitations=(
            "Grade E is not produced in every designation and Q235 has no grade E; check availability in the "
            "product standard.",
            "Through-thickness (Z) properties, GB/T 19879 plate for important tension plates and the rules "
            "for plastic design are not covered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-1107",),
        formula=_formula,
    )
)
