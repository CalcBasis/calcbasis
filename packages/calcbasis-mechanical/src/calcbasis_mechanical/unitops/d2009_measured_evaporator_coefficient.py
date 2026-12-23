"""mechanical/D-2009 — heat transfer coefficient of an evaporator from measured data."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BALANCE, IF97, latent_heat, positive, scope_error

CALC_ID = "mechanical/D-2009"


def _formula(v, ctx):
    ts, tb, tf = v["steam_temperature"], v["boiling_temperature"], v["feed_temperature"]
    if ts <= tb:
        raise scope_error(CALC_ID, "the steam is not hotter than the boiling liquor.", "Check the two temperatures.")
    sensible = v["feed_flow"] * v["specific_heat"] / 1000.0 * (tb - tf) / 3600.0
    duty = sensible + v["evaporation"] * latent_heat(tb) / 3600.0
    if duty <= 0.0:
        raise scope_error(CALC_ID, "the hot feed gives off more heat than the evaporation needs.", "Check the feed.")
    if v["evaporation"] > v["feed_flow"]:
        raise scope_error(CALC_ID, "more water evaporates than is fed.", "Check the two flows.")
    coefficient = 1000.0 * duty / (v["area"] * (ts - tb))
    out = {
        "coefficient": coefficient,
        "heat_duty": duty,
        "heat_flux": duty / v["area"],
        "temperature_difference": ts - tb,
    }
    clean = v["clean_coefficient"]
    if clean is not None:
        out["fouling_resistance"] = 1.0 / coefficient - 1.0 / clean
        out["capacity_left"] = coefficient / clean
        if coefficient > clean:
            ctx.warn("better_than_clean", "The coefficient is above that of the clean surface: check the readings.")
    if v["steam_flow"] is not None:
        given = v["steam_flow"] * latent_heat(ts) / 3600.0
        out["heat_loss_share"] = 1.0 - duty / given
        out["steam_economy"] = v["evaporation"] / v["steam_flow"]
        if duty > given:
            ctx.warn("balance_open", "The liquor takes up more heat than the steam gives: a reading must be wrong.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat transfer coefficient of an evaporator from measured data",
        version="1.0.0",
        summary=(
            "Overall coefficient that an evaporator reaches in service, from the evaporation, the feed and the "
            "temperatures, with the resistance of the fouling, the capacity left against the clean surface and a "
            "check with the steam flow."
        ),
        keywords=(
            "evaporator performance test",
            "measured heat transfer coefficient",
            "evaporator fouling",
            "fouling resistance",
            "evaporator audit",
            "蒸发器传热系数",
            "结垢热阻",
            "蒸发器标定",
            "实测传热系数",
            "蒸发器性能核算",
        ),
        inputs=(
            positive("evaporation", "Water evaporated.", "kg/h", "W"),
            positive("feed_flow", "Feed.", "kg/h", "F"),
            Param(
                "feed_temperature", "Temperature of the feed.", unit="degC", symbol="t_F", hard_min=0.0, hard_max=300.0
            ),
            positive("specific_heat", "Specific heat of the feed.", "J/(kg*K)", "c_F"),
            Param(
                "boiling_temperature",
                "Temperature of the boiling liquor.",
                unit="degC",
                symbol="t_1",
                hard_min=0.0,
                hard_max=300.0,
            ),
            Param(
                "steam_temperature",
                "Condensing temperature of the heating steam, from its pressure.",
                unit="degC",
                symbol="t_S",
                hard_min=0.0,
                hard_max=300.0,
            ),
            positive("area", "Heating surface.", "m**2", "A"),
            positive(
                "clean_coefficient",
                "Coefficient right after cleaning, from the same kind of test.",
                "W/(m**2*K)",
                "U_c",
                required=False,
            ),
            positive("steam_flow", "Heating steam, to check the balance.", "kg/h", "S", required=False),
        ),
        outputs=(
            Output("coefficient", "Overall heat transfer coefficient in service.", "W/(m**2*K)", "U"),
            Output("heat_duty", "Heat taken up by the liquor.", "kW", "q"),
            Output("heat_flux", "Heat flux.", "kW/m**2", "q_A"),
            Output("temperature_difference", "Temperature difference, steam to liquor.", "delta_degC", "Δt"),
            Output("fouling_resistance", "Resistance of the fouling.", "m**2*K/W", "R_f"),
            Output("capacity_left", "Coefficient over that of the clean surface.", "1", "y_U"),
            Output("heat_loss_share", "Share of the steam heat that the liquor does not take up.", "1", "y_q"),
            Output("steam_economy", "Water evaporated per kg of steam.", "1", "R_S"),
        ),
        formulas=(
            "q = [F·c_F/1000·(t_1 − t_F) + W·r(t_1)]/3600",
            "U = 1000·q/[A·(t_S − t_1)], q_A = q/A, Δt = t_S − t_1",
            "R_f = 1/U − 1/U_c, y_U = U/U_c",
            "y_q = 1 − 3600·q/[S·r(t_S)], R_S = W/S",
        ),
        assumptions=(
            ("The state is steady, the steam enters saturated and the condensate leaves at its boiling point."),
            ("The heat of concentration of the solution is not counted."),
        ),
        limitations=(
            (
                "Average the readings over at least an hour. An error of 1 °C in a difference of 10 °C changes "
                "the coefficient by a tenth."
            ),
        ),
        sources=(
            IF97,
            BALANCE,
        ),
        related=(
            "mechanical/D-2001",
            "mechanical/D-2005",
            "mechanical/D-1204",
        ),
        formula=_formula,
    )
)
