"""mechanical/P-806 — economic insulation thickness of a pipe (least total yearly cost)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AIR_PROPERTIES,
    AMBIENT_TEMPERATURE,
    CHURCHILL_BERNSTEIN,
    CHURCHILL_CHU,
    EMISSIVITY,
    MIXED,
    RADIATION,
    WIND_SPEED,
)
from .p802_insulated_pipe_heat_loss import (
    CONDUCTIVITY,
    CYLINDER_CONDUCTION,
    PIPE_DIAMETER,
    PIPE_TEMPERATURE,
    insulated_pipe,
)

CALC_ID = "mechanical/P-806"
MAX_THICKNESS = 1.0  # m, search limit
GOLDEN = (math.sqrt(5.0) - 1.0) / 2.0

ECONOMIC = Source(
    title="Economic thickness of insulation: least sum of the yearly cost of the heat lost and the yearly "
    "charge on the installed insulation",
    license_status="own_derivation",
    note="The principle of the economic thickness methods in GB/T 8175, VDI 2055 and the insulation handbooks. "
    "Those documents give closed-form or tabulated solutions with their own cost terms and were not read; here "
    "the total cost is evaluated with the heat balance of mechanical/P-802 and minimised numerically, with all "
    "prices and the yearly charge rate as inputs.",
)


def _formula(v, ctx):
    tp, ta = v["pipe_temperature"], v["ambient_temperature"]
    if tp == ta:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pipe is at the air temperature, so there is no heat "
            "loss to pay for. No result is returned.",
            hint="Check the pipe and ambient temperatures.",
        )
    d = v["outside_diameter"] / 1e3
    energy = v["operating_hours"] * v["energy_price"] / 1000.0  # currency per W and year
    rate = v["annual_charge_rate"]
    volume_price, surface_price = v["insulation_price"], v["cladding_price"]

    def solve(thickness: float) -> dict:
        if thickness == 0.0:
            layers = []
        else:
            layers = [(thickness, v["insulation_conductivity"])]
        return insulated_pipe(d, layers, tp, ta, v["emissivity"], v["wind_speed"], v["air_pressure"], CALC_ID)

    def costs(thickness: float) -> tuple[float, float, dict]:
        r = solve(thickness)
        outer = r["outer_diameter"]
        investment = volume_price * math.pi / 4.0 * (outer**2 - d**2) + surface_price * math.pi * outer
        return abs(r["per_length"]) * energy, rate * investment, r

    def total(thickness: float) -> float:
        e, i, _ = costs(thickness)
        return e + i

    lo, hi = 1e-4, MAX_THICKNESS
    a, b = hi - GOLDEN * (hi - lo), lo + GOLDEN * (hi - lo)
    fa, fb = total(a), total(b)
    for _ in range(60):
        if fa < fb:
            hi, b, fb = b, a, fa
            a = hi - GOLDEN * (hi - lo)
            fa = total(a)
        else:
            lo, a, fa = a, b, fb
            b = lo + GOLDEN * (hi - lo)
            fb = total(b)
    best = 0.5 * (lo + hi)
    energy_cost, capital_cost, r = costs(best)
    bare_energy = abs(solve(0.0)["per_length"]) * energy
    if best > 0.99 * MAX_THICKNESS:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the total cost is still falling at {MAX_THICKNESS:g} m of "
            "insulation. No result is returned.",
            hint="Check the units of the energy price, the insulation price and the charge rate.",
        )
    if energy_cost + capital_cost >= bare_energy:
        ctx.warn(
            "insulation_not_economic",
            "Even the best thickness costs at least as much per year as the heat lost by the bare pipe; on cost alone "
            "the pipe would be left bare, so the economic thickness is returned as 0 with the costs of the bare "
            "pipe. Insulate for personnel protection or process reasons if needed.",
        )
        best, energy_cost, capital_cost, r = 0.0, bare_energy, 0.0, solve(0.0)
    elif best < 0.01:
        ctx.warn(
            "below_practical_thickness",
            f"The economic thickness ({best * 1e3:.1f} mm) is below what is normally installed; use the smallest "
            "commercial thickness.",
        )
    return {
        "economic_thickness": best * 1e3,
        "total_annual_cost": energy_cost + capital_cost,
        "annual_energy_cost": energy_cost,
        "annual_insulation_cost": capital_cost,
        "bare_annual_energy_cost": bare_energy,
        "heat_loss_per_length": r["per_length"],
        "surface_temperature": r["surface_temperature"],
        "outer_diameter": r["outer_diameter"] * 1e3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Economic insulation thickness of a pipe",
        version="1.1.0",
        summary=(
            "Insulation thickness on a horizontal pipe that gives the lowest total yearly cost per metre: the "
            "cost of the heat lost (from the heat balance of P-802, the operating hours and the energy price) "
            "plus the yearly charge on the installed insulation and cladding. Works for hot and cold lines."
        ),
        keywords=(
            "economic insulation thickness",
            "optimum insulation thickness",
            "insulation payback",
            "least cost insulation",
            "energy cost heat loss",
            "经济保温厚度",
            "保温经济厚度",
            "最佳保温厚度",
        ),
        inputs=(
            PIPE_DIAMETER,
            PIPE_TEMPERATURE,
            CONDUCTIVITY,
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            Param(
                "operating_hours",
                "Hours per year the line is at temperature.",
                unit="h",
                symbol="τ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=8784.0,
            ),
            Param(
                "energy_price",
                "Cost of the heat lost (or, for a cold line, of the cooling) per kilowatt-hour delivered to the "
                "fluid, in any currency; all prices must use the same one. No default.",
                unit="1/(kW*h)",
                symbol="c_E",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "insulation_price",
                "Installed cost of the insulation per cubic metre of insulation.",
                unit="1/m**3",
                symbol="c_V",
                hard_min=0.0,
            ),
            Param(
                "cladding_price",
                "Installed cost of cladding or jacketing per square metre of outer surface. Give 0 if there is none.",
                unit="1/m**2",
                symbol="c_A",
                hard_min=0.0,
            ),
            Param(
                "annual_charge_rate",
                "Share of the insulation investment charged to each year: capital recovery (interest and "
                "depreciation) plus maintenance. 0.15 means 15 % per year. No default.",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1.0,
                range_reason="a charge above 100 % per year writes the insulation off in under a year.",
            ),
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("economic_thickness", "Thickness with the lowest total yearly cost, before rounding.", "mm", "s_ec"),
            Output("total_annual_cost", "Energy plus insulation charge per metre and year.", "1/m", "K"),
            Output("annual_energy_cost", "Cost of the heat lost per metre and year.", "1/m", "K_E"),
            Output("annual_insulation_cost", "Yearly charge on the insulation per metre.", "1/m", "K_I"),
            Output(
                "bare_annual_energy_cost", "Cost of the heat lost by the bare pipe per metre and year.", "1/m", "K_0"
            ),
            Output("heat_loss_per_length", "Heat flow per metre at the economic thickness.", "W/m", "q"),
            Output("surface_temperature", "Outer surface temperature at the economic thickness.", "degC", "T_s"),
            Output("outer_diameter", "Diameter over the insulation.", "mm", "D_o", intermediate=True),
        ),
        formulas=(
            "K_E = |q(s)|·τ·c_E/1000",
            "K_I = b·(c_V·π·(D_o² − D²)/4 + c_A·π·D_o), D_o = D + 2·s",
            "K(s) = K_E + K_I → minimum at s = s_ec",
        ),
        assumptions=(
            "Steady heat loss at the given temperatures for all operating hours; one layer of insulation of "
            "constant conductivity.",
            "Insulation cost proportional to its volume and cladding cost to the outer surface; constant prices.",
        ),
        limitations=(
            "The minimum is flat: thicknesses 20 % either side cost almost the same, so round to a commercial "
            "thickness and let other requirements (surface temperature, condensation, space) decide.",
            "No fixed installation cost per metre, no discounting of rising energy prices and no carbon price "
            "unless they are put into the inputs.",
            "The conductivity is not adjusted as the mean temperature changes with thickness.",
        ),
        sources=(ECONOMIC, CYLINDER_CONDUCTION, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, RADIATION, AIR_PROPERTIES),
        related=("mechanical/P-802", "mechanical/P-805", "mechanical/P-803", "mechanical/P-127"),
        formula=_formula,
    )
)
