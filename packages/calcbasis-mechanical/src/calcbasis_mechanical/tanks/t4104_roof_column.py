"""mechanical/T-4104 — column under a supported cone roof (API 650, 5.10.3.3 and 5.10.4.7)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..steel.g2101_aisc_flexural_buckling import critical_stress
from ..steel.g2105_aisc_slender_element_column import AISC_E7
from ._common import GRAVITY, OTHER_EDITIONS, api650, positive

CALC_ID = "mechanical/T-4104"
SAFETY = 1.67
SLENDER = 180.0


def _formula(v, ctx):
    area, length = v["area"], v["length"]
    load = v["roof_load"] + area / 1e4 * 7850.0 * length * GRAVITY / 1000.0
    slender = v["length_factor"] * length * 1000.0 / v["radius_of_gyration"]
    limit_use = length * 1000.0 / v["radius_of_gyration"] / SLENDER
    if limit_use > 1.0 + 1e-9:
        ctx.warn("too_slender", "L/r_c is above 180, the limit of API 650, 5.10.3.3 for columns.")
    _, stress, _ = critical_stress(v["yield_strength"], v["elastic_modulus"], slender)
    capacity = stress * area * 100.0 / SAFETY / 1000.0
    use = 100.0 * load / capacity
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn("column_overloaded", "The column can buckle under its load.")
    result = {
        "utilization": use,
        "column_load": load,
        "column_capacity": capacity,
        "slenderness": slender,
        "critical_stress": stress,
        "smallest_radius": length * 1000.0 / SLENDER,
    }
    if v["bearing_pressure"] is not None:
        result["base_area"] = load / v["bearing_pressure"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="API 650 column of a supported cone roof",
        version="1.1.0",
        summary="Buckling strength and slenderness limit of a column that carries the roof of a storage tank, with the area that spreads its load on the ground.",
        keywords=(
            "tank roof column design",
            "API 650 column slenderness 180",
            "supported cone roof column buckling",
            "center column storage tank",
            "储罐中心柱",
            "罐顶支柱稳定",
            "支承式锥顶支柱",
        ),
        inputs=(
            positive("roof_load", "Load on the column top, from girders or rafters.", "kN", "P_r"),
            positive("length", "Free length of the column.", "m", "L"),
            positive("area", "Cross-section of the column, less corrosion.", "cm**2", "A"),
            positive("radius_of_gyration", "Least radius of gyration.", "mm", "r_c"),
            Param(
                "length_factor",
                "Effective length factor for buckling.",
                unit="1",
                symbol="K",
                default=1.0,
                default_reason="held sideways at both ends",
                hard_min=0.5,
                hard_max=2.5,
            ),
            positive("yield_strength", "Minimum yield strength of the column.", "MPa", "F_y"),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=200000.0,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("bearing_pressure", "Allowable pressure on the ground.", "kPa", "q_a", required=False),
        ),
        outputs=(
            Output("utilization", "Load over allowable load.", "percent", "η"),
            Output("column_load", "Load at the foot, with the weight of the column.", "kN", "P"),
            Output("column_capacity", "Allowable load.", "kN", "P_a"),
            Output("slenderness", "Slenderness for buckling.", "1", "λ"),
            Output("critical_stress", "Buckling stress.", "MPa", "F_cr"),
            Output("smallest_radius", "Least radius of gyration that API 650 allows.", "mm", "r_min"),
            Output("base_area", "Area that has to spread the load on the ground.", "m**2", "A_b"),
        ),
        formulas=(
            "P = P_r + 7850·A·L·g",
            "λ = K·L/r_c, L/r_c ≤ 180, r_min = L/180",
            "F_e = π²·E/λ²; F_cr = 0.658^(F_y/F_e)·F_y for F_y/F_e ≤ 2.25, otherwise 0.877·F_e",
            "P_a = F_cr·A/1.67, η = P/P_a, A_b = P/q_a",
        ),
        assumptions=(
            "Steel column (7850 kg/m³) with the load in its axis. The whole weight of the column counts for buckling, on the safe side.",
            "The column is held sideways at the roof and by the guide at the bottom.",
        ),
        limitations=(
            OTHER_EDITIONS,
            "API 650 refers to AISC 360 for the strength. Thin walls that buckle by themselves are not covered; see mechanical/G-2105.",
            "Check a centre column for even and for uneven snow (5.10.4.10).",
            "Load spreading plates need at least 12 mm and their own bending check; the wear plate needs 6 mm.",
            "Moving liquid, mixers and earthquakes push the column sideways. That is not included.",
        ),
        sources=(
            api650(
                "5.10.3.3, 5.10.4.7 and 5.10.4.10", "Slenderness limit of 180, load spreading at the foot, snow cases."
            ),
            AISC_E7,
        ),
        related=("mechanical/T-4103", "mechanical/T-4207", "mechanical/G-2101", "mechanical/G-2105"),
        formula=_formula,
    )
)
