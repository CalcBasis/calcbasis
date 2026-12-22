"""mechanical/F-9206 — sonic conductance of pneumatic parts in series or in parallel."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._air import KELVIN, gauge
from ._oil import ATMOSPHERE
from .f9201_pneumatic_valve_flow import ISO6358_PREVIEW, T_REF

CALC_ID = "mechanical/F-9206"

ISO6358_3 = Source(
    title="ISO 6358-3:2014, Pneumatic fluid power: determination of flow-rate characteristics, part 3: method for "
    "calculating steady-state flow-rate characteristics of systems (free sample)",
    publisher="ISO, sample by iTeh Standards",
    license_status="method_cited",
    url="https://cdn.standards.iteh.ai/samples/56616/21f0d545a09447a2962dcc414057a899/ISO-6358-3-2014.pdf",
    note="Read for the principle: the outlet of a part is the inlet of the next, and the choked flow is the largest "
    "one that still leaves a real outlet pressure. The full text was not read.",
)
CHAIN = Source(
    title="CalcBasis derivation: chain of parts with the ellipse of ISO 6358",
    license_status="own_derivation",
    note="Solved by halving the interval of the flow. The common ratio b in parallel is the value that keeps the flow "
    "right at small pressure drops.",
)


def _outlet(flow: float, inlet: float, parts) -> float | None:
    # Highest pressure behind the chain at this flow, or None when a part cannot pass it.
    p = inlet
    for part in parts:
        share = flow / (part["sonic_conductance"] * p)
        if share > 1.0:
            return None
        b = part["critical_pressure_ratio"]
        p *= b + (1.0 - b) * math.sqrt(1.0 - share**2)
        if p <= 0.0:
            return 0.0 if part is parts[-1] else None
    return p


def _largest_flow(inlet: float, outlet: float, parts) -> float:
    if outlet >= inlet:
        return 0.0
    low, high = 0.0, min(part["sonic_conductance"] for part in parts) * inlet
    for _ in range(200):
        middle = (low + high) / 2.0
        behind = _outlet(middle, inlet, parts)
        if behind is None or behind < outlet:
            high = middle
        else:
            low = middle
    return low


def _formula(v, ctx):
    parts = v["parts"]
    series = v["arrangement"] == "series"
    total = sum(part["sonic_conductance"] for part in parts)
    if series:
        conductance = _largest_flow(1.0, 0.0, parts)
        ratio = _outlet(conductance, 1.0, parts)
    else:
        conductance = total
        roots = sum(part["sonic_conductance"] / math.sqrt(1.0 - part["critical_pressure_ratio"]) for part in parts)
        ratio = 1.0 - (total / roots) ** 2
    out = {
        "conductance": conductance,
        "pressure_ratio": ratio,
        "share_of_smallest": conductance / min(part["sonic_conductance"] for part in parts),
    }
    p1, p2 = v["inlet_pressure"], v["outlet_pressure"]
    if (p1 is None) != (p2 is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the flow needs inlet_pressure and outlet_pressure.",
            hint="Give 0 for an outlet into the open, or leave both out.",
        )
    if p1 is not None:
        inlet, outlet = p1 + v["atmospheric_pressure"], p2 + v["atmospheric_pressure"]
        if series:
            flow = _largest_flow(inlet, outlet, parts)
        else:
            flow = sum(_largest_flow(inlet, outlet, [part]) for part in parts)
        out["flow"] = 60.0 * flow * math.sqrt(T_REF / (v["air_temperature"] + KELVIN))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic components in series or in parallel: combined C and b",
        version="1.0.0",
        summary=(
            "Sonic conductance and critical pressure ratio of a whole pneumatic path, such as fitting, valve, "
            "tubing and silencer in a row or two valves side by side, and the flow at given pressures."
        ),
        keywords=(
            "combined sonic conductance",
            "C and b values",
            "components in series",
            "ISO 6358-3",
            "pneumatic path flow",
            "valve and tubing in series",
            "合成声速流导",
            "声速流导串联",
            "声速流导并联",
            "临界压力比合成",
            "气动回路流量",
        ),
        inputs=(
            Param(
                "arrangement",
                "series: the air runs through all parts in the order given. parallel: it divides among them.",
                kind="choice",
                choices=("series", "parallel"),
            ),
            Param(
                "parts",
                "The parts, in the direction of the flow.",
                kind="table",
                fields=(
                    Param(
                        "sonic_conductance",
                        "Sonic conductance C from the data sheet, in L/(s·bar).",
                        unit="L/(s*bar)",
                        symbol="C_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "critical_pressure_ratio",
                        "Critical pressure ratio b from the data sheet.",
                        symbol="b_i",
                        hard_min=0.0,
                        hard_max=0.99,
                        soft_max=0.6,
                        range_reason="0.528 is the value of an ideal nozzle; valves lie below it",
                    ),
                ),
                min_rows=2,
                max_rows=30,
            ),
            gauge("inlet_pressure", "Pressure in front of the first part, to get the flow.", "p_1", required=False),
            gauge(
                "outlet_pressure",
                "Pressure behind the last part; 0 when it blows into the open.",
                "p_2",
                required=False,
            ),
            Param(
                "air_temperature",
                "Temperature of the air.",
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
            ATMOSPHERE,
        ),
        checks=(
            Check(
                "flow_direction",
                "hard",
                "The outlet pressure must not be above the inlet pressure.",
                lambda v: (
                    v["inlet_pressure"] is None
                    or v["outlet_pressure"] is None
                    or v["outlet_pressure"] <= v["inlet_pressure"]
                ),
                hint="Check that the two pressures were not swapped.",
            ),
        ),
        outputs=(
            Output("conductance", "Sonic conductance of the whole.", "L/(s*bar)", "C"),
            Output("pressure_ratio", "Critical pressure ratio of the whole.", "1", "b"),
            Output("flow", "Flow as free air (20 °C, 1 bar).", "L/min", "Q"),
            Output("share_of_smallest", "Conductance over that of the smallest part.", "1", "x_C"),
        ),
        formulas=(
            "q = C_i·p_i·√{1 − [(r_i − b_i)/(1 − b_i)]²}, r_i = p_(i+1)/p_i",
            "series: p_(i+1) = p_i·{b_i + (1 − b_i)·√[1 − (q/(C_i·p_i))²]}",
            "series: C = q_max/p_1, b = p_out/p_1 at q_max",
            "parallel: C = ΣC_i, b = 1 − {C/Σ[C_i/√(1 − b_i)]}²",
            "Q = q·√(293.15 K/T)",
        ),
        assumptions=(
            (
                "Every part follows the ellipse with the exponent 0.5, and the air keeps its temperature through "
                "the path."
            ),
            ("The parts do not disturb each other: there is some straight tubing between them."),
        ),
        limitations=(
            (
                "C and b are measured with total or static pressures and with tubing of the right size; parts "
                "that are screwed together directly can pass less or more."
            ),
            (
                "In parallel the common b fits small pressure drops exactly and the range near choking only "
                "roughly; the flow at given pressures is summed part by part."
            ),
        ),
        sources=(
            ISO6358_3,
            ISO6358_PREVIEW,
            CHAIN,
        ),
        related=(
            "mechanical/F-9201",
            "mechanical/F-9205",
            "mechanical/F-1412",
            "mechanical/F-9210",
        ),
        formula=_formula,
    )
)
