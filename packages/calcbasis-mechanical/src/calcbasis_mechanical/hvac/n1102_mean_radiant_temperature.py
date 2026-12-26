"""mechanical/N-1102 — mean radiant temperature from a globe thermometer."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import COMFORT_CODE, NPTEL_COMFORT, STEFAN, ZERO, degrees, scope_error

CALC_ID = "mechanical/N-1102"


def _formula(v, ctx):
    tg, ta, d = v["globe_temperature"], v["air_temperature"], v["globe_diameter"] / 1000.0
    natural = 1.4 * (abs(tg - ta) / d) ** 0.25
    forced = 6.3 * v["air_velocity"] ** 0.6 / d**0.4
    h = max(natural, forced)
    fourth = (tg + ZERO) ** 4 + h * (tg - ta) / (v["emissivity"] * STEFAN)
    if fourth <= 0.0:
        raise scope_error(
            CALC_ID, "no radiation balance gives this reading.", "Check the velocity and the two temperatures."
        )
    tr = fourth**0.25 - ZERO
    return {
        "radiant_temperature": tr,
        "convection_coefficient": h,
        "natural_coefficient": natural,
        "forced_coefficient": forced,
        "correction": tr - tg,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean radiant temperature from a globe thermometer",
        version="1.0.0",
        summary=(
            "Mean radiant temperature of a room from the reading of a black globe, the air temperature and the "
            "air velocity, with the convection at the globe by still or moving air."
        ),
        keywords=(
            "mean radiant temperature",
            "globe thermometer",
            "black globe temperature",
            "radiant temperature measurement",
            "MRT calculator",
            "平均辐射温度",
            "黑球温度",
            "黑球温度计",
        ),
        inputs=(
            degrees("globe_temperature", "Steady reading in the middle of the globe.", "t_g", -20.0, 120.0),
            degrees("air_temperature", "Temperature of the air beside the globe.", "t_a", -20.0, 100.0),
            Param(
                "air_velocity",
                "Velocity of the air at the globe.",
                unit="m/s",
                symbol="v_a",
                hard_min=0.0,
                hard_max=20.0,
            ),
            Param(
                "globe_diameter",
                "Diameter of the globe.",
                unit="mm",
                symbol="D_g",
                hard_min=20.0,
                hard_max=300.0,
                default=150.0,
                default_reason="the usual globe",
            ),
            Param(
                "emissivity",
                "Emissivity of the globe.",
                unit="1",
                symbol="ε_g",
                hard_min=0.0,
                hard_max=1.0,
                hard_min_exclusive=True,
                default=0.95,
                default_reason="matt black paint",
            ),
        ),
        outputs=(
            Output("radiant_temperature", "Mean radiant temperature.", "degC", "t_r"),
            Output("convection_coefficient", "Coefficient of convection at the globe.", "W/(m**2*K)", "h_g"),
            Output("natural_coefficient", "Coefficient in still air.", "W/(m**2*K)", "h_n"),
            Output("forced_coefficient", "Coefficient in moving air.", "W/(m**2*K)", "h_f"),
            Output("correction", "Mean radiant temperature minus the reading.", "delta_degC", "Δt_r"),
        ),
        formulas=(
            "h_n = 1.4·(|t_g − t_a|/D_g)^0.25",
            "h_f = 6.3·v_a^0.6/D_g^0.4",
            "h_g = max(h_n, h_f)",
            "t_r = [(t_g + 273.15)⁴ + h_g·(t_g − t_a)/(ε_g·σ)]^0.25 − 273.15",
            "Δt_r = t_r − t_g",
        ),
        assumptions=(
            "The globe is at rest: what it takes up by radiation it gives to the air.",
            "D_g in m and v_a in m/s in the coefficients.",
        ),
        limitations=(
            "Wait until the reading is steady: a globe follows slowly.",
            "The error of the velocity counts most when the globe and the air differ much.",
            (
                "A globe averages over all directions. A person near one hot or cold surface sees another mean: use "
                "the view factors of mechanical/H-4004."
            ),
        ),
        sources=(
            COMFORT_CODE,
            NPTEL_COMFORT,
        ),
        related=(
            "mechanical/N-1101",
            "mechanical/N-1104",
            "mechanical/N-1110",
        ),
        formula=_formula,
    )
)
