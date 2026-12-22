"""mechanical/L-5113 — bulk weight density of snow and snow depth, EN 1991-1-3 Annex E."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._en_snow import en1991_1_3

CALC_ID = "mechanical/L-5113"
DENSITY = {"fresh": (1.0, 1.0), "settled": (2.0, 2.0), "old": (2.5, 3.5), "wet": (4.0, 4.0)}


def _formula(v, ctx):
    lo, hi = DENSITY[v["snow_type"]]
    gamma = v["density"]
    if gamma is None:
        gamma = (lo + hi) / 2.0
        if lo != hi:
            ctx.warn("range", f"Old snow ranges {lo:g} to {hi:g} kN/m³; the mean {gamma:g} is used.")
    elif not lo <= gamma <= hi:
        raise CalcError("out_of_scope", f"{CALC_ID}: {v['snow_type']} snow is {lo:g} to {hi:g} kN/m³ in Table E.1.",
                        hint="Pick the snow type that fits the density, or leave density empty.")  # fmt: skip
    out = {"density": gamma}
    if v["snow_load"] is not None:
        out["snow_depth"] = v["snow_load"] / gamma
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bulk weight density of snow and snow depth (EN 1991-1-3)",
        version="1.0.0",
        summary=(
            "Indicative mean bulk weight density of snow on the ground by age (fresh 1.0, settled 2.0, old 2.5 to "
            "3.5, wet 4.0 kN/m³, EN 1991-1-3 Table E.1) and the snow depth d = s/γ for a given load."
        ),
        keywords=(
            "EN 1991-1-3",
            "snow density",
            "bulk weight density",
            "snow depth",
            "雪的重度",
            "积雪深度",
            "雪密度",
        ),  # fmt: skip
        inputs=(
            Param("snow_type", "fresh, settled, old or wet.", kind="choice", choices=tuple(DENSITY)),
            Param(
                "density",
                "Chosen density within the range (old snow).",
                unit="kN/m^3",
                symbol="γ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "snow_load",
                "Snow load to convert into a depth.",
                unit="kN/m^2",
                symbol="s",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("density", "Bulk weight density.", "kN/m^3", "γ"),
            Output("snow_depth", "Depth of snow for the load.", "m", "d"),
        ),
        formulas=("γ: fresh 1.0, settled 2.0, old 2.5–3.5, wet 4.0 kN/m³", "d = s/γ"),
        assumptions=("Indicative mean values (informative annex).",),
        limitations=("Drift calculations use the fixed densities of 5.3.6, 6.2 (2 kN/m³) and 6.3 (3 kN/m³).",),
        sources=(
            en1991_1_3(
                "Annex E, Table E.1",
                "Mean bulk weight density: fresh 1.0, settled (hours or days) 2.0, old (weeks or months) "
                "2.5–3.5, wet 4.0 kN/m³.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-5109",),
        formula=_formula,
    )
)
