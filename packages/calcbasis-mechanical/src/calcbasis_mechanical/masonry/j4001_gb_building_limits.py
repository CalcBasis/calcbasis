"""mechanical/J-4001 — storeys, height and wall spacing of masonry buildings in earthquake zones (GB 55002)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SEISMIC_SCOPE, gb50011, gb55002, scope_error

CALC_ID = "mechanical/J-4001"


_ZONES = ("0.05g", "0.10g", "0.15g", "0.20g", "0.30g", "0.40g")
_LIMITS = {  # GB 55002, Table 5.5.1: height in m and storeys for each zone
    "solid_brick": ((21, 7), (21, 7), (21, 7), (18, 6), (15, 5), (12, 4)),
    "perforated_240": ((21, 7), (21, 7), (18, 6), (18, 6), (15, 5), (9, 3)),
    "perforated_190": ((21, 7), (18, 6), (15, 5), (15, 5), (12, 4), None),
    "block": ((21, 7), (21, 7), (18, 6), (18, 6), (15, 5), (9, 3)),
    "frame_brick_240": ((22, 7), (22, 7), (19, 6), (16, 5), None, None),
    "frame_perforated_190": ((22, 7), (19, 6), (16, 5), (13, 4), None, None),
    "frame_block": ((22, 7), (22, 7), (19, 6), (16, 5), None, None),
}
_INTENSITY = {"0.05g": 0, "0.10g": 1, "0.15g": 1, "0.20g": 2, "0.30g": 2, "0.40g": 3}
_SPACING = {"cast": (15, 15, 11, 7), "precast": (11, 11, 9, 4), "timber_roof": (9, 9, 4, None)}  # Table 5.5.2, m
_RATIO = (2.5, 2.5, 2.0, 1.5)  # GB/T 50011, Table 7.1.4


def _formula(v, ctx):
    kind, zone = v["building"], _INTENSITY[v["acceleration"]]
    row = _LIMITS[kind][_ZONES.index(v["acceleration"])]
    spacing = _SPACING[v["floor"]][zone]
    if row is None or spacing is None:
        raise scope_error(
            CALC_ID, "the code does not allow this kind of building in this zone.", "Choose another structure."
        )
    if kind.startswith("frame") and v["category"] == "important":
        raise scope_error(CALC_ID, "important buildings must not stand on a frame storey.", "Choose another structure.")
    lost = {"normal": 0, "few": 1, "very_few": 2}[v["cross_walls"]]
    lost += (v["category"] == "important") + (v["weak_brick"] == "yes")
    height, storeys = row[0] - 3 * lost, row[1] - lost
    if storeys < 1 or height <= 0:
        raise scope_error(CALC_ID, "the reductions leave no storey.", "Use more cross walls or another structure.")
    if kind.endswith("perforated_190"):
        spacing -= 3
    allowed = height + (1.0 if v["ground_step"] == "yes" else 0.4)
    ratio = v["height"] / v["width"]
    parts = {
        "too many storeys": v["storeys"] / storeys,
        "too high": v["height"] / allowed,
        "too slender: the ratio of height to width": ratio / _RATIO[zone],
        "cross walls too far apart": v["wall_spacing"] / spacing,
    }
    over = [text for text, value in parts.items() if value > 1.0 + 1e-9]
    if over:
        ctx.warn("overloaded", "Beyond the limits: " + "; ".join(over) + ".")
    return {
        "storey_limit": storeys,
        "height_limit": height,
        "height_allowed": allowed,
        "ratio": ratio,
        "ratio_limit": _RATIO[zone],
        "spacing_limit": spacing,
        "utilization": max(parts.values()),
        "lost_storeys": lost,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Storeys, height and wall spacing of masonry buildings in earthquake zones (GB 55002)",
        version="1.0.0",
        summary="Largest number of storeys, total height, height to width ratio and spacing of cross walls of a masonry building for its seismic zone, and a check of the building.",
        keywords=(
            "storeys",
            "building height",
            "cross wall spacing",
            "height to width ratio",
            "number of floors",
            "层数限值",
            "总高度限值",
            "高宽比",
            "抗震横墙间距",
            "横墙较少",
            "底部框架",
            "masonry",
            "seismic",
            "earthquake",
            "砌体",
            "抗震",
            "地震",
        ),
        inputs=(
            Param(
                "building",
                "solid_brick: walls of solid brick, 240 mm. perforated_240 and perforated_190: perforated brick of that thickness. block: small hollow blocks, 190 mm. frame_...: the same above one or two storeys with frames and seismic walls.",
                kind="choice",
                choices=(
                    "solid_brick",
                    "perforated_240",
                    "perforated_190",
                    "block",
                    "frame_brick_240",
                    "frame_perforated_190",
                    "frame_block",
                ),
            ),
            Param(
                "acceleration",
                "Design ground acceleration: 0.05g is intensity 6, 0.10g and 0.15g are 7, 0.20g and 0.30g are 8, 0.40g is 9.",
                kind="choice",
                choices=("0.05g", "0.10g", "0.15g", "0.20g", "0.30g", "0.40g"),
            ),
            Param(
                "category",
                "standard: ordinary building, class C (丙类). important: schools, hospitals and the like, class B (乙类).",
                kind="choice",
                choices=("standard", "important"),
                required=False,
                default="standard",
                default_reason="ordinary building",
            ),
            Param(
                "cross_walls",
                "normal. few: rooms wider than 4.2 m take over 40 % of a storey. very_few: also rooms up to 4.2 m take under 20 % and rooms over 4.8 m over 50 %.",
                kind="choice",
                choices=("normal", "few", "very_few"),
                required=False,
                default="normal",
                default_reason="many cross walls",
            ),
            Param(
                "weak_brick",
                "yes: autoclaved sand-lime or fly ash brick whose shear strength is only 70 % of that of clay brick.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="full shear strength",
            ),
            Param(
                "floor",
                "cast: concrete floors cast in place or precast with a topping. precast: precast slabs. timber_roof: timber roof.",
                kind="choice",
                choices=("cast", "precast", "timber_roof"),
            ),
            Param("storeys", "Number of storeys of the building.", symbol="n", hard_min=1.0, hard_max=20.0, whole=True),
            Param(
                "height",
                "Total height, from the ground outside to the top of the main roof slab or to the eaves.",
                unit="m",
                symbol="H",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "width",
                "Total width of the building, without an open corridor on one side.",
                unit="m",
                symbol="B",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_spacing",
                "Largest distance between seismic cross walls.",
                unit="m",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "ground_step",
                "yes: the ground floor lies more than 0.6 m above the ground outside.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="at most 0.6 m",
            ),
        ),
        outputs=(
            Output("storey_limit", "Largest number of storeys.", "1", "n_max"),
            Output(
                "height_limit", "Largest total height, whole metres of the table with its reductions.", "m", "H_max"
            ),
            Output(
                "height_allowed", "The same with the rounding or the extra height that the code allows.", "m", "H_a"
            ),
            Output("ratio", "Height over width.", "1", "r"),
            Output("ratio_limit", "Largest height over width.", "1", "r_max"),
            Output("spacing_limit", "Largest spacing of cross walls.", "m", "s_max"),
            Output("utilization", "Utilization. Safe up to 1.", "1", "U"),
            Output("lost_storeys", "Storeys taken off the value of the table.", "1", "k"),
        ),
        formulas=(
            "n_max = n_t - k, H_max = H_t - 3 m·k",
            "k: 1 for important, 1 for few or 2 for very few cross walls, 1 for weak brick",
            "H_a = H_max + 0.4 m, or + 1.0 m with a ground step over 0.6 m",
            "r = H/B ≤ r_max",
            "U = max(n/n_max, H/H_a, r/r_max, s/s_max)",
        ),
        assumptions=(
            "The limits hold for buildings with tie columns and ring beams, or core columns, as the code asks.",
            "All storeys above the frames, or all storeys, have seismic walls of at least the thickness of the table.",
        ),
        limitations=(
            SEISMIC_SCOPE,
            "A storey may be 3.6 m high at most (GB/T 50011, 7.1.3).",
            "GB/T 50011, 7.1.2 lets ordinary buildings with few cross walls in intensity 6 and 7 keep the full height when they are strengthened as it says. That is not counted.",
            "In the top storey, cross walls may stand somewhat further apart, except under a timber roof. The frame storeys have limits of their own: 18, 15 and 11 m.",
        ),
        sources=(
            gb55002(
                "5.5.1, 5.5.2", "Tables 5.5.1 and 5.5.2 with the reductions, and the commentary on rounding the height."
            ),
            gb50011("7.1.2 to 7.1.5", "Height to width ratio of Table 7.1.4 and the definition of few cross walls."),
        ),
        related=(
            "mechanical/J-4002",
            "mechanical/J-4005",
            "mechanical/J-4006",
            "mechanical/J-1301",
        ),
        formula=_formula,
    )
)
