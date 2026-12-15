"""mechanical/P-322 — system head curve from static head and one known friction point."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import FLOW

CALC_ID = "mechanical/P-322"
G = 9.80665

SYSTEM_CURVE = Source(
    title="System head curve of a pumped system, H = H_static + k·Q^n",
    license_status="public_domain",
    note="Standard construction in pump and hydraulics texts: the static part (elevation and pressure "
    "difference) does not change with flow, and the friction part scales with flow to the power 2 in fully "
    "turbulent flow (1.85 with Hazen-Williams).",
)


def _formula(v, ctx):
    static = v["static_lift"]
    pressure = v["pressure_difference"]
    if pressure is not None:
        if v["density"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs density to convert pressure_difference to head.",
                hint="Give the liquid density at pumping temperature.",
            )
        static += pressure * 1.0e3 / (v["density"] * G)
    ratio = v["volumetric_flow"] / v["reference_flow"]
    n = v["exponent"]
    friction = v["reference_friction_head"] * ratio**n
    head = static + friction
    if head <= 0.0:
        ctx.warn(
            "no_pump_needed",
            f"The system head is {head:.2f} m: at this flow the static head drives the flow and no pump head "
            "is needed.",
        )
    if ratio < 0.3 or ratio > 2.0:
        ctx.warn(
            "far_from_reference",
            f"The flow is {ratio:.2f} times the reference flow. The friction factor changes with Reynolds "
            "number, so far from the reference point recalculate the friction head (mechanical/P-320).",
        )
    out = {
        "system_head": head,
        "static_head": static,
        "friction_head": friction,
        "resistance_coefficient": v["reference_friction_head"] / v["reference_flow"] ** n,
    }
    if head > 0.0:
        out["friction_fraction"] = friction / head
    return out


register(
    Calculation(
        id=CALC_ID,
        name="System head curve",
        version="1.0.0",
        summary=(
            "Head a pump must deliver at a given flow: static head (elevation and pressure difference between "
            "the vessels) plus friction head scaled from one known point with the flow to the power 2. Use it "
            "to tabulate a system curve and find where it meets a pump curve."
        ),
        keywords=(
            "system curve",
            "system head",
            "static head friction head",
            "pump operating point",
            "系统特性曲线",
            "管路特性曲线",
            "装置扬程",
        ),
        inputs=(
            FLOW,
            Param(
                "static_lift",
                "Elevation of the discharge liquid level (or outlet) above the suction liquid level. Negative "
                "when pumping downhill.",
                unit="m",
                symbol="Δz",
            ),
            Param(
                "reference_flow",
                "Flow at which the friction head is known.",
                unit="m**3/h",
                symbol="Q_ref",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "reference_friction_head",
                "Friction head of suction and discharge piping together at the reference flow "
                "(mechanical/P-320 gives the pressure drop).",
                unit="m",
                symbol="h_ref",
                hard_min=0.0,
            ),
            Param(
                "pressure_difference",
                "Pressure at the discharge vessel minus pressure at the suction vessel. Optional.",
                unit="kPa",
                symbol="Δp",
                required=False,
            ),
            Param(
                "density",
                "Liquid density, needed only with pressure_difference.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "exponent",
                "Exponent of flow in the friction term.",
                symbol="n",
                default=2.0,
                default_reason="fully turbulent flow with constant friction factor and fitting coefficients; use "
                "1.85 with Hazen-Williams, and about 1.75 to 1.9 for smooth pipe at moderate Reynolds number",
                hard_min=1.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("system_head", "Head required from the pump at the given flow.", "m", "H"),
            Output("static_head", "Elevation plus pressure head, independent of flow.", "m", "H_s"),
            Output("friction_head", "Friction head at the given flow.", "m", "h_f"),
            Output("resistance_coefficient", "k in h_f = k·Q^n with Q in m³/h.", "1", "k", intermediate=True),
            Output("friction_fraction", "Friction head over system head.", "1", intermediate=True),
        ),
        formulas=(
            "H_s = dz + dp/(rho*g)",
            "h_f = h_ref*(Q/Q_ref)^n",
            "H = H_s + h_f",
        ),
        assumptions=(
            "Liquid levels, vessel pressures and valve positions are fixed; each change gives another curve.",
            "The friction head scales with a single power of flow from the reference point.",
            "Velocity head difference between the two liquid surfaces is negligible.",
        ),
        limitations=(
            "In laminar or transitional flow the exponent is nearer 1 and changes with flow.",
            "Control valves that modulate, and branches that open or close, change the curve.",
            "Does not find the operating point; compare with the pump curve at several flows.",
        ),
        sources=(SYSTEM_CURVE,),
        related=("mechanical/P-320", "mechanical/P-338", "mechanical/P-339", "mechanical/P-337"),
        formula=_formula,
    )
)
