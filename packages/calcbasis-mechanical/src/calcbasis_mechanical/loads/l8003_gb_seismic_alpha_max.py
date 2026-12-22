"""mechanical/L-8003 — maximum horizontal seismic influence coefficient αmax, GB 55002-2021 Table 4.2.2-1."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_seismic_sources import GB_55002_42

CALC_ID = "mechanical/L-8003"

ACCELERATIONS = ("0.05g", "0.10g", "0.15g", "0.20g", "0.30g", "0.40g")
INTENSITY = {"0.05g": 6, "0.10g": 7, "0.15g": 7, "0.20g": 8, "0.30g": 8, "0.40g": 9}
LEVELS = ("frequent", "fortification", "rare")
ALPHA_MAX = {
    "frequent": (0.04, 0.08, 0.12, 0.16, 0.24, 0.32),
    "fortification": (0.12, 0.23, 0.34, 0.45, 0.68, 0.90),
    "rare": (0.28, 0.50, 0.72, 0.90, 1.20, 1.40),
}

ACCELERATION_PARAM = Param(
    "design_acceleration",
    "Design basic seismic acceleration of the site: 0.05g (intensity 6), 0.10g or 0.15g (7), 0.20g or "
    "0.30g (8), 0.40g (9).",
    kind="choice",
    choices=ACCELERATIONS,
)
LEVEL_PARAM = Param(
    "earthquake_level",
    "Earthquake level: frequent (minor, for strength checks), fortification (design earthquake) or rare "
    "(major, for deformation checks).",
    kind="choice",
    choices=LEVELS,
    default="frequent",
    default_reason="the frequent earthquake is the level of the ordinary member strength check",
)


def alpha_max(acceleration: str, level: str) -> float:
    return ALPHA_MAX[level][ACCELERATIONS.index(acceleration)]


def _formula(v, ctx):
    acc, level = v["design_acceleration"], v["earthquake_level"]
    return {"alpha_max": alpha_max(acc, level), "intensity": float(INTENSITY[acc])}


register(
    Calculation(
        id=CALC_ID,
        name="Maximum horizontal seismic influence coefficient αmax (GB 55002)",
        version="1.0.0",
        summary=(
            "Maximum value αmax of the horizontal seismic influence coefficient from the design basic "
            "seismic acceleration (intensity 6 to 9) and the earthquake level (frequent, fortification or "
            "rare), by GB 55002-2021 Table 4.2.2-1, which replaces GB 50011 Table 5.1.4-1. The values are "
            "minimums; a site safety evaluation may give higher ones."
        ),
        keywords=(
            "GB 55002",
            "GB 50011",
            "seismic influence coefficient",
            "alpha max",
            "maximum seismic coefficient",
            "frequent earthquake",
            "rare earthquake",
            "地震影响系数最大值",
            "αmax",
            "多遇地震",
            "设防地震",
            "罕遇地震",
            "设防烈度",
            "抗震",
        ),
        inputs=(ACCELERATION_PARAM, LEVEL_PARAM),
        outputs=(
            Output("alpha_max", "Maximum horizontal seismic influence coefficient (least value).", "1", "α_max"),
            Output("intensity", "Seismic fortification intensity of the acceleration.", "1", "I", intermediate=True),
        ),
        formulas=(
            "α_max = 0.04, 0.08, 0.12, 0.16, 0.24, 0.32 (frequent; 0.05g to 0.40g)",
            "α_max = 0.12, 0.23, 0.34, 0.45, 0.68, 0.90 (fortification)",
            "α_max = 0.28, 0.50, 0.72, 0.90, 1.20, 1.40 (rare)",
        ),
        assumptions=("Damping ratio 0.05; the damping adjustment is applied on the curve in mechanical/L-8005.",),
        limitations=(
            "The design basic acceleration of a town comes from GB 18306 or the town list of GB 50011 "
            "appendix A; it is an input here.",
            "Where a site safety evaluation gives a larger value it governs; this returns the code minimum.",
        ),
        sources=(GB_55002_42,),
        related=("mechanical/L-8004", "mechanical/L-8005", "mechanical/L-8101"),
        formula=_formula,
    )
)
