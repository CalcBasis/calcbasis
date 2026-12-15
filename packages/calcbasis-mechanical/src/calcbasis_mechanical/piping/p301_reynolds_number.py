"""mechanical/P-301 — Reynolds number and flow regime in a round pipe."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p303_friction_factor import RE_LAMINAR, RE_TURBULENT

CALC_ID = "mechanical/P-301"

DEFINITION = Source(
    title="Definition of the Reynolds number for pipe flow, Re = ρ·v·d/μ; critical zone after Moody, "
    "Friction factors for pipe flow, Trans. ASME 66 (1944) 671–684",
    license_status="method_cited",
    note="Laminar below about Re 2000, turbulent above about 4000, uncertain in between. Some texts quote 2100 "
    "or 2300 for the lower limit.",
)


def _formula(v, ctx):
    vel, d = v["velocity"], v["inside_diameter"] * 1.0e-3
    rho, mu, nu = v["density"], v["dynamic_viscosity"], v["kinematic_viscosity"]
    if nu is not None and mu is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either dynamic_viscosity (with density) or kinematic_viscosity, not both.",
            hint="Remove one of the two viscosities.",
        )
    if nu is None:
        if mu is None or rho is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the viscosity is missing. Give kinematic_viscosity, or dynamic_viscosity together "
                "with density.",
                hint="For water at 20 °C: density 998.2 kg/m**3 and dynamic_viscosity 1.002 mPa*s "
                "(mechanical/P-122 gives other temperatures).",
            )
        nu = mu * 1.0e-3 / rho  # mPa·s over kg/m³ → m²/s
    else:
        nu *= 1.0e-6  # mm²/s → m²/s
    re = vel * d / nu
    if re < RE_LAMINAR:
        regime = 1.0
    elif re <= RE_TURBULENT:
        regime = 2.0
        ctx.warn(
            "critical_zone",
            f"Re = {re:.0f} lies between {RE_LAMINAR:.0f} and {RE_TURBULENT:.0f}: the flow may be laminar or "
            "turbulent, and friction losses cannot be predicted reliably.",
        )
    else:
        regime = 3.0
    return {"reynolds_number": re, "regime": regime, "kinematic_viscosity_used": nu * 1.0e6}


register(
    Calculation(
        id=CALC_ID,
        name="Reynolds number and flow regime in a pipe",
        version="1.0.0",
        summary=(
            "Reynolds number of flow in a round pipe from the mean velocity, the inside diameter and the "
            "viscosity (dynamic with density, or kinematic), with the flow regime: laminar below 2000, "
            "turbulent above 4000, and a warning in the critical zone between them."
        ),
        keywords=(
            "Reynolds number",
            "laminar",
            "turbulent",
            "flow regime",
            "transition",
            "critical zone",
            "雷诺数",
            "层流",
            "湍流",
            "流态",
        ),
        inputs=(
            Param(
                "velocity",
                "Mean velocity in the pipe, volumetric flow divided by flow area (mechanical/P-302).",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Fluid density. Needed with dynamic_viscosity.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "dynamic_viscosity",
                "Dynamic (absolute) viscosity. Give this with density, or give kinematic_viscosity instead.",
                unit="mPa*s",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "kinematic_viscosity",
                "Kinematic viscosity, μ/ρ. Alternative to dynamic_viscosity with density.",
                unit="mm**2/s",
                symbol="ν",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("reynolds_number", "Reynolds number based on inside diameter and mean velocity.", "1", "Re"),
            Output("regime", "Flow regime code: 1 laminar, 2 critical zone, 3 turbulent.", "1"),
            Output("kinematic_viscosity_used", "Kinematic viscosity used.", "mm**2/s", intermediate=True),
        ),
        formulas=(
            "Re = ρ·v·d/μ = v·d/ν",
            "laminar: Re < 2000; critical zone: 2000 ≤ Re ≤ 4000; turbulent: Re > 4000",
        ),
        assumptions=(
            "Newtonian fluid, full round pipe, mean velocity over the bore.",
            "Regime limits of 2000 and 4000 as on the Moody chart.",
        ),
        limitations=(
            "The limits are conventions: with a disturbed inlet turbulence can start lower, and in very quiet "
            "conditions laminar flow can persist well above 4000.",
            "For non-circular ducts use the hydraulic diameter; for non-Newtonian fluids a generalised Reynolds "
            "number is needed.",
        ),
        sources=(DEFINITION,),
        related=("mechanical/P-302", "mechanical/P-303", "mechanical/P-122"),
        formula=_formula,
    )
)
