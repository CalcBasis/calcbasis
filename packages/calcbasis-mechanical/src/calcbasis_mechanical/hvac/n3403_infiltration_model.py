"""mechanical/N-3403 — infiltration from the leakage area with stack and wind."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import LBNL_INFILTRATION

CALC_ID = "mechanical/N-3403"


def _formula(v, ctx):
    area = v["leakage_area"] / 1e4
    difference = abs(v["indoor_temperature"] - v["outdoor_temperature"])
    stack = v["stack_factor"] ** 2 * difference
    wind = v["wind_factor"] ** 2 * v["wind_speed"] ** 2
    specific = math.sqrt(stack + wind)
    if specific <= 0.0:
        ctx.warn("no_force", "Neither a temperature difference nor wind is left: the model gives no infiltration.")
    flow = area * specific
    out = {
        "specific_infiltration": specific,
        "flow": flow * 3600.0,
        "stack_part": math.sqrt(stack),
        "wind_part": math.sqrt(wind),
        "stack_share": stack / (stack + wind) if stack + wind > 0.0 else 0.0,
    }
    if v["volume"] is not None:
        out["air_changes"] = flow * 3600.0 / v["volume"]
    if v["floor_area"] is not None:
        leakage = 1000.0 * area / v["floor_area"] * (v["height"] / 2.5) ** 0.3
        out["normalised_leakage"] = leakage
        out["changes_from_leakage"] = 1.44 * leakage * specific
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Infiltration of a house from its leakage area: stack and wind factors (LBL model)",
        version="1.0.0",
        summary=(
            "Air that leaks into a house by itself after the model of Lawrence Berkeley: the specific "
            "infiltration from the temperature difference and the wind speed with the stack and wind factors, the "
            "flow through the leakage area, the air changes and the share each force carries."
        ),
        keywords=(
            "LBL infiltration model",
            "specific infiltration",
            "stack factor",
            "wind factor",
            "natural infiltration of a house",
            "ASHRAE Standard 119 infiltration",
            "渗透风量估算",
            "热压系数",
            "风压系数",
            "自然渗透",
            "房屋渗透换气次数",
        ),
        inputs=(
            Param(
                "leakage_area",
                "Effective leakage area of the envelope at 4 Pa with a discharge coefficient of 1.",
                unit="cm**2",
                symbol="ELA",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "indoor_temperature",
                "Temperature inside.",
                unit="degC",
                symbol="t_i",
                hard_min=-20.0,
                hard_max=50.0,
                default=20.0,
                default_reason="a heated room",
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_o", hard_min=-60.0, hard_max=60.0
            ),
            Param(
                "wind_speed",
                "Wind speed at the house, not at the weather station.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_max=40.0,
            ),
            Param(
                "stack_factor",
                "Stack factor. 0.12 m/(s·K^0.5) for the usual house of ASHRAE Standard 119; less for a single storey, more for a tall one.",
                unit="m/(s*K**0.5)",
                symbol="f_s",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.12,
                default_reason="the value of ASHRAE Standard 119",
            ),
            Param(
                "wind_factor",
                "Wind factor, without a unit. 0.132 for the usual house of ASHRAE Standard 119 in open terrain.",
                unit="1",
                symbol="f_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.132,
                default_reason="the value of ASHRAE Standard 119",
            ),
            Param(
                "volume",
                "Volume of air in the house, for the air changes.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "floor_area",
                "Floor area, to work out the normalised leakage.",
                unit="m**2",
                symbol="A_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "height",
                "Height of the house, for the normalised leakage.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
                default=2.5,
                default_reason="a single storey of 2.5 m",
            ),
        ),
        outputs=(
            Output(
                "specific_infiltration", "Specific infiltration: the velocity through the leakage area.", "m/s", "s"
            ),
            Output("flow", "Air that leaks in.", "m**3/h", "Q"),
            Output("air_changes", "Air changes by infiltration.", "1/h", "ACH"),
            Output("stack_part", "Specific infiltration of the stack alone.", "m/s", "s_s"),
            Output("wind_part", "Specific infiltration of the wind alone.", "m/s", "s_w"),
            Output(
                "stack_share", "Share of the square of the specific infiltration that the stack carries.", "1", "x_s"
            ),
            Output("normalised_leakage", "Normalised leakage of ASHRAE Standard 119.", "1", "NL"),
            Output(
                "changes_from_leakage",
                (
                    "Air changes from the normalised leakage, with the constant of the report for a storey of about 2.5 "
                    "m."
                ),
                "1/h",
                "ACH_I",
            ),
        ),
        formulas=(
            "s = √(f_s²·ΔT + f_w²·v²)",
            "Q = ELA·s",
            "ACH = Q/V",
            "NL = 1000·(ELA/A_f)·(H/2.5 m)^0.3",
            "ACH_I = 1.44 s/(h·m)·NL·s",
        ),
        assumptions=(
            "The leakage area is the one at 4 Pa with a discharge coefficient of 1, as the model asks.",
            "The two forces add in quadrature, which is what the model of Lawrence Berkeley assumes.",
            "Only the difference of the temperatures counts, not which way it goes.",
        ),
        limitations=(
            (
                "The stack and wind factors stand for a whole kind of house: how the leaks are spread, the terrain "
                "and the shielding. The values of the standard are for usual houses in the United States; for another "
                "house they are only a guide."
            ),
            "The model gives a mean over the hour, not the flow at an instant.",
            (
                "Mechanical ventilation is not in the model. Where a fan runs, the two do not simply add; the larger "
                "one carries most of the flow."
            ),
            (
                "The wind speed is the one at the house. A speed from a weather station has to be brought to the site "
                "first, for example with mechanical/N-3408."
            ),
        ),
        sources=(LBNL_INFILTRATION,),
        related=(
            "mechanical/N-3402",
            "mechanical/N-3404",
            "mechanical/N-3001",
            "mechanical/N-3004",
        ),
        formula=_formula,
    )
)
