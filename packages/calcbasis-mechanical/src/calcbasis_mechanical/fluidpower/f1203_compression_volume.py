"""mechanical/F-1203 — oil volume needed to raise the pressure in a closed volume."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import MECHANICS, Source, exactly_one, pressure
from ._oil import AALTO_FLOW, oil_modulus, positive

CALC_ID = "mechanical/F-1203"

NPTEL_ACCUMULATORS = Source(
    title="NPTEL lecture notes on hydraulics and pneumatics (course 112106175), Module 3, Lecture 29 (accumulators)",
    publisher="NPTEL (Indian Institutes of Technology)",
    license_status="method_cited",
    section="Example 1.5: pressure rise in a closed cylinder",
    url="https://archive.nptel.ac.in/content/storage2/courses/112106175/Module%203/Lecture%2029.pdf",
    note="Read for the relation Δp = K·ΔV/V and its worked example.",
)


def _formula(v, ctx):
    given = exactly_one(
        CALC_ID, v, ("pressure_change", "volume_change"), "Give the pressure rise, or the volume forced in."
    )
    volume, modulus = v["volume"], v["bulk_modulus"]
    if given == "pressure_change":
        rise = v["pressure_change"]
        added = volume * 1000.0 * rise / 10.0 / modulus
    else:
        added = v["volume_change"]
        rise = added / (volume * 1000.0) * modulus * 10.0
    return {
        "added_volume": added,
        "pressure_rise": rise,
        "relative_change": added / (volume * 1000.0),
        "hydraulic_capacity": volume * 100.0 / modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compression volume of hydraulic oil and pressure rise in a closed volume",
        version="1.0.0",
        summary=(
            "Volume of oil that has to be pumped into a filled cylinder, line or vessel to raise its pressure, "
            "ΔV = V·Δp/K, or the pressure rise that a given extra volume causes. The same volume is set free again "
            "when the pressure is let off."
        ),
        keywords=(
            "compressibility",
            "compression volume",
            "bulk modulus",
            "pressure rise",
            "trapped oil",
            "decompression",
            "hydraulic capacity",
            "oil compression",
            "压缩体积",
            "体积弹性模量",
            "油液压缩",
            "升压",
        ),
        inputs=(
            positive("volume", "Volume of oil under pressure: cylinder, lines and fittings.", "L", "V"),
            oil_modulus(
                "Effective bulk modulus of the oil in its container; mechanical/F-1204 and F-1205 give it with air "
                "and with the walls."
            ),
            pressure("pressure_change", "Pressure rise wanted. Give this or volume_change.", "Δp", required=False),
            positive(
                "volume_change",
                "Extra oil volume forced in. Give this or pressure_change.",
                "cm**3",
                "ΔV",
                required=False,
            ),
        ),
        outputs=(
            Output("added_volume", "Oil volume to add for the pressure rise.", "cm**3", "ΔV"),
            Output("pressure_rise", "Pressure rise.", "bar", "Δp"),
            Output("relative_change", "Volume change over the volume.", "1", "x_V"),
            Output("hydraulic_capacity", "Volume to add per bar.", "cm**3/bar", "C_H"),
        ),
        formulas=("ΔV = V·Δp/K", "Δp = K·ΔV/V", "x_V = ΔV/V", "C_H = V/K"),
        assumptions=(
            "Constant bulk modulus over the pressure step, and a change small against the volume.",
            "No leakage and no movement of a piston.",
        ),
        limitations=(
            "Free air makes the oil much softer at low pressure; use the effective modulus at the working pressure.",
        ),
        sources=(AALTO_FLOW, NPTEL_ACCUMULATORS, MECHANICS),
        related=("mechanical/F-1204", "mechanical/F-1205"),
        formula=_formula,
    )
)
