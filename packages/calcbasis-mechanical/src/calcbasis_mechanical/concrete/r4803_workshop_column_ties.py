"""mechanical/R-4803 — Links and top plate of a workshop column in an earthquake (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ._beam import (
    GRADES,
    SCOPE,
    gb50010,
)

CALC_ID = "mechanical/R-4803"
TIES_AT = {  # Table 11.5.2: least diameter in mm for the three columns of grade and site
    "top": (8.0, 8.0, 6.0),
    "base": (10.0, 8.0, 6.0),
    "corner_top": (10.0, 10.0, 8.0),
    "crane_beam": (10.0, 8.0, 8.0),
    "corbel": (10.0, 8.0, 8.0),
    "braced_base": (10.0, 8.0, 8.0),
    "braced_top": (10.0, 10.0, 8.0),
    "restrained": (10.0, 10.0, 8.0),
}


def _formula(v, ctx):
    grade, site, zone = v["seismic_grade"], v["site"], v["zone"]
    hard = site == "III_IV"
    place = {"one": 0, "two": 0 if hard else 1, "three": 1 if hard else 2, "four": 2}[grade]
    height = v["height"]
    if zone == "corbel" and v["corbel_height"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the corbel zone needs corbel_height.",
            hint="Give the whole height of the corbel.",
        )
    length = {
        "top": max(500.0, height),
        "corner_top": max(500.0, height),
        "braced_top": max(500.0, height, 600.0),
        "crane_beam": v["crane_beam_height"] + 300.0 if v["crane_beam_height"] is not None else None,
        "corbel": v["corbel_height"],
        "base": v["base_depth"] + 500.0,
        "braced_base": max(v["base_depth"] + 500.0, 600.0),
        "restrained": 600.0,
    }[zone]
    if length is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the crane beam zone needs crane_beam_height.",
            hint="Give the height of the crane girder with its rail seat, from the foot of the upper column to its top.",
        )
    least = TIES_AT[zone][place]
    result = {"zone_length": length, "least_diameter": least, "largest_spacing": 100.0}
    uses = []
    if (v["tie_diameter"] is None) != (v["tie_spacing"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the links need tie_diameter and tie_spacing.",
            hint="Give both, or leave both out.",
        )
    if v["tie_diameter"] is not None:
        uses += [least / v["tie_diameter"], v["tie_spacing"] / 100.0]
    if v["restraint_drop"] is not None:
        if zone not in ("top", "corner_top", "braced_top"):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: restraint_drop is for the top of the column.",
                hint="Choose one of the three zones at the top.",
            )
        if v["restraint_drop"] <= 2.0 * height:
            result |= {"plate_length": height, "least_plate_length": max(height / 2.0, 300.0)}
            volume = {"one": 1.2, "two": 1.0}.get(grade, 0.8)
            if v["eccentricity"] is not None:
                ratio = v["eccentricity"] / height
                if ratio > 0.25 * (1.0 + 1e-9):
                    ctx.warn(
                        "large_eccentricity",
                        "The force at the top lies further out than a quarter of the depth. The rule for the links stops there, so check this short piece of column by itself.",
                    )
                if ratio >= 1.0 / 6.0 * (1.0 - 1e-9):
                    result["least_volume"] = volume
                    if v["tie_volume"] is not None:
                        uses.append(volume / v["tie_volume"])
            if v["plate"] is not None:
                uses.append(result["least_plate_length"] / v["plate"])
    if uses:
        result["utilization"] = 100.0 * max(uses)
        if max(uses) > 1.0 + 1e-9:
            ctx.warn("too_weak", "The links or the plate do not meet the least values.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Links and top plate of a workshop column in an earthquake (GB/T 50010)",
        version="1.0.0",
        summary="Length of the zones with close links, their least diameter and spacing, and the steel plate at the top of a workshop column that is hinged to the roof beam, to GB/T 50010, 11.5.2 and 11.5.3.",
        keywords=(
            "workshop column",
            "bent column",
            "links",
            "stirrups",
            "confined zone",
            "hinged column",
            "top plate",
            "crane column",
            "GB/T 50010",
            "铰接排架柱",
            "厂房柱",
            "箍筋加密区",
            "柱顶预埋钢板",
            "牛腿",
            "抗震构造",
        ),
        inputs=(
            GRADES,
            Param("site", "Class of the site.", kind="choice", choices=("I_II", "III_IV")),
            Param(
                "zone",
                "Part of the column. top, base: ordinary ends. corner_top: top of a corner column. crane_beam: beside the crane girder. corbel: at the corbel. braced_top, braced_base: ends where a brace meets the column. restrained: a place where something stops the column from moving.",
                kind="choice",
                choices=(
                    "top",
                    "corner_top",
                    "braced_top",
                    "crane_beam",
                    "corbel",
                    "base",
                    "braced_base",
                    "restrained",
                ),
            ),
            positive(
                "height",
                "Depth of the column section in the plane of the frame. At the top: that of the top.",
                "mm",
                "h",
            ),
            Param(
                "base_depth",
                "From the top of the footing to the floor inside.",
                unit="mm",
                symbol="h_f",
                default=500.0,
                default_reason="a usual depth",
                hard_min=0.0,
            ),
            positive(
                "crane_beam_height",
                "From the foot of the upper column to the top of the crane girder.",
                "mm",
                "h_c",
                False,
            ),
            positive("corbel_height", "Whole height of the corbel.", "mm", "h_b", False),
            positive("tie_diameter", "Diameter of the links.", "mm", "d_v", False),
            positive("tie_spacing", "Distance between the links.", "mm", "s", False),
            not_negative(
                "restraint_drop",
                "From the top of the column down to a place that something holds sideways, such as a stiff wall.",
                "mm",
                "h_r",
                False,
            ),
            not_negative(
                "eccentricity", "Distance of the force at the top from the middle of the section.", "mm", "e_0", False
            ),
            positive("tie_volume", "Volume of the links over that of the concrete.", "percent", "ρ_v", False),
            positive("plate", "Length of the steel plate at the top in the plane of the frame.", "mm", "l_p", False),
        ),
        outputs=(
            Output("zone_length", "Length of the zone with close links.", "mm", "l_z"),
            Output("least_diameter", "Least diameter of the links.", "mm", "d_min"),
            Output("largest_spacing", "Largest distance between the links.", "mm", "s_max"),
            Output("plate_length", "Length of the plate that the code prefers.", "mm", "l_1"),
            Output("least_plate_length", "Length that the plate must have in any case.", "mm", "l_2"),
            Output("least_volume", "Least volume ratio of the links at a restrained top.", "percent", "ρ_min"),
            Output("utilization", "The worst of the needed values over those that are there.", "percent", "η"),
        ),
        formulas=(
            "top: l_z = max(500 mm, h)",
            "crane girder: l_z = h_c + 300 mm; corbel: l_z = h_b",
            "base: l_z = h_f + 500 mm; brace or restraint: l_z ≥ 600 mm (300 mm to each side)",
            "d_min from Table 11.5.2, s_max = 100 mm",
            "restraint within 2·h of the top: l_1 = h, l_2 = max(h/2, 300 mm)",
            "h/6 ≤ e_0 ≤ h/4: ρ_min = 1.2 % (grade one), 1.0 % (two), 0.8 % (three, four)",
        ),
        assumptions=(
            "A brace that meets the column at its end is taken with 300 mm to each side of the joint, so that zone is at least 600 mm long.",
        ),
        limitations=(
            SCOPE,
            "For concrete columns of single storey workshops that are hinged to the roof beams.",
            "The page does not check the bending and shear of the column. A stiff wall beside a column makes a short column, which also needs its own shear check.",
        ),
        sources=(gb50010("11.5.2 and 11.5.3, Table 11.5.2", "Zones, links and plate."),),
        related=(
            "mechanical/R-4801",
            "mechanical/R-4804",
            "mechanical/R-4303",
        ),
        formula=_formula,
    )
)
