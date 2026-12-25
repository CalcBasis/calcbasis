"""mechanical/R-9705 — Early strength from the temperature history (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    CEMENT,
    CEMENT_AGEING,
    CYLINDER,
    SCOPE_EN,
    check_range,
    en1992,
)
from ._beam import (
    need_together,
)

CALC_ID = "mechanical/R-9705"


def _formula(v, ctx):
    periods = []
    for i in (1, 2, 3, 4):
        temperature, days = v[f"temperature_{i}"], v[f"days_{i}"]
        if need_together(
            CALC_ID,
            "Each period has a temperature and a length.",
            **{f"temperature_{i}": temperature, f"days_{i}": days},
        ):
            if len(periods) != i - 1:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: period {i} is given, but an earlier one is not.",
                    hint="Fill the periods in order.",
                )
            periods.append((temperature, days))
    rates = [math.exp(13.65 - 4000.0 / (273.0 + temperature)) for temperature, _ in periods]
    age = sum(rate * days for rate, (_, days) in zip(rates, periods, strict=True))
    fck, cement = v["concrete_strength"], v["cement_class"]
    check_range("en1992", fck, None, CALC_ID)
    slow = CEMENT_AGEING[cement]
    growth = math.exp(slow * (1.0 - math.sqrt(28.0 / age)))
    mean = growth * (fck + 8.0)
    result = {
        "equivalent_age": age,
        "real_age": sum(days for _, days in periods),
        "strength_share": growth,
        "mean_strength": mean,
        "last_rate": rates[-1],
    }
    if age > 3.0:
        result["characteristic_strength"] = min(mean - 8.0, fck)
    else:
        ctx.warn(
            "very_young",
            "At an equivalent age of up to 3 days the code asks for tests before you rely on a characteristic strength.",
        )
    if any(temperature < 5.0 for temperature, _ in periods):
        ctx.warn("cold", "Below 5 °C concrete hardens very slowly, and frost can destroy it while it is young.")
    if v["needed_strength"] is not None:
        share = v["needed_strength"] / (fck + 8.0)
        if share >= math.exp(slow):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: this concrete never reaches the needed strength.",
                hint="needed_strength is a mean strength of cylinders in MPa.",
            )
        needed = 28.0 / (1.0 - math.log(share) / slow) ** 2
        result["needed_age"] = needed
        result["utilization"] = 100.0 * v["needed_strength"] / mean
        result["days_to_wait"] = max(needed - age, 0.0) / rates[-1]
        if needed > age * (1.0 + 1e-9):
            ctx.warn("too_early", "The concrete has not reached the needed strength yet.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Early strength from the temperature history (EN 1992-1-1)",
        version="1.0.0",
        summary="Age of the concrete at 20 °C that gives the same maturity as its real temperatures, and the strength at that age, for striking forms or for prestressing, to EN 1992-1-1, 3.1.2 and Annex B.",
        keywords=(
            "equivalent age",
            "maturity",
            "early strength",
            "striking of formwork",
            "curing temperature",
            "concrete age",
            "Eurocode 2",
            "等效龄期",
            "成熟度",
            "早期强度",
            "拆模",
            "混凝土养护温度",
            "欧洲规范",
        ),
        inputs=(
            CYLINDER,
            CEMENT,
            Param(
                "temperature_1",
                "Mean temperature of the concrete in period 1.",
                unit="degC",
                symbol="T_1",
                hard_min=0.0,
                hard_max=80.0,
            ),
            positive("days_1", "Length of period 1 in days.", "day", "t_1"),
            Param(
                "temperature_2",
                "Mean temperature of the concrete in period 2.",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_min=0.0,
                hard_max=80.0,
            ),
            positive("days_2", "Length of period 2 in days.", "day", "t_2", False),
            Param(
                "temperature_3",
                "Mean temperature of the concrete in period 3.",
                unit="degC",
                symbol="T_3",
                required=False,
                hard_min=0.0,
                hard_max=80.0,
            ),
            positive("days_3", "Length of period 3 in days.", "day", "t_3", False),
            Param(
                "temperature_4",
                "Mean temperature of the concrete in period 4.",
                unit="degC",
                symbol="T_4",
                required=False,
                hard_min=0.0,
                hard_max=80.0,
            ),
            positive("days_4", "Length of period 4 in days.", "day", "t_4", False),
            positive(
                "needed_strength",
                "Mean cylinder strength that you need, for example to strike the forms.",
                "MPa",
                "f_n",
                False,
            ),
        ),
        outputs=(
            Output("equivalent_age", "Age at 20 °C with the same maturity.", "day", "t_T"),
            Output("mean_strength", "Mean cylinder strength at this age.", "MPa", "f_cmt"),
            Output(
                "characteristic_strength", "Characteristic cylinder strength, for ages above 3 days.", "MPa", "f_ckt"
            ),
            Output("strength_share", "Strength over the strength at 28 days.", "1", "β_cc"),
            Output("real_age", "Sum of the periods.", "day", "t_r"),
            Output("last_rate", "Days at 20 °C that one day of the last period is worth.", "1", "r_T"),
            Output("needed_age", "Equivalent age for the needed strength.", "day", "t_n"),
            Output("days_to_wait", "Days to wait at the temperature of the last period.", "day", "t_w"),
            Output("utilization", "Needed strength over the mean strength.", "percent", "η"),
        ),
        formulas=(
            "t_T = Σ r_i·t_i, r_i = exp(13.65 − 4000/(273 + T_i))",
            "β_cc = exp[s·(1 − √(28/t_T))], s = 0.38, 0.25 or 0.20 for cement of class S, N or R",
            "f_cmt = β_cc·(f_ck + 8 MPa)",
            "f_ckt = f_cmt − 8 MPa ≤ f_ck for t_T > 3 days",
            "t_n = 28/[1 − ln(f_n/(f_ck + 8 MPa))/s]²",
            "t_w = (t_n − t_T)/r_T ≥ 0",
        ),
        assumptions=(
            "The strength grows with the equivalent age as it does with the real age at 20 °C.",
            "The equivalent age is used for the strength here. The Eurocode gives it in Annex B for creep and shrinkage; for the strength at other temperatures 3.1.2 points to other rules.",
        ),
        limitations=(
            SCOPE_EN,
            "Valid from 0 °C to 80 °C.",
            "Heat curing can lower the final strength. The code has its own rule for it (10.3.1.1).",
            "An estimate only. Confirm the strength with cubes stored beside the member or with a test on the member before you strike forms or stress tendons.",
        ),
        sources=(
            en1992("B.1 (3), Expression (B.10)", "Age with the temperature."),
            en1992("3.1.2, Expressions (3.1) and (3.2)", "Strength with the age."),
        ),
        related=(
            "mechanical/R-1007",
            "mechanical/R-9701",
            "mechanical/R-7008",
        ),
        formula=_formula,
    )
)
