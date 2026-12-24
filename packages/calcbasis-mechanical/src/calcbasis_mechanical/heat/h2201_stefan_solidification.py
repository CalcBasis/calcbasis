"""mechanical/H-2201 — freezing or melting of a flat layer, quasi-steady."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2201"


STEFAN = own(
    "Quasi-steady freezing of a flat layer",
    "Derived from the balance of latent heat at the front with steady conduction through the layer.",
)


def _formula(v, ctx):
    if v["thickness"] is None and v["time"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give thickness or time.", hint="Both may be given together.")
    gap = abs(v["melting_temperature"] - v["outer_temperature"])
    if gap == 0.0:
        raise scope_error(CALC_ID, "without a temperature difference nothing freezes or melts.", "Check them.")
    k, film = v["conductivity"], v["surface_resistance"]
    latent = v["density"] * v["latent_heat"] * 1000.0  # J/m³
    out, layer = {}, None
    if v["time"] is not None:
        drive = 2.0 * gap * v["time"] * 3600.0 / (latent * k)
        layer = k * drive / (math.sqrt(film**2 + drive) + film)
        out["thickness_reached"] = 1000.0 * layer
    if v["thickness"] is not None:
        layer = v["thickness"] / 1000.0
        out["time_to_thickness"] = latent / gap * (layer**2 / (2.0 * k) + film * layer) / 3600.0
    flux = gap / (film + layer / k)
    out |= {"heat_per_surface": latent * layer / 1000.0, "heat_flux": flux, "front_speed": flux / latent * 3.6e6}
    if v["specific_heat"] is not None:
        out["stefan_number"] = v["specific_heat"] * gap / (v["latent_heat"] * 1000.0)
        if out["stefan_number"] > 0.1:
            ctx.warn(
                "large_stefan", "The heat stored in the layer counts: the true time is longer, see mechanical/H-2202."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freezing or melting of a flat layer: thickness and time (Stefan)",
        version="1.0.0",
        summary=(
            "Time for a flat layer to freeze or melt to a thickness, or the thickness after a time, when heat "
            "passes through the layer already formed and a film or a wall: ice on a plate, solidification at a "
            "mould, melting of a slab. For small undercooling."
        ),
        keywords=(
            "Stefan problem quasi-steady",
            "solidification time flat layer",
            "ice growth on a cold plate",
            "melting time of a slab",
            "freezing front",
            "斯蒂芬问题",
            "凝固时间",
            "凝固层厚度",
            "结冰厚度 冷板",
            "熔化时间",
        ),
        inputs=(
            positive(
                "conductivity",
                "Conductivity of the layer that forms and carries the heat: the solid in freezing, the liquid in melting.",
                "W/(m*K)",
                "k",
            ),
            positive("density", "Density of the material that changes phase.", "kg/m**3", "ρ"),
            positive("latent_heat", "Latent heat per mass of the material.", "kJ/kg", "L_h"),
            temperature("melting_temperature", "Temperature of freezing or melting.", "t_p"),
            temperature(
                "outer_temperature",
                "Temperature of the coolant or heating medium, or of the surface when no resistance is given.",
                "t_f",
            ),
            Param(
                "surface_resistance",
                "Resistance between the medium and the layer: film, wall and contact, per area.",
                unit="m**2*K/W",
                symbol="R_s",
                required=False,
                default=0.0,
                default_reason="the surface is held at the outer temperature",
                hard_min=0.0,
            ),
            positive("thickness", "Thickness whose time is wanted.", "mm", "x_t", required=False),
            positive("time", "Time after which the thickness is wanted.", "hour", "τ", required=False),
            positive(
                "specific_heat", "Specific heat of the layer, to judge the error.", "J/(kg*K)", "c", required=False
            ),
        ),
        outputs=(
            Output("time_to_thickness", "Time to the thickness.", "hour", "τ_t"),
            Output("thickness_reached", "Thickness after the time.", "mm", "x_τ"),
            Output("heat_per_surface", "Latent heat per area at the thickness, or after the time.", "kJ/m**2", "q_s"),
            Output("heat_flux", "Heat flux then.", "W/m**2", "q_A"),
            Output("front_speed", "Speed of the front then.", "mm/hour", "v_f"),
            Output("stefan_number", "Stefan number c·Δt/L_h.", "1", "Ste"),
        ),
        formulas=(
            "Δt = |t_p − t_f|",
            "τ_t = ρ·L_h/Δt·(x_t²/(2·k) + R_s·x_t)",
            "x_τ = k·(√(R_s² + 2·Δt·τ/(ρ·L_h·k)) − R_s)",
            "q_s = ρ·L_h·x, q_A = Δt/(R_s + x/k), v_f = q_A/(ρ·L_h), with x = x_t if given, else x_τ",
            "Ste = c·Δt/L_h",
        ),
        assumptions=(
            "The material is at its melting temperature at the start.",
            "The heat stored in the new layer is small against the latent heat: Ste below about 0.1.",
        ),
        limitations=(
            (
                "The true time is longer by roughly the share Ste/3; mechanical/H-2202 is exact for a surface held at "
                "a temperature."
            ),
            (
                "Convection in the liquid is not covered. Pipes are in mechanical/P-809, cylinders and spheres in "
                "mechanical/H-2207."
            ),
        ),
        sources=(STEFAN,),
        related=(
            "mechanical/H-2202",
            "mechanical/H-2207",
            "mechanical/H-2208",
            "mechanical/P-809",
        ),
        formula=_formula,
    )
)
