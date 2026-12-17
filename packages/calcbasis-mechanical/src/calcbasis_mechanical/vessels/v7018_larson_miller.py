"""mechanical/V-7018 — Larson-Miller parameter and equivalent creep rupture time."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-7018"

LARSON_MILLER = Source(
    title="Larson, F. R. and Miller, J., A time-temperature relationship for rupture and creep stresses, "
    "Trans. ASME 74 (1952), 765-775",
    license_status="method_cited",
    note="At a given stress, time to rupture t_r and absolute temperature T trade off so that P = T·(C + log10 "
    "t_r) stays the same, with T in kelvin, t_r in hours and C about 20 for many steels. Two conditions with "
    "the same stress then satisfy T_1·(C + log t_1) = T_2·(C + log t_2). This is the textbook form; material-"
    "specific constants and the stress dependence of P (API 579-1, API 530, EN 10028 data) are not included. "
    "The paper was not read.",
)


def _formula(v, ctx):
    c = v["constant"]
    t1 = v["temperature"] + 273.15
    parameter = t1 * (c + math.log10(v["time"]))
    out = {"larson_miller_parameter": parameter / 1e3}
    if v["second_temperature"] is not None:
        t2 = v["second_temperature"] + 273.15
        exponent = parameter / t2 - c
        if exponent > 12.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the equivalent time at {v['second_temperature']:g} °C "
                "is beyond 10¹² hours; creep is not the life-limiting mechanism there.",
                hint="The relation is meant for temperatures in the creep range of the material.",
            )
        equivalent = 10.0**exponent
        out["equivalent_time"] = equivalent
        out["life_factor"] = equivalent / v["time"]
        if abs(t2 - t1) > 100.0:
            ctx.warn(
                "large_temperature_step",
                "The two temperatures differ by more than 100 K; extrapolating that far with one constant is "
                "unreliable.",
            )
    if not 15.0 <= c <= 25.0:
        ctx.warn("constant_unusual", f"C = {c:g} is outside the usual 15 to 25 for steels.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Larson-Miller parameter and equivalent rupture time",
        version="1.0.0",
        summary=(
            "Larson-Miller parameter of a temperature and time, and the time at a second temperature that "
            "uses up the same creep rupture life at the same stress, for comparing operating periods and "
            "short tests with long service."
        ),
        keywords=(
            "Larson-Miller parameter",
            "creep rupture life",
            "time temperature parameter",
            "creep life",
            "LMP",
            "equivalent time",
            "拉森米勒参数",
            "持久寿命",
            "蠕变寿命",
            "时间温度参数",
            "高温寿命",
        ),
        inputs=(
            Param(
                "temperature",
                "Metal temperature of the first condition.",
                unit="degC",
                symbol="T_1",
                hard_min=200.0,
                hard_max=1200.0,
            ),
            Param(
                "time",
                "Time at the first condition (time to rupture, or a period of service).",
                unit="h",
                symbol="t_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "constant",
                "Larson-Miller constant C of the material, for time in hours and temperature in kelvin "
                "(commonly 20 for carbon and low-alloy steels, about 15 to 18 for some austenitic steels; "
                "take it from the material data). No default.",
                unit="1",
                symbol="C",
                hard_min=5.0,
                hard_max=40.0,
            ),
            Param(
                "second_temperature",
                "Metal temperature of the second condition (optional; gives the equivalent time).",
                unit="degC",
                symbol="T_2",
                required=False,
                hard_min=200.0,
                hard_max=1200.0,
            ),
        ),
        outputs=(
            Output("larson_miller_parameter", "T·(C + log t)/1000, T in K and t in h.", "1", "P"),
            Output("equivalent_time", "Time at the second temperature with the same parameter.", "h", "t_2"),
            Output("life_factor", "Equivalent time over the first time.", "1", "t_2/t_1"),
        ),
        formulas=(
            "P = T_1·(C + log₁₀ t_1)/1000",
            "t_2 = 10^(1000·P/T_2 − C)",
        ),
        assumptions=("Same stress and same material condition in both cases; one constant C over the range.",),
        limitations=(
            "A way to compare times and temperatures, not a life prediction: rupture life at a stress needs "
            "the material's parameter-stress curve and the scatter band of the data.",
            "Extrapolation beyond about three times the longest test, or across changes of mechanism or "
            "microstructure, is unreliable.",
        ),
        sources=(LARSON_MILLER,),
        related=("mechanical/V-2016", "mechanical/V-7015"),
        formula=_formula,
    )
)
