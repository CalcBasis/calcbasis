"""mechanical/Y-3301 — abrasive air jet: removal rate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NPTEL_ABRASIVE, scope_error

CALC_ID = "mechanical/Y-3301"


def _formula(v, ctx):
    grain = v["grain_size"]  # µm
    depth = grain * v["jet_speed"] * math.sqrt(v["abrasive_density"] / (6.0e9 * v["flow_strength"]))
    if depth > 0.25 * grain:
        raise scope_error(
            CALC_ID, "the dents would be deeper than a quarter of the grain.", "Check speed and strength."
        )
    if v["behaviour"] == "brittle":
        single = 2.0 / 3.0 * math.pi * (grain * depth) ** 1.5
    else:
        single = math.pi / 2.0 * grain * depth**2
    # g/min over kg/m³ times µm³ (1e-18 m³)
    impacts = v["abrasive_flow"] / 6.0e4 / (math.pi / 6.0 * grain**3 * 1.0e-18 * v["abrasive_density"])
    rate = impacts * single * 60.0e-9
    out = {"removal_rate": rate, "indent_depth": depth, "volume_per_grain": single, "impact_rate": impacts}
    if v["volume"] is not None:
        out["time"] = v["volume"] / rate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Abrasive air jet: removal rate",
        version="1.0.0",
        summary="Removal rate of an abrasive air jet on brittle or ductile work from the flow and speed of the abrasive, its density and the hardness of the work, with the depth of the dents and the time for a volume.",
        keywords=(
            "abrasive jet machining",
            "AJM",
            "removal rate",
            "brittle",
            "erosion",
            "磨料喷射加工",
            "去除率",
            "脆性材料",
            "微细喷砂",
        ),
        inputs=(
            Param(
                "behaviour",
                "How the work gives way: brittle (cracks out) or ductile (dents).",
                kind="choice",
                choices=("brittle", "ductile"),
            ),
            Param(
                "abrasive_flow",
                "Mass of abrasive per minute.",
                unit="g/min",
                symbol="m_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "jet_speed",
                "Speed of the grains at the work.",
                unit="m/s",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "abrasive_density",
                "Density of the grains.",
                unit="kg/m**3",
                symbol="ρ_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_strength",
                "Flow strength or hardness of the work.",
                unit="GPa",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "grain_size", "Diameter of the grains.", unit="um", symbol="d_g", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "volume",
                "Volume to remove, for the time.",
                unit="mm**3",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("removal_rate", "Volume removed per minute.", "mm**3/min", "Q"),
            Output("indent_depth", "Depth of the dent of one grain.", "um", "δ"),
            Output("volume_per_grain", "Volume removed by one grain.", "um**3", "V_g"),
            Output("impact_rate", "Grains that hit per second.", "1/s", "N"),
            Output("time", "Time for the volume.", "min", "t"),
        ),
        formulas=(
            "δ = d_g·v·√(ρ_g/(6·H))",
            "V_g = (2/3)·π·(d_g·δ)^1.5 (brittle), (π/2)·d_g·δ² (ductile)",
            "Q = N·V_g, N = 6·m_a/(π·d_g³·ρ_g)",
        ),
        assumptions=(
            "Hard round grains hit at a right angle and spend all their energy on the dent.",
            "Brittle work breaks out a half sphere as wide as the dent.",
        ),
        limitations=(
            "An upper estimate: real grains lose energy, bounce into each other and wear.",
            "The removal does not depend on the size of the grains in this model; in tests very fine grains remove less.",
        ),
        sources=(NPTEL_ABRASIVE,),
        related=(
            "mechanical/Y-3302",
            "mechanical/Y-3303",
            "mechanical/Y-3306",
        ),
        formula=_formula,
    )
)
