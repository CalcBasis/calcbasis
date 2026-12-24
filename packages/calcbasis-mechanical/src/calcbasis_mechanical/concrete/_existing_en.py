"""Shared parts of the calculations for existing concrete members to Annex A of EN 1998-3."""

from __future__ import annotations

import math

from calcbasis import CalcError, Param, Source

from ..foundations._gb import not_negative, positive

GAMMA_C, GAMMA_S = 1.5, 1.15  # 5.2.4 (3) of EN 1998-1
CONFIDENCE = {"KL1": 1.35, "KL2": 1.20, "KL3": 1.00}  # Table 3.1
SCOPE_EXISTING = (
    "For existing buildings, to EN 1998-3. These are mean strengths and mean capacities with their own factors, "
    "so do not mix them with the design strengths of new members."
)


def en1998_3(section: str, note: str) -> Source:
    return Source(
        title="EN 1998-3:2005, Eurocode 8: Design of structures for earthquake resistance — Part 3: Assessment and "
        "retrofitting of buildings",
        publisher="CEN",
        license_status="method_cited",
        section=section,
        note=note
        + " Recommended values; a National Annex may set others. Read from a public PDF copy of the 2005 text "
        "with the corrigendum of March 2010.",
    )


ELEMENT = Param(
    "element",
    "primary: counted for the earthquake forces. secondary: only follows the movement.",
    kind="choice",
    choices=("primary", "secondary"),
)
MEAN_CONCRETE = positive(
    "concrete_strength", "Mean cylinder strength of the concrete from tests or records.", "MPa", "f_cm"
)
MEAN_STEEL = positive("yield_strength", "Mean yield strength of the long bars.", "MPa", "f_ym")
KNOWLEDGE = Param(
    "knowledge",
    "How well the building is known, Table 3.1: KL1 limited, KL2 normal, KL3 full.",
    kind="choice",
    choices=("KL1", "KL2", "KL3"),
)
HOOPS = (
    positive("hoop_strength", "Mean yield strength of the links.", "MPa", "f_ywm"),
    positive(
        "hoop_area", "Area of all link legs at one level that run in the direction of the shear.", "mm**2", "A_sx"
    ),
    positive("hoop_spacing", "Distance between the links along the member.", "mm", "s_h"),
    positive("core_width", "Width of the core, to the middle of the links.", "mm", "b_0"),
    positive("core_height", "Height of the core, to the middle of the links.", "mm", "h_0"),
    not_negative(
        "bar_gaps",
        "Sum of the squares of the distances between neighbouring long bars that a link corner or a tie holds, all round.",
        "mm**2",
        "Σb_i²",
    ),
)


def confinement(v, width: float, calc_id: str) -> tuple[float, float]:
    """α of Expression (A.2) and ρ_sx."""
    if v["core_width"] >= width or v["core_height"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{calc_id}: the core must be smaller than the section.",
            hint="core_width and core_height run to the middle of the links.",
        )
    core, tall, space = v["core_width"], v["core_height"], v["hoop_spacing"]
    held = (
        max(1.0 - space / (2.0 * core), 0.0)
        * max(1.0 - space / (2.0 * tall), 0.0)
        * max(1.0 - v["bar_gaps"] / (6.0 * core * tall), 0.0)
    )
    return held, v["hoop_area"] / (width * space)


def yield_rotation(wall: bool, bend: float, span: float, shift: float, height: float, bar: float, fy: float, fc: float):
    """Bending, shear and slip parts of θ_y, Expressions (A.10b) and (A.11b). bend in 1/mm, lengths in mm."""
    return (
        bend * (span + shift) / 3.0,
        0.0013 if wall else 0.0014 * (1.0 + 1.5 * height / span),
        bend * bar * fy / (8.0 * math.sqrt(fc)),
    )


def rotation_powers(force: float, pressed: float, pulled: float, fc: float, slim: float, hoops: float, cross: float):
    """The right sides of Expressions (A.1) and (A.3) before 1/γ_el, for ν, ω', ω, f_c, L_V/h, α·ρ_sx·f_yw/f_c and ρ_d."""
    share = max(0.01, pressed) / max(0.01, pulled)
    long = min(9.0, slim) ** 0.35 * 25.0**hoops
    return (
        0.016 * 0.3**force * (share * fc) ** 0.225 * long * 1.25 ** (100.0 * cross),
        0.0145 * 0.25**force * share**0.3 * fc**0.2 * long * 1.275 ** (100.0 * cross),
    )
