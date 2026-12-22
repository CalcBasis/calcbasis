"""mechanical/L-6102 — effective seismic weight, ASCE 7-02 9.5.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6102"

SNOW_LIMIT = 1.44  # kN/m², 30 lb/ft²


def _formula(v, ctx):
    warn_edition(ctx)
    partition = max(v["partition_load"], 0.48) * v["partition_area"]
    snow = 0.2 * v["flat_roof_snow"] * v["roof_area"] if v["flat_roof_snow"] > SNOW_LIMIT else 0.0
    storage = 0.25 * v["storage_live_load"]
    if 0.0 < v["flat_roof_snow"] <= SNOW_LIMIT:
        ctx.warn("snow_left_out", "The flat roof snow load is not above 1.44 kN/m², so snow does not count.")
    return {
        "seismic_weight": v["dead_load"] + storage + partition + v["equipment_weight"] + snow,
        "storage_part": storage,
        "partition_part": partition,
        "snow_part": snow,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective seismic weight W (ASCE 7-02)",
        version="1.0.0",
        summary="Effective seismic weight of a building or of one level to ASCE 7-02: dead load, a quarter of the storage live load, partitions, permanent equipment and a fifth of a heavy snow load.",
        keywords=(
            "ASCE 7-02",
            "effective seismic weight",
            "seismic mass",
            "25 % storage live load",
            "partition weight 10 psf",
            "20 % snow load",
            "operating weight of equipment",
            "美标地震",
            "有效地震重量",
            "地震质量",
        ),
        inputs=(
            Param(
                "dead_load",
                "Total dead load, without partitions and equipment given below.",
                unit="kN",
                symbol="D",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "storage_live_load",
                "Floor live load of storage areas; public garages and open parking do not count.",
                unit="kN",
                symbol="L_s",
                default=0.0,
                default_reason="No storage areas.",
                hard_min=0.0,
            ),
            Param(
                "partition_area",
                "Floor area designed with an allowance for partitions.",
                unit="m^2",
                symbol="A_p",
                default=0.0,
                default_reason="No partition allowance.",
                hard_min=0.0,
            ),
            Param(
                "partition_load",
                "Actual partition weight per floor area; at least 0.48 kN/m² counts.",
                unit="kPa",
                symbol="g_p",
                default=0.48,
                default_reason="Minimum of 9.5.3 (10 lb/ft²).",
                hard_min=0.0,
            ),
            Param(
                "equipment_weight",
                "Operating weight of permanent equipment.",
                unit="kN",
                symbol="W_e",
                default=0.0,
                default_reason="No permanent equipment.",
                hard_min=0.0,
            ),
            Param(
                "flat_roof_snow",
                "Flat roof snow load (mechanical/L-5002).",
                unit="kPa",
                symbol="p_f",
                default=0.0,
                default_reason="No snow.",
                hard_min=0.0,
            ),
            Param(
                "roof_area",
                "Roof area with that snow load.",
                unit="m^2",
                symbol="A_r",
                default=0.0,
                default_reason="No snow.",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("seismic_weight", "Effective seismic weight.", "kN", "W"),
            Output("storage_part", "Part from storage live load.", "kN", "W_s"),
            Output("partition_part", "Part from partitions.", "kN", "W_p"),
            Output("snow_part", "Part from snow.", "kN", "W_sn"),
        ),
        formulas=(
            "W = D + 0.25 L_s + max(g_p, 0.48 kN/m²) A_p + W_e + W_sn",
            "W_sn = 0.2 p_f A_r when p_f > 1.44 kN/m², otherwise 0",
        ),
        assumptions=("The same rule gives the weight of one level, with the loads of that level.",),
        limitations=(
            "A quarter of the storage load is a minimum; stores that are always full deserve more.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.3", "Components of the effective seismic weight."),),
        related=(
            "mechanical/L-6104",
            "mechanical/L-6106",
            "mechanical/L-5002",
        ),
        formula=_formula,
    )
)
