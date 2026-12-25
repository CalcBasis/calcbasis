"""mechanical/Q-8302 — conductance of a vacuum pipe or opening."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KELVIN, KINETIC, LEYBOLD, R_GAS, scope_error

CALC_ID = "mechanical/Q-8302"


def _formula(v, ctx):
    p1, p2 = v["pressure"], v["outlet_pressure"]
    if p2 >= p1:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the pressure must fall along the pipe.", hint="Exchange the two pressures."
        )
    d, length, mu = v["diameter"] / 1000.0, v["length"], v["viscosity"] * 1e-6
    mean = 0.5 * (p1 + p2)
    rt = 1000.0 * R_GAS * (v["temperature"] + KELVIN) / v["molar_mass"]  # J/kg
    speed = math.sqrt(8.0 * rt / math.pi)
    path = mu / mean * math.sqrt(math.pi * rt / 2.0)
    kn = path / d
    opening = math.pi / 4.0 * d**2 * speed / 4.0
    out = {"knudsen_number": kn, "mean_free_path": 1000.0 * path, "entry_conductance": 1000.0 * opening}
    if length == 0.0:
        if kn < 0.5:
            raise scope_error(
                CALC_ID,
                "a thin opening is only covered in molecular flow.",
                "Lower the pressure or use a nozzle formula.",
            )
        total = opening
    else:
        molecular = math.pi * d**3 * speed / (12.0 * length)
        laminar = math.pi * d**4 * mean / (128.0 * mu * length)
        pipe = laminar + molecular * (1.0 + 1.28 / kn) / (1.0 + 1.58 / kn)
        # in laminar flow the entry is a small loss of velocity head, checked below, and no longer the opening
        total = pipe if kn < 0.01 else 1.0 / (1.0 / pipe + 1.0 / opening)
        out |= {"molecular_conductance": 1000.0 * molecular, "laminar_conductance": 1000.0 * laminar}
        if length < 10.0 * d and kn < 0.5:
            raise scope_error(
                CALC_ID,
                "a pipe shorter than 10 diameters is only covered in molecular flow.",
                "Use a longer pipe or less pressure.",
            )
        flow = total * (p1 - p2)
        reynolds = 4.0 * flow / (rt * math.pi * d * mu)
        if reynolds > 2300.0:
            raise scope_error(
                CALC_ID, "the flow would be turbulent.", "Use a formula for gas pipes, such as mechanical/P-403."
            )
        if flow / (p2 or 1e-300) / (math.pi / 4.0 * d**2) > 0.3 * math.sqrt(rt) and kn < 0.01:
            ctx.warn("fast_flow", "The gas gets fast at the outlet: it can choke, and less flows than computed.")
    if kn < 0.5 and kn > 0.01:
        ctx.warn("transition", "The flow is between laminar and molecular: the formula is an interpolation.")
    out |= {
        "conductance": 3600.0 * total,
        "conductance_litres": 1000.0 * total,
        "gas_flow": total * (p1 - p2),
    }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conductance of a vacuum pipe or opening",
        version="1.0.0",
        summary="Conductance of a round pipe in molecular, transitional and laminar flow at the mean pressure in it, with the Knudsen number, the flow regime, the entry of the pipe, and the gas flow for given pressures.",
        keywords=(
            "vacuum conductance",
            "molecular flow conductance",
            "Knudsen number",
            "viscous flow vacuum pipe",
            "aperture conductance",
            "流导",
            "分子流",
            "粘滞流",
            "过渡流",
            "克努森数",
        ),
        inputs=(
            Param(
                "diameter",
                "Inner diameter of the pipe or opening.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("length", "Length of the pipe; 0 for a thin opening.", unit="m", symbol="L", hard_min=0.0),
            Param(
                "pressure",
                "Pressure at the inlet end, absolute.",
                unit="Pa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("outlet_pressure", "Pressure at the outlet end, absolute.", unit="Pa", symbol="p_2", hard_min=0.0),
            Param(
                "temperature",
                "Temperature of the gas.",
                unit="degC",
                symbol="t",
                required=False,
                default=20.0,
                default_reason="room temperature",
                hard_min=-273.15,
                hard_min_exclusive=True,
            ),
            Param(
                "molar_mass",
                "Molar mass of the gas.",
                unit="g/mol",
                symbol="M",
                required=False,
                default=28.9647,
                default_reason="air",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "viscosity",
                "Dynamic viscosity of the gas.",
                unit="uPa*s",
                symbol="μ",
                required=False,
                default=18.2,
                default_reason="air at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("conductance", "Conductance of the pipe with its entry.", "m**3/h", "C"),
            Output("conductance_litres", "The same in litres per second.", "L/s", "C_L"),
            Output("gas_flow", "Gas flow from the inlet to the outlet.", "Pa*m**3/s", "q"),
            Output("knudsen_number", "Mean free path over the diameter, at the mean pressure.", "1", "Kn"),
            Output("mean_free_path", "Mean free path at the mean pressure.", "mm", "λ_m"),
            Output("molecular_conductance", "Conductance of the pipe in molecular flow, without entry.", "L/s", "C_m"),
            Output("laminar_conductance", "Laminar part of the conductance.", "L/s", "C_v"),
            Output("entry_conductance", "Conductance of the opening in molecular flow.", "L/s", "C_a"),
        ),
        formulas=(
            "v = √[8·R·T/(π·M)], C_a = π/4·d²·v/4, C_m = π·d³·v/(12·L)",
            "C_v = π·d⁴·p_m/(128·μ·L), p_m = (p_1 + p_2)/2",
            "λ_m = μ/p_m·√[π·R·T/(2·M)], Kn = λ_m/d",
            "C_p = C_v + C_m·(1 + 1.28/Kn)/(1 + 1.58/Kn), 1/C = 1/C_p + 1/C_a",
        ),
        assumptions=(
            "The gas keeps its temperature and scatters diffusely at the wall.",
            "In molecular flow entry and pipe are taken in series, which is right to about a tenth for short pipes.",
            "Below a Knudsen number of 0.01 the entry is left out.",
        ),
        limitations=(
            "Turbulent and choked flow are refused or marked.",
            "A bend counts as extra length; other shapes and valves need the maker's conductance.",
        ),
        sources=(
            KINETIC,
            LEYBOLD,
        ),
        related=(
            "mechanical/Q-8303",
            "mechanical/Q-8301",
            "mechanical/P-403",
        ),
        formula=_formula,
    )
)
