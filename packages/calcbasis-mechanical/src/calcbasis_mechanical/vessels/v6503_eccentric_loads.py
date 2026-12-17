"""mechanical/V-6503 — moment and eccentricity from equipment hung off the side of a vessel."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/V-6503"
G = 9.80665

STATICS = Source(
    title="Statics: resultant of parallel forces; stress in a thin ring section under axial load and moment",
    license_status="public_domain_theory",
    note="Weights at offsets x_i, y_i from the vessel axis are equivalent to their sum on the axis with the "
    "moments ΣW·y and ΣW·x. On a thin circular section of mean diameter D the stress W/(π·D·t) ± 4·M/(π·D²·t) "
    "changes sign when the eccentricity M/W exceeds D/4. Textbook statics; the treatment of side-mounted "
    "equipment follows common vessel design practice (Moss, Pressure Vessel Design Manual, not read).",
)


def _formula(v, ctx):
    mass = sum(row["mass"] for row in v["items"])
    mx = sum(row["mass"] * row["offset_x"] for row in v["items"]) * G / 1000.0  # kN·m about y
    my = sum(row["mass"] * row["offset_y"] for row in v["items"]) * G / 1000.0
    weight = mass * G / 1000.0
    moment = math.hypot(mx, my)
    e = moment / weight
    out = {
        "total_weight": weight,
        "eccentric_moment": moment,
        "eccentricity": e * 1000.0,
        "moment_from_x": mx,
        "moment_from_y": my,
        "total_mass": mass,
    }
    d = v["support_diameter"]
    if d is not None:
        ratio = e * 1000.0 / (d / 4.0)
        out["kern_ratio"] = ratio
        if ratio > 1.0:
            ctx.warn(
                "uplift_on_section",
                f"The eccentricity ({e * 1000.0:.0f} mm) is beyond D/4 = {d / 4.0:.0f} mm: under these weights "
                "alone one side of the section is in tension.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Eccentric loads from side-mounted equipment",
        version="1.0.0",
        summary=(
            "Combines the weights of the vessel and of items hung off its side (reboiler, platforms, piping, "
            "davit load) into the total weight, the moment about the vessel axis and the eccentricity, with a "
            "check of whether a circular support section stays in compression."
        ),
        keywords=(
            "eccentric load",
            "side-mounted reboiler",
            "offset weight moment",
            "eccentricity",
            "attached equipment",
            "偏心载荷",
            "侧挂再沸器",
            "外挂设备",
            "偏心弯矩",
            "偏心距",
        ),
        inputs=(
            Param(
                "items",
                "Vessel and attached items with the position of each centre of gravity from the vessel axis "
                "(the vessel itself at 0, 0).",
                kind="table",
                fields=(
                    Param("mass", "Mass of the item.", unit="kg", hard_min=0.0, hard_min_exclusive=True),
                    Param("offset_x", "Offset from the axis in x.", unit="m", hard_min=-100.0, hard_max=100.0),
                    Param("offset_y", "Offset from the axis in y.", unit="m", hard_min=-100.0, hard_max=100.0),
                ),
                min_rows=1,
                max_rows=50,
            ),
            Param(
                "support_diameter",
                "Mean diameter of the circular section carrying the load, such as the skirt (optional).",
                unit="mm",
                symbol="D",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("total_weight", "Sum of the weights.", "kN", "W"),
            Output("eccentric_moment", "Resultant moment about the vessel axis.", "kN*m", "M"),
            Output("eccentricity", "Distance of the resultant from the axis.", "mm", "e"),
            Output("kern_ratio", "Eccentricity over D/4 (with the diameter); above 1 one side lifts.", "1", "4·e/D"),
            Output("moment_from_x", "Moment from the x offsets.", "kN*m", "M_x", intermediate=True),
            Output("moment_from_y", "Moment from the y offsets.", "kN*m", "M_y", intermediate=True),
            Output("total_mass", "Sum of the masses.", "kg", "m", intermediate=True),
        ),
        formulas=(
            "W = g·Σm_i",
            "M_x = g·Σm_i·x_i, M_y = g·Σm_i·y_i, M = √(M_x² + M_y²)",
            "e = M/W;  no tension on a thin ring if e ≤ D/4",
        ),
        assumptions=("Static weights only, acting vertically; rigid attachments.",),
        limitations=(
            "The moment is constant below the lowest attachment; add it to the wind or earthquake moment in the "
            "most unfavourable direction (mechanical/V-2011, V-6101, V-6104).",
            "Local stresses in the shell at the supports of the attached item are not covered.",
        ),
        sources=(STATICS,),
        related=("mechanical/V-6502", "mechanical/V-2011", "mechanical/V-6101", "mechanical/V-6104"),
        formula=_formula,
    )
)
