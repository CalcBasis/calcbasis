"""mechanical/N-3003 — balance of air and heat of a workshop."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-3003"


CP = 1.01  # kJ/(kg·K)


def _formula(v, ctx):
    exhaust, supply = v["exhaust"], v["supply"]
    room, outdoor, circulated = v["room_temperature"], v["outdoor_temperature"], v["recirculated"]
    leaving = room if v["exhaust_temperature"] is None else v["exhaust_temperature"]
    inflow, outflow = max(exhaust - supply, 0.0), max(supply - exhaust, 0.0)
    again = 0.0
    if circulated > 0.0:
        if v["recirculated_temperature"] is None:
            raise missing(CALC_ID, "the recirculated air needs its temperature.", "Give recirculated_temperature.")
        again = CP * circulated * (v["recirculated_temperature"] - room)
    out_heat = v["heat_loss"] + CP * (exhaust * leaving + outflow * room)
    in_heat = v["heat_gain"] + CP * inflow * outdoor + again
    needed = (out_heat - in_heat) / (CP * supply)
    if not -60.0 <= needed <= 150.0:
        raise scope_error(
            CALC_ID, "the supply air would need less than -60 °C or more than 150 °C.", "Change the flows."
        )
    if needed > 70.0:
        ctx.warn("very_warm", "The supply air would be hotter than 70 °C: take more air or other heating.")
    if needed < outdoor:
        ctx.warn("cooling", "The supply air would have to be colder than outdoors: the gains exceed the losses.")
    out = {
        "natural_inflow": inflow,
        "natural_outflow": outflow,
        "supply_temperature": needed,
        "supply_heat": CP * supply * (needed - outdoor),
        "ventilation_loss": CP * (supply + inflow) * (room - outdoor),
    }
    if exhaust > 0.0:
        out["mechanical_share"] = supply / exhaust
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air and heat balance of a ventilated workshop: supply temperature and make-up air",
        version="1.0.0",
        summary=(
            "Balance of a hall with exhaust, mechanical supply, air through doors and gaps, and recirculated warm "
            "air: the natural inflow or outflow, the temperature that the supply air must have, and the heat for "
            "it."
        ),
        keywords=(
            "make-up air heating",
            "workshop ventilation heat balance",
            "air balance exhaust supply",
            "supply air temperature workshop",
            "ventilation heat load",
            "通风热平衡",
            "空气平衡",
            "车间补风",
            "送风温度",
            "通风热负荷",
        ),
        inputs=(
            Param("exhaust", "Air taken out by hoods and fans.", unit="kg/s", symbol="G_p", hard_min=0.0),
            Param(
                "supply",
                "Air blown in by the ventilation, from outdoors.",
                unit="kg/s",
                symbol="G_j",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "room_temperature", "Temperature of the room.", unit="degC", symbol="t_n", hard_min=-20.0, hard_max=60.0
            ),
            Param(
                "outdoor_temperature", "Temperature outdoors.", unit="degC", symbol="t_w", hard_min=-60.0, hard_max=50.0
            ),
            Param(
                "heat_loss",
                "Heat lost through walls, windows and roof and to cold goods.",
                unit="kW",
                symbol="Q_h",
                hard_min=0.0,
            ),
            Param(
                "heat_gain",
                "Heat given off by machines, furnaces, persons and radiators.",
                unit="kW",
                symbol="Q_f",
                hard_min=0.0,
                default=0.0,
                default_reason="no gains",
            ),
            Param(
                "recirculated",
                "Air of the room that is warmed and blown in again.",
                unit="kg/s",
                symbol="G_x",
                hard_min=0.0,
                default=0.0,
                default_reason="no recirculation",
            ),
            Param(
                "recirculated_temperature",
                "Temperature of the recirculated air when it is blown in.",
                unit="degC",
                symbol="t_x",
                hard_min=-20.0,
                hard_max=90.0,
                required=False,
            ),
            Param(
                "exhaust_temperature",
                "Temperature of the air taken out; that of the room if left out.",
                unit="degC",
                symbol="t_p",
                hard_min=-20.0,
                hard_max=200.0,
                required=False,
            ),
        ),
        outputs=(
            Output("natural_inflow", "Air that enters through gaps and doors.", "kg/s", "G_zj"),
            Output("natural_outflow", "Air that leaves through gaps and doors.", "kg/s", "G_zp"),
            Output("supply_temperature", "Temperature that the supply air must have.", "degC", "t_j"),
            Output("supply_heat", "Heat to warm the supply air from outdoors; negative means cooling.", "kW", "Q_j"),
            Output(
                "ventilation_loss", "Heat needed to warm all outdoor air to the temperature of the room.", "kW", "Q_v"
            ),
            Output("mechanical_share", "Share of the exhaust that the mechanical supply makes up.", "1", "x_j"),
        ),
        formulas=(
            "G_zj = max(G_p − G_j, 0), G_zp = max(G_j − G_p, 0)",
            "Q_h + c·(G_p·t_p + G_zp·t_n) = Q_f + c·(G_j·t_j + G_zj·t_w) + c·G_x·(t_x − t_n)",
            "Q_j = c·G_j·(t_j − t_w)",
            "Q_v = c·(G_j + G_zj)·(t_n − t_w)",
            "x_j = G_j/G_p, c = 1.01 kJ/(kg·K)",
        ),
        assumptions=(
            "Steady state; the masses of air in and out are the same.",
            "Air that leaves through gaps has the temperature of the room.",
        ),
        limitations=(
            "Moisture and radiation to persons are not included.",
            "Rooms with pollutants need less supply than exhaust, clean rooms more.",
            "Very warm supply air stays below the ceiling; then use more air or heat the room in another way.",
        ),
        sources=(own("Balances of a ventilated room", "Conservation of mass and energy of the air."),),
        related=(
            "mechanical/N-3001",
            "mechanical/H-7408",
        ),
        formula=_formula,
    )
)
