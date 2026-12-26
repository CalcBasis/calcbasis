"""mechanical/J-1404 — effective thickness of a cavity wall and support of its outer leaf (GB 50003)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003

CALC_ID = "mechanical/J-1404"


_SPACING = {"6": 9.0, "7": 6.0, "8": 3.0, "9": 3.0}


def _formula(v, ctx):
    inner, outer, most = v["inner_leaf"], v["outer_leaf"], _SPACING[v["intensity"]]
    effective = (inner**2 + outer**2) ** 0.5
    if v["cavity"] > 120.0 * (1.0 + 1e-9):
        ctx.warn("wide_cavity", "The cavity should not be wider than 120 mm; the ties are tested up to that width.")
    if v["support_spacing"] is not None and v["support_spacing"] > most * (1.0 + 1e-9):
        ctx.warn("far_supports", "The supports of the outer leaf are farther apart than the code allows.")
    return {
        "effective_thickness": effective,
        "slenderness": 1000.0 * v["effective_height"] / effective,
        "effective_area": 1000.0 * inner,
        "largest_spacing": most,
        "total_thickness": inner + outer + v["cavity"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective thickness of a cavity wall and support of its outer leaf (GB 50003)",
        version="1.0.0",
        summary="Effective thickness and area of a wall of two leaves with ties, its height to thickness ratio, and the largest distance between the supports of the outer leaf.",
        keywords=(
            "cavity wall",
            "sandwich wall",
            "effective thickness",
            "outer leaf",
            "wall ties",
            "夹心墙",
            "有效厚度",
            "有效面积",
            "内叶墙",
            "外叶墙",
            "横向支承间距",
            "拉结件",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "inner_leaf",
                "Thickness of the leaf that carries the load.",
                unit="mm",
                symbol="h_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "outer_leaf",
                "Thickness of the other leaf.",
                unit="mm",
                symbol="h_2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("cavity", "Width of the cavity with its insulation.", unit="mm", symbol="c", hard_min=0.0),
            Param(
                "effective_height",
                "Effective height of the wall (mechanical/J-1403).",
                unit="m",
                symbol="H_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "intensity",
                "Seismic intensity for the design.",
                kind="choice",
                choices=("6", "7", "8", "9"),
                required=False,
                default="6",
                default_reason="lowest intensity in the code",
            ),
            Param(
                "support_spacing",
                "Vertical distance between the supports of the outer leaf, for example shelves at the floors.",
                unit="m",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("effective_thickness", "Effective thickness for the height to thickness ratio.", "mm", "h_l"),
            Output("slenderness", "Height to thickness ratio.", "1", "β"),
            Output("effective_area", "Area that counts in compression, for one metre of wall.", "mm**2", "A"),
            Output("largest_spacing", "Largest distance between the supports of the outer leaf.", "m", "s_max"),
            Output("total_thickness", "Both leaves and the cavity.", "mm", "t"),
        ),
        formulas=(
            "h_l = √(h_1² + h_2²)",
            "β = H_0/h_l",
            "A = h_1·1000 mm",
            "s ≤ s_max = 9 m for intensity 6, 6 m for 7, 3 m for 8 and 9",
        ),
        assumptions=(
            "Ties to 6.4.5 join the two leaves: at most 800 mm apart along the wall and 600 mm in height, or 400 mm in height with earthquakes or vibration.",
            "Only the inner leaf carries floors.",
        ),
        limitations=(
            SCOPE,
            "The ratio must be compared with the permitted one (mechanical/J-1401).",
            "The units of the outer leaf need at least MU10.",
        ),
        sources=(
            gb50003(
                "6.4.1, 6.4.3 to 6.4.5", "Equation 6.4.3, the width of the cavity, and the supports of the outer leaf."
            ),
        ),
        related=(
            "mechanical/J-1401",
            "mechanical/J-1403",
            "mechanical/J-2001",
        ),
        formula=_formula,
    )
)
