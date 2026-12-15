"""mechanical/P-103 — European steel tube dimensions by DN and wall thickness (EN 10220 data)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p101_steel_pipe_dimensions import STEEL_DENSITY, dimensions

CALC_ID = "mechanical/P-103"

EN_10220 = Source(
    title="EN 10220, Seamless and welded steel tubes - Dimensions and masses per unit length (outside "
    "diameters as in ISO 4200)",
    license_status="method_cited",
    note="The standard was not read. The outside diameters, the list of wall thicknesses and the thinnest "
    "and thickest wall offered for each diameter are held here as our own list, read 2026-12-15 from the "
    "size charts of a piping reference site (Projectmaterials, 'EU pipe sizes: EN 10220 and EN ISO 1127'). "
    "The assignment of DN to outside diameter (DN 15 = 21.3 mm ... DN 1200 = 1219 mm) is the usual one of "
    "EN flange and fitting standards, stated from memory. Mass uses the steel density 7850 kg/m³, the "
    "basis of the standard's formula M = 0.0246615·(D − T)·T.",
    url="https://blog.projectmaterials.com/pipes/pipe-tube-sizes/en-10220-1127-eu-pipe-sizes-charts",
)

# DN: (outside diameter, thinnest wall, thickest wall) in mm
SIZES = {
    "DN6": (10.2, 0.5, 2.6),
    "DN8": (13.5, 0.5, 3.6),
    "DN10": (17.2, 0.5, 4.5),
    "DN15": (21.3, 0.5, 5.4),
    "DN20": (26.9, 0.5, 8.0),
    "DN25": (33.7, 0.5, 8.8),
    "DN32": (42.4, 0.5, 10.0),
    "DN40": (48.3, 0.6, 12.5),
    "DN50": (60.3, 0.6, 16.0),
    "DN65": (76.1, 0.8, 20.0),
    "DN80": (88.9, 0.8, 25.0),
    "DN100": (114.3, 1.2, 32.0),
    "DN125": (139.7, 1.6, 40.0),
    "DN150": (168.3, 1.6, 50.0),
    "DN200": (219.1, 1.8, 65.0),
    "DN250": (273.0, 2.0, 65.0),
    "DN300": (323.9, 2.6, 65.0),
    "DN350": (355.6, 2.6, 65.0),
    "DN400": (406.4, 2.6, 65.0),
    "DN450": (457.0, 3.2, 65.0),
    "DN500": (508.0, 3.2, 65.0),
    "DN600": (610.0, 3.2, 65.0),
    "DN700": (711.0, 4.0, 65.0),
    "DN800": (813.0, 4.0, 65.0),
    "DN900": (914.0, 4.0, 65.0),
    "DN1000": (1016.0, 4.0, 65.0),
    "DN1200": (1219.0, 5.0, 65.0),
}
WALLS = (
    0.5, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.3, 2.6, 2.9, 3.2, 3.6, 4.0, 4.5, 5.0, 5.4, 5.6, 6.3, 7.1, 8.0,
    8.8, 10.0, 11.0, 12.5, 14.2, 16.0, 17.5, 20.0, 22.2, 25.0, 28.0, 30.0, 32.0, 36.0, 40.0, 45.0, 50.0, 55.0,
    60.0, 65.0,
)  # fmt: skip

# sizes where the EN outside diameter differs from ASME B36.10 pipe of the same DN by more than 1 mm
NPS_DIFFERENCE = {"DN65": 73.0, "DN125": 141.3}


def _formula(v, ctx):
    od, thinnest, thickest = SIZES[v["nominal_size"]]
    wall = v["wall_thickness"]
    if wall < thinnest - 1e-9 or wall > thickest + 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: {v['nominal_size']} ({od:g} mm) is listed with walls from "
            f"{thinnest:g} to {thickest:g} mm, and {wall:g} mm is outside that. No result is returned.",
            hint="Check the unit of wall_thickness, or use mechanical/P-105 for a tube that is not a listed size.",
        )
    out = dimensions(od, wall, STEEL_DENSITY)
    if not any(abs(wall - w) < 1e-9 for w in WALLS):
        nearest = min(WALLS, key=lambda w: abs(w - wall))
        ctx.warn(
            "not_a_listed_thickness",
            f"{wall:g} mm is not one of the wall thicknesses of the standard series; the nearest is {nearest:g} mm. "
            "The dimensions are calculated for the thickness given.",
        )
    if v["nominal_size"] in NPS_DIFFERENCE:
        ctx.warn(
            "differs_from_nps_pipe",
            f"{v['nominal_size']} tube to EN 10220 is {od:g} mm, but ASME B36.10 pipe of the same DN is "
            f"{NPS_DIFFERENCE[v['nominal_size']]:g} mm. Check which one the flanges and fittings are made for.",
        )
    ctx.warn(
        "nominal_wall",
        "The wall thickness is nominal. The tube's technical delivery standard (for example EN 10216-2) sets the "
        "under-tolerance, which pressure design must subtract.",
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="European steel tube dimensions by DN (EN 10220 data)",
        version="1.0.0",
        summary=(
            "Outside diameter, inside diameter, flow area and mass per metre of European steel tube from its DN "
            "(DN 6 to DN 1200) and wall thickness, with a check that the wall is one the standard series offers "
            "for that diameter."
        ),
        keywords=(
            "EN 10220",
            "ISO 4200",
            "DN outside diameter",
            "European pipe sizes",
            "88.9 x 3.2",
            "metric pipe dimensions",
            "欧标钢管尺寸",
            "钢管外径壁厚",
        ),
        inputs=(
            Param(
                "nominal_size",
                'Nominal size as text, "DN15" to "DN1200". It selects the outside diameter (DN100 is 114.3 mm).',
                kind="choice",
                choices=tuple(SIZES),
            ),
            Param(
                "wall_thickness",
                "Nominal wall thickness. European tube is ordered by outside diameter and wall, for example "
                "114.3 x 3.6; there are no schedule numbers.",
                unit="mm",
                symbol="T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("outside_diameter", "Outside diameter.", "mm", "D"),
            Output("inside_diameter", "Inside diameter D − 2T with the nominal wall.", "mm", "d"),
            Output("mass_per_length", "Mass of plain-end tube per unit length.", "kg/m", "m"),
            Output("wall_thickness", "Nominal wall thickness.", "mm", "T", intermediate=True),
            Output("flow_area", "Cross-sectional area of the bore.", "mm**2", "A", intermediate=True),
            Output("diameter_to_thickness_ratio", "D / T.", "1", intermediate=True),
        ),
        formulas=(
            "look-up of D by DN",
            "d = D − 2·T",
            "m = π·(D − T)·T·ρ",
        ),
        assumptions=(
            "Steel density 7850 kg/m³, the basis of the tabulated masses; austenitic stainless tube is about "
            "1.5 % heavier.",
            "Only the preferred outside diameters (series 1) are listed.",
        ),
        limitations=(
            "Series 2 and 3 outside diameters (for example 30, 38, 57, 108, 133, 159 mm) are not included; use "
            "mechanical/P-105 for those.",
            "Whether a diameter and wall combination is actually stocked depends on the tube standard and mill.",
            "Stainless tube to EN ISO 1127 has its own thickness series, not covered here.",
        ),
        sources=(EN_10220,),
        related=("mechanical/P-101", "mechanical/P-104", "mechanical/P-105", "mechanical/P-206"),
        formula=_formula,
    )
)
