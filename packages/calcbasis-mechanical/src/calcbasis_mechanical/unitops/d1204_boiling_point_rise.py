"""mechanical/D-1204 — boiling point rise from the water activity or the dissolved amount."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ..piping.p122_water_properties import vapour_pressure
from ._common import (
    EQUILIBRIUM,
    IF97,
    bisect,
    boiling_temperature,
    latent_heat,
    one_of,
    positive,
    scope_error,
    share,
)

CALC_ID = "mechanical/D-1204"

WATER_MOLAR_MASS = 18.015
GAS_CONSTANT = 8.314463


def _formula(v, ctx):
    pressure = v["absolute_pressure"]
    water = boiling_temperature(CALC_ID, pressure)
    if one_of(CALC_ID, v, ("water_activity", "solute_fraction")) == "water_activity":
        activity = v["water_activity"]
    else:
        if v["solute_molar_mass"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: solute_fraction needs solute_molar_mass.",
                hint="Sucrose has 342.3 g/mol, sodium chloride 58.44 g/mol.",
            )
        x = v["solute_fraction"]
        moles = x / v["solute_molar_mass"] * v["particles"]
        solvent = (1.0 - x) / WATER_MOLAR_MASS
        activity = solvent / (solvent + moles)
        if activity < 0.95:
            ctx.warn("not_dilute", "The solution is not dilute; a measured water activity is safer than this estimate.")
    top = 340.0
    if activity * vapour_pressure(top) < pressure:
        raise scope_error(CALC_ID, "the solution would boil above 340 °C.", "Check the water activity.")
    solution = bisect(lambda t: activity * vapour_pressure(t) - pressure, water, top)
    kelvin = water + 273.15
    return {
        "solution_boiling_point": solution,
        "boiling_point_rise": solution - water,
        "water_boiling_point": water,
        "water_activity_used": activity,
        "simple_rise": -GAS_CONSTANT * kelvin**2 * math.log(activity) / (latent_heat(water) * WATER_MOLAR_MASS),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Boiling point rise of a solution",
        version="1.0.0",
        summary=(
            "Boiling point of an aqueous solution from its water activity, or for a dilute solution from the "
            "dissolved mass and its molar mass, at any pressure. With the usual short formula for comparison."
        ),
        keywords=(
            "boiling point elevation",
            "boiling point rise",
            "water activity",
            "colligative properties",
            "ebullioscopic",
            "Raoult law boiling point",
            "sugar solution boiling point",
            "salt solution boiling point",
            "沸点升高",
            "水活度",
            "依数性",
            "拉乌尔定律",
            "糖液沸点",
            "盐水沸点",
        ),
        inputs=(
            positive(
                "absolute_pressure",
                "Absolute pressure over the solution.",
                "kPa",
                "p",
                required=False,
                default=101.325,
                default_reason="boiling at atmospheric pressure",
            ),
            positive(
                "water_activity",
                "Water activity of the solution: vapour pressure over that of pure water. Give this or the mass fraction of the solute.",
                "1",
                "a_wg",
                required=False,
                hard_max=1.0,
            ),
            share("solute_fraction", "Mass fraction of the dissolved substance.", "x", required=False),
            positive(
                "solute_molar_mass",
                "Molar mass of the dissolved substance, needed with its mass fraction.",
                "g/mol",
                "M_s",
                required=False,
            ),
            positive(
                "particles",
                "Particles each molecule gives in the solution: 1 for sugar, 2 for NaCl, 3 for CaCl2.",
                "1",
                "i",
                required=False,
                default=1.0,
                default_reason="a substance that does not split into ions",
            ),
        ),
        outputs=(
            Output("solution_boiling_point", "Boiling point of the solution.", "degC", "t_s"),
            Output("boiling_point_rise", "Boiling point above that of water.", "delta_degC", "Δt_b"),
            Output("water_boiling_point", "Boiling point of water at this pressure.", "degC", "t_w"),
            Output("water_activity_used", "Water activity used.", "1", "a_w"),
            Output("simple_rise", "Rise after the short formula.", "delta_degC", "Δt_r"),
        ),
        formulas=(
            "n_s = i·x/M_s, n_w = (1 − x)/18.015",
            "a_w = n_w/(n_w + n_s), or as given",
            "a_w·p_s(t_s) = p, p_s(t_w) = p",
            "Δt_b = t_s − t_w",
            "Δt_r = −R·(t_w + 273.15)²·ln a_w/(r·18.015)",
        ),
        assumptions=(
            ("Only water evaporates."),
            ("With the mass fraction the solution is taken as ideal: Raoult's law, complete splitting into ions."),
        ),
        limitations=(
            (
                "Strong salt, alkali and sugar solutions are far from ideal. Use a measured water activity or "
                "mechanical/D-1203 there."
            ),
            ("The water activity changes a little with the temperature."),
        ),
        sources=(
            EQUILIBRIUM,
            IF97,
        ),
        related=(
            "mechanical/D-1203",
            "mechanical/D-1205",
            "mechanical/D-2001",
            "mechanical/D-1002",
        ),
        formula=_formula,
    )
)
