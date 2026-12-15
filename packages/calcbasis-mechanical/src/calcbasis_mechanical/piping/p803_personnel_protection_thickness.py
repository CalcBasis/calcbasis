"""mechanical/P-803 — insulation thickness that keeps the outer surface at or below a touch temperature limit."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p801_bare_pipe_heat_loss import (
    AIR_PRESSURE,
    AIR_PROPERTIES,
    AMBIENT_TEMPERATURE,
    CHURCHILL_BERNSTEIN,
    CHURCHILL_CHU,
    EMISSIVITY,
    MIXED,
    RADIATION,
    WIND_SPEED,
)
from .p802_insulated_pipe_heat_loss import (
    CONDUCTIVITY,
    CYLINDER_CONDUCTION,
    PIPE_DIAMETER,
    PIPE_TEMPERATURE,
    insulated_pipe,
)

CALC_ID = "mechanical/P-803"

TOUCH_LIMIT = Source(
    title="Surface temperature limit for personnel protection, commonly 60 °C (140 °F)",
    license_status="method_cited",
    note="60 °C is the limit most plant specifications use for surfaces within reach; ASTM C1055 gives the "
    "background (burn threshold against contact time and surface material). The figure is quoted from memory "
    "of common practice and ASTM C1055 was not read. The limit is an input.",
)

MAX_THICKNESS = 2.0  # m, search limit


def _formula(v, ctx):
    tp, ta, limit = v["pipe_temperature"], v["ambient_temperature"], v["max_surface_temperature"]
    if limit <= ta:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the surface temperature limit ({limit:g} °C) is not "
            f"above the air temperature ({ta:g} °C), so no thickness can reach it. No result is returned.",
            hint="Use the highest air temperature at which the limit must hold, below the limit itself.",
        )
    d = v["outside_diameter"] / 1e3

    def solve(thickness: float) -> dict:
        return insulated_pipe(
            d,
            [(thickness, v["insulation_conductivity"])],
            tp,
            ta,
            v["emissivity"],
            v["wind_speed"],
            v["air_pressure"],
            CALC_ID,
        )

    if tp <= limit:
        ctx.warn(
            "no_insulation_needed",
            f"The pipe ({tp:g} °C) is not hotter than the limit ({limit:g} °C); no insulation is needed for "
            "personnel protection.",
        )
        return {"required_thickness": 0.0, "outer_diameter": v["outside_diameter"], "surface_temperature": tp}
    if solve(MAX_THICKNESS)["surface_temperature"] > limit:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: even {MAX_THICKNESS:g} m of this insulation leaves the "
            f"surface above {limit:g} °C. No result is returned.",
            hint="Check the conductivity and its unit, and that the limit is far enough above the air temperature.",
        )
    lo, hi = 0.0, MAX_THICKNESS
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if mid == 0.0 or solve(mid)["surface_temperature"] > limit:
            lo = mid
        else:
            hi = mid
    r = solve(hi)
    return {
        "required_thickness": hi * 1e3,
        "outer_diameter": r["outer_diameter"] * 1e3,
        "surface_temperature": r["surface_temperature"],
        "heat_loss_per_length": r["per_length"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Insulation thickness for personnel protection",
        version="1.0.0",
        summary=(
            "Smallest insulation thickness on a hot horizontal pipe that keeps the outer surface at or below a "
            "touch temperature limit, using the heat balance of P-802. Returns the calculated thickness before "
            "rounding up to a commercial size."
        ),
        keywords=(
            "personnel protection insulation",
            "burn protection",
            "touch temperature",
            "insulation thickness for surface temperature",
            "防烫保温厚度",
            "防烫伤",
            "表面温度限值",
        ),
        inputs=(
            PIPE_DIAMETER,
            PIPE_TEMPERATURE,
            CONDUCTIVITY,
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            Param(
                "max_surface_temperature",
                "Highest outer surface temperature allowed.",
                unit="degC",
                symbol="T_lim",
                default=60.0,
                default_reason="60 °C is the usual plant limit for surfaces within reach; use the project "
                "specification if it differs",
                hard_min=-50.0,
                soft_max=80.0,
                range_reason="limits above about 65 °C are unusual for personnel protection.",
            ),
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("required_thickness", "Calculated minimum insulation thickness.", "mm", "s"),
            Output("outer_diameter", "Diameter over that insulation.", "mm", "D_o"),
            Output("surface_temperature", "Surface temperature at that thickness.", "degC", "T_s"),
            Output("heat_loss_per_length", "Heat loss per metre at that thickness.", "W/m", "q_l"),
        ),
        formulas=(
            "Find s so that T_s(s) = T_lim, with D_o = D + 2·s",
            "(T_p − T_s)·2·π·k/ln(D_o/D) = π·D_o·h·(T_s − T_a)",
            "h = h_c + h_r, from the surface model of P-801 at T_s",
        ),
        assumptions=(
            "Same model as P-802: steady state, single horizontal pipe, one insulation layer, surroundings at "
            "the air temperature.",
            "Use still air and the highest air temperature: wind cools the surface, so the default wind speed of "
            "zero is the safe choice.",
            "The emissivity is that of the finished outer surface. Bright metal cladding runs hotter than a "
            "painted or non-metallic finish and needs more insulation.",
        ),
        limitations=(
            "The result is not rounded: choose the next commercial thickness above it.",
            "Sun on the cladding raises the surface temperature and is not included.",
            "The conductivity is a constant: take it at the mean of the pipe temperature and the limit.",
            "Burn risk also depends on the surface material and contact time, which a single temperature limit "
            "does not capture.",
        ),
        sources=(
            TOUCH_LIMIT,
            CYLINDER_CONDUCTION,
            CHURCHILL_CHU,
            CHURCHILL_BERNSTEIN,
            MIXED,
            AIR_PROPERTIES,
            RADIATION,
        ),
        related=("mechanical/P-802", "mechanical/P-801"),
        formula=_formula,
    )
)
