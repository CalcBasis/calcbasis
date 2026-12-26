"""mechanical/N-3207 — hydrogen and ventilation of a battery room."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own

CALC_ID = "mechanical/N-3207"


FARADAY = 96485.33212  # C/mol
GAS = 8.314462618  # J/(mol·K)


def _formula(v, ctx):
    moles = v["current"] * v["gassing_share"] * 3600.0 / (2.0 * FARADAY)  # mol of hydrogen per cell and hour
    per_cell = moles * GAS * (v["temperature"] + 273.15) / (1000.0 * v["absolute_pressure"])
    hydrogen = v["cells"] * per_cell
    allowed = v["allowed_concentration"]
    ideal = hydrogen * (1.0 - allowed) / allowed
    out = {
        "hydrogen": hydrogen,
        "hydrogen_per_cell": per_cell,
        "hydrogen_mass": v["cells"] * moles * 2.016e-3,
        "oxygen": hydrogen / 2.0,
        "ideal_flow": ideal,
        "flow": v["mixing"] * ideal,
    }
    if v["volume"] is not None:
        out["air_changes"] = v["mixing"] * ideal / v["volume"]
        out["time_to_limit"] = allowed * v["volume"] / hydrogen
        out["time_to_lel"] = 0.04 * v["volume"] / hydrogen
        if out["time_to_limit"] < 0.5:
            ctx.warn("fast", "The room reaches the allowed share in under half an hour without ventilation.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Battery room: the hydrogen that charging makes and the air that dilutes it",
        version="1.0.0",
        summary=(
            "Hydrogen that a bank of cells gives off while it charges, worked out from Faraday law, and the air "
            "the room needs to hold it under the share that is allowed, with the time the room has if the "
            "ventilation stops."
        ),
        keywords=(
            "battery room ventilation",
            "hydrogen evolution charging",
            "Faraday law hydrogen",
            "lead acid battery gassing",
            "hydrogen dilution air",
            "蓄电池室通风",
            "氢气析出量",
            "法拉第定律",
            "氢气稀释",
            "充电析氢",
        ),
        inputs=(
            Param(
                "cells",
                "Number of cells in series that are charging.",
                symbol="n",
                hard_min=1.0,
                hard_max=5000.0,
                whole=True,
            ),
            Param(
                "current",
                "Charging current of the bank at the end of the charge, the same through all the cells in series.",
                unit="A",
                symbol="I",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100000.0,
            ),
            Param(
                "gassing_share",
                "Share of the current that goes into splitting water instead of into the plates. At the end of a charge and on a float charge it is near 1 for the overcharge current.",
                symbol="f_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="the whole overcharge current makes gas",
            ),
            Param(
                "temperature",
                "Temperature in the room, for the volume of the gas.",
                unit="degC",
                symbol="t",
                hard_min=-20.0,
                hard_max=60.0,
                default=25.0,
                default_reason="a room at about 25 °C",
            ),
            Param(
                "absolute_pressure",
                "Absolute pressure in the room.",
                unit="kPa",
                symbol="p",
                hard_min=50.0,
                hard_max=200.0,
                default=101.325,
                default_reason="standard atmosphere at sea level",
            ),
            Param(
                "allowed_concentration",
                "Hydrogen by volume that may stand in the room. 0.01 is the usual rule, a quarter of the lower explosive limit of 0.04.",
                symbol="c_a",
                hard_min=0.001,
                hard_max=0.04,
                default=0.01,
                default_reason="a quarter of the lower explosive limit",
            ),
            Param(
                "mixing",
                "Mixing factor: how much more air is needed than perfect mixing would take. Hydrogen is light and gathers under the ceiling.",
                symbol="K",
                hard_min=1.0,
                hard_max=10.0,
                default=2.0,
                default_reason="a room with its exhaust at the ceiling",
            ),
            Param(
                "volume",
                "Volume of the room, for the air changes and the time without ventilation.",
                unit="m**3",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("hydrogen", "Hydrogen the bank gives off.", "m**3/h", "V_H"),
            Output("hydrogen_per_cell", "Hydrogen one cell gives off.", "m**3/h", "v_c"),
            Output("hydrogen_mass", "Hydrogen by mass.", "kg/h", "m_H"),
            Output("oxygen", "Oxygen that goes with it, half as much by volume.", "m**3/h", "V_O"),
            Output("flow", "Air the room needs, with the mixing factor.", "m**3/h", "L"),
            Output("ideal_flow", "Air at perfect mixing.", "m**3/h", "L_0"),
            Output("air_changes", "Air changes an hour that this air makes.", "1/h", "n_r"),
            Output(
                "time_to_limit",
                "Time in which the room reaches the allowed share with no ventilation at all.",
                "h",
                "τ",
            ),
            Output("time_to_lel", "Time in which it reaches the lower explosive limit of 4 %.", "h", "τ_L"),
        ),
        formulas=(
            "Charge in an hour: q = I·f_g·3600 s",
            "Hydrogen in moles: N = q/(2·F), with the Faraday constant F = 96 485 C/mol",
            "V_H = n·N·R·T/p",
            "V_O = V_H/2, m_H = n·N·2.016 g/mol",
            "L_0 = V_H·(1 − c_a)/c_a, L = K·L_0",
            "τ = c_a·V/V_H, τ_L = 0.04·V/V_H",
        ),
        assumptions=(
            (
                "Every two electrons that go into gassing make one molecule of hydrogen at the negative plate, as the "
                "electrolysis of water does."
            ),
            "The gas is ideal at the state of the room.",
            "All the cells are in series, so the same current flows through each of them.",
            "The air that comes in holds no hydrogen.",
        ),
        limitations=(
            (
                "The share of the current that makes gas is the whole question. On a float charge only a small part "
                "of the float current gasses, while at the end of a boost charge nearly all of it does. The value "
                "should come from the maker of the cells."
            ),
            (
                "A sealed valve regulated cell recombines most of the gas inside it and gives off far less. This "
                "calculation is for a vented cell, or for a sealed one at the end of its life or in a fault."
            ),
            "The acid mist and the heat of the charge are not in here.",
            (
                "National rules may ask for more air than the dilution needs, for instance a fixed number of air "
                "changes. Check them."
            ),
        ),
        sources=(
            own(
                "Hydrogen from Faraday law and its dilution",
                "The charge that goes into gassing, divided by two Faraday constants, gives the moles of hydrogen; the ideal gas law gives its volume, and a steady state balance of the room gives the air. No empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/N-3110",
            "mechanical/N-3001",
            "mechanical/N-3004",
            "mechanical/N-1203",
            "mechanical/N-3112",
        ),
        formula=_formula,
    )
)
