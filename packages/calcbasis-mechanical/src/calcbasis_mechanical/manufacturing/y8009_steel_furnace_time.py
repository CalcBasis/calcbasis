"""mechanical/Y-8009 — furnace temperature and time for heat treating steel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MIL_STEEL, scope_error

CALC_ID = "mechanical/Y-8009"


# temperatures in °F as printed: normalize, anneal, austenitize
STEELS = {
    "1025": ((1600, 1700), (1575, 1650), (1575, 1650)),
    "1035": ((1600, 1700), (1575, 1650), (1525, 1575)),
    "1045": ((1600, 1700), (1550, 1600), (1475, 1550)),
    "1095": ((1500, 1600), (1450, 1525), (1450, 1525)),
    "3140": ((1600, 1700), (1450, 1525), (1475, 1525)),
    "4037": ((1600, 1700), (1525, 1575), (1525, 1575)),
    "4130": ((1600, 1700), (1500, 1600), (1550, 1600)),
    "4135": ((1600, 1700), (1525, 1575), (1550, 1600)),
    "4140": ((1600, 1700), (1525, 1575), (1550, 1600)),
    "4150": ((1525, 1650), (1500, 1550), (1500, 1550)),
    "4330V": ((1600, 1700), (1525, 1600), (1550, 1650)),
    "4335V": ((1600, 1700), (1525, 1600), (1550, 1650)),
    "4340": ((1600, 1700), (1525, 1575), (1500, 1550)),
    "4640": ((1600, 1700), (1525, 1575), (1500, 1550)),
    "6150": ((1600, 1700), (1525, 1575), (1550, 1625)),
    "8630": ((1600, 1700), (1525, 1575), (1525, 1600)),
    "8735": ((1600, 1700), (1525, 1575), (1525, 1600)),
    "8740": ((1600, 1700), (1500, 1575), (1525, 1575)),
    "52100": ((1600, 1700), None, (1500, 1575)),
}
STAINLESS = {
    "304": (1850, 2050),
    "304L": (1850, 2050),
    "309": (1900, 2050),
    "310": (1900, 2050),
    "316": (1900, 2050),
    "316L": (1900, 2050),
    "321": (1750, 2050),
    "347": (1800, 2050),
    "348": (1800, 2050),
}
SINGLE_TEMPER = ("1095", "6150", "52100")  # the double temper does not apply to them
COOL_END = {"4330V": 800, "4335V": 800, "4340": 800, "4640": 750}
# thickness in inches up to: heating up in a furnace and in salt, least holding, in minutes
TIMES = (
    (0.25, 20, 10, 15),
    (0.5, 30, 10, 25),
    (1.0, 45, 10, 30),
    (1.5, 60, 15, 30),
    (2.0, 75, 20, 30),
    (2.5, 90, 25, 40),
    (3.0, 105, 30, 45),
    (3.5, 120, 35, 55),
    (4.0, 135, 40, 60),
    (5.0, 165, 50, 75),
    (6.0, 195, 60, 90),
    (7.0, 225, 75, 105),
    (8.0, 255, 90, 120),
)
STAINLESS_TIMES = ((0.1, 20), (0.25, 25), (0.5, 45), (1.0, 60), (1.5, 75), (2.0, 90), (2.5, 105), (3.0, 120))


def _formula(v, ctx):
    steel, treatment = v["steel"], v["treatment"]
    inch = v["thickness"] / 25.4 * (1.0 - 1.0e-9)
    if steel in STAINLESS:
        if treatment != "anneal":
            raise scope_error(CALC_ID, "austenitic stainless steel is only annealed here.", "Set treatment to anneal.")
        if v["target_strength"] is not None:
            raise scope_error(CALC_ID, "austenitic stainless steel is not tempered.", "Leave out target_strength.")
        if v["copper_plated"] == "yes" or v["heating"] == "salt_bath":
            raise scope_error(
                CALC_ID, "the table for stainless steel is for bare parts in a furnace.", "Change the inputs."
            )
        row = next((hold for limit, hold in STAINLESS_TIMES if inch <= limit), None)
        if row is None:
            raise scope_error(CALC_ID, "the table for stainless steel ends at 3 inches (76.2 mm).", "Use trials.")
        low, high = STAINLESS[steel]
        return {
            "temperature_low": celsius(low),
            "temperature_high": celsius(high),
            "holding_time": float(row),
        }
    row = next((line for line in TIMES if inch <= line[0]), None)
    if row is None:
        raise scope_error(CALC_ID, "the table ends at 8 inches (203.2 mm).", "Use thermocouples in the part.")
    heat_up = float(row[2] if v["heating"] == "salt_bath" else row[1])
    if v["copper_plated"] == "yes":
        heat_up *= 1.5
        ctx.warn("copper_plated", "Copper plate slows the heating: the time shown is the least; prove it by a trial.")
    if treatment == "stress_relief":
        low, high, hold = 1000, 1250, 120.0
    else:
        band = STEELS[steel][("normalize", "anneal", "austenitize").index(treatment)]
        if band is None:
            raise scope_error(CALC_ID, "52100 needs a special annealing cycle.", "Ask the maker of the steel.")
        (low, high), hold = band, float(row[3])
        if steel == "52100" and treatment == "normalize":
            ctx.warn("not_recommended", "The specification does not recommend normalizing 52100.")
    out = {
        "temperature_low": celsius(low),
        "temperature_high": celsius(high),
        "heat_up_time": heat_up,
        "holding_time": hold,
        "furnace_time": heat_up + hold,
    }
    if treatment != "stress_relief":
        out["longest_holding"] = 2.0 * hold
    if treatment == "anneal" and steel not in ("1025", "1035", "1045", "1095", "4037", "4130", "8630", "8735"):
        out["furnace_cool_end"] = celsius(COOL_END.get(steel, 1000))
    if v["target_strength"] is not None:
        strong = v["target_strength"] >= HIGH_STRENGTH
        out["temper_time"] = (
            120.0 + 60.0 * max(0, math.ceil(inch - 1.0)) if strong else 60.0 * max(1.0, v["thickness"] / 25.4)
        )
        out["tempers"] = 2.0 if strong and steel not in SINGLE_TEMPER else 1.0
    return out


HIGH_STRENGTH = 220.0 * 6.894757293  # 220 ksi in MPa


def celsius(fahrenheit: float) -> float:
    return (fahrenheit - 32.0) / 1.8


register(
    Calculation(
        id=CALC_ID,
        name="Furnace temperature and time for heat treating steel",
        version="1.0.1",
        summary="Temperature range, heat-up time and holding time for normalizing, annealing, hardening and stress relieving common alloy and austenitic stainless steels after a US military specification, with the time and number of tempers.",
        keywords=(
            "soaking time",
            "holding time",
            "normalizing",
            "annealing",
            "austenitizing",
            "tempering time",
            "stress relief",
            "保温时间",
            "加热时间",
            "正火",
            "退火",
            "淬火温度",
            "回火时间",
        ),
        inputs=(
            Param(
                "steel",
                "Steel by its AISI number.",
                kind="choice",
                choices=(
                    "1025",
                    "1035",
                    "1045",
                    "1095",
                    "3140",
                    "4037",
                    "4130",
                    "4135",
                    "4140",
                    "4150",
                    "4330V",
                    "4335V",
                    "4340",
                    "4640",
                    "6150",
                    "8630",
                    "8735",
                    "8740",
                    "52100",
                    "304",
                    "304L",
                    "309",
                    "310",
                    "316",
                    "316L",
                    "321",
                    "347",
                    "348",
                ),
            ),
            Param(
                "treatment",
                "What the furnace is to do; stress_relief means before hardening.",
                kind="choice",
                choices=("normalize", "anneal", "austenitize", "stress_relief"),
            ),
            Param(
                "thickness",
                "Smallest dimension of the heaviest section.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "heating",
                "Furnace with air or protective gas, or a salt bath.",
                kind="choice",
                choices=("furnace", "salt_bath"),
                required=False,
                default="furnace",
                default_reason="most common",
            ),
            Param(
                "copper_plated",
                "Whether the part is copper plated.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="bare part",
            ),
            Param(
                "target_strength",
                "Tensile strength after tempering, for the time of the temper.",
                unit="MPa",
                symbol="R_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("temperature_low", "Lower end of the temperature range.", "degC", "T_1"),
            Output("temperature_high", "Upper end of the temperature range.", "degC", "T_2"),
            Output("heat_up_time", "Suggested time to heat up.", "min", "t_h"),
            Output("holding_time", "Least time at temperature.", "min", "t_s"),
            Output("longest_holding", "Longest advisable time at temperature.", "min", "t_m"),
            Output("furnace_time", "Heating up and least holding together.", "min", "t_f"),
            Output("temper_time", "Least time of each temper.", "min", "t_a"),
            Output("tempers", "Least number of tempers.", "1", "n_a"),
            Output(
                "furnace_cool_end",
                "Temperature down to which an annealed alloy steel is cooled in the furnace.",
                "degC",
                "T_c",
            ),
        ),
        formulas=(
            "t_f = t_h + t_s",
            "t_m = 2·t_s",
            "Temper below 1517 MPa: t_a = 1 h·max(1, t/25.4 mm)",
            "Temper from 1517 MPa: t_a = 2 h + 1 h·⌈t/25.4 mm − 1⌉, twice (1095, 6150 and 52100 once)",
        ),
        assumptions=(
            "Simple solid shapes that are heated from all sides, with room between the parts.",
            "Heating up starts when all indicators are within 10 °F of the set temperature; holding starts when the part itself is at temperature.",
        ),
        limitations=(
            "The specification was cancelled in 1999 in favour of SAE AMS-H-6875; parts are treated after AMS 2759. The numbers are for reference.",
            "Only steels with a common tempering rule are included. H-11, D6AC, 9Ni-4Co, Hy-Tuf and AF 1410 have rules of their own.",
            "The temperature of the temper and the quenchant are not given: they follow from the steel and the strength.",
        ),
        sources=(MIL_STEEL,),
        related=(
            "mechanical/Y-8001",
            "mechanical/Y-8002",
            "mechanical/Y-8006",
            "mechanical/Y-8010",
        ),
        formula=_formula,
    )
)
