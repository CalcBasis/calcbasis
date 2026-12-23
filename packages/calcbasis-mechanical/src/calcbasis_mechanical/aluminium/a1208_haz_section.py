"""mechanical/A-1208 — section properties of a welded aluminium section with its soft zones (GB 50429-2007)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, Param, Source, register

from ._gb50429 import EPS, GB_NOTE, HAZ_FACTOR, bad, gb50429, load, positive

CALC_ID = "mechanical/A-1208"


def _formula(v, ctx):
    area, inertia, level, depth = v["area"], v["inertia"], v["centroid_height"], v["depth"]
    if level >= depth:
        raise bad("The centroid lies outside the depth of the section.", "Measure centroid_height from the lower edge.")
    lost = 1.0 - v["haz_factor"]
    zones = []
    for row in v["zones"]:
        size, middle = row["zone_width"] * row["zone_height"], row["zone_level"]
        if middle - row["zone_height"] / 2.0 < -EPS * depth or middle + row["zone_height"] / 2.0 > depth * (1.0 + EPS):
            raise bad("A zone reaches beyond the depth of the section.", "Check zone_level and zone_height.")
        zones.append((size, middle, row["zone_height"]))
    soft = sum(size for size, _, _ in zones)
    if soft > area * (1.0 + EPS):
        raise bad("The zones cover more than the gross area.", "Enter each zone once.")
    kept = area - lost * soft
    centre = (area * level - lost * sum(size * middle for size, middle, _ in zones)) / kept
    left = inertia + area * (level - centre) ** 2
    left -= lost * sum(size * (height**2 / 12.0 + (middle - centre) ** 2) for size, middle, height in zones)
    if left <= 0.0:
        raise bad("The zones take away the whole second moment of area.", "Check inertia and the zones.")
    return {
        "effective_area": kept,
        "effective_inertia": left,
        "modulus_top": left / (depth - centre),
        "modulus_bottom": left / centre,
        "effective_centroid": centre,
        "centroid_shift": centre - level,
        "effective_radius": sqrt(left / kept),
        "haz_area": soft,
        "area_ratio": kept / area,
        "inertia_ratio": left / inertia,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Section properties of a welded aluminium section (GB 50429)",
        version="1.0.0",
        summary=(
            "Area, second moment of area, centroid and section moduli of an aluminium section after the soft zones "
            "beside its welds are made thinner, as GB 50429-2007 asks for."
        ),
        keywords=(
            "welded aluminium section modulus HAZ",
            "effective inertia heat affected zone aluminum",
            "aluminium section properties after welding",
            "centroid shift aluminium weld",
            "铝合金焊接截面 惯性矩",
            "热影响区 截面模量 折减",
        ),
        inputs=(
            positive("area", "Gross area.", "mm**2", "A"),
            positive("inertia", "Gross second moment of area about the axis of bending.", "mm**4", "I"),
            positive("depth", "Depth of the section, square to the axis of bending.", "mm", "h"),
            positive("centroid_height", "Height of the centroid above the lower edge.", "mm", "y_c"),
            HAZ_FACTOR,
            Param(
                "zones",
                "Rectangles of softened metal, each entered once.",
                kind="table",
                symbol="i",
                max_rows=20,
                fields=(
                    positive("zone_width", "Size of the zone along the axis of bending.", "mm", "b_i"),
                    positive("zone_height", "Size of the zone square to the axis of bending.", "mm", "h_i"),
                    load("zone_level", "Height of the middle of the zone above the lower edge.", "mm", "y_i"),
                ),
            ),
        ),
        outputs=(
            Output("effective_area", "Effective area.", "mm**2", "A_e"),
            Output("effective_inertia", "Effective second moment of area.", "mm**4", "I_e"),
            Output("modulus_top", "Effective section modulus at the upper edge.", "mm**3", "W_t"),
            Output("modulus_bottom", "Effective section modulus at the lower edge.", "mm**3", "W_b"),
            Output("effective_centroid", "Height of the effective centroid above the lower edge.", "mm", "y_e"),
            Output("centroid_shift", "Shift of the centroid, upwards positive.", "mm", "Δy"),
            Output("effective_radius", "Effective radius of gyration.", "mm", "i_e"),
            Output("haz_area", "Area of the soft zones.", "mm**2", "A_haz", intermediate=True),
            Output("area_ratio", "Effective over gross area.", "1", "A_e/A", intermediate=True),
            Output("inertia_ratio", "Effective over gross second moment of area.", "1", "I_e/I", intermediate=True),
        ),
        formulas=(
            "A_i = b_i·h_i, A_haz = ΣA_i, r = 1 − ρ_haz",
            "A_e = A − r·A_haz",
            "y_e = (A·y_c − r·Σ(A_i·y_i))/A_e, Δy = y_e − y_c",
            "I_e = I + A·(y_c − y_e)² − r·Σ(A_i·(h_i²/12 + (y_i − y_e)²))",
            "W_t = I_e/(h − y_e), W_b = I_e/y_e, i_e = √(I_e/A_e)",
        ),
        assumptions=(
            "The thinner metal stays centred on the same middle line, so a zone keeps the share ρ_haz of its own area "
            "and of its own second moment of area.",
            "All zones share one strength factor.",
        ),
        limitations=(
            GB_NOTE,
            "Local buckling and holes are not included. In compression the smaller of the two thicknesses counts "
            "(A-1604).",
            "Bending about one main axis. Run it again for the other axis.",
        ),
        sources=(
            gb50429(
                "5.3.1, 5.3.2, 5.4.1 to 5.4.3 and figure 5.4.2", "Reduced thickness in the zone; effective section."
            ),
            Source(
                title="Parallel axis theorem for the reduced section",
                publisher="CalcBasis",
                license_status="own_derivation",
                note="The code gives the thickness; area, centroid and second moment of area follow from geometry.",
            ),
        ),
        related=("mechanical/A-1202", "mechanical/A-1604", "mechanical/A-3001"),
        formula=_formula,
    )
)
