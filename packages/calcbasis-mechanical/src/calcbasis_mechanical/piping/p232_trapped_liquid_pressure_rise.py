"""mechanical/P-232 — pressure rise of a liquid trapped in a pipe when it warms up."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .p231_fill_pressurizing_volume import (
    BULK_MODULUS,
    ELASTIC_MODULUS,
    POISSON,
    RESTRAINT,
    THERMAL_FACTORS,
    WALL_THICKNESS,
    compliance,
    warn_thick,
)
from .p304_darcy_weisbach import DIAMETER

CALC_ID = "mechanical/P-232"

BLOCKED_IN = Source(
    title="Pressure rise of a blocked-in liquid: thermal expansion against liquid compressibility and pipe elasticity",
    license_status="own_derivation",
    note="Equating the volume change of the liquid, V·(β·ΔT − Δp/K), with that of the pipe bore, "
    "V·(k_α·α·ΔT + Δp·c·d/(E·e)), gives Δp = (β − k_α·α)·ΔT/(1/K + c·d/(E·e)). k_α = 3 for a pipe free to "
    "grow and 2·(1 + ν) for a pipe held against axial movement. The same balance underlies the thermal relief "
    "rules of API 521.",
)


def _formula(v, ctx):
    liquid, wall, c = compliance(v)
    warn_thick(v, ctx)
    beta, alpha = v["liquid_expansion_coefficient"], v["pipe_expansion_coefficient"]
    k_alpha = THERMAL_FACTORS[v["restraint"]](v["poisson_ratio"])
    net = beta - k_alpha * alpha
    dt = v["temperature_rise"]
    rate = max(net, 0.0) / (liquid + wall)  # Pa/K
    dp = rate * dt
    hoop = dp * v["inside_diameter"] / (2.0 * v["wall_thickness"])
    if net <= 0.0:
        ctx.warn(
            "no_pressure_rise",
            "The pipe expands at least as much as the liquid, so warming does not raise the pressure; check "
            "the two expansion coefficients.",
        )
    elif dt > 0.0:
        ctx.warn(
            "relief_needed",
            f"The pressure rises by about {rate / 1e3:.0f} kPa per kelvin, {dp / 1e6:.3g} MPa over this "
            "temperature rise, if nothing leaks or yields. A section that can be blocked in full of liquid "
            "needs thermal relief or another way to keep the pressure within the design limit.",
        )
    return {
        "pressure_rise": dp / 1e6,
        "pressure_rise_per_kelvin": rate / 1e3,
        "added_hoop_stress": hoop / 1e6,
        "relief_volume_fraction": max(net, 0.0) * dt,
        "net_expansion_coefficient": net,
        "wall_share": wall / (liquid + wall),
        "wall_factor": c,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure rise of trapped liquid on heating",
        version="1.0.0",
        summary=(
            "Pressure rise in a pipe section blocked in full of liquid when its temperature rises by ΔT: "
            "Δp = (β − k_α·α)·ΔT/(1/K + c·d/(E·e)), the thermal expansion of the liquid in excess of that of "
            "the pipe, taken up by compression of the liquid and elastic stretch of the wall. Also gives the "
            "fraction of the volume that must be relieved to hold the pressure."
        ),
        keywords=(
            "blocked-in liquid thermal expansion",
            "trapped liquid pressure rise",
            "solar heating blocked line",
            "thermal overpressure",
            "hydrotest temperature effect",
            "封闭液体受热升压",
            "液体热膨胀超压",
            "憋压",
        ),
        inputs=(
            DIAMETER,
            WALL_THICKNESS,
            Param(
                "temperature_rise",
                "Temperature rise of the trapped liquid and the pipe.",
                unit="K",
                symbol="ΔT",
                hard_min=0.0,
            ),
            Param(
                "liquid_expansion_coefficient",
                "Volumetric thermal expansion coefficient of the liquid at the mean temperature: water is "
                "about 2.1e-4 1/K at 20 °C and 4.6e-4 at 50 °C; light hydrocarbons are 9e-4 to 15e-4. No default.",
                unit="1/K",
                symbol="β",
                hard_min=0.0,
            ),
            Param(
                "pipe_expansion_coefficient",
                "Linear thermal expansion coefficient of the pipe material: about 1.2e-5 1/K for carbon steel, "
                "1.7e-5 for austenitic stainless steel (mechanical/P-111). No default.",
                unit="1/K",
                symbol="α",
                hard_min=0.0,
            ),
            BULK_MODULUS,
            ELASTIC_MODULUS,
            RESTRAINT,
            POISSON,
        ),
        outputs=(
            Output("pressure_rise", "Pressure rise over the temperature rise.", "MPa", "Δp"),
            Output("pressure_rise_per_kelvin", "Pressure rise per kelvin.", "kPa/K"),
            Output("added_hoop_stress", "Hoop stress added by the pressure rise, Δp·d/(2e).", "MPa"),
            Output(
                "relief_volume_fraction",
                "Fraction of the trapped volume to be relieved to keep the pressure constant, (β − k_α·α)·ΔT.",
                "1",
            ),
            Output("net_expansion_coefficient", "β − k_α·α.", "1/K", intermediate=True),
            Output(
                "wall_share",
                "Share of the excess volume taken up by the pipe wall rather than the liquid.",
                "1",
                intermediate=True,
            ),
            Output("wall_factor", "Factor c of the wall term.", "1", "c", intermediate=True),
        ),
        formulas=(
            "Δp = (β − k_α·α)·ΔT/(1/K + c·d/(E·e))",
            "k_α = 3 (pipe free to grow); 2·(1 + ν) (axially restrained)",
            "c = 5/4 − ν (free, closed ends); 1 − ν² (axially restrained); 1 (hoop strain only)",
            "ΔV/V = (β − k_α·α)·ΔT",
        ),
        assumptions=(
            "The section is completely full of liquid, with no gas pocket, and nothing leaks past the valves.",
            "Liquid and pipe warm by the same amount; properties are constant over the range.",
            "Thin-walled pipe that stays elastic.",
        ),
        limitations=(
            "β of water changes strongly with temperature (it is zero at 4 °C); use the mean value over the range.",
            "A small gas pocket or a slightly leaking valve reduces the rise greatly, but neither can be relied on.",
            "The relief flow rate for a given heat input is mechanical/P-911.",
        ),
        sources=(BLOCKED_IN,),
        related=("mechanical/P-911", "mechanical/P-231", "mechanical/P-111", "mechanical/P-201"),
        formula=_formula,
    )
)
