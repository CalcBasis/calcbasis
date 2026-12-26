"""mechanical/U-6304 — dissolving or burning particle without a layer."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, one_of, own, positive

CALC_ID = "mechanical/U-6304"


def _formula(v, ctx):
    d = v["diameter"] / 1e6
    load = v["solid_concentration"] * d / (v["solid_moles"] * v["fluid_concentration"]) / 60.0
    diffusion = 0.0 if v["diffusivity"] is None else load * d / (8.0 * v["diffusivity"] / 1e4)
    surface = 0.0 if v["reaction_constant"] is None else load / (2.0 * v["reaction_constant"])
    total = diffusion + surface
    if total <= 0.0:
        raise missing(CALC_ID, "no resistance is given.", "Give diffusivity or reaction_constant.")
    # With y = d/d_0: θ = θ_d·(1 − y²) + θ_r·(1 − y)
    if one_of(CALC_ID, v, ("conversion", "time")) == "conversion":
        x = v["conversion"]
        y = (1.0 - x) ** (1.0 / 3.0)
        time = diffusion * (1.0 - y * y) + surface * (1.0 - y)
    else:
        time = v["time"]
        left = max(total - time, 0.0)
        y = 2.0 * left / (surface + math.sqrt(surface**2 + 4.0 * diffusion * left))
        x = 1.0 - y**3
        if time > total:
            ctx.warn("gone", "The particle has gone before this time.")
    if v["diameter"] > 100.0 and v["diffusivity"] is not None:
        ctx.warn("coarse", "Coarse particles move against the fluid: the real time is shorter.")
    return {
        "time_result": time,
        "conversion_result": x,
        "diameter_left": v["diameter"] * y,
        "complete_time": total,
        "diffusion_time": diffusion,
        "reaction_time": surface,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Shrinking particle without ash: time to dissolve or react away",
        version="1.0.0",
        summary=(
            "Time for a sphere that leaves no solid product to dissolve, burn or react to a conversion, with "
            "diffusion through the fluid at rest and reaction at the surface in series, and the size left."
        ),
        keywords=(
            "shrinking particle",
            "dissolution time",
            "particle burnout time",
            "surface reaction control",
            "dissolving sphere",
            "carbon particle combustion",
            "溶解时间",
            "缩小颗粒",
            "颗粒燃尽",
            "颗粒溶解",
            "表面反应",
            "无灰层",
        ),
        inputs=(
            positive("diameter", "Diameter of the particle at the start.", "um", "d_0"),
            positive("solid_concentration", "Moles of the reacting solid per volume of particle.", "mol/m**3", "C_B"),
            positive(
                "solid_moles",
                "Moles of solid that react or dissolve with one mole of the reactant in the fluid.",
                "1",
                "b",
                required=False,
                default=1.0,
                default_reason="one to one",
            ),
            positive(
                "fluid_concentration",
                "Concentration of the reactant in the fluid; for dissolving the solubility less the concentration in the fluid.",
                "mol/m**3",
                "C_f",
            ),
            positive(
                "diffusivity",
                "Diffusivity in the fluid.",
                "cm**2/s",
                "D_f",
                required=False,
                default_reason="no resistance of the diffusion",
            ),
            positive(
                "reaction_constant",
                "First order rate constant per surface.",
                "m/s",
                "k_s",
                required=False,
                default_reason="no resistance of the reaction",
            ),
            Param(
                "conversion",
                "Wanted conversion of the solid. Give this or the time.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                required=False,
            ),
            positive("time", "Time.", "min", "θ_g", required=False),
        ),
        outputs=(
            Output("time_result", "Time.", "min", "θ"),
            Output("conversion_result", "Conversion of the solid.", "1", "X"),
            Output("diameter_left", "Diameter left.", "um", "d"),
            Output("complete_time", "Time until the particle has gone.", "min", "θ_1"),
            Output("diffusion_time", "Part of it due to the diffusion.", "min", "θ_d"),
            Output("reaction_time", "Part of it due to the reaction.", "min", "θ_r"),
        ),
        formulas=(
            "θ_d = C_B·d_0²/(8·b·D_f·C_f), θ_r = C_B·d_0/(2·b·k_s·C_f), θ_1 = θ_d + θ_r",
            "θ = θ_d·[1 − (1 − X)^(2/3)] + θ_r·[1 − (1 − X)^(1/3)]",
            "d = d_0·(1 − X)^(1/3)",
        ),
        assumptions=(
            (
                "The particle stays a sphere, moves with the fluid (Sherwood number 2 on the diameter), and the "
                "concentration in the fluid stays constant."
            ),
            "First order at the surface, constant temperature.",
        ),
        limitations=(
            "Particles above about 100 µm move against the fluid and dissolve faster than here.",
            "A burning particle gets hotter than the gas; use the constants at its temperature.",
            "If the fluid fills up with the product, the time gets longer.",
        ),
        sources=(
            own(
                "Shrinking sphere with two resistances in series",
                "Transfer to a sphere at rest, k = 2·D/d, in series with the reaction, integrated over the diameter.",
            ),
        ),
        related=(
            "mechanical/U-6301",
            "mechanical/U-6306",
            "mechanical/U-6011",
        ),
        formula=_formula,
    )
)
