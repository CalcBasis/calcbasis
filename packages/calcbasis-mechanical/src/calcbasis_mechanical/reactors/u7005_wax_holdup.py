"""mechanical/U-7005 — gas holdup in molten wax."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._bubbles import GRAVITY
from ._common import missing, positive, scope_error

CALC_ID = "mechanical/U-7005"


WAX_REPORT = Source(
    title="Hydrodynamics of Fischer-Tropsch synthesis in slurry bubble column reactors, final report (June 1987)",
    publisher="Texas A&M University for the US Department of Energy",
    license_status="public_domain",
    section="Equations VI-1 to VI-18, tables VI-2 to VI-4",
    url="https://www.osti.gov/servlets/purl/5823505",
    note="Read as page images for the four equations and their ranges.",
)
RANGES = {
    "column_diameter": (0.051, 0.229),
    "liquid_density": (655.0, 730.0),
    "liquid_viscosity": (1.9, 6.4),
    "surface_tension": (20.0, 28.0),
    "gas_density": (0.66, 0.843),
    "hole_diameter": (1.0, 4.0),
    "hole_velocity": (1.63, 331.0),
}


def _formula(v, ctx):
    foam, holes, u = v["regime"] == "foaming", v["distributor"] == "holes", v["gas_velocity"]
    limit = (0.07 if foam else 0.15) if holes else 0.12
    if u > limit * (1.0 + 1e-12):
        raise scope_error(CALC_ID, f"this equation holds up to {limit:g} m/s.", "Check regime and gas_velocity.")
    if holes:
        needed = ["column_diameter", "liquid_density", "surface_tension"]
        if foam:
            needed += ["liquid_viscosity", "gas_density", "hole_diameter", "hole_velocity"]
        absent = [n for n in needed if v[n] is None]
        if absent:
            raise missing(CALC_ID, f"this case needs {', '.join(absent)}.", "Give the missing values.")
        outside = [n for n in needed if not RANGES[n][0] * 0.999 <= v[n] <= RANGES[n][1] * 1.001]
        if outside:
            ctx.warn("outside_tests", f"Outside the range of the tests: {', '.join(outside)}.")
        d, rho, sigma = v["column_diameter"], v["liquid_density"], v["surface_tension"] / 1000.0
        bond, froude = d**2 * rho * GRAVITY / sigma, u / math.sqrt(GRAVITY * d)
        if foam:
            weber = v["hole_diameter"] / 1000.0 * v["gas_density"] * v["hole_velocity"] ** 2 / sigma
            galilei = d**3 * GRAVITY * (rho / v["liquid_viscosity"] * 1000.0) ** 2
            percent = 12.0 * bond**-0.19 * weber**0.13 * galilei**0.11 * froude**0.19
        else:
            percent = 25.0 * bond**0.15 * froude**0.60
    else:
        percent = 10560.0 * u / (1.0 + 130.0 * u) if foam else 98.0 * u**0.61
    if percent > 90.0:
        raise scope_error(CALC_ID, "the equation gives more than 90 % gas.", "The data lie far outside the tests.")
    e = percent / 100.0
    out = {"holdup": e, "bubble_velocity": u / e, "low": 0.7 * e, "high": min(1.0, 1.3 * e)}
    if v["clear_height"] is not None:
        out["expanded_height"] = v["clear_height"] / (1.0 - e)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Gas holdup in a bubble column with molten wax (Fischer-Tropsch)",
        version="1.0.0",
        summary=(
            "Gas share of a bubble column with hot wax or a similar organic liquid of low density, for foaming "
            "and for churning flow, with a perforated plate or a fine sintered plate as distributor."
        ),
        keywords=(
            "Fischer-Tropsch bubble column",
            "molten wax gas holdup",
            "foam bubble column",
            "slurry reactor wax",
            "sintered metal plate",
            "churn-turbulent holdup",
            "费托合成",
            "熔融石蜡",
            "蜡相鼓泡塔",
            "气含率",
            "泡沫流",
            "浆态床",
        ),
        inputs=(
            Param(
                "regime",
                "Foaming: small bubbles that gather as foam. Churning: large bubbles or slugs without foam.",
                kind="choice",
                choices=("foaming", "churning"),
            ),
            Param(
                "distributor",
                "Gas distributor: holes of 1 to 4 mm, or a sintered metal plate with pores of 0.04 mm.",
                kind="choice",
                choices=("holes", "sintered"),
                required=False,
                default="holes",
                default_reason="the usual kind in large columns",
            ),
            Param(
                "gas_velocity",
                "Superficial gas velocity at the conditions in the column.",
                unit="m/s",
                symbol="u_G",
                hard_min=0.01,
                hard_max=0.15,
            ),
            positive("column_diameter", "Inner diameter of the column; needed with holes.", "m", "d_c", required=False),
            positive(
                "liquid_density", "Density of the hot liquid; needed with holes.", "kg/m**3", "ρ_L", required=False
            ),
            positive(
                "liquid_viscosity",
                "Viscosity of the hot liquid; needed for foam with holes.",
                "mPa*s",
                "μ_L",
                required=False,
            ),
            positive(
                "surface_tension",
                "Surface tension of the hot liquid; needed with holes.",
                "mN/m",
                "σ_L",
                required=False,
            ),
            positive(
                "gas_density",
                "Density of the gas in the column; needed for foam with holes.",
                "kg/m**3",
                "ρ_G",
                required=False,
            ),
            positive(
                "hole_diameter", "Diameter of the holes; needed for foam with holes.", "mm", "d_o", required=False
            ),
            positive(
                "hole_velocity", "Gas velocity in the holes; needed for foam with holes.", "m/s", "u_o", required=False
            ),
            positive("clear_height", "Height of the liquid without gas.", "m", "H_0", required=False),
        ),
        outputs=(
            Output("holdup", "Share of the gas in the bubbling volume.", "1", "ε_G"),
            Output("expanded_height", "Height with gas.", "m", "H_G"),
            Output("bubble_velocity", "Mean rise velocity of the gas.", "m/s", "u_m"),
            Output("low", "Holdup less 30 %.", "1", "ε_1"),
            Output("high", "Holdup plus 30 %.", "1", "ε_2"),
        ),
        formulas=(
            "foam, holes: 100·ε_G = 12·Bo^(−0.19)·We^0.13·Ga^0.11·Fr^0.19",
            "churning, holes: 100·ε_G = 25·Bo^0.15·Fr^0.60",
            "sintered plate: foam 100·ε_G = 10560·u_G/(1 + 130·u_G); churning 98·u_G^0.61, u_G in m/s",
            "Bo = d_c²·ρ_L·g/σ_L, We = d_o·ρ_G·u_o²/σ_L, Ga = d_c³·g·ρ_L²/μ_L², Fr = u_G/√(g·d_c)",
            "H_G = H_0/(1 − ε_G), u_m = u_G/ε_G",
        ),
        assumptions=(
            ("Hot liquid without solids at rest. About nine of ten measured points lie within 30 % of the equations."),
        ),
        limitations=(
            (
                "Measured with waxes of 655 to 730 kg/m³, 1.9 to 6.4 mPa·s and 20 to 28 mN/m, gas near atmospheric "
                "pressure, in columns of 51 and 229 mm. Large columns and high pressure lie outside."
            ),
            ("Which regime appears depends on the way the gas was started and on traces in the wax: calculate both."),
            "Catalyst particles change the foam and lower the holdup in most cases.",
        ),
        sources=(WAX_REPORT,),
        related=(
            "mechanical/U-7001",
            "mechanical/U-7006",
            "mechanical/U-7002",
        ),
        formula=_formula,
    )
)
