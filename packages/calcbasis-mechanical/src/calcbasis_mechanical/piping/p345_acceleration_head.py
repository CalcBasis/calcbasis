"""mechanical/P-345 — acceleration head in the suction line of a reciprocating pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-345"
G = 9.80665

# Pump type constant C.
PUMP_TYPES = {
    "simplex_single_acting": 0.400,
    "duplex_single_acting": 0.200,
    "duplex_double_acting": 0.115,
    "triplex": 0.066,
    "quintuplex": 0.040,
    "septuplex": 0.028,
}

HI_ACCELERATION = Source(
    title="Acceleration head of reciprocating pumps, h_a = L·v·N·C/(K·g) (Hydraulic Institute method)",
    license_status="method_cited",
    note="The formula, the pump type constants C (0.400, 0.200, 0.115, 0.066, 0.040, 0.028) and the liquid "
    "factors K (1.4, 1.5, 2.5) were read 2026-12-15 from a Hydraulic Institute question-and-answer column in "
    "Pumps & Systems. The Hydraulic Institute standard itself (ANSI/HI 6.1-6.5) was not read. Constants "
    "quoted elsewhere for other pump types or liquids are not included because they were not checked.",
    url="https://www.pumpsandsystems.com/what-acceleration-head-and-how-can-it-be-calculated",
)


def _formula(v, ctx):
    c = PUMP_TYPES[v["pump_type"]]
    head = v["length"] * v["velocity"] * v["speed"] * c / (v["liquid_factor"] * G)
    out = {"acceleration_head": head, "pump_constant": c}
    if v["density"] is not None:
        out["acceleration_pressure"] = v["density"] * G * head / 1e3
    if v["length"] > 15.0:
        ctx.warn(
            "long_suction_line",
            "The suction line is longer than about 15 m. This empirical formula is meant for short, stiff "
            "suction lines; for long lines it overstates the head, and a pulsation study or a suction "
            "stabilizer close to the pump is the usual answer.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reciprocating pump acceleration head",
        version="1.0.0",
        summary=(
            "Acceleration head needed to speed up the liquid in the suction line of a reciprocating pump on "
            "each stroke, h_a = L·v·N·C/(K·g). It is subtracted from the available NPSH together with the "
            "friction loss."
        ),
        keywords=(
            "acceleration head",
            "reciprocating pump suction",
            "plunger pump NPSH",
            "triplex pump suction line",
            "pulsation suction stabilizer",
            "往复泵加速度头",
            "柱塞泵吸入管",
            "惯性水头损失",
        ),
        inputs=(
            Param(
                "length",
                "Actual length of the suction line from the vessel, or from a suction stabilizer if fitted, "
                "to the pump.",
                unit="m",
                symbol="L",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity",
                "Mean velocity in the suction line at the pump's average flow.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=3.0,
                range_reason="suction lines of reciprocating pumps are normally sized well below 1 m/s.",
            ),
            Param(
                "speed",
                "Crankshaft speed.",
                unit="rpm",
                symbol="N",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1500.0,
                range_reason="reciprocating power pumps rarely run faster; check the unit.",
            ),
            Param(
                "pump_type",
                "Number of cylinders and action, which sets how uneven the flow is.",
                kind="choice",
                choices=tuple(PUMP_TYPES),
            ),
            Param(
                "liquid_factor",
                "Factor K for the compressibility of the liquid: 1.4 for liquids that are almost "
                "incompressible such as deaerated water, 1.5 for most liquids, 2.5 for compressible liquids "
                "such as ethane. No default.",
                symbol="K",
                hard_min=1.0,
                hard_max=2.5,
            ),
            Param(
                "density",
                "Liquid density, to express the head as a pressure. Optional.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("acceleration_head", "Acceleration head in the suction line.", "m", "h_a"),
            Output("acceleration_pressure", "The same as a pressure.", "kPa", "Δp_a"),
            Output("pump_constant", "Pump type constant used.", "1", "C", intermediate=True),
        ),
        formulas=(
            "h_a = L·v·N·C/(K·g)",
            "Δp_a = ρ·g·h_a",
            "NPSHa = (NPSHa without pulsation) − h_a",
        ),
        assumptions=(
            "Short, rigid suction line of one diameter without a stabilizer or accumulator.",
            "N in revolutions per minute, v in m/s, L in m and g in m/s²; C carries the remaining unit "
            "conversion, so the formula gives the same head in consistent US units.",
        ),
        limitations=(
            "An empirical rule. It does not model pressure waves, so it becomes too conservative for long "
            "lines and says nothing about acoustic resonance.",
            "The 15 m length at which a warning is given is a screening value chosen here, not a limit taken "
            "from the Hydraulic Institute.",
            "For a suction line of several diameters, add L·v for each section.",
            "Pump types and liquid factors other than those listed were not checked and are not offered.",
        ),
        sources=(HI_ACCELERATION,),
        related=("mechanical/P-337", "mechanical/P-506", "mechanical/P-302"),
        formula=_formula,
    )
)
