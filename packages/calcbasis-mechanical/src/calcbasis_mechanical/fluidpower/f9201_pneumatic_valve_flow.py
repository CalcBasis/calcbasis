"""mechanical/F-9201 — air flow through a pneumatic component from C and b (ISO 6358)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import KELVIN, gauge
from ._common import exactly_one
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9201"
T_REF = 293.15

MATHWORKS_ISO6358 = Source(
    title="Constant Area Pneumatic Orifice (ISO 6358) block, reference page",
    publisher="MathWorks",
    license_status="method_cited",
    url="https://es.mathworks.com/help/simscape/ref/constantareapneumaticorificeiso6358.html",
    note="Read for the choked and the subsonic equation, the reference temperature 293.15 K and the density "
    "1.185 kg/m³.",
)
ISO6358_PREVIEW = Source(
    title="ISO 6358:1989 Pneumatic fluid power - Components using compressible fluids - Determination of flow-rate "
    "characteristics (official preview)",
    publisher="ISO",
    license_status="method_cited",
    year=1989,
    section="3.2, 3.3 and 4.2",
    url="https://cdn.standards.iteh.ai/samples/12666/7293e1c72ee24a5d8b863a2f0f801114/ISO-6358-1989.pdf",
    note="The free preview was read for the definitions of the sonic conductance and the critical pressure ratio and "
    "for the reference atmosphere (20 °C, 1 bar, 65 % relative humidity). The rest of the standard was not read.",
)
FLUID_POWER_JOURNAL = Source(
    title="Article on the sonic conductance rating of pneumatic valves",
    publisher="Fluid Power Journal",
    license_status="method_cited",
    url="https://fluidpowerjournal.com/?p=4217",
    note="Read for the rule that the greatest flow at 0.6 MPa and 20 °C is 420 times C in L/min.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("sonic_conductance", "flow"), "Give C to get the flow, or the flow to get the C a valve needs."
    )
    patm = v["atmospheric_pressure"]
    p1, p2 = v["inlet_pressure"] + patm, v["outlet_pressure"] + patm
    b, ratio = v["critical_pressure_ratio"], p2 / p1
    heat = math.sqrt(T_REF / (v["air_temperature"] + KELVIN))
    share = 1.0 if ratio <= b else (1.0 - ((ratio - b) / (1.0 - b)) ** 2) ** v["subsonic_index"]
    if share <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: without a pressure drop there is no flow. No result is returned.",
            hint="The outlet pressure must be below the inlet pressure.",
        )
    unit_flow = 60.0 * p1 * heat
    conductance = v["sonic_conductance"] if given == "sonic_conductance" else v["flow"] / (unit_flow * share)
    return {
        "flow_rate": conductance * unit_flow * share,
        "required_conductance": conductance,
        "choked_flow": conductance * unit_flow,
        "pressure_ratio": ratio,
        "flow_share": share,
        "critical_outlet_pressure": b * p1 - patm,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic valve flow from sonic conductance (ISO 6358)",
        version="1.0.0",
        summary=(
            "Air flow through a pneumatic valve, fitting or silencer from its sonic conductance C and critical "
            "pressure ratio b after ISO 6358, choked or subsonic, as free air. Or the C a valve needs for a flow at "
            "given pressures."
        ),
        keywords=(
            "sonic conductance",
            "critical pressure ratio",
            "ISO 6358",
            "pneumatic valve flow",
            "C and b values",
            "choked flow",
            "air flow rate",
            "pneumatic valve sizing",
            "声速流导",
            "临界压力比",
            "气动阀流量",
            "电磁阀流量",
            "壅塞流",
            "气阀选型",
        ),
        inputs=(
            positive(
                "sonic_conductance",
                "Sonic conductance C from the data sheet, in dm³/(s·bar), which is L/(s·bar).",
                "L/(s*bar)",
                "C",
                required=False,
            ),
            positive("flow", "Flow wanted as free air (20 °C, 1 bar), to get C.", "L/min", "Q_w", required=False),
            Param(
                "critical_pressure_ratio",
                "Critical pressure ratio b from the data sheet, between 0 and 1.",
                symbol="b",
                hard_min=0.0,
                hard_max=0.99,
                soft_max=0.53,
                range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
            ),
            gauge("inlet_pressure", "Pressure in front of the component.", "p_1"),
            gauge("outlet_pressure", "Pressure behind the component; 0 when it blows into the open.", "p_2"),
            Param(
                "air_temperature",
                "Temperature of the air in front of the component.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="reference temperature of ISO 6358",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-20.0,
                soft_max=80.0,
                range_reason="usual limits of pneumatic components; check the unit",
            ),
            Param(
                "subsonic_index",
                "Subsonic index m from the data sheet.",
                symbol="m",
                required=False,
                default=0.5,
                default_reason="ellipse of the first edition of ISO 6358, used when a data sheet gives only C and b",
                hard_min=0.3,
                hard_max=1.0,
            ),
            ATMOSPHERE,
        ),
        checks=(
            Check(
                "flow_direction",
                "hard",
                "The outlet pressure must not be above the inlet pressure.",
                lambda v: v["outlet_pressure"] <= v["inlet_pressure"],
                hint="Check that the two pressures were not swapped.",
            ),
        ),
        outputs=(
            Output("flow_rate", "Flow as free air at 20 °C and 1 bar.", "L/min", "Q"),
            Output("required_conductance", "Sonic conductance, given or needed.", "L/(s*bar)", "C"),
            Output("choked_flow", "Greatest flow at this inlet pressure.", "L/min", "Q_max"),
            Output("pressure_ratio", "Absolute outlet over absolute inlet pressure.", "1", "r"),
            Output("flow_share", "Flow over the greatest flow; 1 when choked.", "1", "ψ"),
            Output(
                "critical_outlet_pressure",
                "Outlet gauge pressure below which the flow no longer grows; negative means below the atmosphere.",
                "bar",
                "p_2,cr",
            ),
        ),
        formulas=(
            "r = (p_2 + p_atm)/(p_1 + p_atm)",
            "ψ = 1 for r ≤ b, else {1 − [(r − b)/(1 − b)]²}^m",
            "Q = C·(p_1 + p_atm)·√(293.15 K/T)·ψ",
            "Q_max = C·(p_1 + p_atm)·√(293.15 K/T)",
            "p_2,cr = b·(p_1 + p_atm) − p_atm",
        ),
        assumptions=("Steady flow. The pressures are those directly at the component, not at the regulator.",),
        limitations=(
            "Several components in a row have a smaller C together than each alone; they are not combined here.",
            "A cracking pressure, as of check valves, is not counted.",
        ),
        sources=(MATHWORKS_ISO6358, ISO6358_PREVIEW, FLUID_POWER_JOURNAL),
        related=("mechanical/F-9103", "mechanical/F-9204", "mechanical/F-9101"),
        formula=_formula,
    )
)
