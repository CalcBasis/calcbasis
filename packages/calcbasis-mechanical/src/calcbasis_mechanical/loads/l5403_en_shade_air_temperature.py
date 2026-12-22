"""mechanical/L-5403 — shade air temperature for altitude and return period, EN 1991-1-5 Annex A."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_accidental import en1991_1_5

CALC_ID = "mechanical/L-5403"

K1, K2, K3, K4 = 0.781, 0.056, 0.393, -0.156  # A.2 Note 1
LAPSE_MAX, LAPSE_MIN = 1.0, 0.5  # °C per 100 m, A.1 Note 2


def ratios(p: float) -> tuple[float, float]:
    """T_max,p/T_max and T_min,p/T_min for the annual probability p."""
    if abs(p - 0.02) < 1e-9:
        return 1.0, 1.0
    y = math.log(-math.log(1.0 - p))
    return K1 - K2 * y, K3 + K4 * y


def _formula(v, ctx):
    hot, cold = v["max_shade_temperature"], v["min_shade_temperature"]
    if hot is None and cold is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give max_shade_temperature, min_shade_temperature or both.",
            hint="Take them from the national temperature map.",
        )
    p = 1.0 / v["return_period"]
    high, low = ratios(p)
    rise = v["altitude"] / 100.0
    out = {"annual_probability": p}
    if hot is not None:
        if hot <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the maximum shade air temperature must be above 0 °C.",
                hint="The ratio of A.2 is applied to the temperature in °C.",
            )
        out |= {"max_ratio": high, "design_max_temperature": high * hot - LAPSE_MAX * rise}
    if cold is not None:
        if low != 1.0 and cold >= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: expression (A.2) applies only to a negative minimum temperature.",
                hint="Use return_period 50, or a statistical value for the site.",
            )
        out |= {"min_ratio": low, "design_min_temperature": low * cold - LAPSE_MIN * rise}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Maximum and minimum shade air temperature (EN 1991-1-5)",
        version="1.0.0",
        summary="Maximum and minimum shade air temperature of a site from the 50-year sea-level map values, for another return period and for the altitude, by EN 1991-1-5 Annex A.",
        keywords=(
            "EN 1991-1-5",
            "shade air temperature",
            "Tmax Tmin",
            "thermal actions",
            "return period",
            "altitude correction",
            "欧标遮阴气温",
            "最高最低气温重现期",
            "欧标温度作用",
            "海拔修正",
        ),
        inputs=(
            Param(
                "max_shade_temperature",
                "Maximum shade air temperature at sea level with annual probability 0.02.",
                unit="degC",
                symbol="T_max",
                hard_min=-80.0,
                hard_max=70.0,
                required=False,
            ),
            Param(
                "min_shade_temperature",
                "Minimum shade air temperature at sea level with annual probability 0.02.",
                unit="degC",
                symbol="T_min",
                hard_min=-80.0,
                hard_max=70.0,
                required=False,
            ),
            Param(
                "return_period",
                "Return period.",
                unit="year",
                symbol="R",
                hard_min=2.0,
                hard_max=1000.0,
                default=50.0,
                default_reason="Characteristic value, annual probability 0.02.",
            ),
            Param(
                "altitude",
                "Height of the site above sea level. Use 0 if the map values already belong to the site.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_max=5000.0,
                default=0.0,
                default_reason="Map values are used as given.",
            ),
        ),
        outputs=(
            Output("design_max_temperature", "Maximum shade air temperature of the site.", "degC", "T_max,p"),
            Output("design_min_temperature", "Minimum shade air temperature of the site.", "degC", "T_min,p"),
            Output("max_ratio", "Ratio of the maximum for the return period.", "1", "r_max"),
            Output("min_ratio", "Ratio of the minimum for the return period.", "1", "r_min"),
            Output("annual_probability", "Annual probability of exceedance.", "1", "p"),
        ),
        formulas=(
            "p = 1/R",
            "r_max = k_1 − k_2 ln(−ln(1 − p)), k_1 = 0.781, k_2 = 0.056",
            "r_min = k_3 + k_4 ln(−ln(1 − p)), k_3 = 0.393, k_4 = −0.156",
            "T_max,p = r_max T_max − 1.0 H/100",
            "T_min,p = r_min T_min − 0.5 H/100",
        ),
        assumptions=(
            "The ratio is applied to the sea-level map value and the altitude term is subtracted afterwards; the standard does not state the order.",
            "For R = 50 years both ratios are exactly 1; the rounded coefficients would give 0.9995 and 1.0017.",
        ),
        limitations=(
            "The map values come from the National Annex.",
            "Frost hollows, large cities and coastal sites can differ (A.1(2)).",
        ),
        sources=(
            en1991_1_5(
                "Annex A, A.1(1) Note 2 and A.2, expressions (A.1) and (A.2), Note 1",
                "1.0 °C and 0.5 °C per 100 m; k_1 to k_4 = 0.781, 0.056, 0.393, −0.156.",
            ),
        ),
        related=(
            "mechanical/L-5404",
            "mechanical/L-5402",
            "mechanical/L-1007",
        ),
        formula=_formula,
    )
)
