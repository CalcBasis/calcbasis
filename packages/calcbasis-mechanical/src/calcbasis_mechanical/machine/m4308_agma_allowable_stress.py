"""mechanical/M-4308 — AGMA allowable bending and contact stress of a gear."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._agma import (
    GRADE,
    NOTES,
    RELIABILITY,
    SHIGLEY,
    TEMPERATURE,
    hardness_ratio_factor,
    reliability_factor,
    steel_strength,
)
from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-4308"
# bending life factor below the bend of the curves: (factor, exponent)
SHORT = {"case_carburized": (6.1514, 0.1192), "nitrided": (3.517, 0.0817)}
STEEL = ((400.0, 9.4518, 0.148), (250.0, 4.9404, 0.1045), (160.0, 2.3194, 0.0538))
LONG = {"general": ((1.3558, 0.0178), (1.4488, 0.023)), "critical": ((1.6831, 0.0323), (2.466, 0.056))}


def _short(kind: str, hardness: float | None) -> tuple[float, float]:
    if kind != "through_hardened":
        return SHORT[kind]
    for least, factor, power in STEEL:
        if hardness is not None and hardness >= least:
            return factor, power
    return STEEL[-1][1:]


def life_factors(kind: str, hardness: float | None, cycles: float, service: str = "general") -> tuple[float, float]:
    """Y_N for bending and Z_N for contact. Both curves meet the long life line where they cross it."""
    (bend, bend_power), (touch, touch_power) = LONG[service]
    factor, power = _short(kind, hardness)
    first, first_power = (1.249, 0.0138) if kind == "nitrided" else (2.466, 0.056)
    long_y, short_y = bend * cycles**-bend_power, factor * cycles**-power
    long_z, short_z = touch * cycles**-touch_power, first * cycles**-first_power
    return (short_y if cycles < 3e6 else long_y), (short_z if cycles < 1e7 else long_z)


def _formula(v, ctx):
    kind, hardness, cycles = v["heat_treatment"], v["hardness"], v["load_cycles"]
    bend, touch = v["bending_strength"], v["contact_strength"]
    if bend is None or touch is None:
        if kind != "through_hardened" or hardness is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the strength of this gear is not known.",
                hint="Give hardness for through-hardened steel; for case-hardened or nitrided gears give bending_strength and "
                "contact_strength.",
            )
        found = steel_strength(CALC_ID, hardness, v["steel_grade"])
        bend, touch = bend if bend is not None else found[0], touch if touch is not None else found[1]
    y, z = life_factors(kind, hardness, cycles, v["service"])
    reliable = reliability_factor(v["reliability"])
    work = 1.0
    if v["pinion_hardness"] is not None or v["gear_ratio"] is not None:
        if v["pinion_hardness"] is None or v["gear_ratio"] is None or hardness is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the hardness ratio factor needs both hardnesses and the gear ratio.",
                hint="Give hardness (of this gear), pinion_hardness and gear_ratio, or leave the last two out.",
            )
        work = hardness_ratio_factor(v["pinion_hardness"], hardness, v["gear_ratio"])
    lower = v["temperature_factor"] * reliable
    out = {
        "allowable_bending": bend * y / (v["bending_safety"] * lower),
        "allowable_contact": touch * z * work / (v["contact_safety"] * lower),
        "bending_number": bend,
        "contact_number": touch,
        "bending_life_factor": y,
        "contact_life_factor": z,
        "reliability_factor": reliable,
        "hardness_factor": work,
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="AGMA allowable stresses of a gear",
        version="1.0.0",
        summary="Allowable bending and contact stress of a steel gear from its hardness and grade, the number of load cycles, the reliability "
        "and the temperature, by the textbook version of the AGMA method.",
        keywords=(
            "AGMA allowable stress",
            "allowable bending stress number",
            "allowable contact stress number",
            "stress cycle factor YN ZN",
            "reliability factor KR",
            "hardness ratio factor CH",
            "gear strength from Brinell hardness",
            "齿轮许用应力 AGMA",
            "许用弯曲应力",
            "许用接触应力",
            "应力循环系数",
            "可靠度系数",
        ),
        inputs=(
            Param(
                "heat_treatment",
                "Heat treatment of the gear.",
                kind="choice",
                choices=("through_hardened", "case_carburized", "nitrided"),
                default="through_hardened",
                default_reason="strengths follow from the hardness",
            ),
            optional(
                "hardness", "Brinell hardness of this gear, 160 to 400 HB for the strengths of steel.", None, "HB"
            ),
            GRADE,
            optional("bending_strength", "Bending strength number, if known.", "MPa", "S_t"),
            optional("contact_strength", "Contact strength number, if known.", "MPa", "S_c"),
            Param(
                "load_cycles",
                "Number of load cycles of a tooth in the wanted life.",
                symbol="N",
                hard_min=1e4,
                hard_max=1e11,
            ),
            Param(
                "service",
                "General use takes the upper line for long lives, critical use the lower one.",
                kind="choice",
                choices=tuple(LONG),
                default="general",
                default_reason="usual industrial gears",
            ),
            RELIABILITY,
            TEMPERATURE,
            optional(
                "pinion_hardness",
                "Brinell hardness of the pinion, if this is the softer gear that runs with it.",
                None,
                "HB_P",
            ),
            Param(
                "gear_ratio",
                "Gear ratio, for the same case.",
                symbol="m_G",
                required=False,
                hard_min=1.0,
            ),
            positive(
                "bending_safety",
                "Wanted safety factor against bending.",
                None,
                "S_F",
                required=False,
                default=1.0,
                default_reason="limit stress itself",
            ),
            positive(
                "contact_safety",
                "Wanted safety factor against pitting.",
                None,
                "S_H",
                required=False,
                default=1.0,
                default_reason="limit stress itself",
            ),
        ),
        outputs=(
            Output("allowable_bending", "Allowable bending stress.", "MPa", "σ_all"),
            Output("allowable_contact", "Allowable contact stress.", "MPa", "σ_c,all"),
            Output("bending_number", "Bending strength number.", "MPa", "S_t"),
            Output("contact_number", "Contact strength number.", "MPa", "S_c"),
            Output("bending_life_factor", "Stress cycle factor for bending.", "1", "Y_N"),
            Output("contact_life_factor", "Stress cycle factor for contact.", "1", "Z_N"),
            Output("reliability_factor", "Reliability factor.", "1", "K_R"),
            Output("hardness_factor", "Hardness ratio factor.", "1", "C_H"),
        ),
        formulas=(
            "grade 1: S_t = 0.533·HB + 88.3, S_c = 2.22·HB + 200 (MPa)",
            "grade 2: S_t = 0.703·HB + 113, S_c = 2.41·HB + 237 (MPa)",
            "N ≥ 3·10⁶: Y_N = 1.3558·N^(−0.0178), critical 1.6831·N^(−0.0323); below: a·N^(−b)",
            "a, b: 400 HB 9.4518, 0.148; 250 HB 4.9404, 0.1045; 160 HB 2.3194, 0.0538",
            "a, b: case-carburized 6.1514, 0.1192; nitrided 3.517, 0.0817",
            "N ≥ 10⁷: Z_N = 1.4488·N^(−0.023), critical 2.466·N^(−0.056)",
            "N < 10⁷: Z_N = 2.466·N^(−0.056), nitrided 1.249·N^(−0.0138)",
            "R < 0.99: K_R = 0.658 − 0.0759·ln(1 − R), else K_R = 0.50 − 0.109·ln(1 − R)",
            "C_H = 1 + A'·(m_G − 1), k = HB_P/HB",
            "k < 1.2: A' = 0; 1.2 ≤ k ≤ 1.7: A' = 0.00898·k − 0.00829; k > 1.7: A' = 0.00698",
            "σ_all = S_t·Y_N/(S_F·K_T·K_R), σ_c,all = S_c·Z_N·C_H/(S_H·K_T·K_R)",
        ),
        assumptions=(
            "Between the hardnesses of the bending curves the curve of the lower hardness is taken, which is on the safe side.",
            "The load on the teeth acts in one direction.",
        ),
        limitations=(
            "Teeth loaded in both directions, as on idlers and planets, bear only about 70 % of the bending stress.",
            "Strengths of case-hardened and nitrided gears must be given; they depend on the case and the grade.",
            "The two parts of the reliability factor do not quite meet at 99 %.",
        ),
        sources=(SHIGLEY, NOTES),
        related=("mechanical/M-4309", "mechanical/M-4202", "mechanical/M-4203"),
        formula=_formula,
    )
)
