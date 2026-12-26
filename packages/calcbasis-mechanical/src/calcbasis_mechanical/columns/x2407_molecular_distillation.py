"""mechanical/X-2407 — short path and molecular distillation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import R_GAS, ZERO, own, positive, temperature, value_error

CALC_ID = "mechanical/X-2407"


KINETIC = own(
    "Kinetic theory of gases",
    "Mean free path of hard spheres and the flow of molecules from an ideal gas through an area, both known results of "
    "the kinetic theory. The constants k and R are exact by definition.",
)
BOLTZMANN = 1.380649e-23


def _formula(v, ctx):
    t = v["temperature"] + ZERO
    if t <= 0.0:
        raise value_error(CALC_ID, "the temperature is absolute zero.", "Check the temperature.")
    path = (
        1000.0 * BOLTZMANN * t / (math.sqrt(2.0) * math.pi * (1e-9 * v["molecule_diameter"]) ** 2 * v["still_pressure"])
    )
    largest = 3600.0 * v["vapor_pressure"] * math.sqrt(v["molar_mass"] / 1000.0 / (2.0 * math.pi * R_GAS * t))
    flux = v["evaporation_share"] * largest
    out = {
        "mean_free_path": path,
        "path_ratio": path / v["gap"],
        "largest_flux": largest,
        "flux": flux,
        "pressure_for_gap": v["still_pressure"] * path / v["gap"],
    }
    if v["area"] is not None:
        out["evaporation_rate"] = flux * v["area"]
    if path < v["gap"]:
        ctx.warn("collisions", "The molecules collide on their way: the rate stays below the given one.")
    if v["still_pressure"] >= v["vapor_pressure"]:
        ctx.warn(
            "no_drive", "The pressure is not below the vapour pressure: a gas in the still blocks the evaporation."
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Short path distillation: mean free path, gap and the largest evaporation rate",
        version="1.0.0",
        summary=(
            "Mean free path of the molecules at the pressure of the still, its ratio to the distance between "
            "evaporator and condenser, and the largest rate at which a liquid can evaporate into a vacuum."
        ),
        keywords=(
            "molecular distillation evaporation rate",
            "mean free path of molecules",
            "Langmuir evaporation rate",
            "short path evaporator",
            "Knudsen number vacuum distillation",
            "Hertz-Knudsen equation",
            "分子蒸馏",
            "短程蒸馏",
            "平均自由程",
            "朗格缪尔蒸发速率",
            "克努森数",
            "分子蒸发速率",
        ),
        inputs=(
            positive("molar_mass", "Molar mass of the substance that evaporates.", "g/mol", "M"),
            temperature("temperature", "Temperature of the evaporating film.", "t"),
            positive("vapor_pressure", "Vapour pressure of the substance at this temperature.", "Pa", "p_s"),
            positive("molecule_diameter", "Diameter of the molecule for collisions.", "nm", "σ"),
            positive("still_pressure", "Absolute pressure between evaporator and condenser.", "Pa", "P"),
            positive("gap", "Distance between evaporator and condenser.", "mm", "s"),
            Param(
                "evaporation_share",
                "Share of the largest rate that is reached.",
                symbol="E",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="ideal evaporation without return of molecules",
            ),
            positive("area", "Area of the evaporator.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("mean_free_path", "Mean way of a molecule between two collisions.", "mm", "λ"),
            Output("path_ratio", "Mean free path over the gap.", "1", "r_λ"),
            Output("largest_flux", "Largest mass that can evaporate per area and time.", "kg/(m**2*h)", "j_m"),
            Output("flux", "Mass that evaporates per area and time with the given share.", "kg/(m**2*h)", "j"),
            Output("evaporation_rate", "Mass that evaporates from the area.", "kg/h", "m_E"),
            Output("pressure_for_gap", "Pressure at which the mean free path equals the gap.", "Pa", "P_s"),
        ),
        formulas=(
            "T = t + 273.15 K",
            "λ = k_B·T/(√2·π·σ²·P), k_B = 1.380649·10⁻²³ J/K",
            "r_λ = λ/s, P_s = P·λ/s",
            "j_m = p_s·√[M/(2π·R·T)]",
            "j = E·j_m, m_E = j·A",
        ),
        assumptions=(
            "The vapour is an ideal gas of hard spheres at the temperature of the film.",
            (
                "The largest rate holds when no molecule returns to the liquid: the condenser is much colder and "
                "close by."
            ),
            "The surface of the film has the given temperature and composition.",
        ),
        limitations=(
            ("In a real film the surface is cooler and poorer than the bulk, so the rate stays below the largest one."),
            "For a component of a mixture take its partial pressure over the liquid as vapour pressure.",
            (
                "The diameter for collisions is of the order of the size of the molecule; take it from data on "
                "viscosity or diffusion."
            ),
        ),
        sources=(KINETIC,),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1004",
            "mechanical/X-2201",
        ),
        formula=_formula,
    )
)
