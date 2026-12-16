"""mechanical/P-101 — dimensions of welded and seamless steel pipe by NPS and schedule (ASME B36.10M data)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-101"

ASME_B36_10M_DATA = Source(
    title="ASME B36.10M, Welded and Seamless Wrought Steel Pipe",
    publisher="ASME",
    license_status="method_cited",
    note="Outside diameters and wall thicknesses per size and schedule, entered as data in inches. No text or "
    "complete table is reproduced. The values were entered from the dimensions in general use and compared "
    "with the tables of the Wikipedia article 'Nominal Pipe Size', which cites the 2015 edition. They agree, "
    "except that the article keeps older truncated values for some walls (0.437 in where this table has "
    "0.438 in, a difference of 0.001 in); XXS for NPS 10 and 12 is not in the article. Schedule 10 for NPS 1/8 "
    "to 12 was added from the same article. The standard also lists schedule 5 and many walls without a "
    "schedule number; those are not in this table. Not checked against the current edition itself.",
)

INCH = 25.4  # mm
STEEL_DENSITY = 7850.0  # kg/m³, the density behind the plain-end mass formula of the standard

# NPS label: (DN, outside diameter in inches)
SIZES: dict[str, tuple[int, float]] = {
    "1/8": (6, 0.405),
    "1/4": (8, 0.540),
    "3/8": (10, 0.675),
    "1/2": (15, 0.840),
    "3/4": (20, 1.050),
    "1": (25, 1.315),
    "1-1/4": (32, 1.660),
    "1-1/2": (40, 1.900),
    "2": (50, 2.375),
    "2-1/2": (65, 2.875),
    "3": (80, 3.500),
    "3-1/2": (90, 4.000),
    "4": (100, 4.500),
    "5": (125, 5.563),
    "6": (150, 6.625),
    "8": (200, 8.625),
    "10": (250, 10.750),
    "12": (300, 12.750),
    "14": (350, 14.000),
    "16": (400, 16.000),
    "18": (450, 18.000),
    "20": (500, 20.000),
    "24": (600, 24.000),
}
DN_TO_NPS = {f"DN{dn}": nps for nps, (dn, _) in SIZES.items()}
SIZE_CHOICES = tuple(SIZES) + tuple(DN_TO_NPS)

SCHEDULES = ("STD", "XS", "XXS", "10", "20", "30", "40", "60", "80", "100", "120", "140", "160")

# NPS label: {schedule or weight class: wall thickness in inches}
WALLS: dict[str, dict[str, float]] = {
    "1/8": {"10": 0.049, "40": 0.068, "STD": 0.068, "80": 0.095, "XS": 0.095},
    "1/4": {"10": 0.065, "40": 0.088, "STD": 0.088, "80": 0.119, "XS": 0.119},
    "3/8": {"10": 0.065, "40": 0.091, "STD": 0.091, "80": 0.126, "XS": 0.126},
    "1/2": {"10": 0.083, "40": 0.109, "STD": 0.109, "80": 0.147, "XS": 0.147, "160": 0.188, "XXS": 0.294},
    "3/4": {"10": 0.083, "40": 0.113, "STD": 0.113, "80": 0.154, "XS": 0.154, "160": 0.219, "XXS": 0.308},
    "1": {"10": 0.109, "40": 0.133, "STD": 0.133, "80": 0.179, "XS": 0.179, "160": 0.250, "XXS": 0.358},
    "1-1/4": {"10": 0.109, "40": 0.140, "STD": 0.140, "80": 0.191, "XS": 0.191, "160": 0.250, "XXS": 0.382},
    "1-1/2": {"10": 0.109, "40": 0.145, "STD": 0.145, "80": 0.200, "XS": 0.200, "160": 0.281, "XXS": 0.400},
    "2": {"10": 0.109, "40": 0.154, "STD": 0.154, "80": 0.218, "XS": 0.218, "160": 0.344, "XXS": 0.436},
    "2-1/2": {"10": 0.120, "40": 0.203, "STD": 0.203, "80": 0.276, "XS": 0.276, "160": 0.375, "XXS": 0.552},
    "3": {"10": 0.120, "40": 0.216, "STD": 0.216, "80": 0.300, "XS": 0.300, "160": 0.438, "XXS": 0.600},
    "3-1/2": {"10": 0.120, "40": 0.226, "STD": 0.226, "80": 0.318, "XS": 0.318, "XXS": 0.636},
    "4": {"10": 0.120, "40": 0.237, "STD": 0.237, "80": 0.337, "XS": 0.337, "120": 0.438, "160": 0.531, "XXS": 0.674},
    "5": {"10": 0.134, "40": 0.258, "STD": 0.258, "80": 0.375, "XS": 0.375, "120": 0.500, "160": 0.625, "XXS": 0.750},
    "6": {"10": 0.134, "40": 0.280, "STD": 0.280, "80": 0.432, "XS": 0.432, "120": 0.562, "160": 0.719, "XXS": 0.864},
    "8": {
        "10": 0.148,
        "20": 0.250,
        "30": 0.277,
        "40": 0.322,
        "STD": 0.322,
        "60": 0.406,
        "80": 0.500,
        "XS": 0.500,
        "100": 0.594,
        "120": 0.719,
        "140": 0.812,
        "160": 0.906,
        "XXS": 0.875,
    },
    "10": {
        "10": 0.165,
        "20": 0.250,
        "30": 0.307,
        "40": 0.365,
        "STD": 0.365,
        "60": 0.500,
        "XS": 0.500,
        "80": 0.594,
        "100": 0.719,
        "120": 0.844,
        "140": 1.000,
        "XXS": 1.000,
        "160": 1.125,
    },
    "12": {
        "10": 0.180,
        "20": 0.250,
        "30": 0.330,
        "STD": 0.375,
        "40": 0.406,
        "XS": 0.500,
        "60": 0.562,
        "80": 0.688,
        "100": 0.844,
        "120": 1.000,
        "XXS": 1.000,
        "140": 1.125,
        "160": 1.312,
    },
    "14": {
        "10": 0.250,
        "20": 0.312,
        "30": 0.375,
        "STD": 0.375,
        "40": 0.438,
        "XS": 0.500,
        "60": 0.594,
        "80": 0.750,
        "100": 0.938,
        "120": 1.094,
        "140": 1.250,
        "160": 1.406,
    },
    "16": {
        "10": 0.250,
        "20": 0.312,
        "30": 0.375,
        "STD": 0.375,
        "40": 0.500,
        "XS": 0.500,
        "60": 0.656,
        "80": 0.844,
        "100": 1.031,
        "120": 1.219,
        "140": 1.438,
        "160": 1.594,
    },
    "18": {
        "10": 0.250,
        "20": 0.312,
        "STD": 0.375,
        "30": 0.438,
        "XS": 0.500,
        "40": 0.562,
        "60": 0.750,
        "80": 0.938,
        "100": 1.156,
        "120": 1.375,
        "140": 1.562,
        "160": 1.781,
    },
    "20": {
        "10": 0.250,
        "20": 0.375,
        "STD": 0.375,
        "30": 0.500,
        "XS": 0.500,
        "40": 0.594,
        "60": 0.812,
        "80": 1.031,
        "100": 1.281,
        "120": 1.500,
        "140": 1.750,
        "160": 1.969,
    },
    "24": {
        "10": 0.250,
        "20": 0.375,
        "STD": 0.375,
        "XS": 0.500,
        "30": 0.562,
        "40": 0.688,
        "60": 0.969,
        "80": 1.219,
        "100": 1.531,
        "120": 1.812,
        "140": 2.062,
        "160": 2.344,
    },
}


def nps_of(nominal_size: str) -> str:
    """NPS label for an NPS or DN designation."""
    return DN_TO_NPS.get(nominal_size, nominal_size)


def lookup(
    calc_id: str, walls: dict[str, dict[str, float]], nominal_size: str, schedule: str
) -> tuple[str, int, float, float]:
    """(NPS label, DN, outside diameter, wall thickness), both lengths in mm; refuses a combination not in the table."""
    nps = nps_of(nominal_size)
    dn, od = SIZES[nps]
    available = walls.get(nps, {})
    if schedule not in available:
        offered = ", ".join(sorted(available, key=lambda s: (not s.isdigit(), int(s) if s.isdigit() else 0, s)))
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: NPS {nps} (DN {dn}) has no entry for schedule "
            f"{schedule} in this calculation's table. No result is returned.",
            hint=f"For NPS {nps} this table has: {offered or 'no schedules'}.",
        )
    return nps, dn, od * INCH, available[schedule] * INCH


def dimensions(od: float, wall: float, density: float) -> dict[str, float]:
    """Inside diameter [mm], flow area [mm²] and plain-end mass [kg/m] from outside diameter and wall [mm]."""
    bore = od - 2.0 * wall
    return {
        "outside_diameter": od,
        "wall_thickness": wall,
        "inside_diameter": bore,
        "flow_area": math.pi / 4.0 * bore**2,
        "mass_per_length": math.pi * (od - wall) * wall * density * 1.0e-6,
        "diameter_to_thickness_ratio": od / wall,
    }


def _formula(v, ctx):
    nps, dn, od, wall = lookup(CALC_ID, WALLS, v["nominal_size"], v["schedule"])
    out = dimensions(od, wall, STEEL_DENSITY)
    out["dn"] = float(dn)
    ctx.warn(
        "nominal_wall",
        "The wall thickness is nominal. Pipe specifications allow an under-tolerance (12.5 % for most seamless "
        "pipe), which pressure design must subtract.",
    )
    return out


SIZE_PARAM = Param(
    "nominal_size",
    'Nominal pipe size as text: the NPS designation ("1/2", "1-1/2", "2", "10") or the DN designation '
    '("DN15", "DN40", "DN50", "DN250").',
    kind="choice",
    choices=SIZE_CHOICES,
)

OUTPUTS = (
    Output("outside_diameter", "Outside diameter.", "mm", "D"),
    Output("wall_thickness", "Nominal wall thickness.", "mm", "t"),
    Output("inside_diameter", "Inside diameter D − 2t with the nominal wall.", "mm", "d"),
    Output("mass_per_length", "Mass of plain-end pipe per unit length.", "kg/m", "m"),
    Output("dn", "DN designation that corresponds to the NPS.", "1", "DN"),
    Output("flow_area", "Cross-sectional area of the bore.", "mm**2", "A", intermediate=True),
    Output("diameter_to_thickness_ratio", "D / t.", "1", intermediate=True),
)

register(
    Calculation(
        id=CALC_ID,
        name="Steel pipe dimensions by NPS and schedule (ASME B36.10M data)",
        version="1.1.0",
        summary=(
            "Outside diameter, nominal wall thickness, inside diameter and plain-end mass of carbon and alloy "
            "steel pipe from its nominal size (NPS 1/8 to 24, or DN 6 to 600) and its schedule number or weight "
            "class (STD, XS, XXS, schedules 10 to 160). The dimensions are the inch values of ASME B36.10M "
            "converted exactly to millimetres. Stainless schedules 5S to 80S are in mechanical/P-102."
        ),
        keywords=(
            "pipe schedule",
            "NPS",
            "DN",
            "ASME B36.10",
            "schedule 40",
            "schedule 80",
            "STD",
            "XS",
            "XXS",
            "pipe wall thickness",
            "pipe inside diameter",
            "pipe weight",
            "钢管尺寸",
            "壁厚号",
            "公称直径",
            "管子内径",
            "管子单重",
        ),
        inputs=(
            SIZE_PARAM,
            Param(
                "schedule",
                'Schedule number or weight class as text, for example "40", "80", "STD", "XS".',
                kind="choice",
                choices=SCHEDULES,
            ),
        ),
        outputs=OUTPUTS,
        formulas=(
            "table look-up of D and t by nominal size and schedule",
            "d = D − 2·t",
            "m = π·(D − t)·t·ρ",
        ),
        assumptions=(
            "Dimensions are nominal. Manufacturing tolerances are set by the pipe specification, not by this table.",
            "Mass uses a steel density of 7850 kg/m³, as the mass formula of the standard does.",
        ),
        limitations=(
            "NPS 1/8 to 24 only. Larger sizes are not in this table.",
            "Schedule 5 and schedule 30 below NPS 8 are left out; schedule 10 is listed from NPS 1/8.",
            "Some walls are published in two forms that differ by 0.001 in (0.437 or 0.438 in for 7/16 in); this "
            "table uses the rounded form.",
            "Millimetre values are exact conversions of the inch dimensions; the metric columns of the standard "
            "are rounded (for example 6.02 mm for 0.237 in) and can differ in the last digit.",
            "The table was compared with a public summary and not checked against the current edition of the "
            "standard itself.",
        ),
        sources=(ASME_B36_10M_DATA,),
        related=("mechanical/P-102", "mechanical/P-105"),
        formula=_formula,
    )
)
