"""Snow load of a roof to NBC Canada 2025, 4.1.6.2: shared by the calculations for special roof shapes."""

from __future__ import annotations

from calcbasis import Param

from ._nbc_canada import CATEGORY, IMPORTANCE, LIMIT_STATE, SERVICE
from .l5207_nbc_snow_load import basic_factor, characteristic_length, drift_wind_factor, wind_exposure


class RoofSnow:
    """Factors of the roof and S = I_s [S_s·C_b·C_w·C_s·C_a·C_T + S_r]."""

    def __init__(self, v):
        self.ground, self.rain, self.thermal = v["ground_snow_load"], v["rain_load"], v["thermal_factor"]
        climate = v["winter_temperature"], v["winter_wind_speed"]
        self.importance = SERVICE if v["limit_state"] == "serviceability" else IMPORTANCE[v["importance_category"]]
        self.basic = basic_factor(characteristic_length(v["roof_width"], v["roof_length"]))
        free = wind_exposure(*climate)
        self.covered = max(free, 1.0)  # C_w where snow drifts or is sheltered
        exposed = v["exposure"] == "exposed" and v["importance_category"] not in ("high", "post_disaster")
        self.exposure = free if exposed else self.covered
        self.wind = drift_wind_factor(*climate)
        self.density = min(4.0, 0.43 * self.ground + 2.2)

    def load(self, accumulation: float, cw: float, slope: float = 1.0) -> float:
        snow = self.ground * self.basic * cw * slope * accumulation * self.thermal
        return self.importance * (snow + min(self.rain, snow))


def length(name: str, text: str, symbol: str, **more) -> Param:
    return Param(name, text, unit="m", symbol=symbol, hard_min=0.0, hard_min_exclusive=True, **more)


GROUND = (
    Param(
        "ground_snow_load",
        "1-in-1000-year ground snow load S_s of the place, from Table C-2 of the code.",
        unit="kPa",
        symbol="S_s",
        hard_min=0.0,
        hard_min_exclusive=True,
        hard_max=30.0,
    ),
    Param(
        "rain_load",
        "1-in-1000-year associated rain load S_r of the place, from Table C-2 of the code.",
        unit="kPa",
        symbol="S_r",
        hard_min=0.0,
        hard_max=5.0,
    ),
    Param(
        "winter_temperature",
        "Winter average temperature T_ws of the place, from Table C-2 of the code.",
        unit="degC",
        symbol="T_ws",
        hard_min=-40.0,
        hard_max=0.0,
    ),
    Param(
        "winter_wind_speed",
        "Winter average wind speed V_ws of the place, from Table C-2 of the code.",
        unit="m/s",
        symbol="V_ws",
        hard_min=0.0,
        hard_max=15.0,
    ),
)
PLAN = (
    length("roof_width", "One plan dimension of the roof, for the basic factor.", "w"),
    length("roof_length", "The other plan dimension of the roof.", "l"),
)
GENERAL = (
    Param(
        "exposure",
        "Exposed: C_w of the uniform load follows the climate. Sheltered: parapets or other obstructions keep it at 1.0 or more.",
        kind="choice",
        choices=("sheltered", "exposed"),
        default="sheltered",
        default_reason="C_w at least 1.0, safe side.",
    ),
    CATEGORY,
    LIMIT_STATE,
    Param(
        "thermal_factor",
        "Thermal factor of a heated building, 0.7 to 1.0 (mechanical/L-5207 finds it from the roof insulation).",
        symbol="C_T",
        default=1.0,
        default_reason="Unheated or unknown.",
        hard_min=0.7,
        hard_max=1.0,
    ),
)
PLACE_NOTE = "The place values are not included; mechanical/L-5211 lists them for 680 places."
LOW_NOTE = "On roofs lower than 1 m + S_s/γ the code sets C_b = 1.0; that is not checked."
LOAD_FORMULA = "S = I_s [S_s C_b C_w C_s C_a C_T + S_r], S_r ≤ S_s C_b C_w C_s C_a C_T"
