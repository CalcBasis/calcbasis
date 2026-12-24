"""mechanical/R-6409 — Large bars and bundles of bars (EN 1992-1-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._abroad import (
    SCOPE_EN,
    en1992,
)

CALC_ID = "mechanical/R-6409"


def _formula(v, ctx):
    bar, other = v["bar_diameter"], v["other_diameter"]
    count, others = v["bars"], v["other_bars"]
    if (other is None) != (others == 0.0):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: other_diameter and other_bars belong together.",
            hint="Give both for a bundle of two sizes, or neither.",
        )
    total = count + others
    most = 4.0 if v["place"] == "compression_or_lap" else 3.0
    if total > most:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a bundle here has at most {most:.0f} bars.",
            hint="Four bars are allowed only for vertical bars in compression and in a lap.",
        )
    if other is not None and max(bar, other) / min(bar, other) > 1.7 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bars of a bundle differ too much.",
            hint="The ratio of the diameters is at most 1.7.",
        )
    area = math.pi / 4.0 * (count * bar**2 + others * (other or 0.0) ** 2)
    even = math.sqrt(4.0 * area / math.pi)
    if even > 55.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the equivalent diameter is above 55 mm.",
            hint="Use fewer or thinner bars in the bundle.",
        )
    result = {
        "equivalent_diameter": even,
        "bundle_area": area,
        "clear_distance": max(even, v["aggregate_size"] + 5.0, 20.0),
        "least_cover": even,
    }
    large = even > 32.0 * (1.0 + 1e-9)
    result["parallel_bars"] = 0.25 * area * v["layers"] if large else 0.0
    result["upright_bars"] = 0.25 * area * v["bars_per_layer"] if large else 0.0
    if large:
        thickest = max(bar, other or 0.0)
        result["extra_spacing"] = 5.0 * thickest
        ctx.warn(
            "large_bars",
            "Above 32 mm do not lap the bars unless the section is at least 1 m thick or they carry at most 80 % of their strength.",
        )
        if v["outer_tension_area"] is not None:
            result["skin_across"] = 0.01 * v["outer_tension_area"]
            result["skin_along"] = 0.02 * v["outer_tension_area"]
    if total > 1.0 and even >= 32.0 * (1.0 - 1e-9):
        ctx.warn(
            "stagger",
            "Stagger the ends of the bars of this bundle. In compression put at least four links of 12 mm at its end instead.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Large bars and bundles of bars (EN 1992-1-1)",
        version="1.0.0",
        summary="Equivalent diameter of a bundle of bars, its clear distance and cover, and the extra bars where bars above 32 mm are anchored, to EN 1992-1-1, 8.8 and 8.9.",
        keywords=(
            "bundled bars",
            "bundle",
            "large diameter bars",
            "equivalent diameter",
            "anchorage",
            "surface reinforcement",
            "cover",
            "EN 1992-1-1",
            "Eurocode 2",
            "欧标",
            "并筋",
            "大直径钢筋",
            "等效直径",
            "锚固",
        ),
        inputs=(
            positive("bar_diameter", "Diameter of the bars.", "mm", "φ"),
            Param(
                "bars",
                "Bars of this diameter in one bundle, 1 for a single bar.",
                unit="1",
                symbol="n_b",
                whole=True,
                hard_min=1.0,
                hard_max=4.0,
            ),
            positive("other_diameter", "Diameter of the other bars in a bundle of two sizes.", "mm", "φ_2", False),
            Param(
                "other_bars",
                "Number of these other bars.",
                unit="1",
                symbol="n_2",
                whole=True,
                hard_min=0.0,
                hard_max=3.0,
                default=0.0,
                default_reason="all bars of one size",
            ),
            Param(
                "place",
                "compression_or_lap: upright bars in compression, or bars in a lap. other: all other bars.",
                kind="choice",
                choices=("other", "compression_or_lap"),
                default="other",
                default_reason="the stricter case",
            ),
            Param(
                "aggregate_size",
                "Largest size of the aggregate.",
                unit="mm",
                symbol="d_g",
                default=20.0,
                default_reason="usual concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "layers",
                "Layers of bars or bundles that are anchored at the same place.",
                unit="1",
                symbol="n_l",
                whole=True,
                hard_min=1.0,
                hard_max=6.0,
                default=1.0,
                default_reason="one layer",
            ),
            Param(
                "bars_per_layer",
                "Bars or bundles anchored in each layer.",
                unit="1",
                symbol="n_r",
                whole=True,
                hard_min=1.0,
                hard_max=40.0,
                default=2.0,
                default_reason="two at least",
            ),
            positive(
                "outer_tension_area",
                "Concrete area in tension outside the links, for the mesh at the surface.",
                "mm**2",
                "A_ct",
                False,
            ),
        ),
        outputs=(
            Output("equivalent_diameter", "Diameter of one bar with the area of the bundle.", "mm", "φ_n"),
            Output("bundle_area", "Area of the bundle.", "mm**2", "A_b"),
            Output("clear_distance", "Least clear distance between bundles.", "mm", "s_c"),
            Output("least_cover", "Least cover for the bond.", "mm", "c_b"),
            Output(
                "parallel_bars", "Extra bars along the anchorage, parallel to the face in tension.", "mm**2", "A_sh"
            ),
            Output("upright_bars", "Extra bars along the anchorage, at right angles to this face.", "mm**2", "A_sv"),
            Output("extra_spacing", "Largest spacing of these extra bars.", "mm", "s_x"),
            Output("skin_across", "Mesh at the surface, at right angles to the large bars.", "mm**2", "A_s1"),
            Output("skin_along", "Mesh at the surface, along the large bars.", "mm**2", "A_s2"),
        ),
        formulas=(
            "A_b = π/4·(n_b·φ² + n_2·φ_2²)",
            "φ_n = √(4·A_b/π) ≤ 55 mm, that is φ·√n_b for one size",
            "s_c = max(φ_n, d_g + 5 mm, 20 mm), c_b = φ_n",
            "φ_n > 32 mm: A_sh = 0.25·A_b·n_l, A_sv = 0.25·A_b·n_r",
            "s_x = 5·max(φ, φ_2)",
            "A_s1 = 0.01·A_ct, A_s2 = 0.02·A_ct",
        ),
        assumptions=("The rules for bars above 32 mm apply to a bundle with its equivalent diameter.",),
        limitations=(
            SCOPE_EN,
            "The extra bars are for straight anchorages without pressure across them. They come on top of the bars for shear.",
            "Two bars that touch one above the other in good bond conditions need not count as a bundle.",
            "Durability and fire may need more cover.",
            "The anchorage length itself comes from R-6401 with the equivalent diameter.",
        ),
        sources=(
            en1992("8.8", "Bars above 32 mm."),
            en1992("8.9", "Bundles."),
            en1992("8.2 (2), 4.4.1.2 (3)", "Clear distance and cover."),
        ),
        related=(
            "mechanical/R-6401",
            "mechanical/R-6407",
            "mechanical/R-2510",
        ),
        formula=_formula,
    )
)
