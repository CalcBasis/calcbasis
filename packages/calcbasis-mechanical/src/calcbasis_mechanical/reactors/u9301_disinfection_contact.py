"""mechanical/U-9301 — disinfection contact time and CT value."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import missing, positive, scope_error, temperature
from ._treatment import DISINFECTION_MANUAL

CALC_ID = "mechanical/U-9301"


def _formula(v, ctx):
    rows = v["segments"]
    time = 60.0 * sum(r["baffling"] * r["volume"] for r in rows) / v["flow"]
    ct = v["residual"] * time
    out = {"detention": 60.0 * sum(r["volume"] for r in rows) / v["flow"], "contact_time": time, "ct": ct}
    chlorine = v["temperature"] is not None or v["ph"] is not None
    if chlorine and v["required_ct"] is not None:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: give temperature and ph, or required_ct.", hint="Leave one of them out."
        )
    if v["required_ct"] is not None:
        need, logs = v["required_ct"], v["required_logs"]
    elif chlorine:
        if v["temperature"] is None or v["ph"] is None:
            raise missing(CALC_ID, "the CT value for chlorine needs both.", "Give temperature and ph.")
        t, c, ph, logs = v["temperature"], v["residual"], v["ph"], 3.0
        if not 0.5 - 1e-9 <= t <= 25.0 + 1e-9 or not 0.4 <= c <= 3.0:
            raise scope_error(CALC_ID, "the regression covers 0.5 to 25 °C and 0.4 to 3 mg/L.", "Give required_ct.")
        if t < 12.5:
            need = 0.353 * 3.0 * (12.006 + math.exp(2.46 - 0.073 * t + 0.125 * c + 0.389 * ph))
        else:
            need = 0.361 * 3.0 * (-2.261 + math.exp(2.69 - 0.065 * t + 0.111 * c + 0.361 * ph))
    else:
        return out
    out.update(ct_required=need, ratio=ct / need, logs=logs * ct / need)
    if ct < need:
        ctx.warn("too_little", "The CT value needed is not reached.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Disinfection of water with chlorine: contact time, CT value and inactivation",
        version="1.0.0",
        summary=(
            "Effective contact time of basins and pipes with their baffling factors, CT value from the residual "
            "disinfectant, the CT value needed for 3-log inactivation of Giardia by free chlorine, and the logs "
            "reached."
        ),
        keywords=(
            "CT value disinfection",
            "contact time T10",
            "baffling factor",
            "chlorine contact tank",
            "log inactivation Giardia",
            "CT99.9",
            "clearwell",
            "接触时间",
            "CT值",
            "消毒接触池",
            "清水池",
            "有效接触时间",
            "余氯",
            "贾第鞭毛虫",
        ),
        inputs=(
            Param(
                "segments",
                "Basins and pipes in a row between the dosing and the measurement of the residual.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    positive("volume", "Water volume at the lowest level.", "m**3", "V_i"),
                    Param(
                        "baffling",
                        "Baffling factor: 0.1 without baffles, 0.3 poor, 0.5 average, 0.7 superior, 1.0 for a pipe.",
                        unit="1",
                        symbol="β_i",
                        hard_min=0.05,
                        hard_max=1.0,
                    ),
                ),
            ),
            positive("flow", "Highest hourly flow.", "m**3/h", "q"),
            Param(
                "residual",
                "Residual disinfectant at the end at the highest flow.",
                unit="mg/L",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            temperature("temperature", "Temperature of the water, for free chlorine and Giardia.", "t", required=False),
            Param(
                "ph",
                "pH of the water, for free chlorine and Giardia.",
                unit="1",
                symbol="pH",
                hard_min=6.0,
                hard_max=9.0,
                required=False,
            ),
            positive(
                "required_ct",
                "CT value required for another disinfectant or organism, from the tables of the authority.",
                "min*mg/L",
                "K_g",
                required=False,
            ),
            positive(
                "required_logs",
                "Logs that belong to required_ct.",
                "1",
                "l_g",
                required=False,
                default=3.0,
                default_reason="99.9 %, the requirement for Giardia",
            ),
        ),
        outputs=(
            Output("detention", "Theoretical detention time.", "min", "t_h"),
            Output("contact_time", "Effective contact time.", "min", "t_10"),
            Output("ct", "CT value reached.", "min*mg/L", "K_a"),
            Output("ct_required", "CT value needed.", "min*mg/L", "K_r"),
            Output("ratio", "CT value reached over the value needed.", "1", "r_K"),
            Output("logs", "Log inactivation reached.", "1", "l_a"),
        ),
        formulas=(
            "t_h = 60·ΣV_i/q, t_10 = 60·Σ(β_i·V_i)/q",
            "K_a = C·t_10, r_K = K_a/K_r, l_a = 3·r_K",
            "K_r = 0.353·3·(12.006 + exp(2.46 − 0.073·t + 0.125·C + 0.389·pH)) below 12.5 °C",
            "K_r = 0.361·3·(−2.261 + exp(2.69 − 0.065·t + 0.111·C + 0.361·pH)) from 12.5 °C",
        ),
        assumptions=(
            "The residual at the end counts for the whole segment, which is on the safe side.",
            "Inactivation is proportional to the CT value.",
        ),
        limitations=(
            "Rules of the United States. Other countries set their own contact times and residuals.",
            (
                "The regression covers free chlorine from 0.4 to 3 mg/L, 0.5 to 25 °C and pH 6 to 9, the range of the "
                "tables it was fitted to. It lies at or above the tables."
            ),
            "Every dosing point starts a new segment; add the logs of the segments.",
            "A tracer test gives a better contact time than the baffling factors.",
        ),
        sources=(DISINFECTION_MANUAL,),
        related=(
            "mechanical/U-4002",
            "mechanical/U-4101",
            "mechanical/U-3201",
        ),
        formula=_formula,
    )
)
