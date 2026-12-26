"""mechanical/U-9105 — size of an electrolysis plant."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, own, positive
from ._electrochemistry import FARADAY

CALC_ID = "mechanical/U-9105"


def _formula(v, ctx):
    charge = v["electrons"] * FARADAY * v["production"] / (3.6 * v["molar_mass"] * v["current_efficiency"])
    area = charge / v["current_density"]
    lines = round(v["lines"])
    series = max(1, math.ceil(area / (lines * v["cell_area"]) * (1.0 - 1e-12)))
    total = series * lines
    current = charge / total
    voltage = series * v["cell_voltage"] + v["busbar_voltage"]
    direct = lines * current * voltage / 1000.0
    grid = direct / v["rectifier_efficiency"]
    if voltage > 1000.0:
        ctx.warn("high_voltage", "A line has more than 1000 V: use more lines in parallel.")
    return {
        "area_total": area,
        "cells_line": series,
        "cells_total": total,
        "density_working": current / v["cell_area"],
        "line_current": current,
        "current_total": lines * current,
        "line_voltage": voltage,
        "power_direct": direct,
        "power_grid": grid,
        "rectifier_current": v["reserve"] * lines * current,
        "rectifier_voltage": v["reserve"] * voltage,
        "energy_specific": 1000.0 * grid / v["production"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Electrolysis plant: electrode area, number of cells and rectifier",
        version="1.0.0",
        summary=(
            "Electrode area, number of cells in series and lines in parallel, current and voltage of the "
            "rectifier, and power from the grid for a wanted production."
        ),
        keywords=(
            "electrolyzer sizing",
            "number of cells",
            "rectifier rating",
            "electrode area",
            "current density",
            "electrolysis plant power",
            "电解槽",
            "单元数",
            "整流器容量",
            "电极面积",
            "电流密度",
            "电解装置选型",
            "整流变压器",
        ),
        inputs=(
            positive("production", "Product wanted per time of operation.", "kg/h", "w"),
            positive("molar_mass", "Molar mass of the product.", "g/mol", "M"),
            positive("electrons", "Moles of electrons per mole of product.", "1", "z"),
            Param(
                "current_efficiency",
                "Share of the charge that makes the product.",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("current_density", "Current density on the electrode.", "A/m**2", "j"),
            positive("cell_area", "Electrode area of one cell.", "m**2", "A_c"),
            positive("cell_voltage", "Voltage of one cell at this current density.", "V", "U_c"),
            Param(
                "lines",
                "Lines of cells in parallel, each with its own share of the current.",
                unit="1",
                symbol="N_p",
                hard_min=1.0,
                whole=True,
                required=False,
                default=1,
                default_reason="one line",
            ),
            nonnegative(
                "busbar_voltage",
                "Voltage lost in the busbars and connections of a line.",
                "V",
                "U_b",
                required=False,
                default=0.0,
                default_reason="neglected",
            ),
            Param(
                "reserve",
                "Reserve of the rectifier on current and on voltage.",
                unit="1",
                symbol="f_r",
                hard_min=1.0,
                required=False,
                default=1.1,
                default_reason="10 % each",
            ),
            Param(
                "rectifier_efficiency",
                "Efficiency of rectifier and transformer.",
                unit="1",
                symbol="η_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
                default=0.95,
                default_reason="usual for large units; ask the maker",
            ),
        ),
        outputs=(
            Output("area_total", "Electrode area needed.", "m**2", "A_t"),
            Output("cells_line", "Cells in series in each line.", "1", "N_s"),
            Output("cells_total", "Number of cells.", "1", "N_c"),
            Output("density_working", "Current density with whole cells.", "A/m**2", "j_w"),
            Output("line_current", "Current of a line.", "A", "I_l"),
            Output("current_total", "Direct current of the plant.", "A", "I_t"),
            Output("line_voltage", "Voltage of a line.", "V", "U_l"),
            Output("power_direct", "Direct current power.", "kW", "P_d"),
            Output("power_grid", "Power from the grid.", "kW", "P_g"),
            Output("rectifier_current", "Rated current of the rectifier for all lines.", "A", "I_r"),
            Output("rectifier_voltage", "Rated voltage of the rectifier.", "V", "U_r"),
            Output("energy_specific", "Electricity from the grid per mass of product.", "kW*h/t", "E_m"),
        ),
        formulas=(
            "A_t = z·F·w/(3.6·M·η·j)",
            "N_s = ⌈A_t/(N_p·A_c)⌉, N_c = N_s·N_p, j_w = j·A_t/(N_c·A_c)",
            "I_l = j_w·A_c, I_t = N_p·I_l, U_l = N_s·U_c + U_b",
            "P_d = I_t·U_l/1000, P_g = P_d/η_r, I_r = f_r·I_t, U_r = f_r·U_l, E_m = 1000·P_g/w",
        ),
        assumptions=(
            (
                "All cells work alike. The cell voltage is that of the given current density; the working density is "
                "a little lower, so the result is on the safe side."
            ),
            "Bipolar plates count as one cell for every gap.",
        ),
        limitations=(
            "Leak currents through the common channels of bipolar stacks lower the current efficiency.",
            "Voltages rise as electrodes and membranes age; choose the reserve for the end of their life.",
            "High direct voltages need protection against contact and earth faults.",
        ),
        sources=(
            own(
                "Law of Faraday and Kirchhoff",
                "Current by the production, cells in series carry the same current; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-9101",
            "mechanical/U-9102",
        ),
        formula=_formula,
    )
)
