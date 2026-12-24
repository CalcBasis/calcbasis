"""mechanical/H-2207 — freezing or melting around or inside a cylinder or sphere."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature

CALC_ID = "mechanical/H-2207"


ROUND = own(
    "Quasi-steady freezing of round layers",
    "Derived from the balance of latent heat at the front with steady conduction through a cylindrical or "
    "spherical layer.",
)


def _formula(v, ctx):
    gap = abs(v["melting_temperature"] - v["outer_temperature"])
    if gap == 0.0:
        raise scope_error(CALC_ID, "without a temperature difference nothing freezes or melts.", "Check them.")
    k, film, r0 = v["conductivity"], v["surface_resistance"], v["diameter"] / 2000.0
    inward, sphere = v["direction"] == "inward", v["shape"] == "sphere"
    if not inward and v["thickness"] is None and v["time"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give thickness or time.", hint="Both may be given together.")
    latent = v["density"] * v["latent_heat"] * 1000.0  # J/m³

    def spent(x):
        """Time to a layer of this thickness, with u = x/r_0 to keep the differences exact."""
        u = -x / r0 if inward else x / r0
        square, cube = u * (2.0 + u), u * (3.0 + u * (3.0 + u))
        if sphere:
            conduction = abs(cube / 3.0 - square / 2.0)
            if abs(u) < 1e-4:
                conduction = u * u / 2.0 * abs(1.0 + 2.0 * u / 3.0)
            surface = abs(cube) / 3.0
        else:
            r = 1.0 + u
            conduction = (r * r * math.log(r) if r > 0.0 else 0.0) / 2.0 - square / 4.0
            if abs(u) < 1e-4:
                conduction = u * u / 2.0 * (1.0 + u / 3.0)
            surface = abs(square) / 2.0
        return latent / gap * (r0**2 / k * conduction + film * r0 * surface)

    out = {}
    if inward:
        out["through_time"] = spent(r0) / 3600.0
    layer = v["thickness"] / 1000.0 if v["thickness"] is not None else r0
    if inward and layer > r0 * (1.0 + 1e-12):
        raise scope_error(CALC_ID, "the layer is thicker than the radius.", "Check thickness and diameter.")
    if v["time"] is not None:
        seconds = v["time"] * 3600.0
        low, high = 0.0, r0
        if inward and spent(r0) <= seconds:
            low = r0
            ctx.warn("frozen_through", "The body is frozen through before that time.")
        else:
            while not inward and spent(high) < seconds and high < 1e6 * r0:
                high *= 2.0
        for _ in range(100):
            middle = (low + high) / 2.0
            if spent(middle) < seconds:
                low = middle
            else:
                high = middle
        reached = (low + high) / 2.0
        out["thickness_reached"] = 1000.0 * reached
        if v["thickness"] is None:
            layer = reached
    if v["thickness"] is not None or inward and v["time"] is None:
        out["time_to_thickness"] = spent(min(layer, r0) if inward else layer) / 3600.0
    u = -min(layer / r0, 1.0) if inward else layer / r0
    volume = 4.0 / 3.0 * r0**3 * u * (3.0 + u * (3.0 + u)) if sphere else r0**2 * u * (2.0 + u)
    out["heat"] = latent * math.pi * abs(volume) / 1000.0
    flat = latent / gap * (layer**2 / (2.0 * k) + film * layer)
    out["flat_ratio"] = spent(min(layer, r0) if inward else layer) / flat
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Freezing around or inside a cylinder or sphere: time and thickness",
        version="1.0.0",
        summary=(
            "Time for ice or solid to grow to a thickness outside a cold cylinder or sphere, or inward from the "
            "surface of a round body until it is frozen through, with the film or wall in between: ice banks, "
            "freezing pellets, drops and rods."
        ),
        keywords=(
            "ice growth around a tube",
            "freezing inside a cylinder",
            "sphere solidification time",
            "ice bank tank time",
            "quasi-steady freezing radial",
            "管外结冰时间",
            "圆柱内部冻结",
            "球体凝固时间",
            "冰蓄冷 结冰厚度",
            "液滴冻结",
        ),
        inputs=(
            Param("shape", "Cylinder or sphere.", kind="choice", choices=("cylinder", "sphere")),
            Param(
                "direction",
                "Layer that grows outwards on the cold surface, or inwards from the surface of the body.",
                kind="choice",
                choices=("outward", "inward"),
            ),
            positive("diameter", "Diameter of the cooled surface.", "mm", "D"),
            positive("conductivity", "Conductivity of the layer that forms.", "W/(m*K)", "k"),
            positive("density", "Density of the material that changes phase.", "kg/m**3", "ρ"),
            positive("latent_heat", "Latent heat per mass of the material.", "kJ/kg", "L_h"),
            temperature("melting_temperature", "Temperature of freezing or melting.", "t_p"),
            temperature("outer_temperature", "Temperature of the coolant or heating medium.", "t_f"),
            Param(
                "surface_resistance",
                "Resistance between the medium and the cooled surface, per its area.",
                unit="m**2*K/W",
                symbol="R_s",
                required=False,
                default=0.0,
                default_reason="the surface is held at the temperature of the medium",
                hard_min=0.0,
            ),
            positive(
                "thickness",
                "Thickness whose time is wanted; for inward growth the whole radius when left out.",
                "mm",
                "x_t",
                required=False,
            ),
            positive("time", "Time after which the thickness is wanted.", "hour", "τ", required=False),
        ),
        outputs=(
            Output("time_to_thickness", "Time to the thickness, or until the body is frozen through.", "hour", "τ_t"),
            Output("thickness_reached", "Thickness after the time.", "mm", "x_τ"),
            Output("through_time", "Time until the body is frozen through, for inward growth.", "hour", "τ_d"),
            Output(
                "heat",
                "Latent heat of the layer at the thickness: per metre of a cylinder in kJ, or of the whole sphere.",
                "kJ",
                "Q",
            ),
            Output("flat_ratio", "Time over that of a flat layer of the same thickness.", "1", "x_p"),
        ),
        formulas=(
            "r_0 = D/2, r = r_0 + x (outward), r_0 − x (inward), Δt = |t_p − t_f|, s = +1 (outward), −1 (inward)",
            "cylinder: τ_t = ρ·L_h/Δt·[r²·ln(r/r_0)/(2·k) − (r² − r_0²)/(4·k) + s·R_s·(r² − r_0²)/(2·r_0)]",
            "sphere: τ_t = ρ·L_h/Δt·[(r³ − r_0³)/(3·k·r_0) − (r² − r_0²)/(2·k) + s·R_s·(r³ − r_0³)/(3·r_0²)]",
            (
                "τ_d: r = 0, so ρ·L_h/Δt·(r_0²/(4·k) + R_s·r_0/2) for a cylinder, ρ·L_h/Δt·(r_0²/(6·k) + R_s·r_0/3) "
                "for a sphere"
            ),
            "Q = ρ·L_h·π·|r² − r_0²| per metre, or ρ·L_h·4·π·|r³ − r_0³|/3",
            "x_p = τ_t/[ρ·L_h/Δt·(x²/(2·k) + R_s·x)]",
        ),
        assumptions=(
            "The material is at its melting temperature at the start.",
            "The heat stored in the layer is small against the latent heat.",
        ),
        limitations=(
            "Water that expands on freezing inside a closed body builds up pressure; this is not covered.",
            "The time for pipes with insulation is in mechanical/P-809.",
        ),
        sources=(ROUND,),
        related=(
            "mechanical/H-2201",
            "mechanical/H-2208",
            "mechanical/P-809",
        ),
        formula=_formula,
    )
)
