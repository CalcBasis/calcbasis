"""mechanical/P-302 — flow rate, velocity and diameter of a round pipe (continuity)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-302"
G = 9.80665

CONTINUITY = Source(
    title="Continuity equation for steady flow in a full round pipe, Q = v·π·d²/4 and ṁ = ρ·Q",
    license_status="public_domain",
    note="Elementary fluid mechanics; found in any text.",
)


def _formula(v, ctx):
    d, vel, q, m, rho = (
        v["inside_diameter"],
        v["velocity"],
        v["volumetric_flow"],
        v["mass_flow"],
        v["density"],
    )
    if q is not None and m is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give volumetric_flow or mass_flow, not both.",
            hint="Remove one; the other is returned when density is given.",
        )
    if q is not None:
        q /= 3600.0  # m³/h → m³/s
    if m is not None:
        if rho is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: density is needed to turn a mass flow into a volumetric flow.",
                hint="Add density, for example 998.2 kg/m**3 for water at 20 °C.",
            )
        q = m / rho
    known = sum(x is not None for x in (d, vel, q))
    if known != 2:
        raise CalcError(
            "missing_input" if known < 2 else "invalid_value",
            f"{CALC_ID}: give exactly two of inside_diameter, velocity and flow (volumetric_flow or mass_flow); "
            f"{known} were given.",
            hint="For example volumetric_flow 50 m**3/h and inside_diameter 102.26 mm to get the velocity.",
        )
    if d is None:
        d = math.sqrt(4.0 * q / (math.pi * vel)) * 1.0e3
    area = math.pi / 4.0 * (d * 1.0e-3) ** 2
    if vel is None:
        vel = q / area
    if q is None:
        q = vel * area
    out = {
        "inside_diameter": d,
        "velocity": vel,
        "volumetric_flow": q * 3600.0,
        "flow_area": area * 1.0e6,
        "velocity_head": vel**2 / (2.0 * G),
    }
    if rho is not None:
        out["mass_flow"] = rho * q
        out["dynamic_pressure"] = 0.5 * rho * vel**2
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipe flow rate, velocity and diameter",
        version="1.0.0",
        summary=(
            "Continuity for a full round pipe. Give two of flow rate, mean velocity and inside diameter and get "
            "the third, with the flow area, the velocity head and, when the density is given, the mass flow and "
            "the dynamic pressure. The flow may be given by volume or by mass."
        ),
        keywords=(
            "pipe velocity",
            "flow rate",
            "volumetric flow",
            "mass flow",
            "pipe diameter for velocity",
            "continuity equation",
            "velocity head",
            "管道流速",
            "流量",
            "质量流量",
            "体积流量",
            "管径",
        ),
        inputs=(
            Param(
                "inside_diameter",
                "Inside diameter of the pipe. Leave out to solve for it.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Mean velocity. Leave out to solve for it.",
                unit="m/s",
                symbol="v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volumetric_flow",
                "Volumetric flow rate at flowing conditions. Leave out (and mass_flow too) to solve for the flow.",
                unit="m**3/h",
                symbol="Q",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_flow",
                "Mass flow rate, as an alternative to volumetric_flow. Needs density.",
                unit="kg/s",
                symbol="ṁ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density",
                "Fluid density at flowing conditions. Needed with mass_flow; optional otherwise.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("inside_diameter", "Inside diameter.", "mm", "d"),
            Output("velocity", "Mean velocity.", "m/s", "v"),
            Output("volumetric_flow", "Volumetric flow rate.", "m**3/h", "Q"),
            Output("mass_flow", "Mass flow rate (when density is given).", "kg/s", "ṁ"),
            Output("flow_area", "Cross-sectional area of the bore.", "mm**2", "A", intermediate=True),
            Output("velocity_head", "v²/(2g) with standard gravity.", "m", intermediate=True),
            Output("dynamic_pressure", "ρ·v²/2 (when density is given).", "Pa", intermediate=True),
        ),
        formulas=(
            "A = π·d²/4",
            "Q = v·A",
            "ṁ = ρ·Q",
            "d = √(4·Q/(π·v))",
        ),
        assumptions=(
            "Steady flow filling a round pipe.",
            "Density at flowing conditions; for a gas the volumetric flow changes along the line with pressure.",
        ),
        limitations=(
            "A diameter solved for is the exact bore for the given velocity; choose the next standard size "
            "(mechanical/P-101) and re-run with its bore.",
            "Not for partly full pipes.",
        ),
        sources=(CONTINUITY,),
        related=("mechanical/P-301", "mechanical/P-101", "mechanical/P-304"),
        formula=_formula,
    )
)
