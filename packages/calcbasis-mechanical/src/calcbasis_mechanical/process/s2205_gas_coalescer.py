"""mechanical/S-2205 — filter coalescer for gas: velocities in the media and between the elements."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import (
    GAS_COALESCER,
    GAS_DENSITY,
    GAS_FLOW,
    GAS_VISCOSITY,
    LIQUID_DENSITY,
    REENTRAINMENT,
    liquid_heavier,
    positive,
    terminal_velocity,
)

CALC_ID = "mechanical/S-2205"


def _formula(v, ctx):
    liquid_heavier(CALC_ID, v["liquid_density"], v["gas_density"])
    flow, n = v["gas_flow"] / 3600.0, v["elements"]
    shell, cap = v["vessel_diameter"] / 1000.0, v["cap_diameter"] / 1000.0
    caps = n * math.pi * cap**2 / 4.0
    ring = math.pi * shell**2 / 4.0 - caps
    if ring <= 0.0 or cap >= shell:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the elements fill the whole vessel. No result is returned.",
            hint="Take a wider vessel or fewer elements.",
        )
    fall, _ = terminal_velocity(
        v["droplet_size"] * 1e-6,
        v["liquid_density"] - v["gas_density"],
        v["gas_density"],
        v["gas_viscosity"] / 1000.0,
        CALC_ID,
    )
    limit = v["drainage_factor"] * fall
    out = {
        "annular_area": ring,
        "annular_velocity": flow / ring,
        "critical_velocity": fall,
        "greatest_velocity": limit,
        "use": flow / ring / limit,
        "least_vessel_diameter": math.sqrt(4.0 * (flow / limit + caps) / math.pi) * 1000.0,
    }
    if v["media_area"] is not None:
        out["media_velocity"] = flow / (n * v["media_area"])
    if out["use"] > 1.0 + 1e-9:
        ctx.warn("reentrainment", "The gas between the elements carries the coalesced droplets away again.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Filter coalescer for gas: velocity between the elements",
        version="1.0.0",
        summary=(
            "Gas velocity through the media and in the space between the elements of a vertical filter coalescer, "
            "compared with the velocity that carries coalesced droplets away. Gives the least vessel diameter for "
            "the number of elements."
        ),
        keywords=(
            "gas coalescer sizing",
            "filter separator",
            "coalescing filter annular velocity",
            "coalescer cartridge number",
            "fuel gas coalescer",
            "media velocity",
            "聚结滤芯",
            "气液聚结器",
            "过滤分离器",
            "天然气过滤分离",
            "环隙气速",
            "滤芯数量",
        ),
        inputs=(
            GAS_FLOW,
            GAS_DENSITY,
            LIQUID_DENSITY,
            GAS_VISCOSITY,
            positive("elements", "Number of coalescer elements.", "1", "n", whole=True, hard_max=2000),
            positive("cap_diameter", "Outside diameter of the end cap of an element.", "mm", "d_c"),
            positive("vessel_diameter", "Inside diameter of the vessel around the elements.", "mm", "D"),
            positive(
                "droplet_size",
                "Diameter of the droplets that drain from the outside of the elements. Ask the maker; the finer they are, the lower the velocity must be.",
                "µm",
                "d",
            ),
            Param(
                "drainage_factor",
                "Factor on the critical velocity for the drainage of the element. 1 for plain media; one maker gives 3.1 for its treated media.",
                unit="1",
                symbol="k_a",
                required=False,
                default=1.0,
                default_reason="plain media",
                hard_min=1.0,
                hard_max=3.1,
            ),
            positive(
                "media_area",
                "Media area of one element, for the velocity through the media.",
                "m**2",
                "A_m",
                required=False,
            ),
        ),
        outputs=(
            Output("annular_area", "Free cross-section between the elements.", "m**2", "A_a"),
            Output("annular_velocity", "Gas velocity between the elements at their upper end.", "m/s", "v_a"),
            Output(
                "critical_velocity",
                "Falling velocity of the droplets, the critical velocity of plain media.",
                "m/s",
                "v_c",
            ),
            Output("greatest_velocity", "Allowed velocity between the elements.", "m/s", "v_m"),
            Output("use", "Velocity over the allowed one.", "1", "x_a"),
            Output("least_vessel_diameter", "Least inside diameter for these elements.", "mm", "D_m"),
            Output("media_velocity", "Gas velocity through the media.", "m/s", "v_f"),
        ),
        formulas=(
            "A_a = π·D²/4 − n·π·d_c²/4",
            "v_a = Q_g/A_a, v_f = Q_g/(n·A_m)",
            "v_c = {4·g·d·(ρ_l − ρ_g)/[3·C_D(Re)·ρ_g]}^0.5",
            "v_m = k_a·v_c, x_a = v_a/v_m",
            "D_m = [4·Q_g/(π·v_m) + n·d_c²]^0.5",
        ),
        assumptions=(
            (
                "All the gas leaves the elements to the outside and flows upwards between them, so the velocity "
                "is greatest at the upper end."
            ),
            ("The droplets are spheres."),
        ),
        limitations=(
            (
                "The media velocity has no general limit; it belongs to the element, so compare it with the data "
                "of the maker."
            ),
            ("The least diameter does not show if the elements fit side by side on the tube sheet."),
            ("Solids and slugs belong into a separator in front of the coalescer."),
        ),
        sources=(
            GAS_COALESCER,
            REENTRAINMENT,
        ),
        related=(
            "mechanical/S-2201",
            "mechanical/S-2202",
            "mechanical/S-1001",
        ),
        formula=_formula,
    )
)
