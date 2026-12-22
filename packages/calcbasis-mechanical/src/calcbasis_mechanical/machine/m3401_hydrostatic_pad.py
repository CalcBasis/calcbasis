"""mechanical/M-3401 — circular hydrostatic thrust pad with a central recess."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._film import rp1255, viscosity

CALC_ID = "mechanical/M-3401"
STIFFNESS = Source(
    title="Stiffness of a hydrostatic pad",
    license_status="own_derivation",
    note="Derivative of the load after the film thickness, with the flow through the restrictor equal to the flow through "
    "the pad: constant flow, flow in proportion to the pressure drop (capillary) or to its square root (orifice).",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "film_thickness", "flow")
    outer, inner = v["diameter"] / 2e3, v["recess_diameter"] / 2e3
    if inner >= outer:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the recess is not smaller than the pad.",
            hint="Give recess_diameter below diameter.",
        )
    log = math.log(outer / inner)
    load, eta, area = v["load"] * 1e3, v["viscosity"] / 1e3, math.pi * outer**2
    share = (1.0 - (inner / outer) ** 2) / (2.0 * log)
    recess = load / (share * area)
    if given == "film_thickness":
        gap = v["film_thickness"] / 1e6
        flow = math.pi * gap**3 * recess / (6.0 * eta * log)
    else:
        flow = v["flow"] / 6e4
        gap = (6.0 * eta * log * flow / (math.pi * recess)) ** (1.0 / 3.0)
    supply = recess
    stiff = 3.0
    out = {
        "load_coefficient": share,
        "recess_pressure": recess / 1e6,
        "mean_pressure": load / area / 1e6,
        "film": gap * 1e6,
        "oil_flow": flow * 6e4,
    }
    if v["supply"] != "constant_flow":
        if v["supply_pressure"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: supply_pressure is needed for a pad behind a {v['supply']}.",
                hint="Give supply_pressure, often about twice the recess pressure, or choose constant_flow.",
            )
        supply = v["supply_pressure"] * 1e6
        part = recess / supply
        if part >= 1.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the load needs {recess / 1e6:.4g} MPa in the recess, more than the supply pressure.",
                hint="Raise supply_pressure or use a larger pad or recess.",
            )
        out["pressure_ratio"] = part
        stiff *= (1.0 - part) if v["supply"] == "capillary" else 2.0 * (1.0 - part) / (2.0 - part)
        if not 0.3 <= part <= 0.8:
            ctx.warn(
                "low_stiffness",
                "The recess pressure is far from half to two thirds of the supply pressure, where the pad is stiffest.",
            )
    elif v["supply_pressure"] is not None:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: a pump with constant flow has no fixed supply pressure.",
            hint="Leave supply_pressure out, or choose capillary or orifice as supply.",
        )
    out["stiffness"] = stiff * load / gap / 1e9
    out["pump_power"] = supply * flow
    if v["speed"] is not None:
        turn = v["speed"] * math.pi / 30.0
        out["friction_torque"] = math.pi * eta * turn * (outer**4 - inner**4) / (2.0 * gap)
        out["friction_power"] = out["friction_torque"] * turn
        out["total_power"] = out["pump_power"] + out["friction_power"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Circular hydrostatic thrust pad",
        version="1.0.0",
        summary="Recess pressure, oil flow or film thickness, stiffness and pump power of a round hydrostatic pad with a "
        "central recess, with constant flow, a capillary or an orifice.",
        keywords=(
            "hydrostatic bearing",
            "hydrostatic thrust pad",
            "recess pressure",
            "oil lift pad",
            "bearing stiffness hydrostatic",
            "静压轴承",
            "静压推力垫",
            "静压支承",
            "油腔压力",
        ),
        inputs=(
            positive("load", "Load on the pad.", "kN", "F"),
            positive("diameter", "Outside diameter of the pad.", "mm", "D"),
            positive("recess_diameter", "Diameter of the recess.", "mm", "d"),
            positive("film_thickness", "Oil film over the land. Give either this or flow.", "um", "h", required=False),
            positive("flow", "Oil flow to the pad, in place of the film.", "L/min", "Q", required=False),
            viscosity("Dynamic viscosity of the oil in the film."),
            Param(
                "supply",
                "How the pad gets its oil: a pump with constant flow, or constant pressure with a capillary or an orifice.",
                kind="choice",
                choices=("constant_flow", "capillary", "orifice"),
                default="constant_flow",
                default_reason="one pump or flow divider per pad",
            ),
            positive("supply_pressure", "Pressure before the restrictor.", "MPa", "p_s", required=False),
            positive("speed", "Speed of the runner, for the friction.", "rpm", "n", required=False),
        ),
        outputs=(
            Output("recess_pressure", "Pressure in the recess.", "MPa", "p_r"),
            Output("film", "Thickness of the oil film.", "um", "h_0"),
            Output("oil_flow", "Oil flow through the pad.", "L/min", "Q_0"),
            Output("stiffness", "Load change per change of the film.", "kN/um", "k"),
            Output("pump_power", "Supply pressure times flow, without pump losses.", "W", "P_p"),
            Output("pressure_ratio", "Recess pressure over supply pressure.", "1", "β"),
            Output("mean_pressure", "Load over pad area.", "MPa", "p_m"),
            Output("load_coefficient", "Mean pressure over recess pressure.", "1", "a_f"),
            Output("friction_torque", "Friction torque of the land.", "N*m", "T_f"),
            Output("friction_power", "Friction power of the land.", "W", "P_f"),
            Output("total_power", "Pump power and friction power.", "W", "P"),
        ),
        formulas=(
            "a_f = (1 − (d/D)²)/(2·ln(D/d)), p_m = 4·F/(π·D²), p_r = p_m/a_f",
            "Q_0 = π·h_0³·p_r/(6·μ·ln(D/d))",
            "constant flow: k = 3·F/h_0, p_s = p_r",
            "capillary: k = 3·F·(1 − β)/h_0, β = p_r/p_s",
            "orifice: k = 6·F·(1 − β)/((2 − β)·h_0)",
            "P_p = p_s·Q_0, P = P_p + P_f",
            "T_f = π·μ·ω·(D⁴ − d⁴)/(32·h_0), P_f = T_f·ω, ω = π·n/30",
        ),
        assumptions=(
            "The pressure is the same in the whole recess and falls to zero over the land.",
            "Laminar flow in a film of constant thickness; the faces are parallel and rigid.",
            "The recess is deep, so its friction is left out.",
        ),
        limitations=(
            "Tilting loads need several recesses, each with its own restrictor; they are not covered.",
            "At high speed the oil is thrown outwards; this changes the pressure and is not included.",
        ),
        sources=(
            rp1255(
                "sections 14.2 to 14.5.1, equations 14-5 to 14-17",
                "Pressure, flow, load, friction and pad coefficients of the circular step pad. The pump power is smallest at "
                "d/D = 0.53.",
            ),
            STIFFNESS,
        ),
        related=("mechanical/M-3403", "mechanical/M-3314", "mechanical/M-3313"),
        formula=_formula,
    )
)
