"""mechanical/P-337 — net positive suction head available (NPSHa) at a pump inlet."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY

CALC_ID = "mechanical/P-337"
G = 9.80665
MARGIN_RATIO = 1.1  # smallest NPSHa/NPSHr this calculation accepts without a warning

NPSH_DEFINITION = Source(
    title="Definition of net positive suction head available: total absolute suction head at the pump inlet "
    "less the vapour pressure head of the liquid",
    license_status="public_domain",
    note="NPSHa = (p_s − p_v)/(ρ·g) + z_s − h_f, an energy balance from the liquid surface to the pump inlet. "
    "Found in any pump text; ANSI/HI 9.6.1 gives guidance on the margin over NPSHr.",
)
NPSH_MARGIN = Source(
    title="ANSI/HI 9.6.1, Rotodynamic Pumps: Guideline for NPSH Margin",
    license_status="method_cited",
    note="Recommends a margin ratio NPSHa/NPSHr above 1, typically 1.1 to well above 2 depending on pump type, "
    "suction energy and service. The 1.1 used here as the warning threshold is the low end of that range, "
    "quoted from memory and not read against the standard.",
)


def _formula(v, ctx):
    rho = v["density"]
    ps, pv = v["surface_pressure"] * 1e3, v["vapor_pressure"] * 1e3
    if pv >= ps and v["static_height"] <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the vapour pressure ({pv / 1e3:g} kPa) is not below the "
            f"absolute pressure on the liquid surface ({ps / 1e3:g} kPa) and there is no static head, so the "
            "liquid boils at the surface. No result is returned.",
            hint="Check that both pressures are absolute and that the vapour pressure is for the pumping temperature.",
        )
    pressure_head = (ps - pv) / (rho * G)
    friction_head = v["suction_pressure_drop"] * 1e3 / (rho * G)
    npsha = pressure_head + v["static_height"] - friction_head
    out = {
        "npsh_available": npsha,
        "pressure_head": pressure_head,
        "friction_head": friction_head,
    }
    if npsha <= 0.0:
        ctx.warn(
            "no_npsh",
            f"NPSHa = {npsha:.2f} m is zero or negative: the liquid flashes before it reaches the pump. Raise "
            "the liquid level, lower the pump, shorten or enlarge the suction line, or cool the liquid.",
        )
    required = v["npsh_required"]
    if required is not None:
        out["npsh_margin"] = npsha - required
        out["npsh_margin_ratio"] = npsha / required
        if npsha < required:
            ctx.warn(
                "npsh_insufficient",
                f"NPSHa ({npsha:.2f} m) is below NPSHr ({required:.2f} m): the pump will cavitate.",
            )
        elif npsha / required < MARGIN_RATIO:
            ctx.warn(
                "npsh_margin_low",
                f"NPSHa/NPSHr = {npsha / required:.2f} is below {MARGIN_RATIO}. NPSHr is measured at a 3 % head "
                "drop, so cavitation has already begun there; a margin is needed.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Net positive suction head available (NPSHa)",
        version="1.0.0",
        summary=(
            "Net positive suction head available at a pump inlet, NPSHa = (p_s − p_v)/(ρ·g) + z_s − h_f, from the "
            "absolute pressure on the liquid surface, the vapour pressure at pumping temperature, the height of "
            "the liquid above the pump and the suction line loss. With the pump's NPSHr it also gives the "
            "margin and the margin ratio."
        ),
        keywords=(
            "NPSH available",
            "NPSHa",
            "pump cavitation check",
            "suction head",
            "NPSH margin",
            "汽蚀余量",
            "有效汽蚀余量",
            "泵吸入条件",
        ),
        inputs=(
            Param(
                "vapor_pressure",
                "Vapour pressure of the liquid at the pumping temperature, absolute (mechanical/P-122 for "
                "water). No default.",
                unit="kPa",
                symbol="p_v",
                hard_min=0.0,
            ),
            DENSITY,
            Param(
                "static_height",
                "Height of the liquid surface above the pump inlet centreline, at the lowest operating level. "
                "Negative for a suction lift (pump above the liquid). No default.",
                unit="m",
                symbol="z_s",
            ),
            Param(
                "suction_pressure_drop",
                "Friction pressure drop of the suction line from the vessel to the pump inlet, with fittings, "
                "strainer and entrance loss, at the highest flow (mechanical/P-320 without its elevation term). "
                "No default.",
                unit="kPa",
                symbol="Δp_f",
                hard_min=0.0,
            ),
            Param(
                "surface_pressure",
                "Absolute pressure on the liquid surface in the suction vessel.",
                unit="kPa",
                symbol="p_s",
                default=101.325,
                default_reason="open tank at sea level; give the local atmospheric pressure at altitude, or the "
                "vessel pressure for a closed vessel (for a boiling liquid it equals the vapour pressure)",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "npsh_required",
                "NPSH required by the pump at the same flow, from the pump curve (NPSH3). Optional.",
                unit="m",
                symbol="NPSHr",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("npsh_available", "Net positive suction head available.", "m", "NPSHa"),
            Output("npsh_margin", "NPSHa − NPSHr, when NPSHr is given.", "m"),
            Output("npsh_margin_ratio", "NPSHa/NPSHr, when NPSHr is given.", "1"),
            Output("pressure_head", "(p_s − p_v)/(ρ·g).", "m", intermediate=True),
            Output("friction_head", "Suction line loss as head, h_f = Δp_f/(ρ·g).", "m", "h_f", intermediate=True),
        ),
        formulas=(
            "h_f = Δp_f/(ρ·g)",
            "NPSHa = (p_s − p_v)/(ρ·g) + z_s − h_f",
            "margin = NPSHa − NPSHr; ratio = NPSHa/NPSHr",
        ),
        assumptions=(
            "Steady flow; the velocity head at the pump inlet is part of NPSHa and is not deducted.",
            "The velocity of the liquid surface in the vessel is negligible.",
            "Density and vapour pressure are at the pumping temperature.",
        ),
        limitations=(
            "No acceleration head: reciprocating pumps need it deducted as well.",
            "Dissolved gas, entrained vapour and viscous or hydrocarbon corrections to NPSHr are not considered.",
            "The margin a pump needs depends on its type and suction energy; 1.1 is only the warning threshold.",
        ),
        sources=(NPSH_DEFINITION, NPSH_MARGIN),
        related=("mechanical/P-338", "mechanical/P-320", "mechanical/P-122", "mechanical/P-339"),
        formula=_formula,
    )
)
