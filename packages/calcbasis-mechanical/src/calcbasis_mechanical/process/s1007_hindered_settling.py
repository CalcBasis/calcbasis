"""mechanical/S-1007 — hindered settling of a suspension."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, Param, register

from ._common import DRAG_CORRELATION, HOLDICH_SETTLING, positive, terminal_velocity

CALC_ID = "mechanical/S-1007"


def exponent(re: float, wall: float) -> float:
    """Exponent of Richardson and Zaki; wall is the particle size over the vessel diameter."""
    if re < 0.2:
        return 4.65 + 19.5 * wall
    if re < 1.0:
        return (4.35 + 17.5 * wall) * re**-0.03
    if re < 200.0:
        return (4.45 + 18.0 * wall) * re**-0.1
    return 4.45 * re**-0.1 if re < 500.0 else 2.39


def _formula(v, ctx):
    d, rho = v["particle_diameter"] * 1e-6, v["fluid_density"]
    conc = v["solids_fraction"]
    single, re = terminal_velocity(d, v["particle_density"] - rho, rho, v["fluid_viscosity"] / 1000.0, CALC_ID)
    wall = 0.0 if v["vessel_diameter"] is None else d / v["vessel_diameter"]
    n = exponent(re, wall)
    speed = single * (1.0 - conc) ** n
    best = 1.0 / (n + 1.0)
    return {
        "settling_velocity": speed,
        "single_velocity": single,
        "velocity_ratio": speed / single,
        "exponent": n,
        "reynolds": re,
        "solids_flux": speed * conc * v["particle_density"],
        "maximum_flux": single * (1.0 - best) ** n * best * v["particle_density"],
        "suspension_density": conc * v["particle_density"] + (1.0 - conc) * rho,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hindered settling of a suspension after Richardson and Zaki",
        version="1.0.0",
        summary=(
            "Settling speed of a crowded suspension, in which the particles slow each other down. From the "
            "velocity of a single particle and the share of solids by volume, with the mass of solids that "
            "settles per area."
        ),
        keywords=(
            "hindered settling",
            "Richardson Zaki",
            "settling of a slurry",
            "concentrated suspension settling",
            "solids flux",
            "sedimentation rate",
            "受阻沉降",
            "干涉沉降",
            "浓悬浮液沉降",
            "固体通量",
            "泥浆沉降",
        ),
        inputs=(
            positive("particle_diameter", "Diameter of the particles.", "um", "d"),
            positive("particle_density", "Density of the solid.", "kg/m**3", "ρ_p"),
            positive("fluid_density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("fluid_viscosity", "Dynamic viscosity of the liquid (water at 20 °C: 1 mPa·s).", "mPa*s", "μ"),
            Param(
                "solids_fraction",
                "Share of the solids in the suspension by volume.",
                symbol="C",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.6,
                soft_max=0.4,
                range_reason="thicker suspensions form a bed whose particles touch",
            ),
            positive(
                "vessel_diameter",
                "Inside diameter of a narrow vessel or test tube; leave out for a wide one.",
                "m",
                "D",
                required=False,
            ),
        ),
        checks=(
            Check(
                "solid_heavier",
                "hard",
                "The solid must be denser than the liquid",
                lambda v: v["particle_density"] > v["fluid_density"],
                hint="Check whether the two densities were swapped.",
            ),
        ),
        outputs=(
            Output("settling_velocity", "Speed at which the suspension settles.", "m/s", "w_h"),
            Output("single_velocity", "Terminal velocity of one particle alone.", "m/s", "w"),
            Output("velocity_ratio", "Settling speed over that of one particle.", "1", "x_w"),
            Output("exponent", "Exponent of Richardson and Zaki.", "1", "n"),
            Output("reynolds", "Reynolds number of one particle alone.", "1", "Re"),
            Output("solids_flux", "Mass of solids that settles per area and time.", "kg/(m**2*s)", "G_s"),
            Output("maximum_flux", "Largest solids flux at any concentration.", "kg/(m**2*s)", "G_max"),
            Output("suspension_density", "Density of the suspension.", "kg/m**3", "ρ_m"),
        ),
        formulas=(
            "w_h = w·(1 − C)^n, x_w = w_h/w",
            "w = √[4·g·d·(ρ_p − ρ)/(3·C_D·ρ)], Re = ρ·w·d/μ",
            "n = 4.65 + 19.5·d/D for Re < 0.2; (4.35 + 17.5·d/D)·Re^−0.03 up to 1; (4.45 + 18·d/D)·Re^−0.1 up to 200",
            "n = 4.45·Re^−0.1 up to 500, 2.39 above",
            "G_s = w_h·C·ρ_p, G_max = G_s at C = 1/(n + 1)",
            "ρ_m = C·ρ_p + (1 − C)·ρ",
        ),
        assumptions=(("Round particles of one size that do not stick together."),),
        limitations=(
            ("Flocculated sludge settles by its own law; measure it in a jar."),
            ("With mixed sizes the clear liquid line follows the finest particles."),
        ),
        sources=(
            HOLDICH_SETTLING,
            DRAG_CORRELATION,
        ),
        related=(
            "mechanical/S-1001",
            "mechanical/S-6101",
            "mechanical/S-6302",
        ),
        formula=_formula,
    )
)
