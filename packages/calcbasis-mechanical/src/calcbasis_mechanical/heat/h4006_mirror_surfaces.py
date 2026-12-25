"""mechanical/H-4006 — radiation between mirror-like surfaces."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, own, positive, scope_error, temperature
from ._radiation import emissive_power, emissivity, nasa_radiation

CALC_ID = "mechanical/H-4006"


MIRRORS = nasa_radiation(
    "Section 4.3.1, equation 4-1, example 4-1",
    "Read for plates, concentric cylinders and concentric spheres that reflect like mirrors; the vacuum bottle of the "
    "example is used as a verification case.",
)
MIXED = own(
    "Outer surface that reflects partly like a mirror",
    "Derived by following the radiation: what the mirror part of the shell throws back to itself stays on the shell, "
    "what it throws back from the inner body returns to it. It gives both equations of the source at its ends.",
)


def _formula(v, ctx):
    shape, first, second = v["shape"], v["emissivity_1"], v["emissivity_2"]
    names = {"plates": ("area",), "cylinders": ("inner_diameter", "outer_diameter", "length")}.get(
        shape, ("inner_diameter", "outer_diameter")
    )
    if any(v[n] is None for n in names):
        raise CalcError("missing_input", f"{CALC_ID}: {shape} need {', '.join(names)}.", hint="Give them.")
    if shape == "plates":
        area, ratio = v["area"], 1.0
    else:
        inner, outer = v["inner_diameter"] / 1000.0, v["outer_diameter"] / 1000.0
        if outer <= inner:
            raise scope_error(CALC_ID, "the outer body is not larger than the inner one.", "Check the diameters.")
        ratio = inner / outer if shape == "cylinders" else (inner / outer) ** 2
        area = math.pi * inner * (v["length"] / 1000.0 if shape == "cylinders" else inner)

    def effective(share):
        mirror = share * (1.0 - second)
        return 1.0 / (1.0 / first + ratio * (1.0 / second - 1.0 / (1.0 - mirror)) + mirror / (1.0 - mirror))

    black = area * (emissive_power(v["temperature_1"]) - emissive_power(v["temperature_2"]))
    e = effective(v["mirror_share"])
    return {
        "heat_flow": e * black,
        "mirror_heat_flow": effective(1.0) * black,
        "matt_heat_flow": effective(0.0) * black,
        "effective_emissivity": e,
        "area_1": area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Radiation between polished plates, cylinders or spheres: mirror or matt",
        version="1.0.0",
        summary=(
            "Radiation between two plates, or between a body and the shell around it, when the shell reflects "
            "like a mirror, like a matt surface or partly like both: vacuum flasks, cryostats, silvered shells."
        ),
        keywords=(
            "specular reflection radiation exchange",
            "specular concentric cylinders radiation",
            "vacuum bottle radiation",
            "Dewar silvered wall radiation",
            "mirror like surface heat transfer",
            "diffuse and specular surfaces",
            "镜面反射辐射换热",
            "同心圆筒镜面辐射",
            "真空瓶辐射漏热",
            "杜瓦瓶辐射漏热",
            "漫反射与镜面反射",
        ),
        inputs=(
            Param(
                "shape",
                "Two parallel plates, or one body around the other: long cylinders or spheres.",
                kind="choice",
                choices=("plates", "cylinders", "spheres"),
            ),
            positive("area", "Area of each plate.", "m**2", "A", required=False),
            positive("inner_diameter", "Diameter of the inner body.", "mm", "D_1", required=False),
            positive("outer_diameter", "Inner diameter of the outer body.", "mm", "D_2", required=False),
            positive("length", "Length of the cylinders.", "mm", "L", required=False),
            temperature("temperature_1", "Temperature of the inner body or first plate.", "t_1"),
            temperature("temperature_2", "Temperature of the outer body or second plate.", "t_2"),
            emissivity("emissivity_1", "Emissivity of the inner body or first plate.", "ε_1"),
            emissivity("emissivity_2", "Emissivity of the outer body or second plate.", "ε_2"),
            fraction(
                "mirror_share",
                "Share of the reflection of the outer surface that is mirror-like: 1 for a mirror, 0 for a matt surface.",
                "s",
            ),
        ),
        outputs=(
            Output("heat_flow", "Heat flow from 1 to 2.", "W", "Q"),
            Output(
                "mirror_heat_flow",
                "The same with an outer surface that is a perfect mirror in its reflection.",
                "W",
                "Q_s",
            ),
            Output("matt_heat_flow", "The same with a matt outer surface.", "W", "Q_d"),
            Output("effective_emissivity", "Heat over that of two black surfaces.", "1", "ε_e"),
            Output("area_1", "Area of the inner body or first plate.", "m**2", "A_1"),
        ),
        formulas=(
            "Q = ε_e·A_1·σ·(T_1⁴ − T_2⁴)",
            "1/ε_e = 1/ε_1 + a·(1/ε_2 − 1/(1 − ρ_s)) + ρ_s/(1 − ρ_s), ρ_s = s·(1 − ε_2)",
            "1/ε_e = 1/ε_1 + 1/ε_2 − 1 (mirror, s = 1)",
            "1/ε_e = 1/ε_1 + a·(1/ε_2 − 1) (matt, s = 0)",
            "a = A_1/A_2: 1 (plates), D_1/D_2 (cylinders), (D_1/D_2)² (spheres)",
            "A_1 = A (plates), A_1 = π·D_1·L (cylinders), A_1 = π·D_1² (spheres)",
        ),
        assumptions=(
            "Both surfaces are grey, send out radiation evenly in all directions and have one temperature each.",
            "Cylinders and spheres are concentric; the cylinders are long.",
        ),
        limitations=(
            "How the inner body reflects does not matter, nor does the kind of reflection between plates.",
            (
                "Whether a surface is a mirror depends on its roughness against the wavelength, some 10 µm at room "
                "temperature: polished metal is one, paint is not."
            ),
            "Gas between the surfaces and supports carry heat as well.",
        ),
        sources=(
            MIRRORS,
            MIXED,
        ),
        related=(
            "mechanical/H-4003",
            "mechanical/H-4103",
            "mechanical/H-9001",
            "mechanical/H-9008",
        ),
        formula=_formula,
    )
)
