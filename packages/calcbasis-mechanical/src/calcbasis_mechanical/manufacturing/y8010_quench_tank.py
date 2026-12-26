"""mechanical/Y-8010 — quench tank size and temperature rise."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import HEAT_BALANCE_LOAD, need, one_of, scope_error

CALC_ID = "mechanical/Y-8010"


def _formula(v, ctx):
    if v["fixture_mass"] > 0.0:
        need(CALC_ID, v, ("fixture_heat",), "a fixture")
    drop = v["start_temperature"] - v["end_temperature"]
    if drop <= 0.0:
        raise scope_error(CALC_ID, "the load does not cool down.", "Check the temperatures of the load.")
    energy = (v["load_mass"] * v["load_heat"] + v["fixture_mass"] * (v["fixture_heat"] or 0.0)) * drop
    per_volume = v["bath_density"] * v["bath_heat"]
    if one_of(CALC_ID, v, ("allowed_rise", "bath_volume")) == "allowed_rise":
        rise = v["allowed_rise"]
        volume = energy / (per_volume * rise)
    else:
        volume = v["bath_volume"]
        rise = energy / (per_volume * volume)
    final = v["bath_temperature"] + rise
    if final > v["end_temperature"] * (1.0 + 1e-12):
        raise scope_error(
            CALC_ID,
            f"the bath would end at {final:.4g} °C, hotter than the load.",
            "Use a larger bath or a smaller load.",
        )
    out = {
        "load_energy": energy / 1e6,
        "volume": volume,
        "rise": rise,
        "final_bath": final,
        "volume_ratio": 1000.0 * volume / v["load_mass"],
    }
    if v["load_interval"] is not None:
        out["cooler_power"] = max(0.0, energy / 1000.0 / (60.0 * v["load_interval"]) - v["other_losses"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Quench tank size and temperature rise",
        version="1.0.0",
        summary="Heat of a load, bath volume for an allowed temperature rise or the rise in a given bath, and the cooler power needed between loads.",
        keywords=(
            "quench tank",
            "quench oil volume",
            "temperature rise",
            "oil cooler",
            "heat treatment",
            "淬火槽",
            "淬火油 用量",
            "油温升",
            "冷却器功率",
        ),
        inputs=(
            Param(
                "load_mass", "Mass of the parts per load.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "load_heat",
                "Mean specific heat of the parts between both temperatures.",
                unit="J/(kg*K)",
                symbol="c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fixture_mass",
                "Mass of baskets and fixtures.",
                unit="kg",
                symbol="m_f",
                required=False,
                default=0.0,
                default_reason="no fixture",
                hard_min=0.0,
            ),
            Param(
                "fixture_heat",
                "Mean specific heat of the fixtures.",
                unit="J/(kg*K)",
                symbol="c_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "start_temperature",
                "Temperature of the load as it enters.",
                unit="degC",
                symbol="T_1",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "end_temperature",
                "Temperature of the load as it leaves.",
                unit="degC",
                symbol="T_2",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "bath_temperature",
                "Temperature of the bath before.",
                unit="degC",
                symbol="T_b",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "bath_density",
                "Density of the bath.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bath_heat",
                "Specific heat of the bath.",
                unit="J/(kg*K)",
                symbol="c_b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowed_rise",
                "Allowed rise of the bath, to get the volume.",
                unit="delta_degC",
                symbol="ΔT",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bath_volume",
                "Volume of the bath, to get the rise.",
                unit="m**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "load_interval",
                "Time from load to load, for the cooler.",
                unit="min",
                symbol="t_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "other_losses",
                "Heat that the bath loses by itself.",
                unit="kW",
                symbol="P_o",
                required=False,
                default=0.0,
                default_reason="on the safe side",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("load_energy", "Heat given to the bath per load.", "MJ", "Q_l"),
            Output("volume", "Volume of the bath.", "m**3", "V_b"),
            Output("rise", "Rise of the bath per load.", "delta_degC", "ΔT_b"),
            Output("final_bath", "Bath after the load.", "degC", "T_e"),
            Output("volume_ratio", "Bath volume per mass of the load.", "L/kg", "v_m"),
            Output("cooler_power", "Power of the cooler to be back before the next load.", "kW", "P_c"),
        ),
        formulas=(
            "Q_l = (m·c + m_f·c_f)·(T_1 − T_2)",
            "V_b = Q_l/(ρ·c_b·ΔT_b), T_e = T_b + ΔT_b",
            "P_c = Q_l/t_l − P_o",
        ),
        assumptions=(
            "The bath is mixed and has one temperature.",
            "No bath boils away and none is dragged out.",
        ),
        limitations=(
            "The specific heat of steel changes strongly near 750 °C and the transformation gives heat back: use a mean value over the whole range.",
            "Oil must stay well below its flash point also near the parts; follow the maker's limit.",
            "Flow and agitation are not covered.",
        ),
        sources=(HEAT_BALANCE_LOAD,),
        related=(
            "mechanical/H-8202",
            "mechanical/Y-8005",
            "mechanical/Y-8001",
        ),
        formula=_formula,
    )
)
