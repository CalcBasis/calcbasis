"""mechanical/F-5106 — length of a hydraulic hose assembly."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-5106"

LENGTH_SHEET = Source(
    title="Hose length calculation sheet",
    publisher="Hose supplier (PDF without a named author)",
    license_status="method_cited",
    url="https://cdn.shopify.com/s/files/1/0379/1640/9988/files/length-calculation.pdf",
    note="Read for the method, a quarter or half circle plus the straight ends, and its worked example of 857 mm.",
)
HANSA_FLEX = Source(
    title="Quick reference folder",
    publisher="HANSA-FLEX",
    license_status="method_cited",
    url="https://www.hansa-flex.de/fileadmin/hansaflex/Technical_Information/English/Quick_Reference_Folder_EN.pdf",
    note="Read for the allowance: design length times 1 + Z1 + Z2, with 0.05 for the flexibility and 0.02 for the "
    "change of length under pressure in its example.",
)
HYDRASPECMA = Source(
    title="Calculation of hose length (2025)",
    publisher="HydraSpecma",
    license_status="method_cited",
    url="https://www.hydraspecma.com/media/bcddfyi0/hs-web_en_calculationhoselength_2025.pdf",
    note="Read for how the length is measured, from sealing face to sealing face or to the centre line of an elbow, "
    "and for the need to add the travel.",
)


def _formula(v, ctx):
    bent = math.pi * v["bend_radius"] * v["bend_angle"] / 180.0
    drawn = v["first_straight"] + v["second_straight"] + bent + v["travel"]
    if v["minimum_bend_radius"] is not None and v["bend_radius"] < v["minimum_bend_radius"]:
        ctx.warn(
            "bend_too_tight",
            f"The bend radius of {v['bend_radius']:g} mm is below the {v['minimum_bend_radius']:g} mm the hose allows; "
            "it would kink or fail early.",
        )
    return {
        "hose_length": drawn * (1.0 + v["length_allowance"]),
        "design_length": drawn,
        "bent_length": bent,
    }


def _straight(name: str, which: str, symbol: str) -> Param:
    return Param(
        name,
        f"Straight part at the {which} end up to the bend, with the fitting. It must be at least the fitting and the "
        "free length the hose maker asks for.",
        unit="mm",
        symbol=symbol,
        hard_min=0.0,
    )


register(
    Calculation(
        id=CALC_ID,
        name="Hydraulic hose assembly length with a bend",
        version="1.0.0",
        summary=(
            "Length to order for a hydraulic hose with one bend of any angle, for example 90° or a 180° loop: the "
            "straight ends, the arc on the centre line, the travel of a moving end and an allowance for the change "
            "of length under pressure. The bend is checked against the smallest radius of the hose."
        ),
        keywords=(
            "hose length",
            "hose assembly",
            "bend radius",
            "minimum bend radius",
            "hose loop",
            "hose routing",
            "moving hose",
            "软管长度",
            "软管总成",
            "弯曲半径",
            "最小弯曲半径",
            "软管布置",
        ),
        inputs=(
            _straight("first_straight", "first", "l_1"),
            _straight("second_straight", "second", "l_2"),
            Param(
                "bend_angle",
                "Angle of the bend: 0 for a straight hose, 90 for a corner, 180 for a loop back.",
                unit="deg",
                symbol="θ",
                hard_min=0.0,
                hard_max=360.0,
            ),
            positive("bend_radius", "Radius of the bend on the centre line of the hose.", "mm", "R"),
            Param(
                "travel",
                "Travel of a moving end that the hose has to follow, along its straight part.",
                unit="mm",
                symbol="T",
                required=False,
                default=0.0,
                default_reason="both ends fixed",
                hard_min=0.0,
            ),
            Param(
                "length_allowance",
                "Extra share of the length for slack and shortening under pressure, for example 0.07 (HANSA-FLEX: 0.05 "
                "for flexibility and 0.02 for the change of length).",
                symbol="z",
                required=False,
                default=0.0,
                default_reason="no allowance asked for",
                hard_min=0.0,
                hard_max=0.5,
            ),
            positive(
                "minimum_bend_radius",
                "Smallest bend radius of the hose from its data sheet.",
                "mm",
                "R_min",
                required=False,
            ),
        ),
        outputs=(
            Output("hose_length", "Length of the hose assembly to order.", "mm", "L_H"),
            Output("design_length", "Length without the allowance.", "mm", "L_0"),
            Output("bent_length", "Length of the arc.", "mm", "L_B"),
        ),
        formulas=(
            "L_B = π·R·θ/180°",
            "L_0 = l_1 + l_2 + L_B + T",
            "L_H = L_0·(1 + z)",
        ),
        assumptions=(
            "The hose lies in one plane, bends in a circle and is not twisted.",
            "In a loop the two straight parts run parallel and the free end moves along them.",
        ),
        limitations=(
            "Makers give a larger bend radius for hoses that flex all the time; use that one.",
            "Tolerances of the cut length and the angle between two elbow fittings are not covered.",
        ),
        sources=(LENGTH_SHEET, HANSA_FLEX, HYDRASPECMA),
        related=("mechanical/F-5002", "mechanical/F-5003"),
        formula=_formula,
    )
)
