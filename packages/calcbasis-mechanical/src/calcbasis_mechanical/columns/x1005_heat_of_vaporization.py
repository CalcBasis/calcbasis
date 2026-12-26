"""mechanical/X-1005 — heat of vaporization at another temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import R_GAS, ZERO, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-1005"


WATSON = Source(
    title="Thermodynamics of the liquid state: generalized prediction of properties",
    publisher="K. M. Watson, Industrial & Engineering Chemistry 35, 398-406",
    year=1943,
    license_status="method_cited",
    note="Exponent checked against the documentation of the open-source library chemicals.",
)
CLAPEYRON = own(
    "Equation of Clausius and Clapeyron", "Integrated between two points with a constant heat of vaporization."
)


def _formula(v, ctx):
    tc, points = v["critical_temperature"], ("temperature_a", "pressure_a", "temperature_b", "pressure_b")
    given = [name for name in points if v[name] is not None]
    if (v["known_heat"] is None) == (not given):
        raise CalcError(
            "missing_input" if not given else "invalid_value",
            f"{CALC_ID}: give either a known heat or two points of the vapour pressure curve.",
            hint="known_heat with known_temperature, or temperature_a, pressure_a, temperature_b and pressure_b.",
        )
    if given:
        if len(given) < 4:
            raise CalcError(
                "missing_input", f"{CALC_ID}: two points need both temperatures and pressures.", hint="Give all four."
            )
        ta, tb = v["temperature_a"] + ZERO, v["temperature_b"] + ZERO
        if not (0.0 < ta < tb and v["pressure_a"] < v["pressure_b"]):
            raise value_error(CALC_ID, "point b must be hotter and at the higher pressure.", "Exchange the points.")
        heat = v["volume_factor"] * R_GAS * math.log(v["pressure_b"] / v["pressure_a"]) / (1.0 / ta - 1.0 / tb) / 1000.0
        start = 2.0 / (1.0 / ta + 1.0 / tb)
        if tb - ta < 10.0:
            ctx.warn("close_points", "The points are less than 10 K apart: small errors of the pressures grow.")
    else:
        if v["known_temperature"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: known_temperature is missing.", hint="The heat belongs to a temperature."
            )
        heat, start = v["known_heat"], v["known_temperature"] + ZERO
    t = v["temperature"] + ZERO
    if max(t, start) >= tc:
        raise scope_error(CALC_ID, "a temperature lies above the critical point.", "There is no evaporation there.")
    ratio = ((tc - t) / (tc - start)) ** v["exponent"]
    out = {
        "heat_of_vaporization": heat * ratio,
        "ratio": ratio,
        "starting_heat": heat,
        "starting_temperature": start - ZERO,
    }
    if v["molar_mass"] is not None:
        out["specific_heat_of_vaporization"] = heat * ratio / v["molar_mass"] * 1000.0
    if t > 0.95 * tc:
        ctx.warn("near_critical", "Above 95 % of the critical temperature the exponent is not reliable.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat of vaporization at another temperature (Watson) or from two vapour pressures",
        version="1.0.0",
        summary=(
            "Heat of vaporization of a pure liquid at a temperature from one known value and the critical "
            "temperature, or from two points of the vapour pressure curve (Clausius and Clapeyron), per mole and "
            "per kilogram."
        ),
        keywords=(
            "Watson equation",
            "heat of vaporization temperature correction",
            "Clausius-Clapeyron heat of vaporization",
            "latent heat from vapour pressure",
            "latent heat of an organic liquid",
            "enthalpy of vaporization",
            "汽化潜热",
            "汽化热换算",
            "沃森公式",
            "克劳修斯-克拉佩龙方程",
            "蒸发潜热随温度变化",
            "有机溶剂汽化热",
        ),
        inputs=(
            positive("known_heat", "Known heat of vaporization.", "kJ/mol", "H_1", required=False),
            temperature("known_temperature", "Temperature of the known heat.", "t_1", required=False),
            Param(
                "critical_temperature", "Critical temperature.", unit="K", symbol="T_c", hard_min=1.0, hard_max=5000.0
            ),
            temperature("temperature", "Temperature for which the heat is wanted.", "t"),
            temperature(
                "temperature_a",
                "Lower temperature of two points of the vapour pressure curve; they replace the known heat.",
                "t_a",
                required=False,
            ),
            positive("pressure_a", "Vapour pressure at the lower temperature.", "kPa", "p_a", required=False),
            temperature("temperature_b", "Higher temperature.", "t_b", required=False),
            positive("pressure_b", "Vapour pressure at the higher temperature.", "kPa", "p_b", required=False),
            positive(
                "volume_factor",
                "Difference of the compressibility factors of vapour and liquid, for the two points.",
                "1",
                "ΔZ",
                default=1.0,
                default_reason="ideal vapour, volume of the liquid neglected",
                hard_max=1.0,
            ),
            positive(
                "exponent",
                "Exponent of Watson.",
                "1",
                "n",
                default=0.38,
                default_reason="value of Watson for all substances",
                hard_max=1.0,
            ),
            positive("molar_mass", "Molar mass.", "g/mol", "M", required=False),
        ),
        outputs=(
            Output("heat_of_vaporization", "Heat of vaporization at the temperature.", "kJ/mol", "H_v"),
            Output("specific_heat_of_vaporization", "The same per kilogram.", "kJ/kg", "h_v"),
            Output("ratio", "Heat at the temperature over the known one.", "1", "r_H"),
            Output("starting_heat", "Known heat, or that from the two points.", "kJ/mol", "H_0"),
            Output("starting_temperature", "Temperature it holds for.", "degC", "t_0"),
        ),
        formulas=(
            "H_v = H_0·[(1 − T/T_c)/(1 − T_0/T_c)]^n",
            "from two points: H_0 = ΔZ·R·ln(p_b/p_a)/(1/T_a − 1/T_b)",
            "two points: 1/T_0 = (1/T_a + 1/T_b)/2, else H_0 = H_1, T_0 = T_1",
            "r_H = H_v/H_0, h_v = H_v/M",
        ),
        assumptions=(
            "A pure substance below its critical point.",
            "The value from two points belongs to the mean of the inverse temperatures.",
        ),
        limitations=(
            (
                "The equation of Watson is empirical: a few percent off up to a reduced temperature of about 0.95, "
                "more next to the critical point."
            ),
            ("Two points close to each other enlarge the errors of the pressures; choose them at least 10 K apart."),
            "Vapours that associate, such as acetic acid, have a much smaller ΔZ.",
        ),
        sources=(
            WATSON,
            CLAPEYRON,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1003",
            "mechanical/X-1404",
            "mechanical/X-7001",
        ),
        formula=_formula,
    )
)
