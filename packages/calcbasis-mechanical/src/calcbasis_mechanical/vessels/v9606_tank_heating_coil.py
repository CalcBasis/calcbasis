"""mechanical/V-9606 — immersed heating coil in a storage tank: natural convection coefficient and coil length."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p808_fluid_temperature_drop import SPECIFIC_HEAT
from .v9016_natural_convection import CHURCHILL_CHU, G, nusselt
from .v9102_tube_side_coefficient import CONDUCTIVITY, TUBE_OD, VISCOSITY

CALC_ID = "mechanical/V-9606"

METHOD = Source(
    title="Kern, Process Heat Transfer, chapter 20 (tank coils); heat balance",
    license_status="method_cited",
    note="The liquid in an unstirred tank moves past the coil by natural convection only, so the outside "
    "coefficient is that of a horizontal cylinder in a still fluid (Churchill and Chu, as in mechanical/V-9016) "
    "with the properties at the film temperature. Area = duty/(h·ΔT). Kern's chart for tank coils was not used "
    "and the book was not read.",
)


def _formula(v, ctx):
    delta = v["surface_temperature"] - v["liquid_temperature"]
    if delta <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the coil surface ({v['surface_temperature']:g} °C) must be "
            f"warmer than the liquid ({v['liquid_temperature']:g} °C).",
            hint="This calculation is for heating coils.",
        )
    d = v["tube_outside_diameter"] / 1e3
    mu = v["dynamic_viscosity"] * 1e-3
    k = v["thermal_conductivity"]
    kinematic = mu / v["density"]
    prandtl = v["specific_heat"] * mu / k
    rayleigh = G * v["expansion_coefficient"] * delta * d**3 / kinematic**2 * prandtl
    if rayleigh > 1.0e12:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: Ra = {rayleigh:.3g} is above 1e12, the limit of the "
            "correlation.",
            hint="Check the tube diameter, the viscosity and their units.",
        )
    number = nusselt("horizontal_cylinder", rayleigh, prandtl, True)
    h = number * k / d
    flux = h * delta
    area = v["heat_duty"] * 1e3 / flux
    if rayleigh < 1.0e-5:
        ctx.warn("rayleigh_outside_range", f"Ra = {rayleigh:.3g} is below 1e-5, the lower limit of the correlation.")
    return {
        "heat_transfer_coefficient": h,
        "heat_flux": flux / 1e3,
        "required_area": area,
        "required_length": area / (math.pi * d),
        "nusselt_number": number,
        "rayleigh_number": rayleigh,
        "prandtl_number": prandtl,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tank heating coil: natural convection coefficient and coil length",
        version="1.0.0",
        summary=(
            "Outside film coefficient of a horizontal heating coil or immersed tube in an unstirred tank, by "
            "natural convection, with the heat flux and the coil surface and length needed for a heat duty."
        ),
        keywords=(
            "tank heating coil",
            "immersed coil",
            "steam coil",
            "storage tank heating",
            "natural convection coil",
            "coil length",
            "储罐加热盘管",
            "蒸汽盘管",
            "浸没加热",
            "盘管长度",
            "储罐加热",
        ),
        inputs=(
            Param(
                "heat_duty",
                "Heat the coil must deliver (heat loss of the tank plus heating-up load).",
                unit="kW",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            TUBE_OD,
            Param(
                "surface_temperature",
                "Temperature of the outside surface of the coil; with condensing steam, close to the steam "
                "saturation temperature.",
                unit="degC",
                symbol="T_s",
                hard_min=-50.0,
                hard_max=600.0,
            ),
            Param(
                "liquid_temperature",
                "Bulk temperature of the liquid in the tank.",
                unit="degC",
                symbol="T_b",
                hard_min=-50.0,
                hard_max=600.0,
            ),
            Param(
                "density",
                "Density of the liquid at the film temperature (mean of surface and bulk).",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            VISCOSITY,
            SPECIFIC_HEAT,
            CONDUCTIVITY,
            Param(
                "expansion_coefficient",
                "Volumetric thermal expansion coefficient of the liquid at the film temperature (water at 20 °C "
                "about 0.00021 1/K, mineral oils about 0.0007 1/K). No default.",
                unit="1/K",
                symbol="β",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("heat_transfer_coefficient", "Film coefficient on the outside of the coil.", "W/(m**2*K)", "h"),
            Output("heat_flux", "Heat flux on the coil surface.", "kW/m**2", "q"),
            Output("required_area", "Outside surface of coil needed.", "m**2", "A"),
            Output("required_length", "Length of coil tube needed.", "m", "L"),
            Output("nusselt_number", "Nusselt number on the tube diameter.", "1", "Nu", intermediate=True),
            Output("rayleigh_number", "Rayleigh number on the tube diameter.", "1", "Ra", intermediate=True),
            Output("prandtl_number", "Prandtl number of the liquid.", "1", "Pr", intermediate=True),
        ),
        formulas=(
            "Nu = {0.60 + 0.387·Ra^(1/6)/[1 + (0.559/Pr)^(9/16)]^(8/27)}², h = Nu·k/d_o",
            "Ra = g·β·(T_s − T_b)·d_o³·Pr/ν²",
            "A = Q/[h·(T_s − T_b)], L = A/(π·d_o)",
        ),
        assumptions=(
            "Still liquid, horizontal tubes far enough apart not to disturb one another, uniform surface temperature.",
            "All liquid properties, the viscosity above all, at the film temperature.",
        ),
        limitations=(
            "The resistance of the steam film, the tube wall and fouling is left out: with viscous oils the "
            "outside film governs, otherwise combine the coefficient in mechanical/V-9008. Fouling on tank "
            "coils is often heavy; add surface for it.",
            "No stirred tanks (mechanical/V-9605), no side-entry mixers, no boiling at the coil.",
        ),
        sources=(METHOD, CHURCHILL_CHU),
        related=("mechanical/V-9016", "mechanical/V-9607", "mechanical/V-9602", "mechanical/V-9008"),
        formula=_formula,
    )
)
