"""mechanical/Q-6302 — Least efficiency of a fan in the European Union (Regulation 2024/1834)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import FAN_RULE, scope_error

CALC_ID = "mechanical/Q-6302"


# efficiency grades N of Table 1: static (categories A and C), total (B and D)
GRADES = {
    "axial": (50.0, 64.0),
    "backward_inclined": (52.0, 57.0),
    "forward_curved": (52.0, 57.0),
    "other_centrifugal": (64.0, 67.0),
}
CENTRIFUGAL = ("forward_curved", "backward_inclined", "other_centrifugal")


def _formula(v, ctx):
    kind, power, total = v["fan_type"], v["input_power"], v["category"] in "BD"
    if kind == "forward_curved" and power >= 5.0:
        kind = "other_centrifugal"
    if v["low_noise"] == "yes" and (kind != "axial" or power < 10.0):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: only axial fans of 10 kW or more count as low noise fans.",
            hint="Leave low_noise at no.",
        )
    if kind == "jet":
        if power < 0.75:
            raise scope_error(CALC_ID, "jet fans have a least efficiency from 750 W on.", "Check the input power.")
        slope, shift = (7.32, -21.25) if power < 10.0 else (1.73, -8.35)
        grade = 50.0
    else:
        slope, shift = (4.56, -10.5) if power < 10.0 else (1.1, -2.6)
        if kind == "mixed_flow":
            if total:
                grade = 67.0
            elif v["flow_angle"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: a mixed flow fan needs flow_angle.",
                    hint="It lies between 20° and 70°.",
                )
            else:
                grade = 57.0 + 7.0 * (math.floor(v["flow_angle"] + 0.5) - 45.0) / 25.0
        elif kind != "cross_flow":
            grade = GRADES[kind][total]
    small = total and power < 10.0 and v["fan_type"] in CENTRIFUGAL and (v["specific_speed"] or 1.0) < 0.12
    if kind == "cross_flow":
        out = {"least_efficiency": 0.21}
        if not total:
            ctx.warn("category", "The limit of cross flow fans holds for total efficiency, categories B and D.")
    elif small:
        out = {"least_efficiency": 2.95 * v["specific_speed"] + 0.2}
    else:
        for name, factor in (("dual_use", 0.9), ("reversible", 0.85), ("low_noise", 0.9)):
            if v[name] == "yes":
                grade *= factor
        out = {"grade": grade, "least_efficiency": (slope * math.log(power) + shift + grade) / 100.0}
    if v["measured_efficiency"] is not None:
        out["margin"] = v["measured_efficiency"] - out["least_efficiency"]
        if "grade" in out:
            out["reached_grade"] = 100.0 * v["measured_efficiency"] - slope * math.log(power) - shift
        if out["margin"] < 0.0:
            ctx.warn("too_low", "The fan misses the least efficiency.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Least efficiency of a fan in the European Union (Regulation 2024/1834)",
        version="1.0.0",
        summary="Least efficiency that a fan driven by a motor of 125 W to 500 kW must reach on the market of the European Union from 24 July 2026, by type, measurement category and electric input power, with the factors for dual use, reversible and low noise fans and the check of a measured efficiency.",
        keywords=(
            "fan efficiency grade",
            "ecodesign fans",
            "Regulation (EU) 2024/1834",
            "ErP fan",
            "minimum fan efficiency",
            "欧盟风机能效",
            "风机最低效率",
            "生态设计",
            "能效等级 N",
        ),
        inputs=(
            Param(
                "fan_type",
                "Type of fan. Backward curved and radial fans are other_centrifugal; forward curved fans of 5 kW or more are treated like them.",
                kind="choice",
                choices=(
                    "axial",
                    "forward_curved",
                    "backward_inclined",
                    "other_centrifugal",
                    "mixed_flow",
                    "jet",
                    "cross_flow",
                ),
            ),
            Param(
                "category",
                "Measurement category: A free inlet and outlet, B ducted outlet, C ducted inlet, D ducted on both sides. A and C use static, B and D total efficiency.",
                kind="choice",
                choices=("A", "B", "C", "D"),
                required=False,
                default="A",
                default_reason="free inlet and outlet",
            ),
            Param(
                "input_power",
                "Electric input power at the best point.",
                unit="kW",
                symbol="P_e",
                hard_min=0.125,
                hard_max=500.0,
            ),
            Param(
                "flow_angle",
                "Fan flow angle of a mixed flow fan.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=20.0,
                hard_max=70.0,
            ),
            Param(
                "dual_use",
                "Designed for ventilation and for emergency use.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="ordinary fan",
            ),
            Param(
                "reversible",
                "Reaches at least 80 % of its flow in reverse.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="ordinary fan",
            ),
            Param(
                "low_noise",
                "Axial fan of 10 kW or more with a noise value of at most 32 dB(A).",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="ordinary fan",
            ),
            Param(
                "specific_speed",
                "Specific speed of the regulation, for small centrifugal fans.",
                symbol="σ_BEP",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "measured_efficiency",
                "Efficiency found by the method of the regulation.",
                symbol="η_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("grade", "Efficiency grade after the factors.", "1", "N"),
            Output("least_efficiency", "Least efficiency.", "1", "η_min"),
            Output("margin", "Measured less least efficiency.", "1", "Δη"),
            Output("reached_grade", "Efficiency grade that the fan reaches.", "1", "N_r"),
        ),
        formulas=(
            "P_e < 10 kW: η_min = [4.56·ln(P_e) − 10.5 + N]/100",
            "P_e ≥ 10 kW: η_min = [1.1·ln(P_e) − 2.6 + N]/100",
            "jet fans: [7.32·ln(P_e) − 21.25 + N]/100 or [1.73·ln(P_e) − 8.35 + N]/100",
            "mixed flow, static: N = 57 + 7·(α − 45)/25",
            "centrifugal, σ_BEP < 0.12, P_e < 10 kW, total: η_min = 2.95·σ_BEP + 0.2",
        ),
        assumptions=(
            "The efficiency is that of the whole fan with motor and drive, found by Annex III of the regulation at the best point.",
            "The factors for special fans multiply the grade, not the efficiency.",
        ),
        limitations=(
            "Fans outside the scope of the regulation, such as those for more than 100 °C or for explosive atmospheres, are listed in its Article 1.",
            "The regulation asks for information and spare parts as well.",
        ),
        sources=(FAN_RULE,),
        related=(
            "mechanical/Q-6001",
            "mechanical/Q-2306",
            "mechanical/Q-8202",
        ),
        formula=_formula,
    )
)
