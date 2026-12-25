"""mechanical/R-1101 — Creep coefficient of concrete (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._abroad import (
    CEMENT,
    CYLINDER,
    check_range,
    en1992,
    en_modulus,
)

CALC_ID = "mechanical/R-1101"


def _formula(v, ctx):
    f, moist = v["concrete_strength"], v["humidity"]
    check_range("en1992", f, None, CALC_ID)
    if not 40.0 * (1 - 1e-9) <= moist <= 100.0 * (1 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the humidity must be 40 to 100 %.",
            hint="Use about 50 % inside and 80 % outside.",
        )
    start, end = v["loading_age"], v["age"]
    if end <= start:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: age must be above loading_age.", hint="Both count from the day of casting."
        )
    mean = f + 8.0
    size = 2.0 * v["area"] / v["perimeter"]
    a1, a2, a3 = ((35.0 / mean) ** p if mean > 35.0 else 1.0 for p in (0.7, 0.2, 0.5))
    climate = (1.0 + (1.0 - moist / 100.0) / (0.1 * size ** (1.0 / 3.0)) * a1) * a2
    ripe = start
    if v["temperature"] is not None:
        if not 0.0 <= v["temperature"] <= 80.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the temperature must be 0 to 80 °C.",
                hint="It is the mean temperature between casting and loading.",
            )
        ripe = start * math.exp(-(4000.0 / (273.0 + v["temperature"]) - 13.65))
    power = {"slow": -1.0, "normal": 0.0, "rapid": 1.0}[v["cement_class"]]
    ripe = max(ripe * (9.0 / (2.0 + ripe**1.2) + 1.0) ** power, 0.5)
    young = 1.0 / (0.1 + ripe**0.2)
    strong = 16.8 / math.sqrt(mean)
    notional = climate * strong * young
    slow = min(1.5 * (1.0 + (0.012 * moist) ** 18) * size + 250.0 * a3, 1500.0 * a3)
    grown = ((end - start) / (slow + end - start)) ** 0.3
    creep, raised = notional * grown, 1.0
    if v["stress_ratio"] > 0.45:
        raised = math.exp(1.5 * (v["stress_ratio"] - 0.45))
        ctx.warn(
            "high_stress",
            "The stress is above 45 % of the strength at loading. Creep then grows faster than the stress, and the results count this.",
        )
    return {
        "creep": raised * creep,
        "final_creep": raised * notional,
        "linear_creep": creep,
        "notional_size": size,
        "adjusted_age": ripe,
        "humidity_factor": climate,
        "strength_factor": strong,
        "age_factor": young,
        "time_factor": grown,
        "stress_factor": raised,
        "effective_modulus": en_modulus(f) / (1.0 + raised * creep) / 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Creep coefficient of concrete (EN 1992-1-1)",
        version="1.0.0",
        summary="Creep coefficient at any age from the humidity, the size of the member, the cement and the age at loading, to EN 1992-1-1, Annex B.",
        keywords=(
            "creep",
            "creep coefficient",
            "notional size",
            "relative humidity",
            "age at loading",
            "effective modulus",
            "EN 1992",
            "Eurocode 2",
            "徐变系数",
            "混凝土徐变",
            "加载龄期",
            "有效模量",
        ),
        inputs=(
            CYLINDER,
            positive(
                "humidity",
                "Relative humidity of the air around the member, about 50 % inside and 80 % outside.",
                "percent",
                "RH",
            ),
            positive("area", "Area of the concrete section.", "mm**2", "A_c"),
            positive("perimeter", "Length of the edge of the section that is open to the air.", "mm", "u"),
            positive("loading_age", "Age at which the load comes on.", "day", "t_0"),
            Param(
                "age",
                "Age at which you want the creep.",
                unit="day",
                symbol="t",
                default=25550.0,
                default_reason="70 years, the end value of Figure 3.1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            CEMENT,
            Param(
                "temperature",
                "Mean temperature of the concrete between casting and loading. Without it, 20 °C counts and the age is not changed.",
                unit="degC",
                symbol="T",
                required=False,
            ),
            zero(
                "stress_ratio",
                "Stress that lasts over the characteristic strength at loading. Above 0.45 creep grows faster.",
                "1",
                "k_σ",
                "linear creep",
            ),
        ),
        outputs=(
            Output("creep", "Creep coefficient at this age.", "1", "φ"),
            Output("final_creep", "Creep coefficient after a very long time.", "1", "φ_0"),
            Output("linear_creep", "Creep coefficient at this age without the effect of a high stress.", "1", "φ_t"),
            Output("notional_size", "Notional size of the member.", "mm", "h_0"),
            Output("adjusted_age", "Age at loading, corrected for temperature and cement.", "day", "t_0c"),
            Output("humidity_factor", "Factor for the humidity and the size.", "1", "φ_RH"),
            Output("strength_factor", "Factor for the strength.", "1", "β_f"),
            Output("age_factor", "Factor for the age at loading.", "1", "β_t0"),
            Output("time_factor", "Part of the creep that has happened at this age.", "1", "β_c"),
            Output("stress_factor", "Factor for a high stress.", "1", "k_n"),
            Output("effective_modulus", "Modulus of the concrete for loads that last, E_cm/(1 + φ).", "GPa", "E_eff"),
        ),
        formulas=(
            "φ_t = φ_RH·β_f·β_t0·β_c, φ = k_n·φ_t, φ_0 = k_n·φ_RH·β_f·β_t0",
            "φ_RH = [1 + (1 − RH/100)/(0.1·h_0^(1/3))·α_1]·α_2",
            "h_0 = 2·A_c/u",
            "α_1 = (35/f_cm)^0.7, α_2 = (35/f_cm)^0.2, α_3 = (35/f_cm)^0.5 for f_cm > 35 MPa; all 1 below",
            "β_f = 16.8/√f_cm, f_cm = f_ck + 8",
            "β_t0 = 1/(0.1 + t_0c^0.2)",
            "t_0c = max{t_T·[9/(2 + t_T^1.2) + 1]^α, 0.5}, α = −1 for slow, 0 for normal, 1 for rapid cement",
            "t_T = t_0·exp{−[4000/(273 + T) − 13.65]}",
            "β_c = [(t − t_0)/(β_H + t − t_0)]^0.3",
            "β_H = min{1.5·[1 + (0.012·RH)^18]·h_0 + 250·α_3, 1500·α_3}",
            "k_n = exp[1.5·(k_σ − 0.45)] for k_σ > 0.45",
            "E_eff = E_cm/(1 + φ)",
        ),
        assumptions=(
            "The load stays the same after loading.",
            "The humidity is the mean over the years.",
        ),
        limitations=(
            "Annex B is informative. A test or a National Annex may give other values.",
            "Real creep differs from this value by about 20 % either way.",
            "In the formula for β_H the code writes RH in percent, and this is how it is used here.",
            "The code uses the creep coefficient with the tangent modulus of 1.05·E_cm. The effective modulus here follows 7.4.3 and uses E_cm.",
            "The code gives values up to 40 °C and for a humidity of 40 to 100 %.",
        ),
        sources=(
            en1992("Annex B.1", "Creep coefficient, with cement and temperature."),
            en1992("3.1.4", "Use of the creep coefficient, high stress."),
            en1992("7.4.3 (5)", "Effective modulus."),
        ),
        related=(
            "mechanical/R-1102",
            "mechanical/R-1010",
            "mechanical/R-2513",
            "mechanical/R-4504",
        ),
        formula=_formula,
    )
)
