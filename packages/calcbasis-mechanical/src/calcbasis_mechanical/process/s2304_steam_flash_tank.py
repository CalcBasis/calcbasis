"""mechanical/S-2304 — blowdown or condensate flash tank."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p123_steam_properties import (
    IF97,
    P_SAT_MAX,
    P_SAT_MIN,
    T0,
    region1,
    saturation_state,
    saturation_temperature,
)
from ._common import FLASH_TANK, MECHANICS, positive, upright_diameter

CALC_ID = "mechanical/S-2304"


def _formula(v, ctx):
    p1, p2 = v["inlet_pressure"] / 1000.0, v["tank_pressure"] / 1000.0
    if not (P_SAT_MIN <= p2 < p1 <= P_SAT_MAX):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressures must lie between 0.6117 kPa and 16.53 MPa absolute, with the tank below "
            "the inlet. No result is returned.",
            hint="Both pressures are absolute; add the atmospheric pressure to a gauge reading.",
        )
    h1 = saturation_state(saturation_temperature(p1), p1)["liquid"]["h"]
    t2 = saturation_temperature(p2)
    state = saturation_state(t2, p2)
    share = (h1 - state["liquid"]["h"]) / state["h_fg"]
    steam = share * v["water_flow"]
    rest = v["water_flow"] - steam
    gas = steam * state["vapour"]["v"]
    out = {
        "steam_share": share,
        "steam_flow": steam,
        "drain_flow": rest,
        "steam_volume_flow": gas,
        "tank_temperature": t2 - T0,
        "tank_diameter": upright_diameter(gas / 3600.0, v["tank_velocity"]) * 1000.0,
        "vent_diameter": upright_diameter(gas / 3600.0, v["vent_velocity"]) * 1000.0,
    }
    if v["drain_limit"] is not None:
        if v["drain_limit"] <= v["cooling_temperature"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the cooling water must be colder than the drain limit.",
                hint="Check cooling_temperature and drain_limit.",
            )
        cool = 0.0
        if v["drain_limit"] < t2 - T0:
            mixed = region1(v["drain_limit"] + T0, max(p2, 0.101325))["h"]
            cold = region1(v["cooling_temperature"] + T0, max(p2, 0.101325))["h"]
            cool = rest * (state["liquid"]["h"] - mixed) / (mixed - cold)
        out["cooling_water"] = cool
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blowdown and condensate flash tank with vent",
        version="1.0.0",
        summary=(
            "Steam that flashes off when boiler blowdown or hot condensate enters a tank at low pressure, with "
            "the diameters of the tank and of its vent, and the cold water that cools the drain to the limit of "
            "the sewer. Also for vented condensate receivers."
        ),
        keywords=(
            "blowdown tank sizing",
            "boiler blowdown flash tank",
            "condensate flash tank",
            "condensate receiver vent size",
            "flash steam vent",
            "blowdown separator",
            "blowdown cooling water",
            "排污扩容器",
            "排污膨胀器",
            "凝结水闪蒸罐",
            "凝结水回收罐",
            "排汽管直径",
            "二次蒸汽",
        ),
        inputs=(
            positive("water_flow", "Mass flow of boiling water: blowdown or condensate.", "kg/h", "W"),
            positive(
                "inlet_pressure", "Absolute pressure at which the water boils before the valve or trap.", "kPa", "p_1"
            ),
            positive(
                "tank_pressure",
                "Absolute pressure in the tank.",
                "kPa",
                "p_2",
                required=False,
                default=101.325,
                default_reason="tank vented to the atmosphere at sea level",
            ),
            positive(
                "tank_velocity",
                "Velocity of the steam in the tank.",
                "m/s",
                "v_t",
                required=False,
                default=3.048,
                default_reason="10 ft/s, NIH bulletin",
            ),
            positive(
                "vent_velocity",
                "Velocity of the steam in the vent.",
                "m/s",
                "v_a",
                required=False,
                default=18.288,
                default_reason="60 ft/s, NIH bulletin",
            ),
            Param(
                "drain_limit",
                "Highest temperature of the drain, to size the cooling water.",
                unit="degC",
                symbol="t_m",
                required=False,
                hard_min=5.0,
                hard_max=100.0,
            ),
            Param(
                "cooling_temperature",
                "Temperature of the cooling water.",
                unit="degC",
                symbol="t_c",
                required=False,
                default=15.0,
                default_reason="common tap water",
                hard_min=1.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("tank_diameter", "Smallest inside diameter of an upright tank.", "mm", "D_t"),
            Output("vent_diameter", "Smallest inside diameter of the vent.", "mm", "d_a"),
            Output("steam_share", "Mass share that flashes off.", "1", "x_s"),
            Output("steam_flow", "Mass flow of flash steam.", "kg/h", "W_s"),
            Output("drain_flow", "Water left in the tank.", "kg/h", "W_l"),
            Output("steam_volume_flow", "Volume flow of flash steam.", "m**3/h", "Q_s"),
            Output("tank_temperature", "Temperature in the tank.", "degC", "t_2"),
            Output("cooling_water", "Cold water to mix with the drain.", "kg/h", "W_c"),
        ),
        formulas=(
            "x_s = (h_1 − h_2)/h_fg2, enthalpies of water and steam from IAPWS-IF97",
            "W_s = x_s·W, W_l = W − W_s, Q_s = W_s·v_g2",
            "D_t = √[4·Q_s/(π·v_t)]",
            "d_a = √[4·Q_s/(π·v_a)]",
            "W_c = W_l·(h_2 − h_m)/(h_m − h_c)",
        ),
        assumptions=(
            ("The water arrives boiling at the inlet pressure; no heat is lost."),
            ("The flow is steady. For intermittent blowdown enter the flow while the valve is open."),
        ),
        limitations=(
            ("Check the pressure loss of the vent; a long vent raises the pressure in the tank."),
            ("Local rules may set least sizes, a design pressure and the temperature of the drain, often 60 °C."),
            ("If the traps leak live steam, the vent must carry it as well."),
        ),
        sources=(
            FLASH_TANK,
            IF97,
            MECHANICS,
        ),
        related=(
            "mechanical/P-415",
            "mechanical/S-2303",
            "mechanical/S-1103",
        ),
        formula=_formula,
    )
)
