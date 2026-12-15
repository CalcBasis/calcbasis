"""mechanical/P-102 — dimensions of stainless steel pipe by NPS and schedule 5S to 80S (ASME B36.19M data)."""

from __future__ import annotations

from calcbasis import Calculation, Param, Source, register

from .p101_steel_pipe_dimensions import OUTPUTS, SIZE_PARAM, dimensions, lookup

CALC_ID = "mechanical/P-102"

ASME_B36_19M_DATA = Source(
    title="ASME B36.19M, Stainless Steel Pipe",
    publisher="ASME",
    license_status="method_cited",
    note="Wall thicknesses per size and schedule, entered as data in inches. No text or complete table is "
    "reproduced. The values were entered from the dimensions in general use and agree with the tables of the "
    "Wikipedia article 'Nominal Pipe Size', which cites the 2004 edition. Not checked against the current "
    "edition itself.",
)

SCHEDULES = ("5S", "10S", "40S", "80S")

# NPS label: {schedule: wall thickness in inches}
WALLS: dict[str, dict[str, float]] = {
    "1/8": {"10S": 0.049, "40S": 0.068, "80S": 0.095},
    "1/4": {"10S": 0.065, "40S": 0.088, "80S": 0.119},
    "3/8": {"10S": 0.065, "40S": 0.091, "80S": 0.126},
    "1/2": {"5S": 0.065, "10S": 0.083, "40S": 0.109, "80S": 0.147},
    "3/4": {"5S": 0.065, "10S": 0.083, "40S": 0.113, "80S": 0.154},
    "1": {"5S": 0.065, "10S": 0.109, "40S": 0.133, "80S": 0.179},
    "1-1/4": {"5S": 0.065, "10S": 0.109, "40S": 0.140, "80S": 0.191},
    "1-1/2": {"5S": 0.065, "10S": 0.109, "40S": 0.145, "80S": 0.200},
    "2": {"5S": 0.065, "10S": 0.109, "40S": 0.154, "80S": 0.218},
    "2-1/2": {"5S": 0.083, "10S": 0.120, "40S": 0.203, "80S": 0.276},
    "3": {"5S": 0.083, "10S": 0.120, "40S": 0.216, "80S": 0.300},
    "3-1/2": {"5S": 0.083, "10S": 0.120, "40S": 0.226, "80S": 0.318},
    "4": {"5S": 0.083, "10S": 0.120, "40S": 0.237, "80S": 0.337},
    "5": {"5S": 0.109, "10S": 0.134, "40S": 0.258, "80S": 0.375},
    "6": {"5S": 0.109, "10S": 0.134, "40S": 0.280, "80S": 0.432},
    "8": {"5S": 0.109, "10S": 0.148, "40S": 0.322, "80S": 0.500},
    "10": {"5S": 0.134, "10S": 0.165, "40S": 0.365, "80S": 0.500},
    "12": {"5S": 0.156, "10S": 0.180, "40S": 0.375, "80S": 0.500},
    "14": {"5S": 0.156, "10S": 0.188},
    "16": {"5S": 0.165, "10S": 0.188},
    "18": {"5S": 0.165, "10S": 0.188},
    "20": {"5S": 0.188, "10S": 0.218},
    "24": {"5S": 0.218, "10S": 0.250},
}


def _formula(v, ctx):
    nps, dn, od, wall = lookup(CALC_ID, WALLS, v["nominal_size"], v["schedule"])
    out = dimensions(od, wall, v["density"])
    out["dn"] = float(dn)
    ctx.warn(
        "nominal_wall",
        "The wall thickness is nominal. Pipe specifications allow an under-tolerance (12.5 % for most seamless "
        "pipe), which pressure design must subtract.",
    )
    if v["schedule"] in ("5S", "10S"):
        ctx.warn(
            "thin_wall_no_threads",
            "Schedules 5S and 10S are too thin for threading to ASME B1.20.1.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stainless steel pipe dimensions by NPS and schedule (ASME B36.19M data)",
        version="1.0.0",
        summary=(
            "Outside diameter, nominal wall thickness, inside diameter and plain-end mass of stainless steel "
            "pipe from its nominal size (NPS 1/8 to 24, or DN 6 to 600) and schedule 5S, 10S, 40S or 80S. The "
            "dimensions are the inch values of ASME B36.19M converted exactly to millimetres. Carbon steel "
            "schedules are in mechanical/P-101."
        ),
        keywords=(
            "stainless pipe schedule",
            "5S",
            "10S",
            "40S",
            "80S",
            "ASME B36.19",
            "NPS",
            "DN",
            "stainless pipe wall thickness",
            "不锈钢管尺寸",
            "壁厚号",
            "公称直径",
        ),
        inputs=(
            SIZE_PARAM,
            Param("schedule", 'Schedule as text: "5S", "10S", "40S" or "80S".', kind="choice", choices=SCHEDULES),
            Param(
                "density",
                "Density of the pipe material, used only for the mass.",
                unit="kg/m**3",
                symbol="ρ",
                default=8000.0,
                default_reason="typical of austenitic grades such as 304 and 316 (about 7900 to 8000 kg/m³); "
                "give about 7700 kg/m³ for ferritic and martensitic grades or 7800 kg/m³ for duplex.",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=7500.0,
                soft_max=8300.0,
                range_reason="stainless steels lie between about 7600 and 8100 kg/m³.",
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
        ),
        limitations=(
            "NPS 1/8 to 24 only; schedules 40S and 80S only up to NPS 12, where they were checked.",
            "Millimetre values are exact conversions of the inch dimensions; the metric columns of the standard "
            "are rounded and can differ in the last digit.",
            "The table was compared with a public summary and not checked against the current edition of the "
            "standard itself.",
        ),
        sources=(ASME_B36_19M_DATA,),
        related=("mechanical/P-101", "mechanical/P-105"),
        formula=_formula,
    )
)
