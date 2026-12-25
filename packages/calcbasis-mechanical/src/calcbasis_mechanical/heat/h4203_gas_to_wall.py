"""mechanical/H-4203 — radiation of hot gas to walls and tubes."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._gas import AHTT_GAS, BEAM, DIOXIDE, GAS_EXCHANGE, VAPOUR, WSGG, gas_state
from ._radiation import ZERO, emissive_power, emissivity

CALC_ID = "mechanical/H-4203"


def _formula(v, ctx):
    wall = v["wall_temperature"] + ZERO
    difference = v["gas_temperature"] - v["wall_temperature"]
    if wall < 200.0 or difference <= 0.0:
        raise scope_error(
            CALC_ID, "the wall must be colder than the gas and warmer than 200 K.", "Check the temperatures."
        )
    emitted, absorbed, _ = gas_state(CALC_ID, v, ctx, wall)
    black = emitted * emissive_power(v["gas_temperature"]) - absorbed * emissive_power(v["wall_temperature"])
    grey = v["wall_emissivity"]
    radiant = grey * black / (1.0 - (1.0 - absorbed) * (1.0 - grey))
    total = radiant + v["convection_coefficient"] * difference
    out = {
        "radiant_flux": radiant,
        "total_flux": total,
        "radiation_coefficient": radiant / difference,
        "emissivity": emitted,
        "absorptivity": absorbed,
        "black_wall_flux": black,
    }
    if v["area"] is not None:
        out["heat_flow"] = total * v["area"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiation of combustion gas to furnace walls and tubes",
        version="1.0.0",
        summary=(
            "Heat flux from hot gas with water vapour and carbon dioxide to a grey wall around it, the equivalent "
            "surface coefficient to add to convection, and the total with convection: furnaces, boiler passes, "
            "waste heat boilers, exhaust ducts."
        ),
        keywords=(
            "gas radiation to wall",
            "flue gas radiation heat transfer",
            "radiant heat flux combustion gas",
            "equivalent radiation coefficient flue gas",
            "boiler gas radiation",
            "烟气辐射换热",
            "炉墙辐射",
            "烟气对管束辐射",
            "气体与壁面辐射",
            "锅炉烟道辐射",
        ),
        inputs=(
            VAPOUR,
            DIOXIDE,
            BEAM,
            temperature("gas_temperature", "Temperature of the gas.", "t_g"),
            temperature("wall_temperature", "Surface temperature of wall or tubes.", "t_w"),
            emissivity("wall_emissivity", "Emissivity of the wall.", "ε_w"),
            Param(
                "convection_coefficient",
                "Coefficient of convection between gas and wall.",
                unit="W/(m**2*K)",
                symbol="h_c",
                hard_min=0.0,
                default=0.0,
                default_reason="radiation only",
            ),
            positive("area", "Surface of the wall, for the heat flow.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("radiant_flux", "Net heat flux by radiation into the wall.", "W/m**2", "q_r"),
            Output("total_flux", "Heat flux with convection.", "W/m**2", "q"),
            Output("heat_flow", "Heat flow with convection.", "kW", "Q"),
            Output("radiation_coefficient", "Equivalent coefficient of the radiation.", "W/(m**2*K)", "h_r"),
            Output("emissivity", "Emissivity of the gas.", "1", "ε_g"),
            Output("absorptivity", "Absorptivity of the gas for the radiation of the wall.", "1", "α_g"),
            Output("black_wall_flux", "Heat flux by radiation if the wall were black.", "W/m**2", "q_b"),
        ),
        formulas=(
            "ε_g, α_g: from p_w, p_c, L, t_g and t_w as in mechanical/H-4202",
            "q_b = ε_g·σ·T_g⁴ − α_g·σ·T_w⁴, T = t + 273.15 K",
            "q_r = ε_w·q_b/(1 − (1 − α_g)·(1 − ε_w))",
            "h_r = q_r/(t_g − t_w), q = q_r + h_c·(t_g − t_w), Q = q·A",
        ),
        assumptions=(
            "Gas and wall have one temperature each, and the wall surrounds the gas.",
            "The part that the wall reflects is absorbed by the gas with the same absorptivity α_g.",
        ),
        limitations=(
            "Soot and dust in the gas are not included; luminous flames radiate much more.",
            "In a large furnace the gas is not mixed to one temperature: divide it into zones.",
            "Range as in mechanical/H-4202: 600 to 2400 K and 0.001 to 10 atm·m near 1 atm.",
        ),
        sources=(
            GAS_EXCHANGE,
            WSGG,
            AHTT_GAS,
        ),
        related=(
            "mechanical/H-4202",
            "mechanical/H-4201",
            "mechanical/H-4106",
            "mechanical/H-3003",
        ),
        formula=_formula,
    )
)
