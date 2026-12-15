"""mechanical/P-805 — insulation thickness that limits the heat loss of a pipe to an allowable value."""

from __future__ import annotations

import math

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

CALC_ID = "mechanical/P-805"
MAX_THICKNESS = 2.0  # m, search limit

SEARCH = Source(
    title="Thickness for an allowable heat loss, found by solving the insulated-pipe heat balance of "
    "mechanical/P-802 for the thickness",
    license_status="own_derivation",
    note="Insulation standards such as GB 50264 and GB/T 8175 size thickness from a maximum allowable heat "
    "loss, tabulated against the operating temperature. Those tables were not read and are not reproduced: "
    "the allowable loss is an input, either per metre of pipe or per square metre of the outer surface.",
)


def _formula(v, ctx):
    per_length, flux = v["allowable_loss_per_length"], v["allowable_surface_flux"]
    if (per_length is None) == (flux is None):
        raise CalcError(
            "missing_input" if per_length is None else "invalid_value",
            "Give exactly one of allowable_loss_per_length and allowable_surface_flux.",
            hint="Use the per-length limit for a W/m target, or the surface flux for a W/m² limit from a standard.",
        )
    tp, ta = v["pipe_temperature"], v["ambient_temperature"]
    if tp == ta:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the pipe is at the air temperature, so there is no heat "
            "loss to limit. No result is returned.",
            hint="Check the pipe and ambient temperatures.",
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

    def excess(r: dict) -> float:
        loss = abs(r["per_length"])
        if per_length is not None:
            return loss - per_length
        return loss / (math.pi * r["outer_diameter"]) - flux

    def result(thickness: float, r: dict) -> dict:
        return {
            "required_thickness": thickness * 1e3,
            "heat_loss_per_length": r["per_length"],
            "surface_heat_flux": r["per_length"] / (math.pi * r["outer_diameter"]),
            "surface_temperature": r["surface_temperature"],
            "outer_diameter": r["outer_diameter"] * 1e3,
        }

    bare = solve(0.0)
    if excess(bare) <= 0.0:
        ctx.warn("no_insulation_needed", "The bare pipe already loses no more than the allowable value.")
        return result(0.0, bare)
    if excess(solve(MAX_THICKNESS)) > 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: even {MAX_THICKNESS:g} m of this insulation loses more "
            "than the allowable value. No result is returned.",
            hint="Check the allowable loss and the conductivity and their units.",
        )
    lo, hi = 0.0, MAX_THICKNESS
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if excess(solve(mid)) > 0.0:
            lo = mid
        else:
            hi = mid
    r = solve(hi)
    if hi > d:
        ctx.warn(
            "very_thick_insulation",
            f"The thickness ({hi * 1e3:.0f} mm) exceeds the pipe diameter. The loss falls only slowly with more "
            "thickness at this point; a lower-conductivity material or a higher allowable loss is usually the "
            "better answer.",
        )
    return result(hi, r)


register(
    Calculation(
        id=CALC_ID,
        name="Insulation thickness for an allowable heat loss",
        version="1.0.0",
        summary=(
            "Smallest insulation thickness on a horizontal pipe that keeps the heat loss at or below an "
            "allowable value, given per metre of pipe (W/m) or per square metre of outer surface (W/m²), using "
            "the heat balance of P-802. Returns the calculated thickness before rounding up to a commercial size."
        ),
        keywords=(
            "insulation thickness heat loss",
            "allowable heat loss insulation",
            "maximum heat loss thickness",
            "pipe lagging thickness",
            "insulation sizing",
            "允许热损失保温厚度",
            "保温层厚度计算",
            "最大允许散热损失",
        ),
        inputs=(
            PIPE_DIAMETER,
            PIPE_TEMPERATURE,
            CONDUCTIVITY,
            AMBIENT_TEMPERATURE,
            EMISSIVITY,
            Param(
                "allowable_loss_per_length",
                "Allowable heat loss (or gain, for a cold line) per metre of pipe. Give this or the surface flux.",
                unit="W/m",
                symbol="q_l,allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_surface_flux",
                "Allowable heat loss per square metre of the insulation outer surface, the form in which "
                "insulation standards tabulate it. Give this or the per-length value.",
                unit="W/m**2",
                symbol="q_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            WIND_SPEED,
            AIR_PRESSURE,
        ),
        outputs=(
            Output("required_thickness", "Calculated minimum insulation thickness.", "mm", "s"),
            Output("heat_loss_per_length", "Heat loss per metre at that thickness (negative: gain).", "W/m", "q_l"),
            Output("surface_heat_flux", "Heat loss per unit outer surface at that thickness.", "W/m**2", "q"),
            Output("surface_temperature", "Surface temperature at that thickness.", "degC", "T_s"),
            Output("outer_diameter", "Diameter over that insulation.", "mm", "D_o"),
        ),
        formulas=(
            "Find s so that |q_l(s)| = q_l,allow, or |q_l(s)|/(π·D_o) = q_allow, with D_o = D + 2·s",
            "q_l = (T_p − T_s)·2·π·k/ln(D_o/D) = π·D_o·h·(T_s − T_a)",
            "h = h_c + h_r, from the surface model of P-801 at T_s",
        ),
        assumptions=(
            "Same model as P-802: steady state, single horizontal pipe, one insulation layer, surroundings at "
            "the air temperature.",
            "The loss falls as thickness grows, which holds for pipes larger than the critical diameter 2k/h "
            "(a few millimetres for insulation in air).",
            "For a loss limit use the design wind speed, which raises the loss; still air is not conservative here.",
        ),
        limitations=(
            "The result is not rounded: choose the next commercial thickness above it.",
            "The conductivity is a constant: take it at the mean of the pipe and surface temperatures and "
            "rerun if the surface temperature differs much from the first guess.",
            "This is the thickness for a loss limit only. The economic thickness, the burn-protection thickness "
            "(P-803) and the condensation thickness (P-804) are separate checks; use the largest.",
            "Supports, valves and flanges add loss that the plain-run value does not include.",
        ),
        sources=(SEARCH, CYLINDER_CONDUCTION, CHURCHILL_CHU, CHURCHILL_BERNSTEIN, MIXED, AIR_PROPERTIES, RADIATION),
        related=("mechanical/P-802", "mechanical/P-803", "mechanical/P-804"),
        formula=_formula,
    )
)
