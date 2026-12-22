"""mechanical/F-9003 — dew point of compressed air at another pressure."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._air import (
    ATLAS_COPCO,
    GAS_CONSTANT,
    KELVIN,
    M_WATER,
    NPL_HUMIDITY,
    dew_point_water,
    frost_point_ice,
    gauge,
    vapour_pressure_water,
)
from ._oil import ATMOSPHERE

CALC_ID = "mechanical/F-9003"


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    p1, p2 = v["pressure"] + patm, v["new_pressure"] + patm
    vapour = vapour_pressure_water(v["dew_point"])
    if vapour >= p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: at this dew point the vapour pressure is above the whole pressure. No result is returned.",
            hint="Check the dew point and the pressure.",
        )
    new = vapour * p2 / p1
    out = {
        "new_dew_point": dew_point_water(new),
        "vapour_pressure": 1000.0 * new,
        # g per m³ of the air as it is at the new pressure and its new dew point
        "water_content": 1e8 * new * M_WATER / (GAS_CONSTANT * (dew_point_water(new) + KELVIN)),
    }
    if out["new_dew_point"] < 0.0:
        out["new_frost_point"] = frost_point_ice(new)
    if not -45.0 <= out["new_dew_point"] <= 60.0:
        ctx.warn(
            "outside_magnus_range",
            f"The new dew point of {out['new_dew_point']:.4g} °C lies outside -45 to 60 °C, where the vapour pressure "
            "formula is within 0.6 %.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure dew point to atmospheric dew point",
        version="1.0.0",
        summary=(
            "Dew point of compressed air at another pressure: the pressure dew point of a dryer as an atmospheric dew "
            "point, or the reverse. The share of water vapour stays the same, so its pressure follows the absolute "
            "pressure of the air. Below 0 °C also the frost point."
        ),
        keywords=(
            "pressure dew point",
            "atmospheric dew point",
            "dew point conversion",
            "compressed air dryer",
            "frost point",
            "moisture in compressed air",
            "压力露点",
            "常压露点",
            "露点对应",
            "干燥机",
            "压缩空气含水",
        ),
        inputs=(
            Param(
                "dew_point",
                "Known dew point, over water, at the known pressure.",
                unit="degC",
                symbol="T_d",
                hard_min=-100.0,
                hard_max=100.0,
                soft_min=-45.0,
                soft_max=60.0,
                range_reason="the vapour pressure formula is within 0.6 % from -45 to 60 °C",
            ),
            gauge("pressure", "Pressure at which the dew point is known; 0 for the open air.", "p_1"),
            gauge("new_pressure", "Pressure for which the dew point is wanted; 0 for the open air.", "p_2"),
            ATMOSPHERE,
        ),
        outputs=(
            Output("new_dew_point", "Dew point over water at the new pressure.", "degC", "T_d2"),
            Output("new_frost_point", "Frost point over ice at the new pressure, below 0 °C.", "degC", "T_f2"),
            Output("vapour_pressure", "Partial pressure of the water vapour at the new pressure.", "mbar", "e_2"),
            Output(
                "water_content", "Water in a cubic metre of the air at the new pressure and dew point.", "g/m**3", "a"
            ),
        ),
        formulas=(
            "e_1 = 6.112 mbar·exp[17.62·T_d/(243.12 + T_d)]",
            "e_2 = e_1·(p_2 + p_atm)/(p_1 + p_atm)",
            "T_d2 = 243.12·x/(17.62 − x), x = ln(e_2/6.112 mbar)",
            "T_f2 = 272.62·x/(22.46 − x)",
            "a = e_2·M_w/(R·T_d2), T_d2 in kelvin",
        ),
        assumptions=(
            "Ideal gas mixture: no water is lost or added between the two pressures.",
            "The small rise of the vapour pressure by the air pressure (about 0.5 % at 1 bar) is not counted.",
        ),
        limitations=(
            "Tables and instruments differ by a degree or two below 0 °C, depending on whether they mean the dew point "
            "over water or the frost point over ice.",
        ),
        sources=(NPL_HUMIDITY, ATLAS_COPCO),
        related=("mechanical/F-9004", "mechanical/F-9303"),
        formula=_formula,
    )
)
