"""mechanical/P-119 — ASME B16.5 flange outside diameter, bolt circle and bolting by class and size."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-119"
INCH = 25.4

B16_5_DIMENSIONS = Source(
    title="ASME B16.5, Pipe Flanges and Flanged Fittings: flange outside diameter, bolt circle, number and size "
    "of bolts, as reproduced by The Engineering ToolBox, 'ASME/ANSI B16.5 Flanges and Bolt Dimensions - Class "
    "150 to 2500', and by Texas Flange, 'ANSI B16.5 Forged Flanges' (one page per class)",
    license_status="method_cited",
    note="On 2026-12-15 all rows of Classes 150 to 2500 were read from the Engineering ToolBox page and compared "
    "with the Texas Flange dimension pages (outside diameter, bolt circle, number of holes, hole diameter; 125 "
    "rows; Texas Flange lists Class 900 from NPS 3 only, the smaller sizes being the Class 1500 dimensions). "
    "They agree except the Class 900 NPS 16 bolt circle, 24-1/2 in on the Engineering ToolBox and 24.25 in at "
    "Texas Flange; 24.25 in is used, as a third table (Thermometrics, 'Class 900 flanges') also gives it. Bolt "
    "holes are 1/8 in larger than the bolts in both tabulations. The standard itself was not read and no "
    "edition is named by the sources. Flange thickness, hub and facing dimensions are not included: only one "
    "of the sources lists them.",
    url="https://www.engineeringtoolbox.com/flanges-bolts-dimensions-d_464.html",
)

# class -> NPS -> (outside diameter, number of bolts, bolt diameter, bolt circle diameter), inches
FLANGES_IN = {
    "150": {
        "1/2": (3.5, 4, 0.5, 2.375),
        "3/4": (3.875, 4, 0.5, 2.75),
        "1": (4.25, 4, 0.5, 3.125),
        "1-1/4": (4.625, 4, 0.5, 3.5),
        "1-1/2": (5, 4, 0.5, 3.875),
        "2": (6, 4, 0.625, 4.75),
        "2-1/2": (7, 4, 0.625, 5.5),
        "3": (7.5, 4, 0.625, 6),
        "3-1/2": (8.5, 8, 0.625, 7),
        "4": (9, 8, 0.625, 7.5),
        "5": (10, 8, 0.75, 8.5),
        "6": (11, 8, 0.75, 9.5),
        "8": (13.5, 8, 0.75, 11.75),
        "10": (16, 12, 0.875, 14.25),
        "12": (19, 12, 0.875, 17),
        "14": (21, 12, 1, 18.75),
        "16": (23.5, 16, 1, 21.25),
        "18": (25, 16, 1.125, 22.75),
        "20": (27.5, 20, 1.125, 25),
        "24": (32, 20, 1.25, 29.5),
    },
    "300": {
        "1/2": (3.75, 4, 0.5, 2.625),
        "3/4": (4.625, 4, 0.625, 3.25),
        "1": (4.875, 4, 0.625, 3.5),
        "1-1/4": (5.25, 4, 0.625, 3.875),
        "1-1/2": (6.125, 4, 0.75, 4.5),
        "2": (6.5, 8, 0.625, 5),
        "2-1/2": (7.5, 8, 0.75, 5.875),
        "3": (8.25, 8, 0.75, 6.625),
        "3-1/2": (9, 8, 0.75, 7.25),
        "4": (10, 8, 0.75, 7.875),
        "5": (11, 8, 0.75, 9.25),
        "6": (12.5, 12, 0.75, 10.625),
        "8": (15, 12, 0.875, 13),
        "10": (17.5, 16, 1, 15.25),
        "12": (20.5, 16, 1.125, 17.75),
        "14": (23, 20, 1.125, 20.25),
        "16": (25.5, 20, 1.25, 22.5),
        "18": (28, 24, 1.25, 24.75),
        "20": (30.5, 24, 1.25, 27),
        "24": (36, 24, 1.5, 32),
    },
    "400": {
        "1/2": (3.75, 4, 0.5, 2.625),
        "3/4": (4.625, 4, 0.625, 3.25),
        "1": (4.875, 4, 0.625, 3.5),
        "1-1/4": (5.25, 4, 0.625, 3.875),
        "1-1/2": (6.125, 4, 0.75, 4.5),
        "2": (6.5, 8, 0.625, 5),
        "2-1/2": (7.5, 8, 0.75, 5.875),
        "3": (8.25, 8, 0.75, 6.625),
        "3-1/2": (9, 8, 0.875, 7.25),
        "4": (10, 8, 0.875, 7.875),
        "5": (11, 8, 0.875, 9.25),
        "6": (12.5, 12, 0.875, 10.625),
        "8": (15, 12, 1, 13),
        "10": (17.5, 16, 1.125, 15.25),
        "12": (20.5, 16, 1.25, 17.75),
        "14": (23, 20, 1.25, 20.25),
        "16": (25.5, 20, 1.375, 22.5),
        "18": (28, 24, 1.375, 24.75),
        "20": (30.5, 24, 1.5, 27),
        "24": (36, 24, 1.75, 32),
    },
    "600": {
        "1/2": (3.75, 4, 0.5, 2.625),
        "3/4": (4.625, 4, 0.625, 3.25),
        "1": (4.875, 4, 0.625, 3.5),
        "1-1/4": (5.25, 4, 0.625, 3.875),
        "1-1/2": (6.125, 4, 0.75, 4.5),
        "2": (6.5, 8, 0.625, 5),
        "2-1/2": (7.5, 8, 0.75, 5.875),
        "3": (8.25, 8, 0.75, 6.625),
        "3-1/2": (9, 8, 0.875, 7.25),
        "4": (10.75, 8, 0.875, 8.5),
        "5": (13, 8, 1, 10.5),
        "6": (14, 12, 1, 11.5),
        "8": (16.5, 12, 1.125, 13.75),
        "10": (20, 16, 1.25, 17),
        "12": (22, 20, 1.25, 19.25),
        "14": (23.75, 20, 1.375, 20.75),
        "16": (27, 20, 1.5, 23.75),
        "18": (29.25, 20, 1.625, 25.75),
        "20": (32, 24, 1.625, 28.5),
        "24": (37, 24, 1.875, 33),
    },
    "900": {
        "1/2": (4.75, 4, 0.75, 3.25),
        "3/4": (5.125, 4, 0.75, 3.5),
        "1": (5.875, 4, 0.875, 4),
        "1-1/4": (6.25, 4, 0.875, 4.375),
        "1-1/2": (7, 4, 1, 4.875),
        "2": (8.5, 8, 0.875, 6.5),
        "2-1/2": (9.625, 8, 1, 7.5),
        "3": (9.5, 8, 0.875, 7.5),
        "4": (11.5, 8, 1.125, 9.25),
        "5": (13.75, 8, 1.25, 11),
        "6": (15, 12, 1.125, 12.5),
        "8": (18.5, 12, 1.375, 15.5),
        "10": (21.5, 16, 1.375, 18.5),
        "12": (24, 20, 1.375, 21),
        "14": (25.25, 20, 1.5, 22),
        "16": (27.75, 20, 1.625, 24.25),
        "18": (31, 20, 1.875, 27),
        "20": (33.75, 20, 2, 29.5),
        "24": (41, 20, 2.5, 35.5),
    },
    "1500": {
        "1/2": (4.75, 4, 0.75, 3.25),
        "3/4": (5.125, 4, 0.75, 3.5),
        "1": (5.875, 4, 0.875, 4),
        "1-1/4": (6.25, 4, 0.875, 4.375),
        "1-1/2": (7, 4, 1, 4.875),
        "2": (8.5, 8, 0.875, 6.5),
        "2-1/2": (9.625, 8, 1, 7.5),
        "3": (10.5, 8, 1.125, 8),
        "4": (12.25, 8, 1.25, 9.5),
        "5": (14.75, 8, 1.5, 11.5),
        "6": (15.5, 12, 1.375, 12.5),
        "8": (19, 12, 1.625, 15.5),
        "10": (23, 12, 1.875, 19),
        "12": (26.5, 16, 2, 22.5),
        "14": (29.5, 16, 2.25, 25),
        "16": (32.5, 16, 2.5, 27.75),
        "18": (36, 16, 2.75, 30.5),
        "20": (38.75, 16, 3, 32.75),
        "24": (46, 16, 3.5, 39),
    },
    "2500": {
        "1/2": (5.25, 4, 0.75, 3.5),
        "3/4": (5.5, 4, 0.75, 3.75),
        "1": (6.25, 4, 0.875, 4.25),
        "1-1/4": (7.25, 4, 1, 5.125),
        "1-1/2": (8, 4, 1.125, 5.75),
        "2": (9.25, 8, 1, 6.75),
        "2-1/2": (10.5, 8, 1.125, 7.75),
        "3": (12, 8, 1.25, 9),
        "4": (14, 8, 1.5, 10.75),
        "5": (16.5, 8, 1.75, 12.75),
        "6": (19, 8, 2, 14.5),
        "8": (21.75, 12, 2, 17.25),
        "10": (26.5, 12, 2.5, 21.25),
        "12": (30, 12, 2.75, 24.375),
    },
}  # fmt: skip
CLASSES = tuple(FLANGES_IN)
SIZES = tuple(FLANGES_IN["150"])


def flange(pressure_class: str, size: str, calc_id: str = CALC_ID) -> tuple[float, int, float, float]:
    """(outside diameter, number of bolts, bolt diameter, bolt circle) in inches."""
    row = FLANGES_IN[pressure_class].get(size)
    if row is None:
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: Class {pressure_class} is not tabulated in NPS {size}. No "
            "result is returned.",
            hint="Class 2500 ends at NPS 12; Classes 900 and above have no NPS 3-1/2.",
        )
    return row


def _formula(v, ctx):
    od, count, bolt, circle = flange(v["pressure_class"], v["nominal_size"])
    hole = bolt + 0.125
    pitch = math.pi * circle / count
    if v["nominal_size"] in ("3-1/2", "5"):
        ctx.warn(
            "uncommon_size",
            f"NPS {v['nominal_size']} is rarely stocked; its dimensions are listed for existing equipment.",
        )
    return {
        "flange_outside_diameter": od * INCH,
        "bolt_circle_diameter": circle * INCH,
        "number_of_bolts": float(count),
        "bolt_diameter": bolt * INCH,
        "bolt_hole_diameter": hole * INCH,
        "bolt_pitch": pitch * INCH,
        "bolt_diameter_inch": bolt,
        "pitch_to_bolt_ratio": pitch / bolt,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flange and bolting dimensions (ASME B16.5)",
        version="1.0.0",
        summary=(
            "Looks up, for an ASME B16.5 flange of Class 150 to 2500 and NPS 1/2 to 24, the flange outside "
            "diameter, the bolt circle diameter, the number of bolts, the bolt diameter and the bolt hole "
            "diameter, and gives the bolt pitch around the circle."
        ),
        keywords=(
            "flange dimensions",
            "bolt circle diameter",
            "number of flange bolts",
            "flange bolt size",
            "ASME B16.5 dimensions",
            "ANSI flange chart",
            "法兰尺寸",
            "螺栓孔中心圆",
            "法兰螺栓数量",
            "法兰螺栓规格",
        ),
        inputs=(
            Param("pressure_class", "Flange class.", kind="choice", choices=CLASSES),
            Param(
                "nominal_size",
                'Nominal pipe size as text, for example "1/2", "1-1/2", "8", "24".',
                kind="choice",
                choices=SIZES,
            ),
        ),
        outputs=(
            Output("flange_outside_diameter", "Outside diameter of the flange.", "mm", "O"),
            Output("bolt_circle_diameter", "Diameter of the bolt circle.", "mm", "C"),
            Output("number_of_bolts", "Number of bolts.", "1", "n"),
            Output("bolt_diameter", "Nominal bolt diameter (inch series).", "mm", "d_b"),
            Output("bolt_hole_diameter", "Bolt hole diameter, 1/8 in larger than the bolt.", "mm", "d_h"),
            Output("bolt_pitch", "Bolt spacing along the bolt circle, π·C/n.", "mm", "p", intermediate=True),
            Output("bolt_diameter_inch", "Nominal bolt diameter in inches, as tabulated.", "inch", intermediate=True),
            Output("pitch_to_bolt_ratio", "Bolt pitch over bolt diameter.", "1", intermediate=True),
        ),
        formulas=("d_h = d_b + 1/8 in", "p = π·C/n"),
        assumptions=(
            "Dimensions are the same for weld neck, slip-on, socket weld, threaded, lap joint and blind flanges "
            "of one class and size.",
            "Inch dimensions converted at 25.4 mm per inch; the standard's own metric tables round to 0.1 mm or "
            "1 mm, so they can differ slightly.",
        ),
        limitations=(
            "Flange thickness, hub, bore, raised face and ring joint dimensions are not included.",
            "Bolt length depends on the facing and gasket and is not given.",
            "NPS 26 and larger are in ASME B16.47, which is not tabulated. Class 2500 ends at NPS 12.",
        ),
        sources=(B16_5_DIMENSIONS,),
        related=("mechanical/P-113", "mechanical/P-226", "mechanical/P-101"),
        formula=_formula,
    )
)
