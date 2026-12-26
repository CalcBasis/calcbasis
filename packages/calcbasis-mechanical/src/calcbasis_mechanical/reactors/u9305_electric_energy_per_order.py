"""mechanical/U-9305 — electric energy of UV and oxidation reactors."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import missing, positive
from ._treatment import IUPAC_FIGURES

CALC_ID = "mechanical/U-9305"


def _formula(v, ctx):
    a, b = v["start_concentration"], v["end_concentration"]
    if b >= a:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the concentration does not fall.", hint="Check the concentrations."
        )
    batch = (v["volume"], v["time"])
    if v["flow"] is not None:
        if any(x is not None for x in batch):
            raise CalcError("invalid_value", f"{CALC_ID}: give the flow, or volume and time.", hint="Leave one out.")
        water = v["flow"]
        energy = v["power"] / water
    elif None in batch:
        raise missing(CALC_ID, "the water is missing.", "Give flow, or volume and time.")
    else:
        water = v["volume"]
        energy = v["power"] * v["time"] / water
    logs = math.log10(a / b)
    out = {
        "energy_order": energy / logs,
        "energy_mass": 1000.0 * energy / (a - b),
        "logs": logs,
        "energy_volume": energy,
        "mass_removed": water * (a - b) / 1000.0,
    }
    if (v["target_flow"] is None) != (v["target_logs"] is None):
        raise missing(CALC_ID, "another duty needs its flow and logs.", "Give target_flow and target_logs.")
    if v["target_flow"] is not None:
        out["power_needed"] = out["energy_order"] * v["target_flow"] * v["target_logs"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electric energy per order and per mass for UV and oxidation reactors",
        version="1.0.0",
        summary=(
            "Electric energy that a UV or advanced oxidation reactor needs to lower a pollutant by a factor of "
            "ten per volume of water, or per mass of it, for a batch or a flow, and the power for another duty."
        ),
        keywords=(
            "electric energy per order",
            "EEO",
            "EEM",
            "advanced oxidation energy",
            "UV hydrogen peroxide energy",
            "photochemical reactor power",
            "单位电能消耗",
            "高级氧化能耗",
            "紫外氧化",
            "每数量级电能",
            "光化学反应器电耗",
        ),
        inputs=(
            positive("power", "Electric power drawn, with the ballast and pumps that belong to it.", "kW", "P"),
            positive("start_concentration", "Concentration at the start or the inlet.", "mg/L", "γ_1"),
            positive("end_concentration", "Concentration at the end or the outlet.", "mg/L", "γ_2"),
            positive(
                "flow", "Flow of the water. Give this, or volume and time of a batch.", "m**3/h", "q", required=False
            ),
            positive("volume", "Volume of the batch.", "m**3", "V", required=False),
            positive("time", "Time of the batch.", "h", "θ", required=False),
            positive("target_flow", "Flow of another duty.", "m**3/h", "q_2", required=False),
            positive("target_logs", "Powers of ten of the other duty.", "1", "l_2", required=False),
        ),
        outputs=(
            Output("energy_order", "Electric energy per order.", "kW*h/m**3", "E_EO"),
            Output("energy_mass", "Electric energy per mass of the pollutant.", "kW*h/kg", "E_EM"),
            Output("logs", "Powers of ten that are removed.", "1", "l_r"),
            Output("energy_volume", "Electric energy per volume of water.", "kW*h/m**3", "E_V"),
            Output("mass_removed", "Mass removed per hour, or in the batch.", "kg", "m_r"),
            Output("power_needed", "Power for the other duty.", "kW", "P_2"),
        ),
        formulas=(
            "E_V = P/q (flow), P·θ/V (batch), l_r = lg(γ_1/γ_2)",
            "E_EO = E_V/l_r, E_EM = 1000·E_V/(γ_1 − γ_2)",
            "P_2 = E_EO·q_2·l_2",
        ),
        assumptions=(
            (
                "Low concentration: the pollutant falls by the same factor for the same energy, so the energy per "
                "order is the figure to carry over."
            ),
            ("High concentration: the same mass is removed for the same energy, so the energy per mass is the figure."),
        ),
        limitations=(
            (
                "The energy per order holds for the same water: turbidity, other absorbing substances, peroxide dose "
                "and path length change it."
            ),
            "The energy to make hydrogen peroxide or ozone is not contained.",
            "Between the two cases neither figure is constant.",
        ),
        sources=(IUPAC_FIGURES,),
        related=(
            "mechanical/U-9304",
            "mechanical/U-9306",
            "mechanical/U-9104",
        ),
        formula=_formula,
    )
)
