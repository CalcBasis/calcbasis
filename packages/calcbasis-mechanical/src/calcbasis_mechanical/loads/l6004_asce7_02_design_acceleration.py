"""mechanical/L-6004 — design spectral accelerations, ASCE 7-02 9.4.1.2.4 and 9.4.1.2.5."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6004"


def _formula(v, ctx):
    warn_edition(ctx)
    sms, sm1 = v["fa"] * v["s_s"], v["fv"] * v["s_1"]
    if v["s_1"] > v["s_s"]:
        ctx.warn("check_inputs", "S_1 is larger than S_S, which is unusual; check that they are not exchanged.")
    sds, sd1 = 2.0 * sms / 3.0, 2.0 * sm1 / 3.0
    return {"s_ds": sds, "s_d1": sd1, "s_ms": sms, "s_m1": sm1, "short_limit": sd1 / sds}


register(
    Calculation(
        id=CALC_ID,
        name="Design spectral accelerations S_DS and S_D1 (ASCE 7-02)",
        version="1.0.0",
        summary="Design spectral response accelerations at short periods and at 1 s to ASCE 7-02, from the mapped values and the site coefficients: two thirds of the maximum considered earthquake.",
        keywords=(
            "ASCE 7-02",
            "SDS",
            "SD1",
            "design spectral acceleration",
            "SMS SM1",
            "site coefficient Fa Fv",
            "two thirds",
            "美标地震",
            "设计谱加速度",
            "场地系数",
        ),
        inputs=(
            Param(
                "s_s",
                "Mapped spectral acceleration at short periods, in g.",
                symbol="S_S",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "s_1",
                "Mapped spectral acceleration at 1 s, in g.",
                symbol="S_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "fa",
                "Site coefficient for short periods, from Table 9.4.1.2.4a; 1.0 for Site Class B.",
                symbol="F_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "fv",
                "Site coefficient for 1 s, from Table 9.4.1.2.4b; 1.0 for Site Class B.",
                symbol="F_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
        ),
        outputs=(
            Output("s_ds", "Design spectral acceleration at short periods, in g.", "1", "S_DS"),
            Output("s_d1", "Design spectral acceleration at 1 s, in g.", "1", "S_D1"),
            Output("s_ms", "Maximum considered value at short periods, in g.", "1", "S_MS"),
            Output("s_m1", "Maximum considered value at 1 s, in g.", "1", "S_M1"),
            Output("short_limit", "End of the flat part of the spectrum.", "s", "T_S"),
        ),
        formulas=(
            "S_MS = F_a S_S, S_M1 = F_v S_1",
            "S_DS = 2/3 S_MS, S_D1 = 2/3 S_M1",
            "T_S = S_D1/S_DS",
        ),
        assumptions=("The mapped values are for 5 % damping and Site Class B.",),
        limitations=(
            "The maps and the tables of F_a and F_v are not included.",
            "Site Class F needs a site-specific study.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.4.1.2.4, 9.4.1.2.5, Eq. 9.4.1.2.4-1 to 9.4.1.2.5-2",
                "Adjustment for the site and the factor of two thirds.",
            ),
        ),
        related=(
            "mechanical/L-6001",
            "mechanical/L-6005",
            "mechanical/L-6008",
        ),
        formula=_formula,
    )
)
