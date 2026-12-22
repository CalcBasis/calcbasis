"""mechanical/S-7003 — open expansion tank."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..piping.p122_water_properties import KELL_1975, density
from ._common import MECHANICS, positive, share

CALC_ID = "mechanical/S-7003"


def _formula(v, ctx):
    if v["expansion"] is not None:
        growth = v["expansion"]
    elif v["cold_temperature"] is None or v["hot_temperature"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give cold_temperature and hot_temperature of the water, or expansion for another liquid.",
            hint="The expansion is the volume gained over the cold volume, for example 0.03.",
        )
    else:
        growth = density(v["cold_temperature"]) / density(v["hot_temperature"]) - 1.0
    if growth <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the liquid does not expand between these temperatures. No result is returned.",
            hint="Check whether the two temperatures were swapped; water shrinks up to 4 °C.",
        )
    gain = v["system_volume"] * growth
    reserve = v["reserve_share"] * v["system_volume"]
    out = {
        "tank_volume": (gain + reserve) / v["usable_share"],
        "expansion_volume": gain,
        "reserve_volume": reserve,
        "expansion_used": growth,
    }
    if v["tank_area"] is not None:
        out["level_rise"] = gain / v["tank_area"]
        out["usable_height"] = (gain + reserve) / v["tank_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Open expansion tank volume",
        version="1.0.0",
        summary=(
            "Volume of the open tank at the highest point of a heating, chilled water or hot oil circuit. It "
            "takes up the growth of the liquid when it warms up and holds a reserve for losses, with the rise of "
            "the level."
        ),
        keywords=(
            "open expansion tank",
            "vented expansion tank",
            "header tank heating",
            "thermal oil expansion tank",
            "feed and expansion cistern",
            "开式膨胀水箱",
            "高位水箱",
            "膨胀水箱容积",
            "导热油膨胀槽",
        ),
        inputs=(
            positive("system_volume", "Liquid in the whole circuit when cold.", "L", "V_s"),
            Param(
                "cold_temperature",
                "Temperature when the circuit is cold.",
                unit="degC",
                symbol="t_1",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            Param(
                "hot_temperature",
                "Highest mean temperature of the water.",
                unit="degC",
                symbol="t_2",
                required=False,
                hard_min=0.0,
                hard_max=100.0,
            ),
            positive(
                "expansion",
                "Volume gained over the cold volume, for other liquids. Replaces the value for water.",
                "1",
                "e_g",
                required=False,
            ),
            Param(
                "reserve_share",
                "Liquid kept in the tank when cold, as a share of the circuit.",
                unit="1",
                symbol="x_r",
                required=False,
                default=0.0,
                default_reason="no reserve counted",
                hard_min=0.0,
                hard_max=1.0,
            ),
            share(
                "usable_share",
                "Share of the tank between the lowest level and the overflow.",
                "x_u",
                required=False,
                default=1.0,
                default_reason="the result is then the volume between those two levels",
            ),
            positive("tank_area", "Area of the tank in plan, for the levels.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("tank_volume", "Volume of the tank.", "L", "V_t"),
            Output("expansion_volume", "Volume the liquid gains.", "L", "V_e"),
            Output("reserve_volume", "Reserve in the tank when cold.", "L", "V_r"),
            Output("expansion_used", "Volume gained over the cold volume.", "1", "e"),
            Output("level_rise", "Rise of the level from cold to hot.", "mm", "Δh"),
            Output("usable_height", "Lowest level to overflow.", "mm", "h_u"),
        ),
        formulas=(
            "e = ρ(t_1)/ρ(t_2) − 1 for water, or e = e_g",
            "V_e = e·V_s, V_r = x_r·V_s",
            "V_t = (V_e + V_r)/x_u",
            "Δh = V_e/A, h_u = (V_e + V_r)/A",
        ),
        assumptions=(
            ("The circuit is open to the atmosphere at the tank; density of water after Kell (1975)."),
            ("The growth of the pipes is left out, which is on the safe side."),
        ),
        limitations=(
            (
                "The tank must stand above the highest point and far enough above the pump that no point falls "
                "below atmospheric pressure."
            ),
            ("The feed and the vent pipe must have no valve that can be shut."),
            ("Open tanks let oxygen in; closed tanks (mechanical/S-7002) avoid that."),
        ),
        sources=(
            MECHANICS,
            KELL_1975,
        ),
        related=(
            "mechanical/S-7002",
            "mechanical/P-122",
        ),
        formula=_formula,
    )
)
