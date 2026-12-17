"""mechanical/V-9607 — heat loss of a heated storage tank through wall, roof and bottom."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ..piping.p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AMBIENT_TEMPERATURE,
    EMISSIVITY,
    STEFAN_BOLTZMANN,
    WIND_SPEED,
    G,
    air_properties,
)
from .v9016_natural_convection import nusselt

CALC_ID = "mechanical/V-9607"

METHOD = Source(
    title="Kumana, J. D. and Kothari, S. P., Predict storage-tank heat transfer precisely, Chemical Engineering, "
    "22 March 1982; textbook correlations (Churchill and Chu, Churchill and Bernstein, McAdams, turbulent flat "
    "plate) and the conduction shape factor of a disc on a half space",
    license_status="method_cited",
    note="Wall: natural convection of a vertical plate of the shell height (Churchill and Chu) and forced "
    "convection of a cylinder of the tank diameter in cross flow (Churchill and Bernstein). Roof: heated plate "
    "facing up, Nu = 0.15·Ra^(1/3) on area over perimeter D/4 (McAdams), and Nu = 0.037·Re^0.8·Pr^(1/3) on the "
    "diameter in wind. Natural and forced Nusselt-based coefficients are combined as (h_n⁴ + h_f⁴)^(1/4), as "
    "in mechanical/P-801, and radiation to surroundings at air temperature is added. With insulation the "
    "surface temperature follows from the balance of conduction through the layer and the loss from its "
    "surface. Bottom: Q = 2·D·k_g·(T − T_g), the shape factor of an isothermal disc on a half space. The "
    "correlations are restated from memory of standard textbooks and are the ones already used in "
    "mechanical/P-801 and V-9016; the article, which also treats the films inside the tank, was not read.",
)


def outside_coefficient(
    kind: str, size: float, diameter: float, ts: float, ta: float, eps: float, wind: float, p: float
):
    """Convection plus radiation coefficient of the wall ('wall', size = height) or the roof ('roof')."""
    tsk, tak = ts + 273.15, ta + 273.15
    film = 0.5 * (tsk + tak)
    air = air_properties(film, p * 1e3)
    nu_kin = air["mu"] / air["rho"]
    length = size if kind == "wall" else diameter / 4.0
    rayleigh = G / film * abs(tsk - tak) * length**3 / nu_kin**2 * air["pr"]
    if kind == "wall":
        natural = nusselt("vertical_plate", rayleigh, air["pr"], True) * air["k"] / length
    else:
        natural = 0.15 * rayleigh ** (1.0 / 3.0) * air["k"] / length
    reynolds = wind * diameter / nu_kin
    forced = 0.0
    if reynolds * air["pr"] >= 0.2:
        if kind == "wall":
            number = (
                0.3
                + 0.62
                * reynolds**0.5
                * air["pr"] ** (1.0 / 3.0)
                / (1.0 + (0.4 / air["pr"]) ** (2.0 / 3.0)) ** 0.25
                * (1.0 + (reynolds / 282000.0) ** 0.625) ** 0.8
            )
        else:
            number = 0.037 * reynolds**0.8 * air["pr"] ** (1.0 / 3.0)
        forced = number * air["k"] / diameter
    convection = (natural**4 + forced**4) ** 0.25
    radiation = eps * STEFAN_BOLTZMANN * (tsk**2 + tak**2) * (tsk + tak)
    return convection + radiation, rayleigh


def surface_loss(kind, size, diameter, liquid, ambient, eps, wind, p, resistance):
    """(heat flux W/m², surface temperature, coefficient, Rayleigh number) of wall or roof."""
    if resistance == 0.0:
        h, rayleigh = outside_coefficient(kind, size, diameter, liquid, ambient, eps, wind, p)
        return h * (liquid - ambient), liquid, h, rayleigh
    low, high = ambient, liquid
    for _ in range(80):
        ts = 0.5 * (low + high)
        h, rayleigh = outside_coefficient(kind, size, diameter, ts, ambient, eps, wind, p)
        if (liquid - ts) / resistance > h * (ts - ambient):
            low = ts
        else:
            high = ts
    return (liquid - ts) / resistance, ts, h, rayleigh


def _formula(v, ctx):
    liquid, ambient = v["liquid_temperature"], v["ambient_temperature"]
    if liquid <= ambient:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the liquid ({liquid:g} °C) must be warmer than the air "
            f"({ambient:g} °C).",
            hint="This calculation is for heated tanks.",
        )
    wall_s, roof_s, k = v["wall_insulation_thickness"], v["roof_insulation_thickness"], v["insulation_conductivity"]
    if (wall_s is not None or roof_s is not None) and k is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: insulation_conductivity is needed with an insulation thickness.",
            hint="Give the conductivity of the insulation at its mean temperature, or leave the thicknesses out.",
        )
    d, height = v["tank_diameter"], v["shell_height"]
    eps, wind, p = v["emissivity"], v["wind_speed"], v["air_pressure"]
    wall_r = 0.0 if wall_s is None else wall_s / 1e3 / k
    roof_r = 0.0 if roof_s is None else roof_s / 1e3 / k
    wall_q, wall_t, wall_h, wall_ra = surface_loss("wall", height, d, liquid, ambient, eps, wind, p, wall_r)
    roof_q, roof_t, roof_h, _roof_ra = surface_loss("roof", height, d, liquid, ambient, eps, wind, p, roof_r)
    wall = wall_q * math.pi * d * height
    roof = roof_q * math.pi * d * d / 4.0
    bottom = 2.0 * d * v["ground_conductivity"] * (liquid - v["ground_temperature"])
    if bottom < 0.0:
        ctx.warn("ground_warmer_than_liquid", "The ground is warmer than the liquid: the bottom gains heat.")
    if wall_ra > 1.0e12:
        ctx.warn(
            "rayleigh_outside_range",
            f"Ra = {wall_ra:.3g} on the shell height is above 1e12, the stated limit of the vertical plate "
            "relation; it is used beyond it, as is usual for tanks.",
        )
    if wall_s is None or roof_s is None:
        ctx.warn(
            "bare_surface_at_liquid_temperature",
            "A bare wall or roof is taken at the liquid temperature. The film inside the tank, and the vapour "
            "space under the roof, lower the real loss, for viscous liquids considerably.",
        )
    return {
        "total_heat_loss": (wall + roof + bottom) / 1e3,
        "wall_heat_loss": wall / 1e3,
        "roof_heat_loss": roof / 1e3,
        "bottom_heat_loss": bottom / 1e3,
        "wall_surface_temperature": wall_t,
        "roof_surface_temperature": roof_t,
        "wall_coefficient": wall_h,
        "roof_coefficient": roof_h,
    }


def _positive(name: str, text: str, unit: str, symbol: str, required: bool = True) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, hard_min=0.0, hard_min_exclusive=True, required=required)


register(
    Calculation(
        id=CALC_ID,
        name="Heat loss of a heated storage tank (wall, roof, bottom)",
        version="1.0.0",
        summary=(
            "Heat lost by a heated vertical storage tank to the air through its wall and roof, bare or "
            "insulated, by convection in wind or still air and by radiation, and to the ground through its "
            "bottom, with the surface temperatures."
        ),
        keywords=(
            "tank heat loss",
            "storage tank",
            "heated tank",
            "tank insulation",
            "heat loss to ground",
            "tank roof heat loss",
            "储罐散热",
            "储罐热损失",
            "罐壁散热",
            "罐顶散热",
            "罐底散热",
            "储罐保温",
        ),
        inputs=(
            _positive("tank_diameter", "Diameter of the tank.", "m", "D"),
            _positive("shell_height", "Height of the shell.", "m", "H"),
            Param(
                "liquid_temperature",
                "Temperature at which the contents are held.",
                unit="degC",
                symbol="T",
                hard_min=-50.0,
                hard_max=400.0,
            ),
            AMBIENT_TEMPERATURE,
            WIND_SPEED,
            EMISSIVITY,
            AIR_PRESSURE,
            _positive(
                "wall_insulation_thickness", "Insulation on the wall (optional; bare without it).", "mm", "s_w", False
            ),
            _positive(
                "roof_insulation_thickness", "Insulation on the roof (optional; bare without it).", "mm", "s_r", False
            ),
            _positive(
                "insulation_conductivity",
                "Thermal conductivity of the insulation at its mean temperature (needed with a thickness).",
                "W/(m*K)",
                "k_i",
                False,
            ),
            _positive(
                "ground_conductivity",
                "Thermal conductivity of the ground under the tank (dry sand about 0.3, moist soil 1 to 2, "
                "wet soil or concrete up to about 2.5 W/(m·K)). No default.",
                "W/(m*K)",
                "k_g",
            ),
            Param(
                "ground_temperature",
                "Temperature of the ground far from the tank.",
                unit="degC",
                symbol="T_g",
                hard_min=-50.0,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("total_heat_loss", "Heat loss of the tank.", "kW", "Q"),
            Output("wall_heat_loss", "Loss through the wall.", "kW", "Q_w"),
            Output("roof_heat_loss", "Loss through the roof.", "kW", "Q_r"),
            Output("bottom_heat_loss", "Loss to the ground.", "kW", "Q_b"),
            Output("wall_surface_temperature", "Outside surface temperature of the wall.", "degC", "T_sw"),
            Output("roof_surface_temperature", "Outside surface temperature of the roof.", "degC", "T_sr"),
            Output(
                "wall_coefficient",
                "Convection plus radiation coefficient on the wall.",
                "W/(m**2*K)",
                "h_w",
                intermediate=True,
            ),
            Output(
                "roof_coefficient",
                "Convection plus radiation coefficient on the roof.",
                "W/(m**2*K)",
                "h_r",
                intermediate=True,
            ),
        ),
        formulas=(
            "Q_w = π·D·H·h_w·(T_sw − T_a), Q_r = (π·D²/4)·h_r·(T_sr − T_a)",
            "(T − T_s)·k_i/s = h·(T_s − T_a)   (insulated; T_s = T when bare)",
            "h = (h_n⁴ + h_f⁴)^(1/4) + ε·σ·(T_s² + T_a²)·(T_s + T_a)   (absolute temperatures in the last term)",
            "Q_b = 2·D·k_g·(T − T_g)",
            "Q = Q_w + Q_r + Q_b",
        ),
        assumptions=(
            "The whole inside of wall and roof is at the liquid temperature; the roof is treated as flat.",
            "Insulation thin compared with the tank radius; surroundings for radiation at air temperature; no "
            "sun, no rain.",
            "Steady conduction into deep ground of uniform conductivity.",
        ),
        limitations=(
            "An upper estimate for bare tanks and part-full tanks, because the film inside the wall and the "
            "vapour space under the roof are left out.",
            "No heat-up load, no losses through supports, nozzles or wet insulation; a tank on a ventilated or "
            "insulated foundation loses less through the bottom.",
        ),
        sources=(METHOD,),
        related=("mechanical/V-9606", "mechanical/P-802", "mechanical/V-9016", "mechanical/V-9602"),
        formula=_formula,
    )
)
