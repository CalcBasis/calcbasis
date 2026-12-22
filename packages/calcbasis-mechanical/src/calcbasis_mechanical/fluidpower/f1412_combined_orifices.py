"""mechanical/F-1412 — equivalent size of orifices in series or in parallel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import SHARP_EDGE_CD, UFL_ORIFICE, positive

CALC_ID = "mechanical/F-1412"

LEE_COMBINED = Source(
    title="Two formulas for combinations of restrictors",
    publisher="The Lee Company",
    license_status="method_cited",
    url="https://www.theleeco.com/engineering/lohm-laws-working-with-liquids/"
    "two-formulas-for-combinations-of-restrictors/",
    note="Read for the two laws, written there with Lohm ratings (a Lohm rating is inversely proportional to the flow "
    "area), and for the examples with 2000, 3000 and 5000 Lohms.",
)


def _formula(v, ctx):
    areas = [r["count"] * math.pi * r["diameter"] ** 2 / 4.0 for r in v["stages"]]
    series = v["arrangement"] == "series"
    if series:
        area = sum(a**-2 for a in areas) ** -0.5
    else:
        area = sum(areas)
    out = {
        "equivalent_area": area,
        "equivalent_diameter": math.sqrt(4.0 * area / math.pi),
        "largest_share": (area / min(areas)) ** 2 if series else max(areas) / area,
    }
    if v["pressure_difference"] is not None:
        out["flow"] = (
            0.06 * v["discharge_coefficient"] * area * math.sqrt(2e5 * v["pressure_difference"] / v["density"])
        )
        if series:
            out["largest_stage_drop"] = out["largest_share"] * v["pressure_difference"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Orifices in series or in parallel: equivalent area and flow",
        version="1.0.0",
        summary=(
            "One orifice that does the same as several orifices, one behind the other or side by side: equivalent "
            "flow area and diameter, the flow at a given pressure difference, and the share that the smallest stage "
            "takes of the pressure or the largest stage of the flow."
        ),
        keywords=(
            "orifices in series",
            "orifices in parallel",
            "equivalent orifice",
            "equivalent area",
            "restrictors in series",
            "damping orifices",
            "Lohm",
            "串联节流孔",
            "并联节流孔",
            "等效面积",
            "阻尼孔串联",
            "多级节流",
        ),
        inputs=(
            Param(
                "arrangement",
                "series: the oil runs through all stages one after the other. parallel: it divides among them.",
                kind="choice",
                choices=("series", "parallel"),
            ),
            Param(
                "stages",
                "The orifices, one row for each stage or branch. Equal holes side by side in one stage are counted "
                "in its row.",
                kind="table",
                fields=(
                    Param(
                        "diameter",
                        "Diameter of the hole.",
                        unit="mm",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("count", "Number of equal holes side by side.", symbol="z_i", hard_min=1.0, whole=True),
                ),
                min_rows=2,
                max_rows=30,
            ),
            positive(
                "pressure_difference", "Pressure difference over the whole arrangement.", "bar", "Δp", required=False
            ),
            Param(
                "discharge_coefficient",
                "Discharge coefficient of the holes.",
                symbol="C_d",
                required=False,
                default=SHARP_EDGE_CD,
                default_reason="sharp-edged holes in turbulent flow",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("equivalent_area", "Area of the single orifice that does the same.", "mm**2", "A_e"),
            Output("equivalent_diameter", "Diameter of that orifice.", "mm", "d_e"),
            Output("flow", "Flow at the given pressure difference.", "L/min", "Q"),
            Output(
                "largest_share",
                "In series: share of the pressure difference taken by the smallest stage. In parallel: share of the "
                "flow through the largest branch.",
                "1",
                "x_max",
            ),
            Output("largest_stage_drop", "Pressure drop of the smallest stage in series.", "bar", "Δp_max"),
        ),
        formulas=(
            "A_i = z_i·π·d_i²/4",
            "series: 1/A_e² = Σ1/A_i²",
            "parallel: A_e = ΣA_i",
            "d_e = √(4·A_e/π)",
            "Q = C_d·A_e·√(2·Δp/ρ)",
            "series: x_max = (A_e/A_min)², Δp_max = x_max·Δp; parallel: x_max = A_max/A_e",
        ),
        assumptions=(
            "All holes have the same discharge coefficient and turbulent flow.",
            "In series each jet loses its speed before the next stage.",
        ),
        limitations=(
            "Holes closely behind each other let more oil through, because the jet reaches the next hole.",
            "Not for long, thin channels with laminar flow, see mechanical/F-1403.",
        ),
        sources=(LEE_COMBINED, UFL_ORIFICE),
        related=("mechanical/F-1401", "mechanical/F-1403", "mechanical/F-4006"),
        formula=_formula,
    )
)
