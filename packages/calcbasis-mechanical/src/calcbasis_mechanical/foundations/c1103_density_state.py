"""mechanical/C-1103 — Density of sand and gravel from blow counts (GB 50007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE, gb50007

CALC_ID = "mechanical/C-1103"
LIMITS = {"sand": (10.0, 15.0, 30.0), "gravel": (5.0, 10.0, 20.0)}


def _formula(v, ctx):
    limits = LIMITS[v["soil"]]
    n = v["blow_count"]
    place = sum(n > limit for limit in limits)
    result = {"density": 1.0 + place, "lower_bound": 0.0 if place == 0 else limits[place - 1]}
    if place < 3:
        result["upper_bound"] = limits[place]
    if place == 0:
        ctx.warn("loose", "Loose ground settles easily and, below the water table, sand can liquefy in an earthquake.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Density of sand and gravel from blow counts (GB 50007)",
        version="1.0.0",
        summary="Loose, slightly dense, medium dense or dense from the blow count of the standard penetration test in sand or of the heavy cone in gravel, after GB 50007.",
        keywords=(
            "砂土密实度 标贯击数",
            "relative density",
            "standard penetration test",
            "dynamic probing",
            "SPT blow count",
            "N63.5",
            "砂土密实度",
            "碎石土密实度",
            "标准贯入",
            "重型动力触探",
            "GB 50007",
        ),
        inputs=(
            Param(
                "soil",
                "sand with the standard penetration test, or gravel with the heavy cone of 63.5 kg.",
                kind="choice",
                choices=("sand", "gravel"),
            ),
            Param(
                "blow_count",
                "Mean blow count: sand as measured (N), gravel after all corrections (N63.5).",
                symbol="N",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("density", "Density: 1 loose, 2 slightly dense, 3 medium dense, 4 dense.", "1", "K_d"),
            Output("lower_bound", "The blow count is above this limit of the class.", "1", "N_1"),
            Output("upper_bound", "Highest blow count of the class. Dense ground has none.", "1", "N_2"),
        ),
        formulas=(
            "sand: limits of N at 10, 15 and 30",
            "gravel: limits of N63.5 at 5, 10 and 20",
            "K_d = 1 + number of limits below N",
        ),
        assumptions=("The count on a limit belongs to the looser class.",),
        limitations=(
            SCOPE,
            "The gravel table holds for a mean grain size up to 50 mm and grains up to 100 mm. Coarser ground is judged by Appendix B of the code.",
            "The names differ from those of other codes. The American terms start at other counts.",
        ),
        sources=(gb50007("4.1.6 and 4.1.8, Tables 4.1.6 and 4.1.8", "Density classes of gravel and sand."),),
        related=(
            "mechanical/C-1203",
            "mechanical/C-1202",
            "mechanical/C-2501",
        ),
        formula=_formula,
    )
)
