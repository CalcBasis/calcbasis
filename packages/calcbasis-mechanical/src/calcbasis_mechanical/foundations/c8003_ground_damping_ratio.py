"""mechanical/C-8003 — Damping ratio of a machine foundation on natural ground (GB 50040)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive, zero
from ._machine import SCOPE, embedment

CALC_ID = "mechanical/C-8003"


def _formula(v, ctx):
    area = v["base_area"]
    mass_ratio = v["mass"] / (v["soil_density"] * area * math.sqrt(area))
    plain = (0.16 if v["soil"] == "clay" else 0.11) / math.sqrt(mass_ratio)
    ratio = embedment(v["embedment_depth"], area)
    vertical = (1.0 + ratio) * plain
    other = (1.0 + 2.0 * ratio) * 0.5 * plain
    if max(vertical, other) >= 1.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the damping comes out at or above critical. The block is too light for its base.",
            hint="Check mass and base_area.",
        )
    return {
        "vertical_damping": vertical,
        "coupled_damping": other,
        "torsional_damping": other,
        "mass_ratio": mass_ratio,
        "embedment_ratio": ratio,
        "vertical_factor": 1.0 + ratio,
        "other_factor": 1.0 + 2.0 * ratio,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Damping ratio of a machine foundation on natural ground (GB 50040)",
        version="1.0.0",
        summary="Damping ratios of a block on natural ground for vertical, coupled sliding and rocking, and twisting vibration, from its mass and base area, to GB 50040-2020, 3.4.9 and 3.4.10.",
        keywords=(
            "machine foundation",
            "damping ratio",
            "soil damping",
            "mass ratio",
            "embedment",
            "动力机器基础",
            "阻尼比",
            "地基阻尼比",
            "基组质量比",
            "竖向阻尼比",
            "水平回转",
            "扭转阻尼",
            "基础埋深",
            "GB 50040",
        ),
        inputs=(
            positive("mass", "Mass of the block with the machine and the soil on the base (C-8007).", "t", "m"),
            positive("base_area", "Area of the base.", "m**2", "A"),
            positive("soil_density", "Density of the soil below the base.", "t/m**3", "ρ"),
            Param("soil", "Kind of soil below the base.", kind="choice", choices=("clay", "silt_or_sand")),
            zero(
                "embedment_depth",
                "Depth of the base below the ground, with backfill on all sides.",
                "m",
                "h_t",
                "embedment is left out, on the safe side",
            ),
        ),
        outputs=(
            Output("vertical_damping", "Damping ratio of the vertical vibration.", "1", "ζ_z"),
            Output(
                "coupled_damping",
                "Damping ratio of the first and of the second mode of sliding with rocking.",
                "1",
                "ζ_h",
            ),
            Output("torsional_damping", "Damping ratio of the twisting vibration.", "1", "ζ_ψ"),
            Output("mass_ratio", "Mass ratio.", "1", "m_r"),
            Output("embedment_ratio", "Embedment ratio used.", "1", "δ_d"),
            Output("vertical_factor", "Factor of embedment on the vertical damping.", "1", "β_z"),
            Output("other_factor", "Factor of embedment on the other damping ratios.", "1", "β"),
        ),
        formulas=(
            "m_r = m/(ρ·A·√A)",
            "clay: ζ_z = β_z·0.16/√m_r",
            "silt or sand: ζ_z = β_z·0.11/√m_r",
            "ζ_h = ζ_ψ = β·0.5·(ζ_z/β_z)",
            "δ_d = h_t/√A ≤ 0.6, β_z = 1 + δ_d, β = 1 + 2·δ_d",
        ),
        assumptions=(
            "The two modes of sliding with rocking have the same damping ratio in the standard.",
            "The block lies on natural ground.",
        ),
        limitations=(
            SCOPE,
            "The standard prefers values measured on site to GB/T 50269.",
            "For piles the factors differ (3.4.21 of the standard).",
            "Elastic half-space theory gives larger values (C-8111).",
        ),
        sources=(gb50040("3.4.9, 3.4.10", "Damping ratios of natural ground and the effect of embedment."),),
        related=(
            "mechanical/C-8002",
            "mechanical/C-8007",
            "mechanical/C-8101",
            "mechanical/C-8111",
        ),
        formula=_formula,
    )
)
