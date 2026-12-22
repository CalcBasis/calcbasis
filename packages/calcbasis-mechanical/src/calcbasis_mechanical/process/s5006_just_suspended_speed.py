"""mechanical/S-5006 — impeller speed that just suspends solids."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import POWER_NUMBERS, ZWIETERING, G, positive

CALC_ID = "mechanical/S-5006"


def _formula(v, ctx):
    rho, d = v["liquid_density"], v["impeller_diameter"] / 1000.0
    if v["solid_density"] <= rho:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the solids must be denser than the liquid. No result is returned.",
            hint="Floating solids need a different method; check the two densities.",
        )
    nu = v["viscosity"] / 1000.0 / rho
    buoyancy = G * (v["solid_density"] - rho) / rho
    speed = (
        v["suspension_constant"]
        * nu**0.1
        * (v["particle_diameter"] * 1e-6) ** 0.2
        * buoyancy**0.45
        * (100.0 * v["solids_ratio"]) ** 0.13
        / d**0.85
    )
    out = {"just_suspended_speed": 60.0 * speed, "tip_speed": math.pi * speed * d, "kinematic_viscosity": nu * 1e6}
    if v["power_number"] is not None:
        solids = v["solids_ratio"]
        slurry = (1.0 + solids) / (1.0 / rho + solids / v["solid_density"])
        out["slurry_density"] = slurry
        out["power"] = v["power_number"] * slurry * speed**3 * d**5 / 1000.0
    if v["speed"] is not None:
        out["speed_ratio"] = v["speed"] / out["just_suspended_speed"]
        if out["speed_ratio"] < 1.0:
            ctx.warn("solids_settle", "The speed is too low to keep all the solids off the bottom.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Agitator speed that just suspends solids (Zwietering)",
        version="1.0.0",
        summary=(
            "Lowest impeller speed at which no particle rests on the bottom of a stirred tank for more than a "
            "second or two, by the correlation of Zwietering. With the power at that speed and the check of a "
            "chosen speed."
        ),
        keywords=(
            "just suspended speed",
            "Zwietering",
            "solids suspension",
            "off-bottom suspension",
            "Njs",
            "slurry agitator speed",
            "固体悬浮",
            "临界悬浮转速",
            "悬浮转速",
            "搅拌悬浮颗粒",
            "完全离底悬浮",
        ),
        inputs=(
            positive(
                "suspension_constant",
                "Constant S of the impeller and its position; typical values are 5 to 7. Take it from the maker or a "
                "chart for your impeller, its size and its height above the bottom.",
                "1",
                "S",
                soft_min=2.0,
                soft_max=15.0,
                range_reason="typical values are 5 to 7",
            ),
            positive("impeller_diameter", "Diameter of the impeller.", "mm", "D"),
            positive("particle_diameter", "Diameter of the solid particles.", "um", "d_p"),
            positive("solid_density", "Density of the solid.", "kg/m**3", "ρ_s"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive("viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ"),
            positive(
                "solids_ratio",
                "Mass of solids over mass of liquid, for example 0.1 for 10 kg in 100 kg of liquid.",
                "1",
                "x_s",
                soft_max=0.5,
                range_reason="the correlation is used for moderate loads of solids",
            ),
            positive("power_number", "Power number of the impeller, for the power.", "1", "N_p", required=False),
            positive("speed", "Chosen speed, to check it.", "rpm", "N", required=False),
        ),
        outputs=(
            Output("just_suspended_speed", "Lowest speed that keeps all solids moving.", "rpm", "N_js"),
            Output("tip_speed", "Speed of the blade tips at that speed.", "m/s", "u_t"),
            Output("power", "Power at that speed.", "kW", "P"),
            Output("speed_ratio", "Chosen speed over the lowest speed.", "1", "x_N"),
            Output("slurry_density", "Density of the slurry.", "kg/m**3", "ρ_m"),
            Output("kinematic_viscosity", "Kinematic viscosity of the liquid.", "mm**2/s", "ν", intermediate=True),
        ),
        formulas=(
            "N_js = S·ν^0.1·d_p^0.2·[g·(ρ_s − ρ_l)/ρ_l]^0.45·(100·x_s)^0.13/D^0.85 (SI units, 1/s)",
            "ν = μ/ρ_l",
            "u_t = π·N_js·D",
            "ρ_m = (1 + x_s)/(1/ρ_l + x_s/ρ_s)",
            "P = N_p·ρ_m·N_js³·D⁵",
            "x_N = N/N_js",
        ),
        assumptions=(("Baffled tank with turbulent flow; particles of about one size that settle freely."),),
        limitations=(
            (
                "The result is no better than the constant S, which changes with impeller type, size and height "
                "above the bottom."
            ),
            ("Just suspended is not evenly mixed: an even slurry needs a higher speed."),
            ("Treat it as a first estimate and confirm it with a test."),
        ),
        sources=(
            ZWIETERING,
            POWER_NUMBERS,
        ),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5011",
            "mechanical/P-327",
        ),
        formula=_formula,
    )
)
