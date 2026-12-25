"""mechanical/H-4003 — radiation shields between two surfaces."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import chain, fraction, positive, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, emissive_power, emissivity, temperature_of

CALC_ID = "mechanical/H-4003"


MOST = 10


def _formula(v, ctx):
    shape, rows = v["shape"], v["shields"]
    diameters = [v["diameter_1"], *(r["diameter"] or None for r in rows), v["diameter_2"]]
    if shape == "plates":
        if any(d is not None for d in diameters):
            raise CalcError(
                "invalid_value", f"{CALC_ID}: plates have no diameter.", hint="Leave them out, or change the shape."
            )
        areas = [v["area"]] * len(diameters)
    else:
        if any(d is None for d in diameters[:-1]):
            raise CalcError(
                "missing_input", f"{CALC_ID}: {shape} need diameter_1 and one for each shield.", hint="Give them all."
            )
        known = [d for d in diameters if d is not None]
        if any(b < a for a, b in zip(known, known[1:], strict=False)):
            raise scope_error(CALC_ID, "the diameters do not grow from surface 1 to surface 2.", "Order them.")
        power = 1 if shape == "cylinders" else 2
        areas = [math.pi * (d / 1000.0) ** power if d is not None else math.inf for d in diameters]
    front = [r["emissivity"] for r in rows] + [v["emissivity_2"]]
    back = [v["emissivity_1"]] + [r["emissivity_back"] or r["emissivity"] for r in rows]
    parts = [1.0 / (back[j] * areas[j]) + (1.0 / front[j] - 1.0) / areas[j + 1] for j in range(len(rows) + 1)]
    first, last = emissive_power(v["temperature_1"]), emissive_power(v["temperature_2"])
    flow, levels = chain(first, last, parts)
    bare = 1.0 / (v["emissivity_1"] * areas[0]) + (1.0 / v["emissivity_2"] - 1.0) / areas[-1]
    out = {"heat_flow": flow, "bare_heat_flow": (first - last) / bare, "reduction": 1.0 - bare / sum(parts)}
    for i, level in enumerate(levels[:-1], 1):
        out[f"shield_{i}"] = temperature_of(level)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Radiation shields between plates, cylinders or spheres",
        version="1.0.0",
        summary=(
            "Heat that still passes between two surfaces with one or several thin reflecting shields between "
            "them, the reduction, and the temperature of every shield: furnace doors, vacuum insulation, cold "
            "lines, heat shields over hot parts."
        ),
        keywords=(
            "radiation shield heat reduction",
            "multilayer reflective shields",
            "shield temperature radiation",
            "low emissivity foil between walls",
            "vacuum multilayer insulation estimate",
            "遮热板",
            "多层遮热板减热",
            "遮热罩温度",
            "低发射率箔",
            "辐射隔热",
        ),
        inputs=(
            Param(
                "shape",
                "Large parallel plates, long concentric cylinders, or concentric spheres.",
                kind="choice",
                choices=("plates", "cylinders", "spheres"),
            ),
            temperature("temperature_1", "Temperature of surface 1, the inner one of cylinders and spheres.", "t_1"),
            temperature("temperature_2", "Temperature of surface 2.", "t_2"),
            emissivity("emissivity_1", "Emissivity of surface 1.", "ε_1"),
            emissivity("emissivity_2", "Emissivity of surface 2.", "ε_2"),
            positive("diameter_1", "Diameter of surface 1, for cylinders and spheres.", "mm", "D_1", required=False),
            positive(
                "diameter_2",
                "Diameter of surface 2; without it surface 2 counts as very large.",
                "mm",
                "D_2",
                required=False,
            ),
            Param(
                "shields",
                "Shields from surface 1 to surface 2.",
                kind="table",
                fields=(
                    emissivity("emissivity", "Emissivity of the side towards surface 1.", "ε_i"),
                    fraction(
                        "emissivity_back",
                        "Emissivity of the other side.",
                        "ε_bi",
                        required=False,
                        default=0.0,
                        default_reason="0 stands for the same as the side towards surface 1",
                    ),
                    Param(
                        "diameter",
                        "Diameter of the shield, for cylinders and spheres.",
                        unit="mm",
                        symbol="D_i",
                        required=False,
                        default=0.0,
                        default_reason="plates have none",
                        hard_min=0.0,
                    ),
                ),
                min_rows=1,
                max_rows=MOST,
            ),
            positive(
                "area", "Area of plates.", "m**2", "A", required=False, default=1.0, default_reason="per square metre"
            ),
        ),
        outputs=(
            Output(
                "heat_flow",
                "Heat flow from surface 1 to surface 2: of the plates, per metre of cylinders, or of the spheres.",
                "W",
                "Q",
            ),
            Output("bare_heat_flow", "The same without shields.", "W", "Q_0"),
            Output("reduction", "Share of the heat that the shields hold back.", "1", "x_s"),
            *(Output(f"shield_{i}", f"Temperature of shield {i}.", "degC", f"t_s{i}") for i in range(1, MOST + 1)),
        ),
        formulas=(
            "A_j = A (plates), π·D_j per metre (cylinders), π·D_j² (spheres), for each surface j",
            (
                "R_j = 1/(ε·A_j) + (1/ε' − 1)/A_{j+1} between each surface and the next, ε and ε' of the sides that "
                "face each other"
            ),
            "Q = σ·(T_1⁴ − T_2⁴)/Σ R_j, Q_0 = σ·(T_1⁴ − T_2⁴)/(1/(ε_1·A_1) + (1/ε_2 − 1)/A_2)",
            "T_si⁴ = T_1⁴ − (Q/σ)·Σ_{j≤i} R_j",
            "x_s = 1 − Q/Q_0",
        ),
        assumptions=(
            "The surfaces are grey and diffuse, and each has one temperature.",
            "Vacuum, or no convection between the shields; no contact between them.",
        ),
        limitations=(
            (
                "Gas between the shields, spacers and edges add heat; real multilayer insulation passes several times "
                "the ideal value."
            ),
        ),
        sources=(AHTT_ENCLOSURE,),
        related=(
            "mechanical/V-9017",
            "mechanical/H-4004",
        ),
        formula=_formula,
    )
)
