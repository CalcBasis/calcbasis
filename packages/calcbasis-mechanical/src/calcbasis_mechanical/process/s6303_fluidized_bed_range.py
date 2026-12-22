"""mechanical/S-6303 — operating range of a fluidized bed."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._common import DRAG_CORRELATION, FLUIDIZATION_TEST, WEN_YU, fluidization_velocity, positive, terminal_velocity

CALC_ID = "mechanical/S-6303"


def _formula(v, ctx):
    small, large = v["smallest_particle"] / 1000.0, v["largest_particle"] / 1000.0
    if small > large:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the smallest particle is larger than the largest.",
            hint="Check whether the two sizes were swapped.",
        )
    rho, mu = v["fluid_density"], v["fluid_viscosity"] / 1000.0
    delta = v["particle_density"] - rho
    if delta <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the particles must be denser than the fluid. No result is returned.",
            hint="Check whether the two densities were swapped.",
        )
    low = fluidization_velocity(large, delta, rho, mu)
    high, _ = terminal_velocity(small, delta, rho, mu, CALC_ID)
    out = {
        "lower_velocity": low,
        "upper_velocity": high,
        "window": high / low,
        "carryover_large": terminal_velocity(large, delta, rho, mu, CALC_ID)[0],
        "fluidization_small": fluidization_velocity(small, delta, rho, mu),
    }
    if high <= low:
        ctx.warn(
            "no_window", "No velocity moves the largest particles without blowing out the smallest; sieve the feed."
        )
    if v["velocity"] is not None:
        out["fluidization_ratio"] = v["velocity"] / low
        out["carryover_ratio"] = v["velocity"] / high
        if v["velocity"] < low:
            ctx.warn("coarse_at_rest", "The largest particles stay at rest and collect on the grid.")
        if v["velocity"] > high:
            ctx.warn("fines_lost", "The smallest particles are blown out of the bed.")
        if v["fluid_flow"] is not None:
            out["bed_area"] = v["fluid_flow"] / 3600.0 / v["velocity"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Velocity range of a fluidized bed with mixed particle sizes",
        version="1.0.0",
        summary=(
            "Range of fluid velocity in which a fluidized bed of mixed particle sizes works: above the velocity "
            "that moves the largest particles and below the one that blows out the smallest. With a check of your "
            "velocity and the bed area."
        ),
        keywords=(
            "fluidized bed operating range",
            "elutriation velocity",
            "entrainment of fines",
            "particle carryover velocity",
            "fluidized bed velocity window",
            "bed area fluidized bed dryer",
            "流化床操作范围",
            "带出速度",
            "颗粒夹带",
            "流化速度范围",
            "流化床面积",
        ),
        inputs=(
            positive("smallest_particle", "Size of the smallest particles that must stay in the bed.", "mm", "d_1"),
            positive("largest_particle", "Size of the largest particles that must float.", "mm", "d_2"),
            positive("particle_density", "Density of the particles.", "kg/m**3", "ρ_p"),
            positive("fluid_density", "Density of the gas or liquid.", "kg/m**3", "ρ"),
            positive("fluid_viscosity", "Dynamic viscosity of the fluid (air at 20 °C: 0.018 mPa·s).", "mPa*s", "μ"),
            positive("velocity", "Fluid velocity over the empty cross-section, to check.", "m/s", "u", required=False),
            positive(
                "fluid_flow", "Fluid flow, for the area of the bed at this velocity.", "m**3/h", "Q", required=False
            ),
        ),
        outputs=(
            Output("lower_velocity", "Minimum fluidization velocity of the largest particles.", "m/s", "u_1"),
            Output("upper_velocity", "Terminal velocity of the smallest particles.", "m/s", "u_2"),
            Output("window", "Upper over lower velocity.", "1", "x_u"),
            Output("carryover_large", "Terminal velocity of the largest particles.", "m/s", "w_2"),
            Output("fluidization_small", "Minimum fluidization velocity of the smallest particles.", "m/s", "u_3"),
            Output("fluidization_ratio", "Velocity over the lower limit.", "1", "x_1"),
            Output("carryover_ratio", "Velocity over the upper limit.", "1", "x_2"),
            Output("bed_area", "Cross-section of the bed.", "m**2", "A"),
        ),
        formulas=(
            "Ar = ρ·(ρ_p − ρ)·g·d³/μ²",
            "u_mf(d) = μ/(ρ·d)·[√(33.7² + 0.0408·Ar) − 33.7]",
            "w(d) = √[4·g·d·(ρ_p − ρ)/(3·C_D·ρ)], C_D after Clift and Gauvin",
            "u_1 = u_mf(d_2), u_3 = u_mf(d_1)",
            "u_2 = w(d_1), w_2 = w(d_2), x_u = u_2/u_1",
            "x_1 = u/u_1, x_2 = u/u_2, A = Q/u",
        ),
        assumptions=(
            ("Round particles; each size is treated on its own."),
            ("Particles above the bed fly singly, so the terminal velocity counts."),
        ),
        limitations=(
            ("In a mixture fine particles help coarse ones to float, so the lower limit is on the safe side."),
            (
                "Bubbles throw particles up even below the upper limit; leave free height above the bed or fit a "
                "cyclone."
            ),
            ("Very fine powders stick together and do not follow these formulas."),
        ),
        sources=(
            WEN_YU,
            FLUIDIZATION_TEST,
            DRAG_CORRELATION,
        ),
        related=(
            "mechanical/S-6302",
            "mechanical/S-1001",
            "mechanical/S-6001",
        ),
        formula=_formula,
    )
)
