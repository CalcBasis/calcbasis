"""mechanical/J-4203 — openings, bands and vertical bars of masonry in earthquakes (IS 4326)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import is4326, scope_error

CALC_ID = "mechanical/J-4203"


_CATEGORY = {"1.0": {"II": 2, "III": 3, "IV": 4, "V": 5}, "1.5": {"II": 3, "III": 4, "IV": 5, "V": 5}}  # Table 2
_OPENINGS = {2: (0.60, 0.50, 0.42), 3: (0.55, 0.46, 0.37), 4: (0.50, 0.42, 0.33), 5: (0.50, 0.42, 0.33)}  # Table 4
_PIERS = {2: (340.0, 0.0), 3: (450.0, 230.0), 4: (560.0, 450.0), 5: (560.0, 450.0)}  # b_4 and b_5, Table 4
_BANDS = (  # span in m, then bars and diameter for categories B to E, Table 6
    (5.0, ((2, 8), (2, 8), (2, 8), (2, 10))),
    (6.0, ((2, 8), (2, 8), (2, 10), (2, 12))),
    (7.0, ((2, 8), (2, 10), (2, 12), (4, 10))),
    (8.0, ((2, 10), (2, 12), (4, 10), (4, 12))),
)
_UPRIGHT = {  # storeys: from the ground up, a diameter for categories B to E, Table 7
    1: ((0, 0, 10, 12),),
    2: ((0, 0, 12, 16), (0, 0, 10, 12)),
    3: ((0, 12, 12, 16), (0, 10, 12, 16), (0, 10, 10, 12)),
    4: ((12, 12, 20), (10, 12, 16), (10, 10, 12), (10, 10, 10)),
}


def _formula(v, ctx):
    storeys, storey = int(v["storeys"]), int(v["storey"])
    kind = _CATEGORY[v["importance"]][v["zone"]]
    if storey > storeys:
        raise scope_error(CALC_ID, "the wall lies above the top storey.", "Check storey and storeys.")
    if kind == 5 and storeys == 4:
        raise scope_error(CALC_ID, "category E allows at most three storeys.", "Use fewer storeys or another system.")
    if v["wall_length"] > 8.0 * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, "Table 6 ends at 8 m between cross walls.", "Add a cross wall or buttress, or calculate the band."
        )
    limit = _OPENINGS[kind][min(storeys, 3) - 1]
    pier, corner = _PIERS[kind]
    ratio = v["opening_width"] / v["wall_length"]
    use = [ratio / limit]
    if v["pier_width"] is not None:
        use.append(pier / v["pier_width"])
    if v["corner_distance"] is not None and corner > 0.0:
        use.append(corner / max(v["corner_distance"], 1.0))
    if max(use) > 1.0 + 1e-9:
        ctx.warn("strengthen_openings", "The openings break Table 4. Frame them with reinforced concrete (8.3.3).")
    if v["wall_thickness"] < 200.0:
        ctx.warn("thin_wall", "The bands of Table 6 assume walls of at least 200 mm. Thinner walls need a frame (8.5).")
    bars, size = next(row for top, row in _BANDS if v["wall_length"] <= top * (1.0 + 1e-9))[kind - 2]
    upright = float(_UPRIGHT[storeys][storey - 1][kind - 2])
    return {
        "utilization": max(use),
        "category": float(kind),
        "opening_ratio": ratio,
        "largest_opening_ratio": limit,
        "least_pier": pier,
        "least_corner_distance": corner,
        "band_bars": float(bars),
        "band_bar_diameter": float(size),
        "band_depth": 75.0 if bars == 2 else 150.0,
        "vertical_bar": upright,
        "vertical_area": math.pi * upright**2 / 4.0 * max(1.0, v["wall_thickness"] / 340.0),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Openings, bands and vertical bars of masonry in earthquakes (IS 4326)",
        version="1.0.0",
        summary="Building category from zone and importance, largest share of openings, least piers, and the steel of the horizontal bands and at corners and jambs.",
        keywords=(
            "seismic band",
            "lintel band",
            "openings in bearing walls",
            "vertical reinforcement at corners",
            "building category",
            "圈带",
            "开洞率",
            "竖向钢筋",
            "墙垛宽度",
            "IS 4326",
            "Indian Standard",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("zone", "Seismic zone of IS 1893-1.", kind="choice", choices=("II", "III", "IV", "V")),
            Param(
                "importance",
                "Importance factor of IS 1893-1.",
                kind="choice",
                choices=("1.0", "1.5"),
                required=False,
                default="1.0",
                default_reason="ordinary buildings",
            ),
            Param("storeys", "Number of storeys.", symbol="n", hard_min=1.0, whole=True, hard_max=4.0),
            Param(
                "storey",
                "Storey of the wall, counted from the ground.",
                symbol="i",
                required=False,
                default=1.0,
                default_reason="ground floor",
                hard_min=1.0,
                whole=True,
                hard_max=4.0,
            ),
            Param(
                "wall_length",
                "Length of the wall between cross walls, centre to centre.",
                unit="m",
                symbol="l_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall.",
                unit="mm",
                symbol="t",
                required=False,
                default=230.0,
                default_reason="one brick",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "opening_width",
                "Width of all openings in this length.",
                unit="m",
                symbol="b_o",
                required=False,
                default=0.0,
                default_reason="no openings",
                hard_min=0.0,
            ),
            Param(
                "pier_width",
                "Narrowest pier between openings.",
                unit="mm",
                symbol="b_4",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "corner_distance",
                "Distance from the inside corner of the outer wall to the first opening.",
                unit="mm",
                symbol="b_5",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("utilization", "Largest use of the limits for openings, piers and corner. Safe up to 1.", "1", "u"),
            Output("category", "Building category: 2 = B, 3 = C, 4 = D, 5 = E.", "1", "K"),
            Output("opening_ratio", "Width of the openings over the length of the wall.", "1", "r_o"),
            Output("largest_opening_ratio", "Largest such ratio.", "1", "r_max"),
            Output("least_pier", "Least width of a pier.", "mm", "b_4min"),
            Output("least_corner_distance", "Least distance to the corner.", "mm", "b_5min"),
            Output("band_bars", "Number of bars in each band.", "1", "n_b"),
            Output("band_bar_diameter", "Diameter of the bars in each band.", "mm", "d_b"),
            Output("band_depth", "Least depth of the band.", "mm", "h_b"),
            Output(
                "vertical_bar",
                "Diameter of the single upright bar at corners, junctions and jambs in this storey; 0 when none is needed.",
                "mm",
                "d_v",
            ),
            Output("vertical_area", "Area of upright steel there, increased for walls above 340 mm.", "mm**2", "A_v"),
        ),
        formulas=(
            "r_o = b_o/l_w ≤ r_max",
            "u = max(r_o/r_max, b_4min/b_4, b_5min/b_5)",
            "A_v = (π·d_v²/4)·max(1, t/340)",
        ),
        assumptions=(
            "High-strength deformed bars, and concrete of grade M20 in the bands.",
            "Lengths between two rows of Table 6 use the longer row.",
        ),
        limitations=(
            "Follows IS 4326:2013. The tables were read in a machine-read public copy and compared with the edition of 1993.",
            "Rectangular units in the mortars of the code, up to 15 m and four storeys.",
            "Which bands are needed, and the bracing of the roof, follow from Table 5.",
            "For hollow blocks see 8.6 of the code.",
        ),
        sources=(is4326("7.1, 8.3, 8.4", "Tables 2, 4, 5, 6 and 7."),),
        related=(
            "mechanical/J-1407",
            "mechanical/J-3507",
            "mechanical/J-4201",
        ),
        formula=_formula,
    )
)
