"""mechanical/F-1413 — resistance, capacitance and inertance of a hydraulic line."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._oil import LAMINAR_RE_MAX, VISCOSITY, bore_reynolds, oil_modulus, positive

CALC_ID = "mechanical/F-1413"

CSUN_FLUID = Source(
    title="Fluid systems, chapter 5, part 1 (course ME 584)",
    publisher="California State University, Northridge",
    license_status="method_cited",
    url="https://www.ecs.csun.edu/~nhuttho/me584/Chapter%205%20Fluid%20Systems_part%201.pdf",
    note="Read for the resistance 128·μ·l/(π·d⁴) of laminar flow, the capacitance V/K and the inertance ρ·l/A.",
)
WAVES = Source(
    title="CalcBasis derivation: pressure waves in a filled line",
    license_status="own_derivation",
    note="Speed √(K/ρ); a line that is closed at one end swings with a quarter of the wave length, one that is alike "
    "at both ends with half of it.",
)


def _formula(v, ctx):
    d, length = v["bore"] / 1000.0, v["length"]
    area = math.pi * d**2 / 4.0
    modulus, rho = v["bulk_modulus"] * 1e6, v["density"]
    wave = math.sqrt(modulus / rho)
    out = {
        "resistance": 128.0 * v["dynamic_viscosity"] / 1e3 * length / (math.pi * d**4) / 1e5 / 6e4,
        "capacitance": area * length / modulus * 1e5 * 1e6,
        "inertance": rho * length / area / 1e5 / 6e4,
        "wave_speed": wave,
        "travel_time": 1000.0 * length / wave,
        "quarter_wave_frequency": wave / (4.0 * length),
        "half_wave_frequency": wave / (2.0 * length),
    }
    if v["flow"] is not None:
        out["reynolds_number"] = bore_reynolds(v["flow"], v["bore"], rho, v["dynamic_viscosity"])
        out["pressure_drop"] = out["resistance"] * v["flow"]
        if out["reynolds_number"] > LAMINAR_RE_MAX:
            ctx.warn(
                "flow_not_laminar",
                f"The Reynolds number is {out['reynolds_number']:.0f}: the flow is turbulent and loses more pressure. "
                "Use mechanical/F-5003 for the loss.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic line as resistance, capacitance and inertance, with its natural frequencies",
        version="1.0.0",
        summary=(
            "Lumped values of an oil-filled pipe or hose for a circuit model: laminar resistance, capacitance and "
            "inertance, the time a pressure wave needs to run through it, and the frequencies at which it "
            "resonates."
        ),
        keywords=(
            "hydraulic resistance",
            "hydraulic capacitance",
            "inertance",
            "lumped parameter",
            "line resonance",
            "pressure wave travel time",
            "quarter wave",
            "液阻",
            "液容",
            "液感",
            "集总参数",
            "管路共振频率",
            "压力波传播时间",
        ),
        inputs=(
            positive("length", "Length of the line.", "m", "l"),
            positive("bore", "Inside diameter of the line.", "mm", "d"),
            VISCOSITY,
            oil_modulus(
                "Bulk modulus of the oil in the line, lowered by air and by the give of the wall, see "
                "mechanical/F-1204 and mechanical/F-1205."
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
            positive("flow", "Flow, to check that it is laminar and to get the loss.", "L/min", "Q", required=False),
        ),
        outputs=(
            Output("resistance", "Laminar resistance: pressure over flow.", "bar/(L/min)", "R_h"),
            Output("capacitance", "Capacitance: oil taken up per bar.", "mL/bar", "C_h"),
            Output("inertance", "Inertance: pressure over the change of the flow in a second.", "bar/(L/min/s)", "L_h"),
            Output("wave_speed", "Speed of a pressure wave.", "m/s", "c"),
            Output("travel_time", "Time a wave needs for the length.", "ms", "t_w"),
            Output("quarter_wave_frequency", "First resonance when one end is closed and one open.", "Hz", "f_4"),
            Output("half_wave_frequency", "First resonance when both ends are alike.", "Hz", "f_2"),
            Output("pressure_drop", "Laminar pressure drop at the flow.", "bar", "Δp"),
            Output("reynolds_number", "Reynolds number at the flow.", "1", "Re", intermediate=True),
        ),
        formulas=(
            "R_h = 128·μ·l/(π·d⁴)",
            "C_h = π·d²·l/(4·K)",
            "L_h = 4·ρ·l/(π·d²)",
            "c = √(K/ρ), t_w = l/c",
            "f_4 = c/(4·l), f_2 = c/(2·l)",
            "Δp = R_h·Q",
        ),
        assumptions=(
            ("Laminar flow, and changes that are slow against the travel time of a wave."),
            ("Straight line of constant bore."),
        ),
        limitations=(
            ("For fast changes a long line has to be cut into several pieces, each with its own values."),
            ("Damping of the waves is not covered; hoses damp much more than steel pipes."),
        ),
        sources=(
            CSUN_FLUID,
            WAVES,
        ),
        related=(
            "mechanical/F-8201",
            "mechanical/F-1204",
            "mechanical/F-1205",
            "mechanical/F-2011",
        ),
        formula=_formula,
    )
)
