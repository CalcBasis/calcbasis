"""mechanical/U-9101 — yield of an electrolysis (Faraday)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, positive, scope_error
from ._electrochemistry import FARADAY

CALC_ID = "mechanical/U-9101"


def _formula(v, ctx):
    unknown = [n for n in ("current", "time", "current_efficiency", "mass") if v[n] is None]
    if len(unknown) != 1:
        raise missing(
            CALC_ID, "one of four values must be open.", "Give three of current, time, current_efficiency, mass."
        )
    # kg per A·h at a current efficiency of 1
    yield_ = 3.6 * v["cells"] * v["molar_mass"] / (v["electrons"] * FARADAY)
    current, time, share, mass = v["current"], v["time"], v["current_efficiency"], v["mass"]
    if mass is None:
        mass = yield_ * share * current * time
    elif current is None:
        current = mass / (yield_ * share * time)
    elif time is None:
        time = mass / (yield_ * share * current)
    else:
        share = mass / (yield_ * current * time)
        if share > 1.0:
            raise scope_error(
                CALC_ID, "more product than the charge can make.", "Check mass, current, time and electrons."
            )
    out = {
        "mass_result": mass,
        "current_result": current,
        "time_result": time,
        "efficiency_result": share,
        "charge": current * time,
        "mass_theory": mass / share,
        "rate": mass / time,
    }
    if v["cell_voltage"] is not None:
        out["energy_specific"] = v["electrons"] * FARADAY * v["cell_voltage"] / (3.6 * v["molar_mass"] * share)
        out["energy"] = out["energy_specific"] * mass / 1000.0
        if v["reversible_voltage"] is not None:
            if v["reversible_voltage"] > v["cell_voltage"]:
                raise scope_error(CALC_ID, "the cell voltage is below the least one.", "Check the voltages.")
            out["energy_efficiency"] = share * v["reversible_voltage"] / v["cell_voltage"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Electrolysis: yield, current efficiency and energy (Faraday)",
        version="1.0.0",
        summary=(
            "Mass that an electrolysis makes in a time by the law of Faraday, or the current, the time or the "
            "current efficiency for a mass, with the electricity used per mass of product and the energy "
            "efficiency."
        ),
        keywords=(
            "Faraday law",
            "electrolysis yield",
            "current efficiency",
            "specific energy consumption",
            "electrolysis energy per tonne",
            "charge",
            "法拉第定律",
            "电解",
            "电流效率",
            "电耗",
            "理论产量",
            "吨产品电耗",
            "电解产量",
        ),
        inputs=(
            positive("molar_mass", "Molar mass of the product.", "g/mol", "M"),
            positive("electrons", "Moles of electrons per mole of product.", "1", "z"),
            positive("current", "Current through one cell.", "A", "I_g", required=False),
            Param(
                "cells",
                "Number of cells in series that carry this current.",
                unit="1",
                symbol="N",
                hard_min=1.0,
                whole=True,
                required=False,
                default=1,
                default_reason="single cell",
            ),
            positive("time", "Time of electrolysis.", "h", "θ_g", required=False),
            Param(
                "current_efficiency",
                "Share of the charge that makes the product.",
                unit="1",
                symbol="η_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive(
                "mass",
                "Mass of the product. Give all but one of current, time, current_efficiency and mass.",
                "kg",
                "m_g",
                required=False,
            ),
            positive("cell_voltage", "Voltage of one cell.", "V", "U_c", required=False),
            positive(
                "reversible_voltage",
                "Least voltage by the thermodynamics, for the energy efficiency.",
                "V",
                "U_r",
                required=False,
            ),
        ),
        outputs=(
            Output("mass_result", "Mass of the product.", "kg", "m"),
            Output("current_result", "Current.", "A", "I"),
            Output("time_result", "Time.", "h", "θ"),
            Output("efficiency_result", "Current efficiency.", "1", "η"),
            Output("charge", "Charge through one cell.", "A*h", "Q"),
            Output("mass_theory", "Mass at a current efficiency of 1.", "kg", "m_t"),
            Output("rate", "Mass of product per time.", "kg/h", "w"),
            Output("energy_specific", "Electricity per mass of product, direct current.", "kW*h/t", "E_m"),
            Output("energy", "Electricity used.", "kW*h", "E"),
            Output("energy_efficiency", "Energy efficiency.", "1", "η_E"),
        ),
        formulas=(
            "m = N·η·M·I·θ·3.6/(z·F), F = 96485.33212 C/mol",
            "Q = I·θ, m_t = m/η, w = m/θ",
            "E_m = z·F·U_c/(3.6·M·η), E = E_m·m/1000, η_E = η·U_r/U_c",
        ),
        assumptions=(
            "Current and current efficiency are means over the time.",
            "The electricity is that of the cells; rectifier, busbars and pumps come on top.",
        ),
        limitations=(
            "The energy efficiency holds for a reaction whose heat effect is not counted.",
            "Product lost after the cell is not part of the current efficiency here.",
        ),
        sources=(
            own(
                "Law of Faraday",
                "Moles of product by the moles of electrons; the Faraday constant is exact in the SI of 2019 as the product of the elementary charge and the Avogadro constant.",
            ),
        ),
        related=(
            "mechanical/U-9102",
            "mechanical/U-9105",
        ),
        formula=_formula,
    )
)
