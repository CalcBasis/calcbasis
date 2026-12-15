"""mechanical/P-231 — fill volume of a line and the extra liquid needed to raise it to test pressure."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DIAMETER, LENGTH

CALC_ID = "mechanical/P-231"

# Volume strain of a thin-walled pipe per unit of p·d/(E·e), as a function of Poisson's ratio.
WALL_FACTORS = {
    "free_closed_ends": lambda nu: 1.25 - nu,
    "axially_restrained": lambda nu: 1.0 - nu**2,
    "hoop_only": lambda nu: 1.0,
}
# Thermal volume strain of the pipe bore per unit of α·ΔT (used by mechanical/P-232).
THERMAL_FACTORS = {
    "free_closed_ends": lambda nu: 3.0,
    "axially_restrained": lambda nu: 2.0 * (1.0 + nu),
    "hoop_only": lambda nu: 3.0,
}

ELASTICITY = Source(
    title="Compressibility of the liquid and elastic strain of a thin-walled pipe under internal pressure",
    license_status="own_derivation",
    note="ΔV/V = Δp·(1/K + c·d/(E·e)). From Hooke's law with hoop stress p·d/(2e): a free pipe with closed ends "
    "also carries the axial stress p·d/(4e), giving 2·ε_θ + ε_x = (p·d/(E·e))·(5/4 − ν); a pipe held against "
    "axial movement gives (p·d/(E·e))·(1 − ν²); counting the hoop strain alone gives p·d/(E·e).",
)

BULK_MODULUS = Param(
    "bulk_modulus",
    "Bulk modulus of the liquid at the test temperature: about 2.2 GPa for water at 20 °C, 1.0 to 1.7 GPa for "
    "oils. No default.",
    unit="GPa",
    symbol="K",
    hard_min=0.0,
    hard_min_exclusive=True,
)
WALL_THICKNESS = Param(
    "wall_thickness",
    "Wall thickness of the pipe.",
    unit="mm",
    symbol="e",
    hard_min=0.0,
    hard_min_exclusive=True,
)
ELASTIC_MODULUS = Param(
    "elastic_modulus",
    "Young's modulus of the pipe wall at temperature: about 200 GPa for steel, 195 for austenitic stainless "
    "steel, 170 for ductile iron (mechanical/P-110). No default.",
    unit="GPa",
    symbol="E",
    hard_min=0.0,
    hard_min_exclusive=True,
)
POISSON = Param(
    "poisson_ratio",
    "Poisson's ratio of the pipe wall.",
    symbol="ν",
    default=0.3,
    default_reason="steel; plastics are 0.38 to 0.46",
    hard_min=0.0,
    hard_max=0.5,
)
RESTRAINT = Param(
    "restraint",
    "How the pipe can strain: free_closed_ends (free to lengthen, end caps carry the pressure thrust), "
    "axially_restrained (anchored or buried, no axial strain) or hoop_only (hoop strain alone, the usual "
    "simplified formula). No default.",
    kind="choice",
    choices=tuple(WALL_FACTORS),
)


def compliance(v) -> tuple[float, float, float]:
    """(liquid term 1/K, wall term c·d/(E·e), c) in 1/Pa."""
    c = WALL_FACTORS[v["restraint"]](v["poisson_ratio"])
    wall = c * v["inside_diameter"] / (v["elastic_modulus"] * 1e9 * v["wall_thickness"])
    return 1.0 / (v["bulk_modulus"] * 1e9), wall, c


def warn_thick(v, ctx) -> None:
    ratio = v["inside_diameter"] / v["wall_thickness"]
    if ratio < 10.0:
        ctx.warn(
            "thick_wall",
            f"d/e = {ratio:.1f} is below 10. The thin-wall formula overestimates the expansion of a thick "
            "wall, so the wall term is on the high side.",
        )


def _formula(v, ctx):
    d = v["inside_diameter"] * 1e-3
    volume = math.pi / 4.0 * d**2 * v["length"]
    liquid, wall, c = compliance(v)
    warn_thick(v, ctx)
    dp = v["pressure_rise"] * 1e3
    air = v["air_fraction"]
    out = {
        "fill_volume": volume,
        "volume_per_metre": volume / v["length"] * 1e3,
        "pressurizing_volume": volume * dp * (liquid + wall) * 1e3,
        "liquid_compression_volume": volume * dp * liquid * 1e3,
        "pipe_expansion_volume": volume * dp * wall * 1e3,
        "volume_per_pressure": volume * (liquid + wall) * 1e3 * 1e5,
        "wall_factor": c,
    }
    if air > 0.0:
        p0 = v["atmospheric_pressure"] * 1e3
        # isothermal compression of the trapped air from atmospheric pressure to the test pressure
        air_volume = volume * air * (1.0 - p0 / (p0 + dp)) * 1e3
        out["air_compression_volume"] = air_volume
        out["pressurizing_volume"] += air_volume
        ctx.warn(
            "trapped_air",
            f"Trapped air of {air:.2%} of the line volume adds {air_volume:.3g} L to the pressurizing volume "
            "and stores energy; vent the line as completely as possible before a hydrostatic test.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Line fill volume and pressurizing volume for a hydrostatic test",
        version="1.0.0",
        summary=(
            "Volume of liquid to fill a pipe, V = (π/4)·d²·L, and the extra volume that must be pumped in to "
            "raise the full line by a pressure Δp: ΔV = V·Δp·(1/K + c·d/(E·e)), the compression of the liquid "
            "plus the elastic expansion of the pipe. Optionally adds the compression of a trapped air "
            "fraction. The volume per bar also tells how much pressure a given leak or temperature change costs."
        ),
        keywords=(
            "hydrotest water volume",
            "pressurizing volume",
            "line fill volume",
            "pressure test pump volume",
            "volume per bar",
            "试压用水量",
            "充水量",
            "升压体积",
        ),
        inputs=(
            DIAMETER,
            WALL_THICKNESS,
            LENGTH,
            Param(
                "pressure_rise",
                "Pressure increase from the filled, vented line to the test pressure (the gauge test pressure "
                "when filling ends at atmospheric pressure).",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
            ),
            BULK_MODULUS,
            ELASTIC_MODULUS,
            RESTRAINT,
            POISSON,
            Param(
                "air_fraction",
                "Fraction of the line volume occupied by trapped air at atmospheric pressure after filling.",
                default=0.0,
                default_reason="fully vented line; even 0.1 % of air can add as much volume as the liquid "
                "compression at moderate test pressures",
                hard_min=0.0,
                hard_max=0.2,
            ),
            Param(
                "atmospheric_pressure",
                "Absolute pressure of the trapped air after filling.",
                unit="kPa",
                default=101.325,
                default_reason="standard atmosphere; only used when air_fraction is above zero",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("fill_volume", "Volume of liquid to fill the line.", "m**3", "V"),
            Output("pressurizing_volume", "Extra volume to pump in to reach the pressure rise.", "l", "ΔV"),
            Output("volume_per_pressure", "Volume added per bar of pressure rise (liquid and pipe).", "l/bar"),
            Output("liquid_compression_volume", "Part taken up by compression of the liquid.", "l", intermediate=True),
            Output("pipe_expansion_volume", "Part taken up by expansion of the pipe.", "l", intermediate=True),
            Output(
                "air_compression_volume",
                "Part taken up by the trapped air; only with air_fraction above zero.",
                "l",
                intermediate=True,
            ),
            Output("volume_per_metre", "Fill volume per metre of pipe.", "l/m", intermediate=True),
            Output("wall_factor", "Factor c of the wall term.", "1", "c", intermediate=True),
        ),
        formulas=(
            "V = (π/4)·d²·L",
            "ΔV = V·Δp·(1/K + c·d/(E·e))",
            "c = 5/4 − ν (free, closed ends); 1 − ν² (axially restrained); 1 (hoop strain only)",
            "ΔV_air = V·φ·(1 − p_0/(p_0 + Δp))",
        ),
        assumptions=(
            "Thin-walled, linearly elastic pipe of one size; constant bulk modulus over the pressure range.",
            "Constant temperature during pressurizing; trapped air is compressed isothermally.",
        ),
        limitations=(
            "Fittings, valves, vessels and hoses in the test section are not included; add their volumes.",
            "The bulk modulus of water rises by about 5 % per 10 MPa and changes with temperature; plastic "
            "pipe creeps, so its volume keeps growing during the test.",
            "A temperature change during the test shifts the pressure (mechanical/P-232).",
        ),
        sources=(ELASTICITY,),
        related=("mechanical/P-227", "mechanical/P-232", "mechanical/P-101", "mechanical/P-501"),
        formula=_formula,
    )
)
