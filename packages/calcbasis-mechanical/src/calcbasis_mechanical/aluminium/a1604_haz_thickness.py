"""mechanical/A-1604 — effective thickness of a welded aluminium plate (GB 50429-2007)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._gb50429 import GB_NOTE, HAZ_FACTOR, bad, choice, gb50429, load, positive

CALC_ID = "mechanical/A-1604"


def _formula(v, ctx):
    thickness, width, zone = v["thickness"], v["width"], v["haz_width"]
    if zone > width * (1.0 + 1.0e-9):
        raise bad("The heat-affected zone is wider than the plate.", "Enter at most the width of the plate.")
    outside_zone = thickness
    if v["stress"] == "compression" and v["buckling_thickness"] is not None:
        outside_zone = v["buckling_thickness"]
        if outside_zone > thickness:
            raise bad("buckling_thickness is above the thickness of the plate.", "Check buckling_thickness.")
    soft = v["haz_factor"] * thickness
    inside = min(soft, outside_zone)
    area = zone * inside + (width - zone) * outside_zone
    return {
        "zone_thickness": inside,
        "effective_area": area,
        "area_share": area / (width * thickness),
        "haz_thickness": soft,
        "outside_thickness": outside_zone,
        "lost_area": width * thickness - area,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Effective thickness of welded aluminium plates (GB 50429)",
        version="1.0.0",
        summary=(
            "Thickness that counts in the heat-affected zone of a welded aluminium plate and the effective area of "
            "the whole plate by GB 50429-2007, in tension or in compression with local buckling."
        ),
        keywords=(
            "heat affected zone effective thickness",
            "welded aluminium plate effective area",
            "HAZ reduced section aluminum",
            "热影响区 有效厚度",
            "焊接铝板 有效截面积",
        ),
        inputs=(
            choice("stress", "Stress in the plate.", "tension", "compression"),
            positive("width", "Width of the plate.", "mm", "b"),
            positive("thickness", "Thickness of the plate.", "mm", "t"),
            HAZ_FACTOR,
            load("haz_width", "Width of all heat-affected zones in this plate together (A-1202).", "mm", "b_z"),
            positive(
                "buckling_thickness",
                "Effective thickness for local buckling (A-1601); the full thickness if left out.",
                "mm",
                "t_e",
                required=False,
            ),
        ),
        outputs=(
            Output("zone_thickness", "Thickness that counts inside the zone.", "mm", "t_z"),
            Output("effective_area", "Effective area of the plate.", "mm**2", "A_pe"),
            Output("area_share", "Effective over real area.", "1", "ρ_A"),
            Output("lost_area", "Area that does not count.", "mm**2", "ΔA"),
            Output("haz_thickness", "Thickness for the lost strength alone.", "mm", "t_ehaz", intermediate=True),
            Output("outside_thickness", "Thickness that counts outside the zone.", "mm", "t_o", intermediate=True),
        ),
        formulas=(
            "t_ehaz = ρ_haz·t",
            "t_o = t in tension, t_e in compression; t_z = min(t_ehaz, t_o)",
            "A_pe = b_z·t_z + (b − b_z)·t_o, ρ_A = A_pe/(b·t), ΔA = b·t − A_pe",
        ),
        assumptions=("The design strength stays that of the base metal; only the thickness is lowered.",),
        limitations=(
            GB_NOTE,
            "A plate in bending is partly in tension and partly in compression: split it at the neutral axis.",
        ),
        sources=(
            gb50429("5.3.1, 5.3.2, 5.4.1", "Effective thickness in the zone, and the smaller of both in compression."),
        ),
        related=("mechanical/A-1201", "mechanical/A-1202", "mechanical/A-1601"),
        formula=_formula,
    )
)
