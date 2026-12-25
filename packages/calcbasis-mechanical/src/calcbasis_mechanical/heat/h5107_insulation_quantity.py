"""mechanical/H-5107 — quantities of insulation and cladding."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error
from ._insulation import THICKNESS

CALC_ID = "mechanical/H-5107"


GEOMETRY = own(
    "Volume and surface of a covered cylinder with heads",
    "Exact geometry of cylinder, spheroid, sphere and disc.",
)


def _heads(shape, radius, s):
    """Volume, outer area and bare area of the cover of two heads."""
    a = radius + s
    if shape == "none":
        return 0.0, 0.0, 0.0
    if shape == "flat":
        return 2.0 * math.pi * a * a * s, 2.0 * math.pi * a * (a + 2.0 * s), 2.0 * math.pi * radius**2
    if shape == "hemispherical":
        return 4.0 / 3.0 * math.pi * (a**3 - radius**3), 4.0 * math.pi * a * a, 4.0 * math.pi * radius**2

    def area(r, depth):
        e = math.sqrt(1.0 - (depth / r) ** 2)
        return 2.0 * math.pi * r * r * (1.0 + (1.0 - e * e) / e * math.atanh(e))

    depth = radius / 2.0
    return 4.0 / 3.0 * math.pi * (a * a * (depth + s) - radius**2 * depth), area(a, depth + s), area(radius, depth)


def _formula(v, ctx):
    radius, s, length = v["diameter"] / 2000.0, v["insulation_thickness"] / 1000.0, v["length"] / 1000.0
    if s > 1e4 * radius:
        raise scope_error(CALC_ID, "the insulation is far thicker than the vessel.", "Check the sizes.")
    a = radius + s
    volume, area, bare = _heads(v["head"], radius, s)
    volume += math.pi * s * (radius + a) * length
    area += 2.0 * math.pi * a * length
    more = 1.0 + v["waste"]
    out = {
        "insulation_volume": volume,
        "cladding_area": area,
        "order_volume": volume * more,
        "order_area": area * more,
        "surface_covered": bare + 2.0 * math.pi * radius * length,
    }
    if v["insulation_density"] is not None:
        out["insulation_mass"] = volume * v["insulation_density"]
    if v["cladding_thickness"] is not None and v["cladding_density"] is not None:
        out["cladding_mass"] = area * v["cladding_thickness"] / 1000.0 * v["cladding_density"]
    if "insulation_mass" in out and "cladding_mass" in out:
        out["added_mass"] = out["insulation_mass"] + out["cladding_mass"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Quantity of insulation and cladding for vessels and pipes",
        version="1.0.0",
        summary=(
            "Volume and mass of the insulation, area and mass of the cladding and the quantity to order with "
            "waste, for a pipe, a shell alone or a vessel with two heads."
        ),
        keywords=(
            "insulation quantity take-off",
            "insulation volume vessel heads",
            "cladding area vessel",
            "jacketing area pipe",
            "insulation area with heads",
            "保温材料用量",
            "保温工程量",
            "保护层面积",
            "保温层体积",
            "保温棉方量",
        ),
        inputs=(
            positive("diameter", "Outer diameter of the bare shell or pipe.", "mm", "D"),
            positive("length", "Length of the cylinder.", "mm", "L"),
            Param(
                "head",
                "Shape of both heads; none for a pipe.",
                kind="choice",
                choices=("none", "flat", "ellipsoidal", "hemispherical"),
            ),
            THICKNESS,
            positive("insulation_density", "Density of the insulation.", "kg/m**3", "ρ", required=False),
            positive("cladding_thickness", "Thickness of the cladding.", "mm", "s_c", required=False),
            positive("cladding_density", "Density of the cladding.", "kg/m**3", "ρ_c", required=False),
            Param(
                "waste",
                "Allowance for cuts, laps and waste on the net quantity.",
                unit="1",
                symbol="w",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="net quantities",
            ),
        ),
        outputs=(
            Output("insulation_volume", "Net volume of the insulation.", "m**3", "V"),
            Output("cladding_area", "Net area of the cladding.", "m**2", "A"),
            Output("order_volume", "Volume with waste.", "m**3", "V_w"),
            Output("order_area", "Area with waste.", "m**2", "A_w"),
            Output("insulation_mass", "Net mass of the insulation.", "kg", "m"),
            Output("cladding_mass", "Net mass of the cladding.", "kg", "m_c"),
            Output("added_mass", "Mass of both on the vessel.", "kg", "m_t"),
            Output("surface_covered", "Bare surface that is insulated.", "m**2", "A_i"),
        ),
        formulas=(
            "a = D/2 + s; shell: V_1 = π·(a² − D²/4)·L, A_1 = 2·π·a·L",
            (
                "ellipsoidal heads: V_2 = 4/3·π·(a²·(D/4 + s) − D³/16), A_2 = 2·π·a²·(1 + (1 − e²)/e·artanh e), e² = "
                "1 − ((D/4 + s)/a)²"
            ),
            "hemispherical heads: V_2 = 4/3·π·(a³ − D³/8), A_2 = 4·π·a²",
            "flat heads: V_2 = 2·π·a²·s, A_2 = 2·π·a² + 4·π·a·s",
            "V = V_1 + V_2, A = A_1 + A_2, V_w = V·(1 + w), A_w = A·(1 + w)",
            "m = ρ·V, m_c = ρ_c·s_c·A, m_t = m + m_c",
        ),
        assumptions=(
            (
                "Insulation of one thickness on shell and heads; on flat heads it reaches to the outer edge of that "
                "on the shell."
            ),
            "Ellipsoidal heads are half as deep as their radius (2:1) without a straight flange.",
        ),
        limitations=(
            "Nozzles, supports, flanges and pipe bends are not deducted or added.",
            (
                "Contracts and standards count quantities by rules of their own, often with factors for heads and "
                "fittings."
            ),
        ),
        sources=(GEOMETRY,),
        related=(
            "mechanical/H-5101",
            "mechanical/V-1018",
            "mechanical/P-806",
        ),
        formula=_formula,
    )
)
