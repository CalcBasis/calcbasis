"""mechanical/D-1103 — moisture of grain in balance with air."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CORN_DRYING, CORN_SENSORS, one_of, positive, scope_error, share

CALC_ID = "mechanical/D-1103"


def _formula(v, ctx):
    t = v["air_temperature"]
    if v["equation"] == "henderson":
        k, c, n = v["constant_k"], v["constant_c"], v["constant_n"]

        def humidity(m: float) -> float:
            return -math.expm1(-k * (t + c) * m**n)

        def moisture(h: float) -> float:
            return (-math.log1p(-h) / (k * (t + c))) ** (1.0 / n)

    else:
        names = ("chung_pfost_a", "chung_pfost_b", "chung_pfost_c")
        missing = [x for x in names if v[x] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the Chung-Pfost equation needs {', '.join(missing)}.",
                hint="The constants belong to one grain and to drying or to wetting; take them from its data.",
            )
        a, b, c = (v[x] for x in names)

        def humidity(m: float) -> float:
            return math.exp(-a / (t + c) * math.exp(-b * m))

        def moisture(h: float) -> float:
            return -math.log(-(t + c) * math.log(h) / a) / b

    if one_of(CALC_ID, v, ("relative_humidity", "moisture")) == "moisture":
        m = 100.0 * v["moisture"]
        h = humidity(m)
    else:
        h = v["relative_humidity"]
        if not 0.0 < h < 1.0:
            raise scope_error(
                CALC_ID, "dry and saturated air have no point on the curve.", "Give a humidity between 0 and 1."
            )
        m = moisture(h)
        if m <= 0.0:
            raise scope_error(
                CALC_ID,
                "the equation gives no moisture for air as dry as this.",
                "The Chung-Pfost equation does not hold near dryness.",
            )
    if not 0.1 <= h <= 0.9:
        ctx.warn("outside_data", "Below 10 % and above 90 % relative humidity the equations of grain are not reliable.")
    return {
        "equilibrium_moisture": m / 100.0,
        "wet_basis_moisture": m / (100.0 + m),
        "equilibrium_humidity": h,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equilibrium moisture content of grain",
        version="1.0.0",
        summary=(
            "Moisture at which grain is in balance with air of a given temperature and humidity, or the humidity "
            "of the air between grain of a known moisture."
        ),
        keywords=(
            "grain moisture",
            "EMC grain",
            "ERH",
            "corn storage",
            "Henderson equation",
            "Chung-Pfost equation",
            "safe storage moisture",
            "粮食平衡含水率",
            "玉米水分",
            "谷物平衡水分",
            "粮仓湿度",
            "安全水分",
        ),
        inputs=(
            Param(
                "equation",
                "Form of the curve: modified Henderson, with the constants of shelled corn as default, or modified Chung-Pfost with constants that you give.",
                kind="choice",
                choices=("henderson", "chung_pfost"),
                required=False,
                default="henderson",
                default_reason="constants of corn are known",
            ),
            Param(
                "air_temperature",
                "Temperature of the air and the grain.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=150.0,
            ),
            share("relative_humidity", "Relative humidity of the air. Give this or the moisture.", "φ", required=False),
            positive(
                "moisture",
                "Moisture of the grain, kg of water per kg of dry grain.",
                "1",
                "X",
                required=False,
                hard_max=2.0,
            ),
            positive(
                "constant_k",
                "Constant K of the modified Henderson equation, with the temperature in °C and the moisture in percent of the dry mass.",
                "1",
                "K_H",
                required=False,
                default=6.876e-05,
                default_reason="shelled corn",
            ),
            Param(
                "constant_n",
                "Its exponent N.",
                unit="1",
                symbol="N_H",
                required=False,
                default=2.0,
                default_reason="shelled corn",
                hard_min=0.5,
                hard_max=10.0,
            ),
            Param(
                "constant_c",
                "Its temperature C, added to the temperature.",
                unit="delta_degC",
                symbol="C_H",
                hard_min=0.0,
                hard_max=500.0,
                required=False,
                default=45.5555555555556,
                default_reason="shelled corn",
            ),
            positive(
                "chung_pfost_a",
                "Constant A of the modified Chung-Pfost equation, in °C.",
                "delta_degC",
                "A_P",
                required=False,
            ),
            positive(
                "chung_pfost_b",
                "Its constant B, for the moisture in percent of the dry mass.",
                "1",
                "B_P",
                required=False,
            ),
            Param(
                "chung_pfost_c",
                "Its temperature C.",
                unit="delta_degC",
                symbol="C_P",
                hard_min=0.0,
                hard_max=500.0,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "equilibrium_moisture", "Moisture in balance with the air, kg of water per kg of dry grain.", "1", "X_e"
            ),
            Output("wet_basis_moisture", "The same moisture over the mass of the moist grain.", "1", "x_e"),
            Output("equilibrium_humidity", "Relative humidity in balance with the grain.", "1", "φ_e"),
        ),
        formulas=(
            "Henderson: 1 − φ_e = exp[−K_H·(t + C_H)·(100·X_e)^N_H]",
            "Chung-Pfost: φ_e = exp{−A_P/(t + C_P)·exp(−B_P·100·X_e)}",
            "x_e = X_e/(1 + X_e)",
        ),
        assumptions=(
            ("The grain has come to balance with the air around it."),
            ("The default constants describe shelled yellow dent corn: 3.82e-5 and T + 50 in °F, converted to °C."),
        ),
        limitations=(
            (
                "Grain that dries holds more water than grain that takes up water at the same humidity; varieties "
                "differ by about a percentage point."
            ),
            ("For another grain give its own constants."),
        ),
        sources=(
            CORN_DRYING,
            CORN_SENSORS,
        ),
        related=(
            "mechanical/D-1101",
            "mechanical/D-1104",
            "mechanical/D-1106",
            "mechanical/D-4306",
        ),
        formula=_formula,
    )
)
