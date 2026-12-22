"""mechanical/F-4404 — flow gain, flow-pressure coefficient and pressure gain of a spool valve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import NPTEL, pressure
from ._oil import SHARP_EDGE_CD, positive

CALC_ID = "mechanical/F-4404"

NPTEL_COEFFICIENTS = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 2, Lecture 21 (servo valves)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Flow gain and flow-pressure coefficient of a zero-lap spool; Examples 1.1 and 1.2",
    url=NPTEL + "Module%202/Lecture%2021.pdf",
    note="Read for the flow equation of a zero-lap spool with the constant 6.7 and the flow gains of a 6 mm spool at "
    "140 and 210 bar. The printed result of its Example 1.4 does not follow from its data and is not used.",
)
DERIVATIVES = Source(
    title="CalcBasis derivation: partial derivatives of the load flow of a zero-lap four-way valve",
    license_status="own_derivation",
    note="K_q = ∂Q/∂x, K_c = −∂Q/∂p_L and K_p = K_q/K_c.",
)


def _formula(v, ctx):
    ps, pl, x = v["supply_pressure"], v["load_pressure"], v["spool_opening"]
    if pl >= ps:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the load pressure must be below the supply pressure. No result is returned.",
            hint="Give the pressure difference between the two sides of the actuator.",
        )
    if v["area_gradient"] is not None:
        width = v["area_gradient"]
    elif v["spool_diameter"] is not None:
        width = math.pi * v["spool_diameter"]
    else:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give area_gradient, or spool_diameter for a port around the whole spool.",
            hint="The area gradient is the total width of the ports; see mechanical/F-4006.",
        )
    rest = ps - pl
    scale = 0.06 * v["discharge_coefficient"] * width * math.sqrt(1e5 / v["density"])
    gain = scale * math.sqrt(rest)
    out = {
        "flow_gain": gain,
        "load_flow": gain * x,
        "no_load_flow": scale * math.sqrt(ps) * x,
        "flow_pressure_coefficient": gain * x / (2.0 * rest),
        "null_flow_gain": scale * math.sqrt(ps),
        "port_width": width,
    }
    if x > 0.0:
        out["pressure_gain"] = 2.0 * rest / x
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Servo valve coefficients: flow gain, flow-pressure coefficient and pressure gain",
        version="1.0.0",
        summary=(
            "Linear coefficients of a zero-lap four-way spool valve at its working point: how the flow changes with "
            "the spool travel and with the load pressure. They feed the control loop of a servo drive."
        ),
        keywords=(
            "flow gain",
            "flow-pressure coefficient",
            "pressure sensitivity",
            "pressure gain",
            "valve coefficients",
            "linearized valve",
            "zero lap spool",
            "阀系数",
            "流量增益",
            "压力增益",
            "流量压力系数",
            "零开口滑阀",
        ),
        inputs=(
            pressure("supply_pressure", "Supply pressure less tank pressure.", "p_s"),
            pressure(
                "load_pressure",
                "Pressure difference over the actuator.",
                "p_L",
                required=False,
                default=0.0,
                default_reason="no load, the point with the largest flow gain",
            ),
            Param(
                "spool_opening",
                "Travel of the spool from the middle.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
            ),
            positive("area_gradient", "Total width of the ports of one edge.", "mm", "w", required=False),
            positive("spool_diameter", "Diameter of a spool with ports all around.", "mm", "d", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the edges.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp edge in turbulent flow",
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
            Output("flow_gain", "Flow gain: change of the flow per millimetre of travel.", "L/min/mm", "K_q"),
            Output(
                "flow_pressure_coefficient",
                "Loss of flow per bar of load pressure.",
                "L/min/bar",
                "K_c",
            ),
            Output("pressure_gain", "Pressure gain: load pressure per millimetre of travel.", "bar/mm", "K_p"),
            Output("load_flow", "Flow at this point.", "L/min", "Q_L"),
            Output("no_load_flow", "Flow at this travel without load.", "L/min", "Q_0"),
            Output("null_flow_gain", "Flow gain without load.", "L/min/mm", "K_q0"),
            Output("port_width", "Width of the ports used.", "mm", "w", intermediate=True),
        ),
        formulas=(
            "w = π·d for a port around the spool",
            "Q_L = C_d·w·x·√[(p_s − p_L)/ρ]",
            "K_q = C_d·w·√[(p_s − p_L)/ρ], K_q0 = C_d·w·√(p_s/ρ)",
            "K_c = Q_L/[2·(p_s − p_L)]",
            "K_p = K_q/K_c = 2·(p_s − p_L)/x",
        ),
        assumptions=(
            "Zero lap, equal and sharp edges, no pressure in the tank line.",
            "The load pressure acts against the movement.",
        ),
        limitations=(
            "Near the middle the leakage over worn edges decides: the real K_c is not zero and the real pressure gain "
            "not endless there. Take measured values for the stability of the loop.",
        ),
        sources=(DERIVATIVES, NPTEL_COEFFICIENTS),
        related=("mechanical/F-4402", "mechanical/F-4006", "mechanical/F-8301", "mechanical/F-4403"),
        formula=_formula,
    )
)
