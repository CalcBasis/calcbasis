"""mechanical/S-1101 — usual retention times of the liquid in a separator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MECHANICS, RETENTION, positive, share

CALC_ID = "mechanical/S-1101"

# service: least and greatest usual time in minutes
TIMES = {
    "light_oil": (1.0, 1.0),
    "medium_oil": (1.0, 2.0),
    "heavy_oil": (2.0, 4.0),
    "foaming_crude": (2.0, 5.0),
    "strongly_foaming_crude": (15.0, 15.0),
    "amine": (10.0, 10.0),
    "foaming_amine": (30.0, 30.0),
    "water_from_light_oil": (3.0, 5.0),
    "water_from_heavy_oil_above_38C": (5.0, 10.0),
    "water_from_heavy_oil_27_to_38C": (10.0, 20.0),
    "water_from_heavy_oil_16_to_27C": (20.0, 30.0),
    "glycol_from_hydrocarbon": (20.0, 60.0),
    "amine_from_hydrocarbon": (10.0, 30.0),
}


def _formula(v, ctx):
    low, high = TIMES[v["service"]]
    flow = v["liquid_flow"] / 60.0
    out = {
        "least_time": low,
        "greatest_time": high,
        "least_volume": flow * low,
        "greatest_volume": flow * high,
        "vessel_volume": flow * high / v["filled_share"],
    }
    if v["liquid_volume"] is not None:
        out["actual_time"] = v["liquid_volume"] / flow
        if out["actual_time"] < low * (1.0 - 1e-9):
            ctx.warn("short_time", "The liquid stays for a shorter time than is usual for this service.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Usual retention time of the liquid in a separator",
        version="1.0.0",
        summary=(
            "Time that the liquid usually stays in a gas-liquid or liquid-liquid separator, by service, and the "
            "liquid volume that it needs. Checks an existing vessel as well."
        ),
        keywords=(
            "liquid retention time",
            "separator residence time",
            "retention time table",
            "oil water separation time",
            "foaming crude retention",
            "degassing time",
            "停留时间",
            "液体停留时间推荐值",
            "分离器停留时间",
            "油水分离时间",
            "起泡原油",
        ),
        inputs=(
            Param(
                "service",
                "What is separated. The first seven are gas from a liquid: light_oil above 35 °API, medium_oil 20 to 30 °API, heavy_oil 10 to 20 °API. The others are two liquids; there light oil is above 35 °API and heavy oil below.",
                kind="choice",
                choices=(
                    "light_oil",
                    "medium_oil",
                    "heavy_oil",
                    "foaming_crude",
                    "strongly_foaming_crude",
                    "amine",
                    "foaming_amine",
                    "water_from_light_oil",
                    "water_from_heavy_oil_above_38C",
                    "water_from_heavy_oil_27_to_38C",
                    "water_from_heavy_oil_16_to_27C",
                    "glycol_from_hydrocarbon",
                    "amine_from_hydrocarbon",
                ),
                required=True,
            ),
            positive(
                "liquid_flow",
                "Flow of the liquid that needs the time. With two liquids, calculate each one by itself.",
                "m**3/h",
                "Q_l",
            ),
            share(
                "filled_share",
                "Share of the vessel that this liquid fills.",
                "x_f",
                required=False,
                default=0.5,
                default_reason="half full",
            ),
            positive(
                "liquid_volume",
                "Liquid volume of an existing vessel, to check its time.",
                "m**3",
                "V_a",
                required=False,
            ),
        ),
        outputs=(
            Output("least_time", "Lower end of the usual time.", "min", "t_1"),
            Output("greatest_time", "Upper end of the usual time.", "min", "t_2"),
            Output("least_volume", "Liquid volume for the lower end.", "m**3", "V_1"),
            Output("greatest_volume", "Liquid volume for the upper end.", "m**3", "V_2"),
            Output("vessel_volume", "Volume of the whole vessel for the upper end.", "m**3", "V"),
            Output("actual_time", "Time in the existing vessel.", "min", "t_a"),
        ),
        formulas=(
            "t_1, t_2 = 1 … 60 min (by service)",
            "V_1 = Q_l·t_1, V_2 = Q_l·t_2",
            "V = V_2/x_f",
            "t_a = V_a/Q_l",
        ),
        assumptions=(("The liquid moves through evenly, without short cuts and dead corners."),),
        limitations=(
            (
                "The times are usual values of one design course, not a guarantee. Tests with the real liquids, "
                "above all with foam and emulsions, come first."
            ),
            ("Hold-up for control and for operators comes on top, see mechanical/S-1102 and S-1103."),
        ),
        sources=(
            RETENTION,
            MECHANICS,
        ),
        related=(
            "mechanical/S-1103",
            "mechanical/S-1102",
            "mechanical/S-3106",
        ),
        formula=_formula,
    )
)
