"""mechanical/S-7002 — closed expansion tank."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import KELL_1975, density
from ._common import EXPANSION_TANK, MECHANICS, positive

CALC_ID = "mechanical/S-7002"


def _formula(v, ctx):
    patm = v["atmospheric_pressure"]
    low, high = v["fill_pressure"] + patm, v["maximum_pressure"] + patm
    if high <= low:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the maximum pressure must be above the fill pressure.",
            hint="Raise the setting of the safety valve or lower the fill pressure.",
        )
    if v["expansion"] is not None:
        liquid = v["expansion"]
    elif v["cold_temperature"] is None or v["hot_temperature"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give cold_temperature and hot_temperature of the water, or expansion for another liquid.",
            hint="The expansion is the volume gained over the cold volume, for example 0.03.",
        )
    else:
        if v["hot_temperature"] <= v["cold_temperature"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the hot temperature must be above the cold temperature.",
                hint="Check whether the two temperatures were swapped.",
            )
        liquid = density(v["cold_temperature"]) / density(v["hot_temperature"]) - 1.0
    pipes = 0.0
    if v["pipe_expansion"] > 0.0:
        if v["cold_temperature"] is None or v["hot_temperature"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: pipe_expansion needs cold_temperature and hot_temperature.",
                hint="Give both temperatures or leave the expansion of the pipes out.",
            )
        pipes = 3.0 * v["pipe_expansion"] * 1e-6 * (v["hot_temperature"] - v["cold_temperature"])
    net = liquid - pipes
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid does not expand more than the pipes. No result is returned.",
            hint="Water shrinks up to 4 °C; check the temperatures and the expansion of the pipes.",
        )
    gain = v["system_volume"] * net
    share = 1.0 - low / high if v["tank_type"] == "diaphragm" else patm / low - patm / high
    tank = gain / share
    return {
        "tank_volume": tank,
        "expansion_volume": gain,
        "net_expansion": net,
        "acceptance_share": share,
        "tank_ratio": tank / v["system_volume"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Closed expansion tank volume for hot water systems",
        version="1.0.0",
        summary=(
            "Volume of the closed expansion tank that takes up the growth of the water when a heating or cooling "
            "circuit warms up, without passing the pressure limit. For diaphragm tanks and for plain tanks with "
            "an air cushion."
        ),
        keywords=(
            "expansion tank",
            "diaphragm expansion tank",
            "compression tank",
            "hydronic expansion",
            "heating system expansion vessel",
            "thermal expansion of water",
            "膨胀罐",
            "定压罐",
            "隔膜式膨胀罐",
            "闭式膨胀水箱",
            "热水膨胀量",
        ),
        inputs=(
            positive("system_volume", "Water in the whole circuit when cold.", "L", "V_s"),
            Param(
                "fill_pressure",
                "Gauge pressure at the tank when cold; also the gas charge of a diaphragm tank.",
                unit="bar",
                symbol="p_1",
                hard_min=0.0,
            ),
            positive(
                "maximum_pressure", "Highest gauge pressure at the tank, a little below the safety valve.", "bar", "p_2"
            ),
            Param(
                "cold_temperature",
                "Temperature when the circuit is filled.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "hot_temperature",
                "Highest mean temperature of the water.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_max=150.0,
            ),
            positive(
                "expansion",
                "Volume gained over the cold volume, for glycol mixtures and other liquids. Replaces "
                "the value for water.",
                "1",
                "e_g",
                required=False,
                soft_max=0.2,
                range_reason="water gains about 4 % from 10 to 100 °C",
            ),
            Param(
                "pipe_expansion",
                "Linear expansion coefficient of the pipes, to count their growth; 0 leaves it out.",
                unit="um/(m*K)",
                symbol="α",
                required=False,
                default=0.0,
                default_reason="on the safe side",
                hard_min=0.0,
                soft_max=30.0,
                range_reason="steel has about 12, copper about 17",
            ),
            Param(
                "tank_type",
                "Tank with a diaphragm and charged to the fill pressure, or plain tank filled from "
                "atmospheric pressure.",
                kind="choice",
                choices=("diaphragm", "air_cushion"),
                required=False,
                default="diaphragm",
                default_reason="usual today",
            ),
            positive(
                "atmospheric_pressure",
                "Atmospheric pressure, added to the gauge pressures.",
                "bar",
                "p_a",
                required=False,
                default=1.01325,
                default_reason="standard atmosphere at sea level",
            ),
        ),
        outputs=(
            Output("tank_volume", "Smallest total volume of the tank.", "L", "V_t"),
            Output("expansion_volume", "Water the tank has to take up.", "L", "V_e"),
            Output("net_expansion", "Expansion of the water less that of the pipes, over the cold volume.", "1", "e"),
            Output("acceptance_share", "Share of the tank that can take up water.", "1", "x_a"),
            Output("tank_ratio", "Tank volume over system volume.", "1", "x_t"),
        ),
        formulas=(
            "e = ρ(t_1)/ρ(t_2) − 1 − 3·α·(t_2 − t_1), or e = e_g − 3·α·(t_2 − t_1)",
            "V_e = V_s·e",
            "x_a = 1 − (p_1 + p_a)/(p_2 + p_a) (diaphragm)",
            "x_a = p_a/(p_1 + p_a) − p_a/(p_2 + p_a) (air cushion)",
            "V_t = V_e/x_a, x_t = V_t/V_s",
        ),
        assumptions=(
            ("The gas in the tank keeps its temperature (p·V constant)."),
            ("The diaphragm tank is charged to the fill pressure before the water comes in, so it starts empty."),
        ),
        limitations=(
            (
                "Standards for heating systems ask for a water reserve in the cold tank and for margins to the "
                "safety valve; add them."
            ),
            ("Above 100 °C the pressure must also keep the water from boiling at the highest point."),
            ("The diaphragm of the tank must be able to take up the expansion volume; see the data sheet."),
        ),
        sources=(
            MECHANICS,
            KELL_1975,
            EXPANSION_TANK,
        ),
        related=(
            "mechanical/P-122",
            "mechanical/S-7001",
        ),
        formula=_formula,
    )
)
