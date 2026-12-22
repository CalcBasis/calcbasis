"""mechanical/F-8103 — decompression of a pressurised oil volume."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import pressure
from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, oil_modulus, positive

CALC_ID = "mechanical/F-8103"

POWER_MOTION_DECOMPRESSION = Source(
    title="Book 2, chapter 7: why decompression is necessary in hydraulic systems",
    publisher="Power & Motion",
    license_status="method_cited",
    url="https://www.powermotiontech.com/technologies/other-technologies/article/21884323/"
    "book-2-chapter-7-why-decompression-is-necessary-in-hydraulic-systems",
    note="Read for the example of a press: 3941 in³ at 2800 psi, 1 % per 1000 psi with the stretch of the machine, "
    "give 110 in³ of extra oil.",
)
DECOMPRESSION = Source(
    title="CalcBasis derivation: a compressed volume that empties through an orifice",
    license_status="own_derivation",
    note="Pressure falls by K/V times the volume let out; the flow goes with the root of the pressure.",
)


def _formula(v, ctx):
    volume, modulus = v["oil_volume"], v["bulk_modulus"]
    p1, p2 = v["pressure"], v["end_pressure"]
    if p2 >= p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the end pressure must be below the pressure. No result is returned.",
            hint="Decompression often ends at a few bar, or at zero.",
        )
    if v["orifice_diameter"] is not None and v["decompression_time"] is not None:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give orifice_diameter or decompression_time, not both.",
            hint="The orifice gives the time, the time gives the orifice.",
        )
    out = {
        "released_volume": volume * (p1 - p2) / (10.0 * modulus),
        "stored_energy": 100.0 * volume * p1**2 / (2.0 * 10.0 * modulus) / 1000.0,
    }
    # time × area, in s·mm²
    product = (
        2.0
        * volume
        / 1000.0
        / (modulus * 1e6 * v["discharge_coefficient"])
        * math.sqrt(v["density"] / 2.0)
        * (math.sqrt(p1 * 1e5) - math.sqrt(p2 * 1e5))
        * 1e6
    )
    diameter, time = v["orifice_diameter"], v["decompression_time"]
    if diameter is not None:
        time = product / (math.pi * diameter**2 / 4.0)
    elif time is not None:
        diameter = math.sqrt(4.0 * product / time / math.pi)
    if diameter is not None:
        area = math.pi * diameter**2 / 4.0
        out["time"] = time
        out["orifice"] = diameter
        out["first_flow"] = 0.06 * v["discharge_coefficient"] * area * math.sqrt(2e5 * p1 / v["density"])
        out["mean_flow"] = 60.0 * out["released_volume"] / time
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Decompression of a hydraulic press or cylinder: volume, time and orifice",
        version="1.0.0",
        summary=(
            "Oil that must be let out of a pressurised cylinder before the main valve opens, the energy stored in "
            "it, and the time a decompression orifice needs, or the orifice for a wanted time."
        ),
        keywords=(
            "decompression",
            "press decompression",
            "decompression shock",
            "pre-opening",
            "stored energy oil",
            "compressed oil volume",
            "泄压",
            "卸压时间",
            "预卸压",
            "液压机卸压",
            "泄压冲击",
            "释压",
        ),
        inputs=(
            positive("oil_volume", "Oil under pressure: cylinder at its position, lines and block.", "L", "V"),
            pressure("pressure", "Pressure before the decompression.", "p_1"),
            pressure(
                "end_pressure",
                "Pressure at which the main valve may open.",
                "p_2",
                required=False,
                default=0.0,
                default_reason="down to tank pressure",
            ),
            oil_modulus(
                "Bulk modulus of the oil with the stretch of cylinder and frame, see mechanical/F-1205. A press "
                "frame can halve the value of the oil."
            ),
            positive("orifice_diameter", "Decompression orifice, to get the time.", "mm", "d", required=False),
            positive("decompression_time", "Time wanted, to get the orifice.", "s", "t", required=False),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the opening.",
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
            Output("released_volume", "Oil that has to flow out.", "L", "ΔV"),
            Output("time", "Time to the end pressure.", "s", "t"),
            Output("orifice", "Diameter of the orifice.", "mm", "d"),
            Output("stored_energy", "Energy in the compressed oil.", "kJ", "E"),
            Output("first_flow", "Flow through the orifice at the start.", "L/min", "Q_1"),
            Output("mean_flow", "Mean flow over the time.", "L/min", "Q_m"),
        ),
        formulas=(
            "ΔV = V·(p_1 − p_2)/K",
            "E = V·p_1²/(2·K)",
            "t = 2·V/(K·C_d·A)·√(ρ/2)·(√p_1 − √p_2)",
            "A = π·d²/4",
            "Q_1 = C_d·A·√(2·p_1/ρ), Q_m = ΔV/t",
        ),
        assumptions=(
            ("The bulk modulus is the same at all pressures."),
            ("The piston stands still, and nothing presses behind the orifice."),
        ),
        limitations=(
            ("Below about 50 bar air in the oil makes it much softer, so the last part takes longer."),
            ("The stretched frame of a press gives its energy to the oil too; put it into the bulk modulus."),
        ),
        sources=(
            POWER_MOTION_DECOMPRESSION,
            DECOMPRESSION,
            UFL_ORIFICE,
        ),
        related=(
            "mechanical/F-1203",
            "mechanical/F-8102",
            "mechanical/F-1401",
            "mechanical/F-1205",
        ),
        formula=_formula,
    )
)
