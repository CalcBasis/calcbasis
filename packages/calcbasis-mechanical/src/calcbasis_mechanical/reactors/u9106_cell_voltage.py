"""mechanical/U-9106 — cell voltage and heat of an electrolysis cell."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import missing, nonnegative, own, positive, scope_error

CALC_ID = "mechanical/U-9106"


def _formula(v, ctx):
    j = v["current_density"]
    out = {}
    total = v["reversible_voltage"] + v["contact_loss"]
    for side in ("anode", "cathode"):
        slope, exchange = v[f"{side}_slope"], v[f"{side}_exchange"]
        if (slope is None) != (exchange is None):
            raise missing(CALC_ID, f"the {side} needs two values.", f"Give {side}_slope and {side}_exchange.")
        if slope is None:
            continue
        if j <= exchange:
            raise scope_error(
                CALC_ID,
                f"the current density is not above the exchange current density of the {side}.",
                "The Tafel equation does not hold there.",
            )
        out[f"{side}_over"] = slope * math.log10(j / exchange)
        total += out[f"{side}_over"]
        if j < 10.0 * exchange:
            ctx.warn(f"{side}_low_current", f"Below ten times the exchange current density of the {side}: uncertain.")
    resistance = v["membrane_resistance"] / 1e4  # ohm·m²
    if v["gap"] > 0.0:
        if v["conductivity"] is None:
            raise missing(CALC_ID, "a gap needs the conductivity.", "Give conductivity.")
        resistance += v["gap"] / 1000.0 / v["conductivity"]
    out["ohmic"] = j * resistance
    total += out["ohmic"]
    out |= {"cell_voltage": total, "voltage_efficiency": v["reversible_voltage"] / total}
    if v["thermoneutral_voltage"] is not None:
        out["heat_density"] = j * (total - v["thermoneutral_voltage"])
        if v["area"] is not None:
            out["heat"] = out["heat_density"] * v["area"] / 1000.0
    if v["area"] is not None:
        out["power"] = total * j * v["area"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Voltage of an electrolysis cell: parts, efficiency and heat",
        version="1.0.0",
        summary=(
            "Voltage of an electrolysis cell from the reversible voltage, the overvoltages of both electrodes by "
            "the Tafel equation, the resistance of electrolyte and membrane and of the leads, with the voltage "
            "efficiency and the heat to remove."
        ),
        keywords=(
            "cell voltage",
            "Tafel overpotential",
            "ohmic drop electrolyte",
            "polarization curve",
            "electrolyzer heat",
            "thermoneutral voltage",
            "voltage efficiency",
            "电解槽电压",
            "槽电压",
            "过电位",
            "塔菲尔",
            "欧姆降",
            "热中性电压",
            "电解槽散热",
            "极化曲线",
        ),
        inputs=(
            positive(
                "reversible_voltage", "Least voltage by the thermodynamics at the conditions of the cell.", "V", "U_r"
            ),
            positive("current_density", "Current density.", "A/m**2", "j"),
            positive(
                "anode_slope", "Tafel slope of the anode, per decade of current density.", "V", "b_a", required=False
            ),
            positive("anode_exchange", "Exchange current density of the anode.", "A/m**2", "j_a", required=False),
            positive(
                "cathode_slope",
                "Tafel slope of the cathode, as a positive value per decade.",
                "V",
                "b_c",
                required=False,
            ),
            positive("cathode_exchange", "Exchange current density of the cathode.", "A/m**2", "j_c", required=False),
            nonnegative(
                "gap",
                "Width of the electrolyte between the electrodes.",
                "mm",
                "δ_g",
                required=False,
                default=0.0,
                default_reason="electrodes on the membrane",
            ),
            positive(
                "conductivity",
                "Conductivity of the electrolyte, with gas bubbles if there are any.",
                "S/m",
                "κ_e",
                required=False,
            ),
            nonnegative(
                "membrane_resistance",
                "Resistance of membrane or diaphragm times area.",
                "ohm*cm**2",
                "R_m",
                required=False,
                default=0.0,
                default_reason="none",
            ),
            nonnegative(
                "contact_loss",
                "Voltage lost in leads and contacts.",
                "V",
                "U_k",
                required=False,
                default=0.0,
                default_reason="neglected",
            ),
            positive(
                "thermoneutral_voltage",
                "Voltage at which the cell neither warms nor cools, −ΔH/(z·F) of the reaction taken as positive, for the heat.",
                "V",
                "U_h",
                required=False,
            ),
            positive(
                "area", "Area of all cells of the stack together, for power and heat.", "m**2", "A_t", required=False
            ),
        ),
        outputs=(
            Output("cell_voltage", "Voltage of the cell.", "V", "U_c"),
            Output("anode_over", "Overvoltage of the anode.", "V", "η_a"),
            Output("cathode_over", "Overvoltage of the cathode.", "V", "η_c"),
            Output("ohmic", "Loss in electrolyte and membrane.", "V", "U_o"),
            Output("voltage_efficiency", "Reversible voltage over cell voltage.", "1", "η_V"),
            Output("heat_density", "Heat per area; negative if the cell must be heated.", "W/m**2", "q_h"),
            Output("power", "Power of all cells.", "kW", "P"),
            Output("heat", "Heat to remove from all cells.", "kW", "Q_h"),
        ),
        formulas=(
            "η_a = b_a·lg(j/j_a), η_c = b_c·lg(j/j_c)",
            "U_o = j·(δ_g/κ_e + R_m)",
            "U_c = U_r + η_a + η_c + U_o + U_k, η_V = U_r/U_c",
            "q_h = j·(U_c − U_h), P = U_c·j·A_t/1000, Q_h = q_h·A_t/1000",
        ),
        assumptions=(
            (
                "Uniform current density, steady state. The overvoltages follow the Tafel equation, which holds above "
                "about ten times the exchange current density."
            ),
            "An electrode without data counts as free of loss.",
        ),
        limitations=(
            "Close to the limiting current the voltage rises above this value, see U-9102.",
            (
                "Measured Tafel data depend on the material, the temperature and the roughness; take them for the "
                "same electrode."
            ),
            "Gas that leaves with vapour carries heat away on top.",
        ),
        sources=(
            own(
                "Sum of the voltages in the cell",
                "Reversible voltage, overvoltages, ohmic drops in series; the heat is the energy put in less the enthalpy of the reaction.",
            ),
        ),
        related=(
            "mechanical/U-9101",
            "mechanical/U-9105",
        ),
        formula=_formula,
    )
)
