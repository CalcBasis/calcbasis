"""mechanical/H-4106 — radiation between a plane and rows of tubes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import own, positive, scope_error, temperature
from ._radiation import emissive_power, emissivity

CALC_ID = "mechanical/H-4106"


CATALOG = Source(
    title="A Catalog of Radiation Heat Transfer Configuration Factors, 3rd edition",
    publisher="J. R. Howell, The University of Texas at Austin",
    license_status="method_cited",
    section="Factor C-7",
    url="https://www.thermalradiation.net/indexCat.html",
    note="Read for the factor from an infinite plane to a row of tubes in front of it.",
)
NETWORK = own(
    "Rows of tubes before a wall as a network of radiation",
    "Several rows, the wall behind and the emissivities are combined with surface and space resistances in series and "
    "parallel; one row with a reradiating wall is exact for diffuse surfaces of even radiosity.",
)


def _formula(v, ctx):
    x = v["diameter"] / v["pitch"]
    if x > 1.0:
        raise scope_error(CALC_ID, "the tubes overlap.", "The pitch must not be smaller than the diameter.")
    gap = math.sqrt(1.0 - x * x)
    one = 1.0 - gap + x * math.atan(gap / x)
    rows = 1.0 - (1.0 - one) ** v["rows"]
    caught = rows + (1.0 - rows) * rows if v["back"] == "reradiating" else rows
    ratio = v["rows"] * math.pi * x
    exchange = 1.0 / (1.0 / v["source_emissivity"] - 1.0 + 1.0 / caught + (1.0 / v["tube_emissivity"] - 1.0) / ratio)
    out = {
        "direct_factor": one,
        "rows_factor": rows,
        "effective_factor": caught,
        "exchange_factor": exchange,
        "area_ratio": ratio,
    }
    if (v["source_temperature"] is None) != (v["tube_temperature"] is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the heat flux needs both temperatures.", hint="Give both or neither."
        )
    if v["source_temperature"] is not None:
        flux = exchange * (emissive_power(v["source_temperature"]) - emissive_power(v["tube_temperature"]))
        out |= {"heat_flux": flux, "tube_flux": flux / ratio}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiation from a furnace or wall to rows of tubes",
        version="1.0.0",
        summary=(
            "Share of the radiation of a plane that rows of tubes in front of it catch, directly and with an "
            "insulated wall behind them, and the heat flux to tubes of given temperature and emissivity: fired "
            "heaters, boiler screens, radiant panels."
        ),
        keywords=(
            "tube row view factor",
            "effective emissivity tube bank",
            "cold plane absorption efficiency",
            "furnace radiation to tubes",
            "fired heater radiant section",
            "管排角系数",
            "炉管辐射",
            "有效辐射面积",
            "加热炉辐射段",
            "水冷壁角系数",
        ),
        inputs=(
            positive("diameter", "Outer diameter of the tubes.", "mm", "D"),
            positive("pitch", "Distance between the axes of neighbouring tubes in a row.", "mm", "s"),
            Param(
                "rows",
                "Rows of tubes one behind the other.",
                unit="1",
                symbol="n",
                hard_min=1,
                hard_max=10,
                whole=True,
                default=1,
                default_reason="one row",
            ),
            Param(
                "back",
                "What is behind the tubes: an insulated wall that sends all heat back, or nothing.",
                kind="choice",
                choices=("reradiating", "open"),
            ),
            temperature(
                "source_temperature",
                "Temperature of the plane, such as flame front or hot wall.",
                "t_1",
                required=False,
            ),
            temperature("tube_temperature", "Surface temperature of the tubes.", "t_2", required=False),
            emissivity(
                "source_emissivity", "Emissivity of the plane.", "ε_1", default=1.0, default_reason="black plane"
            ),
            emissivity("tube_emissivity", "Emissivity of the tubes.", "ε_2", default=1.0, default_reason="black tubes"),
        ),
        outputs=(
            Output("direct_factor", "View factor from the plane to one row.", "1", "F_1"),
            Output("rows_factor", "View factor from the plane to all rows.", "1", "F_n"),
            Output(
                "effective_factor",
                "Share of the radiation of the plane that the tubes catch with what is behind them.",
                "1",
                "F_e",
            ),
            Output(
                "exchange_factor",
                "Factor of the net exchange with both emissivities, per area of the plane.",
                "1",
                "F_g",
            ),
            Output("heat_flux", "Net heat flux per area of the plane.", "W/m**2", "q_1"),
            Output("tube_flux", "Net heat flux per area of the tubes, mean over their surface.", "W/m**2", "q_2"),
            Output("area_ratio", "Surface of the tubes over the area of the plane.", "1", "x_A"),
        ),
        formulas=(
            "x = D/s, F_1 = 1 − √(1 − x²) + x·arctan(√(1 − x²)/x)",
            "F_n = 1 − (1 − F_1)^n",
            "F_e = F_n + (1 − F_n)·F_n (reradiating), F_n (open)",
            "x_A = n·π·D/s, 1/F_g = 1/ε_1 − 1 + 1/F_e + (1/ε_2 − 1)/x_A",
            "q_1 = F_g·σ·(T_1⁴ − T_2⁴), q_2 = q_1/x_A, T = t + 273.15 K",
        ),
        assumptions=(
            "The rows are long and wide beside the pitch, and all tubes have the same temperature.",
            "Each further row catches the same share of what passes the one before it, as with staggered rows.",
            "The wall behind is well insulated and has one temperature.",
        ),
        limitations=(
            "The side of the tubes that faces the plane gets much more than the mean flux.",
            "Gas between plane and tubes also radiates: see mechanical/H-4203.",
            "With an open back, what the tubes send out backwards is left out.",
        ),
        sources=(
            CATALOG,
            NETWORK,
        ),
        related=(
            "mechanical/H-4104",
            "mechanical/H-4005",
            "mechanical/H-4203",
        ),
        formula=_formula,
    )
)
