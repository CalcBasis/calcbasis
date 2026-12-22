"""mechanical/M-3104 — contamination factor of a grease-lubricated rolling bearing."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import optional

CALC_ID = "mechanical/M-3104"
DG03 = Source(
    title="Harris, T.; Rumbarger, J. H.; Butterfield, C. P.: Wind Turbine Design Guideline DG03 (NREL/TP-500-42362)",
    publisher="National Renewable Energy Laboratory, 2009",
    license_status="public_domain",
    section="4.5.3, equation 25 and table 7",
    url="https://digital.library.unt.edu/ark:/67531/metadc929141/",
    note="Formula and constants of ISO 281:2007 for grease, which itself was not read. Equation 25 contains the number 0.173, "
    "which is κ^0.68 for the κ = 0.076 of that guide, besides κ^0.68 itself. It is left out here.",
)
# level -> (c_1, c_2 below 500 mm, c_2 from 500 mm)
LEVELS = {
    "high_cleanliness": (0.0864, 0.6796, 0.6796),
    "normal_cleanliness": (0.0432, 1.141, 1.141),
    "slight_to_typical_contamination": (0.0177, 1.887, 1.677),
    "severe_contamination": (0.0115, 2.662, 2.662),
    "very_severe_contamination": (0.00617, 4.06, 4.06),
}


def contamination_factor(level: str, kappa: float, mean: float) -> tuple[float, float]:
    c_1, small, large = LEVELS[level]
    film = min(1.0, c_1 * min(kappa, 4.0) ** 0.68 * mean**0.55)
    return film, film * (1.0 - (small if mean < 500.0 else large) / mean ** (1.0 / 3.0))


def _formula(v, ctx):
    kappa, mean = v["viscosity_ratio"], v["mean_diameter"]
    film, factor = contamination_factor(v["cleanliness"], kappa, mean)
    if factor <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a bearing of {mean:g} mm is too small for the constants of {v['cleanliness']}.",
            hint="Take e_C = 0 in the life calculation: dirt then sets the life, not fatigue. Seal the bearing better.",
        )
    out = {"contamination_factor": factor, "film_part": film, "size_part": factor / film}
    if v["fatigue_limit"] is not None and v["equivalent_load"] is not None:
        out["clean_ratio"] = factor * v["fatigue_limit"] / v["equivalent_load"]
    elif v["fatigue_limit"] is not None or v["equivalent_load"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: only one of fatigue_limit and equivalent_load is given.",
            hint="Give both to get e_C·C_u/P, or neither.",
        )
    if "contamination" in v["cleanliness"]:
        ctx.warn(
            "dirt_in_grease", "Hard particles dent the raceways. Better seals gain more life than a larger bearing."
        )
    if not 0.1 <= kappa <= 4.0:
        ctx.warn("kappa_out_of_range", "The formula goes with κ from 0.1 to 4. A higher κ counts as 4.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Contamination factor of a greased rolling bearing",
        version="1.0.0",
        summary="Contamination factor e_C of a grease-lubricated rolling bearing from cleanliness, viscosity ratio and size, for the "
        "modified rating life.",
        keywords=(
            "contamination factor",
            "eC bearing",
            "eta c factor",
            "grease contamination bearing life",
            "cleanliness bearing life",
            "污染系数",
            "轴承清洁度",
            "润滑脂污染",
            "eC 系数",
        ),
        inputs=(
            Param(
                "cleanliness",
                "high: greased and sealed at the maker, clean mounting. normal: sealed for life with shields. "
                "slight_to_typical: usual housing seals, some wear particles. severe: poor seals, dirty place. "
                "very_severe: dirt gets in freely.",
                kind="choice",
                choices=tuple(LEVELS),
            ),
            Param(
                "viscosity_ratio",
                "Viscosity ratio with the base oil of the grease, from mechanical/M-3103.",
                symbol="κ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("mean_diameter", "Mean diameter of the bearing, (d + D)/2.", "mm", "d_m"),
            optional("fatigue_limit", "Fatigue load limit.", "kN", "C_u"),
            optional("equivalent_load", "Dynamic equivalent load.", "kN", "P"),
        ),
        outputs=(
            Output("contamination_factor", "Contamination factor.", "1", "e_C"),
            Output("film_part", "Part from film and size, at most 1.", "1", "a"),
            Output("size_part", "Part from the size of the particles.", "1", "b"),
            Output("clean_ratio", "e_C·C_u/P for the modified life.", "1", "x_C"),
        ),
        formulas=(
            "e_C = a·b, a = c_1·κ^0.68·d_m^0.55 ≤ 1, b = 1 − c_2/d_m^(1/3)",
            "high cleanliness: c_1 = 0.0864, c_2 = 0.6796; normal: 0.0432, 1.141",
            "slight to typical: c_1 = 0.0177, c_2 = 1.887 (d_m < 500 mm) or 1.677",
            "severe: c_1 = 0.0115, c_2 = 2.662; very severe: c_1 = 0.00617, c_2 = 4.06",
            "x_C = e_C·C_u/P",
        ),
        assumptions=(
            "Grease lubrication. The level of dirt stays the same over the whole life.",
            "d_m in mm. κ counts up to 4.",
        ),
        limitations=(
            "Oil lubrication with filters has other constants and is not covered.",
            "The choice of the level is a judgement; one step changes the factor by about two.",
            "Water in the grease shortens the life too and is not contained.",
        ),
        sources=(DG03,),
        related=("mechanical/M-3102", "mechanical/M-3103", "mechanical/M-3105"),
        formula=_formula,
    )
)
