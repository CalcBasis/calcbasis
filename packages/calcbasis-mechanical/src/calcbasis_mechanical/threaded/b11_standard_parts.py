"""mechanical/B-11 — dimensions of standard metric hexagon fasteners, washers and clearance holes."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/B-11"

ISO_FASTENER_DIMENSIONS = Source(
    title="ISO 4014 / ISO 4017 (hexagon head bolts and screws, product grades A and B), ISO 4032 (hexagon "
    "regular nuts, style 1), ISO 7089 (plain washers, normal series, product grade A), ISO 273 (clearance "
    "holes for bolts and screws), ISO 261 / ISO 262 (general purpose metric threads, coarse pitch series)",
    publisher="ISO",
    license_status="method_cited",
    note="Individual nominal dimensions of the first-choice sizes M3 to M36, entered as data. No text, "
    "drawings or complete tables are reproduced. Pitch, width across flats, head height, bearing diameter, nut height, washer dimensions and the medium "
    "clearance holes up to M30 were compared with published dimension tables of fastener suppliers and "
    "engineering references. The fine and coarse clearance holes and the M36 medium hole were not confirmed "
    "from a public source.",
)

# d: (pitch, width across flats s, head height k, washer-face diameter d_w min, nut height m max,
#     clearance hole fine / medium / coarse, washer inside d1, washer outside d2, washer thickness h)   [mm]
TABLE: dict[float, tuple[float, ...]] = {
    3.0: (0.5, 5.5, 2.0, 4.57, 2.4, 3.2, 3.4, 3.6, 3.2, 7.0, 0.5),
    4.0: (0.7, 7.0, 2.8, 5.88, 3.2, 4.3, 4.5, 4.8, 4.3, 9.0, 0.8),
    5.0: (0.8, 8.0, 3.5, 6.88, 4.7, 5.3, 5.5, 5.8, 5.3, 10.0, 1.0),
    6.0: (1.0, 10.0, 4.0, 8.88, 5.2, 6.4, 6.6, 7.0, 6.4, 12.0, 1.6),
    8.0: (1.25, 13.0, 5.3, 11.63, 6.8, 8.4, 9.0, 10.0, 8.4, 16.0, 1.6),
    10.0: (1.5, 16.0, 6.4, 14.63, 8.4, 10.5, 11.0, 12.0, 10.5, 20.0, 2.0),
    12.0: (1.75, 18.0, 7.5, 16.63, 10.8, 13.0, 13.5, 14.5, 13.0, 24.0, 2.5),
    16.0: (2.0, 24.0, 10.0, 22.49, 14.8, 17.0, 17.5, 18.5, 17.0, 30.0, 3.0),
    20.0: (2.5, 30.0, 12.5, 28.19, 18.0, 21.0, 22.0, 24.0, 21.0, 37.0, 3.0),
    24.0: (3.0, 36.0, 15.0, 33.61, 21.5, 25.0, 26.0, 28.0, 25.0, 44.0, 4.0),
    30.0: (3.5, 46.0, 18.7, 42.75, 25.6, 31.0, 33.0, 35.0, 31.0, 56.0, 4.0),
    36.0: (4.0, 55.0, 22.5, 51.11, 31.0, 37.0, 39.0, 42.0, 37.0, 66.0, 5.0),
}
_SERIES = {"fine": 5, "medium": 6, "coarse": 7}


def lookup(diameter: float) -> tuple[float, ...] | None:
    """Table row for a nominal diameter in mm, or None when the size is not in the table."""
    for size, row in TABLE.items():
        if abs(size - diameter) <= 1.0e-6:
            return row
    return None


def _formula(v, ctx):
    d = v["nominal_diameter"]
    row = lookup(d)
    if row is None:
        sizes = ", ".join(f"M{size:g}" for size in TABLE)
        raise CalcError(
            "out_of_scope",
            f"nominal diameter {d:g} mm is not one of the sizes in the table ({sizes})",
            hint="Use one of the listed first-choice sizes. Second-choice sizes (M14, M18, M22, M27, M33), fine "
            "pitch threads and inch sizes are not in the table; take their dimensions from the product standard.",
        )
    pitch, flats, head, face, nut, *_holes, washer_in, washer_out, washer_h = row
    hole = row[_SERIES[v["hole_series"]]]
    return {
        "pitch": pitch,
        "width_across_flats": flats,
        "width_across_corners": flats / math.cos(math.radians(30.0)),
        "head_height": head,
        "bearing_diameter": face,
        "nut_height": nut,
        "clearance_hole": hole,
        "clearance_hole_fine": row[5],
        "clearance_hole_medium": row[6],
        "clearance_hole_coarse": row[7],
        "washer_inner_diameter": washer_in,
        "washer_outer_diameter": washer_out,
        "washer_thickness": washer_h,
        "diametral_clearance": hole - d,
        "bearing_area": math.pi / 4.0 * (face**2 - hole**2),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Standard metric hexagon fastener dimensions",
        version="1.0.0",
        tier="open",
        summary=(
            "Dimensions of standard metric hexagon head bolts and screws, regular nuts, plain washers and "
            "clearance holes for the first-choice sizes M3 to M36: coarse pitch, width across flats, head "
            "height, washer-face (bearing) diameter under the head, nut height, clearance hole diameter in the "
            "fine, medium or coarse series, and washer dimensions. These are the geometric inputs that the "
            "joint calculations need (bearing diameter and hole diameter for mechanical/B-04, B-14 and B-17, "
            "pitch for B-01 and B-02)."
        ),
        keywords=(
            "hex bolt dimensions",
            "ISO 4014",
            "ISO 4017",
            "ISO 4032",
            "ISO 7089",
            "ISO 273",
            "clearance hole",
            "width across flats",
            "wrench size",
            "washer dimensions",
            "bearing diameter",
            "coarse pitch",
            "标准件尺寸",
            "六角头螺栓尺寸",
            "通孔直径",
            "对边宽度",
            "垫圈尺寸",
            "螺母高度",
        ),  # fmt: skip
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter: 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 30 or 36 mm (M3 to M36).",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                metric_thread=True,
            ),
            Param(
                "hole_series",
                "Clearance hole series: fine, medium or coarse.",
                kind="choice",
                choices=("fine", "medium", "coarse"),
                default="medium",
                default_reason="the medium series is the usual choice for general mechanical engineering; "
                "say fine for precise location or coarse for large positional tolerances.",
            ),
        ),
        outputs=(
            Output("pitch", "Coarse thread pitch.", "mm", "P"),
            Output("width_across_flats", "Width across flats of bolt head and nut (wrench size).", "mm", "s"),
            Output("head_height", "Nominal height of the hexagon head.", "mm", "k"),
            Output(
                "bearing_diameter",
                "Minimum diameter of the washer face under the head: the outside diameter of the bearing surface.",
                "mm",
                "d_w",
            ),
            Output("nut_height", "Maximum height of the regular hexagon nut (style 1).", "mm", "m"),
            Output("clearance_hole", "Clearance hole diameter in the chosen series.", "mm", "d_h"),
            Output("washer_inner_diameter", "Nominal inside diameter of the plain washer.", "mm", "d_1"),
            Output("washer_outer_diameter", "Nominal outside diameter of the plain washer.", "mm", "d_2"),
            Output("washer_thickness", "Nominal thickness of the plain washer.", "mm", "h"),
            Output("clearance_hole_fine", "Clearance hole, fine series.", "mm", intermediate=True),
            Output("clearance_hole_medium", "Clearance hole, medium series.", "mm", intermediate=True),
            Output("clearance_hole_coarse", "Clearance hole, coarse series.", "mm", intermediate=True),
            Output(
                "width_across_corners",
                "Width across corners of a sharp hexagon, s / cos 30°. The standards give a slightly smaller "
                "minimum for real heads.",
                "mm",
                "e",
                True,
            ),
            Output("diametral_clearance", "d_h − d.", "mm", intermediate=True),
            Output(
                "bearing_area",
                "Annular bearing area under the head for the chosen hole, π/4 · (d_w² − d_h²), without chamfers.",
                "mm**2",
                "A_p",
                True,
            ),
        ),
        formulas=(
            "table look-up by nominal diameter (values are nominal dimensions of the product standards)",
            "e = s / cos 30°",
            "A_p = π/4 · (d_w² − d_h²)",
        ),
        assumptions=(
            "Hexagon head bolts and screws of product grade A (to M24) or B (M30, M36), regular nuts style 1, "
            "plain washers of the normal series, coarse thread.",
            "Nominal dimensions are returned, except the bearing diameter (minimum) and the nut height (maximum).",
        ),
        limitations=(
            "First-choice sizes M3 to M36 only. No second-choice sizes, fine pitch threads, inch fasteners, "
            "socket head screws, flange bolts or structural (large hexagon) bolts.",
            "No tolerances. For manufacturing or inspection use the product standards themselves.",
            "The table has not yet been checked line by line against the current editions of the standards.",
        ),
        sources=(ISO_FASTENER_DIMENSIONS,),
        related=("mechanical/B-01", "mechanical/B-04", "mechanical/B-14", "mechanical/B-17"),
        formula=_formula,
    )
)
