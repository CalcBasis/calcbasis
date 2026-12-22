"""mechanical/F-4303 — steady flow force on a valve spool."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import positive

CALC_ID = "mechanical/F-4303"
_WAYS = ("flow", "opening_area", "pressure_difference")

MACHINE_DESIGN_FORCE = Source(
    title="Sizing up flow forces",
    publisher="Machine Design",
    license_status="method_cited",
    url="https://www.machinedesign.com/archive/sizing-flow-forces",
    note="Read for F = 2·C_d·C_v·A·p·cos α with C_d = 0.7, C_v = 1 and the jet angle of 69° after von Mises, which "
    "gives 0.5·A·p, and for the form 6.15e-4·Q²/A in lbf, gal/min and square inches at a given flow.",
)
MOMENTUM = Source(
    title="CalcBasis derivation from the momentum of the jet",
    license_status="own_derivation",
    note="F = ρ·Q·v·cos θ with the jet speed v = C_v·√(2·Δp/ρ).",
)


def _formula(v, ctx):
    given = [n for n in _WAYS if v[n] is not None]
    if len(given) != 2:
        raise CalcError(
            "missing_input" if len(given) < 2 else "invalid_value",
            f"{CALC_ID}: give exactly two of {', '.join(_WAYS)}; {len(given)} were given.",
            hint="The third follows from the orifice equation.",
        )
    cd, rho = v["discharge_coefficient"], v["density"]
    if v["pressure_difference"] is None:
        speed = v["flow"] / 6e4 / (cd * v["opening_area"] * 1e-6)
        dp, area, flow = rho * speed**2 / 2e5, v["opening_area"], v["flow"]
    else:
        dp = v["pressure_difference"]
        speed = math.sqrt(2e5 * dp / rho)
        if v["flow"] is None:
            area, flow = v["opening_area"], cd * v["opening_area"] * speed * 0.06
        else:
            flow, area = v["flow"], v["flow"] / (0.06 * cd * speed)
    jet = v["velocity_coefficient"] * speed
    force = v["metering_edges"] * rho * flow / 6e4 * jet * math.cos(math.radians(v["jet_angle"]))
    out = {"flow_force": force, "flow_through": flow, "area": area, "pressure_drop": dp, "jet_velocity": jet}
    if v["opening"] is not None:
        out["force_gradient"] = force / v["opening"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steady flow force on a valve spool",
        version="1.0.0",
        summary=(
            "Axial force with which the oil jet pulls a spool towards its closed position, from the pressure "
            "difference, the flow and the opening, and the spring rate this force acts like."
        ),
        keywords=(
            "flow force",
            "Bernoulli force",
            "spool force",
            "jet angle",
            "solenoid force",
            "steady-state flow force",
            "液动力",
            "稳态液动力",
            "阀芯受力",
            "射流角",
            "电磁铁推力",
        ),
        inputs=(
            pressure("pressure_difference", "Pressure difference over one metering edge.", "Δp", required=False),
            positive("flow", "Flow over that edge.", "L/min", "Q", required=False),
            positive("opening_area", "Open area at that edge.", "mm**2", "A", required=False),
            positive(
                "opening",
                "Opening of the port along the travel, to get the force per millimetre.",
                "mm",
                "x",
                required=False,
            ),
            Param(
                "metering_edges",
                "Edges with this flow and pressure difference: 2 for a four-way valve with equal edges.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one edge",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "jet_angle",
                "Angle between the jet and the axis of the spool.",
                unit="deg",
                symbol="θ",
                required=False,
                default=69.0,
                default_reason="sharp edges and no radial clearance, after von Mises",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the edge.",
                symbol="C_d",
                required=False,
                default=0.7,
                default_reason="value of the source for flow forces, a little on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "velocity_coefficient",
                "Velocity coefficient of the jet.",
                symbol="C_v",
                required=False,
                default=1.0,
                default_reason="no loss in the jet",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("flow_force", "Axial force, in the closing direction.", "N", "F"),
            Output("force_gradient", "Force per millimetre of opening; it acts like a spring.", "N/mm", "c_f"),
            Output("flow_through", "Flow over the edge.", "L/min", "Q"),
            Output("area", "Open area.", "mm**2", "A"),
            Output("pressure_drop", "Pressure difference over the edge.", "bar", "Δp"),
            Output("jet_velocity", "Velocity of the jet.", "m/s", "v"),
        ),
        formulas=(
            "Q = C_d·A·√(2·Δp/ρ)",
            "v = C_v·√(2·Δp/ρ)",
            "F = z·ρ·Q·v·cos θ = 2·z·C_d·C_v·A·Δp·cos θ",
            "c_f = F/x",
        ),
        assumptions=("Steady flow; the jet leaves or enters the spool chamber over a sharp edge.",),
        limitations=(
            "The jet angle depends on the shape and the sharpness of the edge; a smaller angle gives a larger force.",
            "Friction, the force of a changing flow and compensating spool shapes are not covered.",
        ),
        sources=(MACHINE_DESIGN_FORCE, MOMENTUM),
        related=("mechanical/F-4006", "mechanical/F-4101", "mechanical/F-1401"),
        formula=_formula,
    )
)
