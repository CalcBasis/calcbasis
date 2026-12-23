"""mechanical/M-1420 — grade of a grease and viscosity of its base oil for a rolling bearing."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._oil_grade import ISO_VG, at_least
from ._strength import need, optional
from ._viscosity import CONSTANT, KELVIN, WALTHER, WaltherLine, double_log
from .m3103_viscosity_ratio import NTN, reference_viscosity

CALC_ID = "mechanical/M-1420"
NORIA = Source(
    title="Step-by-Step Grease Selection",
    publisher="Machinery Lubrication (Noria)",
    license_status="method_cited",
    section="Consistency, table 1",
    url="https://www.machinerylubrication.com/Articles/Print/798",
    note="Read on 2026-12-23: NLGI grade by the speed factor DN and the operating temperature.",
)
CHESTERTON = Source(
    title="Bearing Reliability Pocket Guide, EN25661",
    publisher="A. W. Chesterton Company",
    license_status="method_cited",
    section="Grease selection guide",
    url="https://chesterton.com/Files/Product%20Assets/Lubricants/EN25661_Bearing_Reliability_Pocket_Guide.pdf",
    note="Read on 2026-12-23: the same grades with the speed factor in mm·rpm, −34 to 37 °C and 37 to 135 °C.",
)
FUCHS = Source(
    title="NLGI grades and the consistency of a grease",
    publisher="FUCHS",
    license_status="method_cited",
    url="https://fuchs.com/es/en/products/product-program/lubricating-greases/ngli-ratings",
    note="Read on 2026-12-23: worked penetration of the grades in tenths of a millimetre. DIN 51818 itself was not read.",
)
# lowest and highest temperature in °C (−30, 0 and 100 °F to 100, 150 and 275 °F), grades for DN up to 75, 150 and 300 thousand
RANGES = {
    "cold": (-310.0 / 9.0, 340.0 / 9.0, (1, 2, 2)),
    "normal": (-160.0 / 9.0, 590.0 / 9.0, (2, 2, 3)),
    "hot": (340.0 / 9.0, 135.0, (2, 3, 3)),
}
STEPS = (75000.0, 150000.0, 300000.0)
PENETRATION = {1: (31.0, 34.0), 2: (26.5, 29.5), 3: (22.0, 25.0)}  # mm


def _formula(v, ctx):
    bore, outside, speed = v["bore"], v["outside_diameter"], v["speed"]
    if not bore < outside <= 10.0 * bore:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the outside diameter must be larger than the bore, and at most ten times as large.",
            hint="bore and outside_diameter are the boundary dimensions of the bearing.",
        )
    factor = bore * speed
    if factor > STEPS[-1] * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the speed factor {factor:.4g} mm·rpm is above 300,000, where the table ends.",
            hint="Ask the grease maker for a high-speed grease, or use oil.",
        )
    low, high, grades = RANGES[v["temperature_range"]]
    grade = grades[next(k for k, step in enumerate(STEPS) if factor <= step * (1.0 + 1e-9))]
    mean = (bore + outside) / 2.0
    reference = reference_viscosity(speed, mean)
    out = {
        "nlgi_grade": float(grade),
        "lowest_penetration": PENETRATION[grade][0],
        "highest_penetration": PENETRATION[grade][1],
        "needed_viscosity": reference,
        "speed_factor": factor,
        "mean_speed_factor": mean * speed,
    }
    temperature = v["temperature"]
    if temperature is not None and not low - 0.5 <= temperature <= high + 0.5:
        raise CalcError(
            "conflicting_inputs",
            f"{CALC_ID}: {temperature:g} °C is not in the chosen range of {low:.0f} °C to {high:.0f} °C.",
            hint="cold is −34 to 38 °C, normal is −18 to 66 °C and hot is 38 to 135 °C.",
        )
    if v["oil_viscosity_40"] is not None or v["oil_viscosity_100"] is not None:
        need(
            CALC_ID,
            v,
            "the check of the base oil",
            "oil_viscosity_40",
            "oil_viscosity_100",
            "temperature",
        )
        line = WaltherLine(CALC_ID, (40.0, v["oil_viscosity_40"]), (100.0, v["oil_viscosity_100"]))
        actual = line.viscosity(temperature)
        ratio = actual / reference
        shift = line.slope * math.log10((temperature + KELVIN) / (40.0 + KELVIN))
        wanted = 10.0 ** (10.0 ** min(double_log(reference) + shift, 2.0)) - CONSTANT
        out |= {"viscosity_at_work": actual, "viscosity_ratio": ratio, "needed_viscosity_40": wanted}
        vg = at_least(wanted)
        if vg is not None:
            out["viscosity_grade"] = float(vg)
        if ratio < 1.0 - 1e-9:
            ctx.warn(
                "thin_base_oil", "The base oil is too thin at this temperature. Choose a grease with a thicker one."
            )
        elif ratio > 4.0:
            ctx.warn(
                "thick_base_oil", "The base oil is more than four times as thick as needed: more friction and heat."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Grease for a rolling bearing: grade and base oil",
        version="1.0.0",
        summary="NLGI grade of a bearing grease from the speed and the temperature, the viscosity its base oil must have at work, "
        "and a check of the oil of a grease that you have in mind.",
        keywords=(
            "grease selection",
            "NLGI grade",
            "grease consistency",
            "base oil viscosity grease",
            "bearing grease speed factor DN",
            "worked penetration",
            "DIN 51818",
            "润滑脂选择",
            "润滑脂稠度等级",
            "NLGI 等级",
            "锥入度",
            "基础油粘度",
            "轴承润滑脂",
        ),
        inputs=(
            positive("bore", "Bore of the bearing.", "mm", "d"),
            positive("outside_diameter", "Outside diameter of the bearing.", "mm", "D"),
            positive("speed", "Speed of the bearing.", "rpm", "n"),
            Param(
                "temperature_range",
                "Range of the working temperature: cold −34 to 38 °C, normal −18 to 66 °C, hot 38 to 135 °C.",
                kind="choice",
                choices=tuple(RANGES),
                default="normal",
                default_reason="most machines indoors",
            ),
            Param(
                "temperature",
                "Working temperature of the bearing, for the check of the base oil.",
                unit="degC",
                symbol="T",
                required=False,
            ),
            optional(
                "oil_viscosity_40", "Viscosity of the base oil at 40 °C, from the grease data sheet.", "mm**2/s", "ν_40"
            ),
            optional(
                "oil_viscosity_100",
                "Viscosity of the base oil at 100 °C, from the grease data sheet.",
                "mm**2/s",
                "ν_100",
            ),
        ),
        outputs=(
            Output("nlgi_grade", "NLGI grade: a higher number is a stiffer grease.", "1", "G"),
            Output("lowest_penetration", "Smallest worked penetration of this grade.", "mm", "p_min"),
            Output("highest_penetration", "Largest worked penetration of this grade.", "mm", "p_max"),
            Output(
                "needed_viscosity", "Viscosity that the base oil needs at the working temperature.", "mm**2/s", "ν_1"
            ),
            Output("viscosity_ratio", "Viscosity of the base oil over the needed one.", "1", "κ"),
            Output(
                "needed_viscosity_40", "Viscosity at 40 °C that a base oil of the same kind needs.", "mm**2/s", "ν_n"
            ),
            Output("viscosity_grade", "Thinnest ISO VG of the base oil that is enough.", "1", "VG"),
            Output("viscosity_at_work", "Viscosity of the base oil at the working temperature.", "mm**2/s", "ν", True),
            Output("speed_factor", "Bore times speed, in mm·rpm.", "1", "DN"),
            Output("mean_speed_factor", "Mean diameter times speed, in mm·rpm.", "1", "n·d_m", True),
        ),
        formulas=(
            "DN = d·n; grade 1, 2, 2 (cold), 2, 2, 3 (normal) or 2, 3, 3 (hot) for DN up to 75,000, 150,000 and 300,000 mm·rpm",
            "d_m = (d + D)/2; ν_1 = 45000·n^−0.83·d_m^−0.5 below 1000 rpm, 4500·n^−0.5·d_m^−0.5 from 1000 rpm",
            "log log(ν + 0.7) = A − B·log(T + 273.15) through ν_40 and ν_100; κ = ν/ν_1",
            "log log(ν_n + 0.7) = log log(ν_1 + 0.7) + B·log((T + 273.15)/313.15)",
        ),
        assumptions=(
            "Rolling bearing with a normal load. The base oil alone makes the film; the thickener is not counted.",
            "The oil of another grade thins out with temperature at the same slope as the oil that is given.",
        ),
        limitations=(
            "The grade also depends on the kind of bearing, the thickener and the base oil. Large, vertical or shaking "
            "bearings often take a stiffer grease, and long feed lines a softer one.",
            "The thickener, additives, dropping point and water resistance are not checked.",
            "Mixing two greases can make both fail. Ask the maker before you change.",
        ),
        sources=(NORIA, CHESTERTON, FUCHS, NTN, WALTHER, ISO_VG),
        related=("mechanical/M-3103", "mechanical/F-1103"),
        formula=_formula,
    )
)
