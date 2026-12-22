"""mechanical/F-1311 — flow for flushing hydraulic pipes."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._lines import line_loss
from ._oil import positive

ISO_23309_SAMPLE = Source(
    title="ISO 23309:2020, Hydraulic fluid power systems - Assembled systems - Methods of cleaning lines by flushing "
    "(free sample)",
    publisher="ISO, sample by iTeh",
    license_status="method_cited",
    year=2020,
    section="8.3",
    url="https://cdn.standards.iteh.ai/samples/74772/6b05723a3857478cba15a7d6b0656f80/ISO-23309-2020.pdf",
    note="Read for the three demands: a Reynolds number above 4000 and above the one in service, at least 1.5 times the "
    "flow in service, and oil of at least 40 °C; and for the constant 21220 of the Reynolds number.",
)
MACHINERY_LUBRICATION_FLUSH = Source(
    title="Achieving Optimal Turbulence: The Role of the Reynolds Number in Oil Flushing",
    publisher="Machinery Lubrication",
    license_status="method_cited",
    url="https://www.machinerylubrication.com/Articles/Print/33040?id=33040",
    note="Read for a second opinion: 4000 is a common minimum, the author asks for 10 000.",
)
# Re = 4·Q/(π·d·ν) with L/min, mm and mm²/s
REYNOLDS = 4.0e6 / (60.0 * math.pi)

CALC_ID = "mechanical/F-1311"


def _formula(v, ctx):
    bore, viscosity = v["bore"], v["kinematic_viscosity"]
    wanted, service = v["least_reynolds"], v["service_flow"]
    by_factor = 0.0
    out = {}
    if service is not None:
        by_factor = v["flow_factor"] * service
        if v["service_viscosity"] is not None:
            out["service_reynolds"] = REYNOLDS * service / (bore * v["service_viscosity"])
            wanted = max(wanted, out["service_reynolds"])
    by_reynolds = wanted * bore * viscosity / REYNOLDS
    flow = max(by_reynolds, by_factor)
    out["flushing_flow"] = flow
    out["flow_by_reynolds"] = by_reynolds
    out["reynolds"] = REYNOLDS * flow / (bore * viscosity)
    out["velocity"] = flow / 6.0e4 / (math.pi * bore**2 / 4.0e6)
    if v["length"] is not None:
        line = line_loss({**v, "flow": flow}, ctx)
        out["line_drop"] = line["friction"] + line["fittings"]
        out["hydraulic_power"] = out["line_drop"] * flow / 600.0
    available = v["available_flow"]
    if available is not None:
        out["reached_reynolds"] = REYNOLDS * available / (bore * viscosity)
        out["largest_viscosity"] = REYNOLDS * available / (bore * wanted)
        if available < flow * (1.0 - 1e-9):
            ctx.warn(
                "flushing_pump_too_small",
                "The flow at hand is too small: warm the oil, take a thinner flushing oil, or "
                "flush the lines one after the other.",
            )
    if v["oil_temperature"] is not None and v["oil_temperature"] < 40.0:
        ctx.warn("oil_too_cold", "ISO 23309 asks for at least 40 °C while flushing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flushing flow of hydraulic pipes (turbulent flow)",
        version="1.0.0",
        summary=(
            "Flow a flushing unit must push through a hydraulic pipe so that the oil is turbulent and carries the "
            "dirt out, from the pipe bore and the viscosity, with the velocity, the pressure and power it takes, "
            "and the viscosity a given pump can handle."
        ),
        keywords=(
            "hydraulic pipe flushing flow",
            "flushing Reynolds number 4000",
            "ISO 23309",
            "oil flushing turbulent flow",
            "flushing pump size",
            "管路冲洗 流量",
            "油冲洗 雷诺数",
            "液压管道 冲洗",
            "冲洗泵 流量 选择",
            "冲洗 紊流",
        ),
        inputs=(
            positive("bore", "Bore of the pipe; take the widest one of a loop.", "mm", "d"),
            positive("kinematic_viscosity", "Viscosity of the flushing oil at its temperature.", "mm**2/s", "ν"),
            positive("service_flow", "Flow in this pipe in service.", "L/min", "Q_s", required=False),
            positive("service_viscosity", "Viscosity of the oil in service.", "mm**2/s", "ν_s", required=False),
            positive(
                "least_reynolds",
                "Smallest Reynolds number you accept.",
                "1",
                "Re_0",
                required=False,
                default=4000.0,
                default_reason="ISO 23309",
                soft_min=4000.0,
                range_reason="below 4000 the flow is not surely turbulent",
            ),
            Param(
                "flow_factor",
                "Flushing flow over the flow in service, at least.",
                symbol="k",
                required=False,
                default=1.5,
                default_reason="ISO 23309",
                hard_min=1.0,
            ),
            positive("available_flow", "Flow of the flushing pump at hand.", "L/min", "Q_p", required=False),
            Param(
                "oil_temperature",
                "Temperature of the flushing oil, for a check.",
                unit="degC",
                symbol="T",
                required=False,
                hard_min=-60.0,
                hard_max=200.0,
            ),
            positive("length", "Length of the pipe loop, for its pressure drop.", "m", "L", required=False),
            Param(
                "fittings_k",
                "Sum of the loss coefficients of bends and fittings.",
                symbol="ΣK",
                required=False,
                default=0.0,
                default_reason="straight pipe",
                hard_min=0.0,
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
            Output("flushing_flow", "Flow needed for flushing.", "L/min", "Q_f"),
            Output("flow_by_reynolds", "Flow needed for turbulence alone.", "L/min", "Q_t"),
            Output("reynolds", "Reynolds number at the flushing flow.", "1", "Re"),
            Output("velocity", "Velocity of the oil while flushing.", "m/s", "v"),
            Output("service_reynolds", "Reynolds number in service.", "1", "Re_s"),
            Output("line_drop", "Pressure drop of the pipe loop.", "bar", "Δp"),
            Output("hydraulic_power", "Hydraulic power for the loop.", "kW", "P"),
            Output("reached_reynolds", "Reynolds number with the pump at hand.", "1", "Re_p"),
            Output("largest_viscosity", "Thickest oil the pump at hand can flush with.", "mm**2/s", "ν_max"),
        ),
        formulas=(
            "Re = 21221·Q/(d·ν), Q in L/min, d in mm, ν in mm²/s",
            "Re_w = max(Re_0, Re_s)",
            "Q_t = Re_w·d·ν/21221",
            "Q_f = max(Q_t, k·Q_s)",
            "v = 4·Q_f/(π·d²)",
            "Δp = (0.316/Re^0.25·L/d + ΣK)·ρ·v²/2, P = Δp·Q_f",
            "ν_max = 21221·Q_p/(d·Re_w)",
        ),
        assumptions=(
            (
                "The pipe is smooth and full of oil. All pipes of one loop carry the same flow, so the widest one "
                "decides."
            ),
        ),
        limitations=(
            (
                "How long to flush and when to take the sample is not covered: flush until the cleanliness target "
                "is reached, see mechanical/F-1304."
            ),
            ("Cylinders, motors and servo valves are bridged while flushing."),
        ),
        sources=(
            ISO_23309_SAMPLE,
            MACHINERY_LUBRICATION_FLUSH,
        ),
        related=(
            "mechanical/F-5003",
            "mechanical/F-1304",
            "mechanical/F-1301",
        ),
        formula=_formula,
    )
)
