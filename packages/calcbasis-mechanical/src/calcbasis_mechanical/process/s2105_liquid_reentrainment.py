"""mechanical/S-2105 — gas velocity that tears droplets off a liquid surface."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import ENTRAINMENT_INCEPTION, GAS_DENSITY, GAS_VISCOSITY, LIQUID_DENSITY, G, liquid_heavier, positive

CALC_ID = "mechanical/S-2105"


def _formula(v, ctx):
    rl, rg, ml = v["liquid_density"], v["gas_density"], v["liquid_viscosity"] / 1000.0
    liquid_heavier(CALC_ID, rl, rg)
    sigma = v["surface_tension"] / 1000.0
    film = v["liquid_flow"] / 3600.0 * rl / v["wetted_width"]
    re = 4.0 * film / ml
    number = ml / math.sqrt(rl * sigma * math.sqrt(sigma / (G * (rl - rg))))
    least = (10.0 / 0.347) ** 1.5 * (rl / rg) ** 0.75 * (v["gas_viscosity"] / v["liquid_viscosity"]) ** 1.5
    out = {"film_reynolds": re, "viscosity_number": number, "least_reynolds": least}
    if re <= least:
        ctx.warn("no_entrainment", "The liquid layer is too thin for waves that the gas could tear off.")
        return out
    low = 2.0 if v["flow_direction"] == "down" else 160.0
    rough = number**0.8 if number < 1.0 / 15.0 else 0.1146
    if re > 1635.0:
        x = rough
    elif re > low:
        x = (11.78 * number**0.8 if number < 1.0 / 15.0 else 1.35) * re ** (-1.0 / 3.0)
    else:
        x = 1.5 / math.sqrt(re)
    out["critical_velocity"] = x * sigma / ml * math.sqrt(rl / rg)
    if v["gas_velocity"] is not None:
        out["use"] = v["gas_velocity"] / out["critical_velocity"]
        if out["use"] > 1.0 + 1e-9:
            ctx.warn("entrainment", "The gas tears droplets off the liquid surface at this velocity.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas velocity that tears droplets off a liquid surface",
        version="1.0.0",
        summary=(
            "Gas velocity at which waves on a flowing liquid layer break up and droplets are carried away again, "
            "after Ishii and Grolmes. For horizontal separators, wet walls and pipes with a liquid film."
        ),
        keywords=(
            "liquid re-entrainment",
            "Ishii Grolmes",
            "inception of entrainment",
            "roll wave entrainment",
            "critical gas velocity liquid film",
            "horizontal separator gas velocity limit",
            "再夹带",
            "二次夹带",
            "液面夹带",
            "临界气速",
            "液膜夹带起始",
        ),
        inputs=(
            Param(
                "flow_direction",
                "Direction of the liquid layer: horizontal or upwards with the gas, or down a wall.",
                kind="choice",
                choices=("horizontal_or_up", "down"),
                required=False,
                default="horizontal_or_up",
                default_reason="horizontal separator or pipe",
            ),
            positive("liquid_flow", "Flow of the liquid under the gas.", "m**3/h", "Q_l"),
            positive(
                "wetted_width",
                "Wetted edge of the cross-section, over which the liquid flows. In a separator the arc of the shell below the liquid level, in a wetted pipe π times the diameter.",
                "m",
                "b_w",
            ),
            LIQUID_DENSITY,
            GAS_DENSITY,
            positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_l"),
            GAS_VISCOSITY,
            positive("surface_tension", "Surface tension of the liquid against the gas.", "mN/m", "σ"),
            positive(
                "gas_velocity",
                "Gas velocity over the liquid, relative to it, to be checked.",
                "m/s",
                "v_g",
                required=False,
            ),
        ),
        outputs=(
            Output("film_reynolds", "Reynolds number of the liquid layer.", "1", "Re_f"),
            Output("viscosity_number", "Viscosity number of the liquid.", "1", "N_μ"),
            Output("least_reynolds", "Reynolds number below which no droplets are torn off.", "1", "Re_0"),
            Output(
                "critical_velocity", "Gas velocity relative to the liquid at which entrainment starts.", "m/s", "v_c"
            ),
            Output("use", "Gas velocity over the critical one.", "1", "x_v"),
        ),
        formulas=(
            "Re_f = 4·Q_l·ρ_l/(b_w·μ_l)",
            "N_μ = μ_l/{ρ_l·σ·[σ/(g·(ρ_l − ρ_g))]^0.5}^0.5",
            "Re_0 = (10/0.347)^1.5·(ρ_l/ρ_g)^0.75·(μ_g/μ_l)^1.5",
            "X = N_μ^0.8 (N_μ < 1/15), 0.1146 (above); Re_f > 1635",
            "X = 11.78·N_μ^0.8·Re_f^(−1/3) (N_μ < 1/15), 1.35·Re_f^(−1/3) (above); Re_f ≤ 1635",
            "X = 1.5·Re_f^(−1/2); Re_f ≤ 160, down a wall 2",
            "v_c = X·(σ/μ_l)·(ρ_l/ρ_g)^0.5, x_v = v_g/v_c",
        ),
        assumptions=(
            (
                "The liquid layer is thin against the diameter, below about one part in 300. The criteria also "
                "have a factor for thicker layers, which is left out here."
            ),
        ),
        limitations=(
            (
                "The criteria were made for liquid films in pipes. In a separator with a deep liquid they are a "
                "guide; keep a clear distance and use the K value as well."
            ),
            ("The criteria jump a little where one regime ends and the next begins."),
            ("They say when entrainment starts, not how much liquid is carried away."),
        ),
        sources=(ENTRAINMENT_INCEPTION,),
        related=(
            "mechanical/S-2101",
            "mechanical/S-2102",
            "mechanical/S-1003",
        ),
        formula=_formula,
    )
)
