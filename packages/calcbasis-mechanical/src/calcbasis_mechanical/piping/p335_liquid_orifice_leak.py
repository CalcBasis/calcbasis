"""mechanical/P-335 — liquid discharge through a hole or orifice."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY

CALC_ID = "mechanical/P-335"
G = 9.80665

ORIFICE = Source(
    title="Orifice equation for an incompressible liquid, Q = C_d·A·sqrt(2·Δp/ρ) (Torricelli, Bernoulli)",
    license_status="public_domain",
    note="Classical result given in every fluid mechanics text. The discharge coefficient 0.61 for a sharp-edged "
    "hole in fully turbulent flow is the commonly quoted value, from general knowledge; rounded or thick-walled "
    "openings discharge more (up to about 1.0).",
)


def _formula(v, ctx):
    rho, cd = v["density"], v["discharge_coefficient"]
    dp = (v["pressure_difference"] or 0.0) * 1.0e3 + rho * G * (v["liquid_head"] or 0.0)
    if dp <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs a driving pressure: give pressure_difference, liquid_head, or both.",
            hint="pressure_difference is the pressure inside minus the pressure outside at the liquid surface; "
            "liquid_head is the height of liquid above the hole.",
        )
    area = math.pi / 4.0 * (v["hole_diameter"] * 1.0e-3) ** 2
    jet = math.sqrt(2.0 * dp / rho)
    flow = cd * area * jet
    ctx.warn(
        "non_flashing_liquid_only",
        "The result holds for a liquid that stays liquid through the hole. A liquid stored above its boiling "
        "point at the outside pressure flashes; the mass flow is then lower and needs a two-phase method.",
    )
    return {
        "volumetric_flow": flow * 3600.0,
        "mass_flow": flow * rho,
        "jet_velocity": jet,
        "driving_pressure": dp / 1.0e3,
        "hole_area": area * 1.0e6,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Liquid leak rate through a hole or orifice",
        version="1.0.0",
        summary=(
            "Discharge of a non-flashing liquid through a hole, from the pressure difference and the liquid "
            "head above it, with the orifice equation. For leak and spill estimates, drain holes and tank "
            "outflow at a given level."
        ),
        keywords=(
            "liquid leak rate",
            "orifice equation",
            "hole discharge",
            "Torricelli",
            "tank outflow",
            "液体泄漏量",
            "孔口出流",
            "泄漏速率",
        ),
        inputs=(
            Param(
                "hole_diameter",
                "Diameter of the hole, or of the circle with the same area.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
            Param(
                "pressure_difference",
                "Pressure inside at the liquid surface (or in the pipe) minus the pressure outside. Optional "
                "when liquid_head is given.",
                unit="kPa",
                symbol="Δp",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "liquid_head",
                "Height of liquid above the hole. Optional.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the opening.",
                symbol="C_d",
                default=0.61,
                default_reason="sharp-edged hole in fully turbulent flow; use up to 1.0 for a rounded opening or "
                "a full-bore rupture, which gives the conservative (largest) release",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("volumetric_flow", "Volume flow through the hole.", "m**3/h", "Q"),
            Output("mass_flow", "Mass flow through the hole.", "kg/s", "ṁ"),
            Output("jet_velocity", "Ideal velocity of the jet, before the discharge coefficient.", "m/s", "v"),
            Output("driving_pressure", "Pressure difference plus liquid head.", "kPa", "Δp_t", intermediate=True),
            Output("hole_area", "Area of the hole.", "mm**2", "A", intermediate=True),
        ),
        formulas=(
            "dp_t = dp + rho*g*h",
            "v = sqrt(2*dp_t/rho)",
            "Q = C_d*A*v",
            "m = rho*Q",
        ),
        assumptions=(
            "Incompressible liquid that does not flash or cavitate in the opening.",
            "The hole is small against the vessel or pipe, so the approach velocity is negligible.",
            "Pressure and level are those at the moment considered; they fall as the contents drain.",
        ),
        limitations=(
            "Not for flashing liquids, two-phase releases or gases (mechanical/P-408 for gas).",
            "Not for long cracks or holes in thick walls at low Reynolds number, where C_d differs.",
            "Does not give the time to empty a vessel.",
        ),
        sources=(ORIFICE,),
        related=("mechanical/P-311", "mechanical/P-314", "mechanical/P-408"),
        formula=_formula,
    )
)
