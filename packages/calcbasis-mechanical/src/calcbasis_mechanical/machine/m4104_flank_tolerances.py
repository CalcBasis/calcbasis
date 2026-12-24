"""mechanical/M-4104 — flank tolerances of cylindrical gears by class (ISO 1328-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import optional

CALC_ID = "mechanical/M-4104"
ISO_1328_1 = Source(
    title="ISO 1328-1:2013, Cylindrical gears — ISO system of flank tolerance classification — Part 1",
    publisher="ISO, 2013 (confirmed 2026)",
    license_status="method_cited",
    section="Clause 1 and 3",
    url="https://standards.iteh.ai/catalog/standards/iso/2e3cdcb5-1a38-4c01-876d-c90b15b6bb43/iso-1328-1-2013",
    note="The public preview was read for the range of application and the definitions. It ends before the formulas.",
)
FORMULAS = Source(
    title="ISO 1328 flank tolerance calculator: formulas and worked example",
    publisher="Applied Mech Calc",
    license_status="method_cited",
    section="Formulas, rounding, worked example",
    url="https://www.appliedmechcalc.com/iso-1328-calculator.html",
    note="States the class 5 formulas, the step √2, the rounding and one gear worked out. A drawing for a contract "
    "should be compared with the text of the standard.",
)
MODULE, DIAMETER, WIDTH, TEETH = (0.5, 70.0), (5.0, 15000.0), (4.0, 1200.0), (5, 1000)


def rounded(value: float) -> float:
    """Steps of 0.1 µm below 5 µm, 0.5 µm up to 10 µm, 1 µm above."""
    step = 0.1 if value < 5.0 else 0.5 if value <= 10.0 else 1.0
    return math.floor(value / step + 0.5 + 1e-9) * step


def _formula(v, ctx):
    m, b = v["module"], v["face_width"]
    z = whole(CALC_ID, v["teeth"], "the number of teeth", TEETH[0])
    a = whole(CALC_ID, v["tolerance_class"], "the tolerance class", 1)
    d = m * z / math.cos(math.radians(v["helix_angle"]))
    for value, (low, high), what in (
        (m, MODULE, "the normal module in mm"),
        (d, DIAMETER, "the reference diameter in mm"),
        (b, WIDTH, "the face width in mm"),
        (z, TEETH, "the number of teeth"),
    ):
        if not low <= value <= high:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {what} is {value:.6g}; the standard covers {low:g} to {high:g}.",
                hint="Agree the tolerances with the manufacturer.",
            )
    step = math.sqrt(2.0) ** (a - 5)
    pitch = (0.001 * d + 0.4 * m + 5.0) * step
    total_pitch = (0.002 * d + 0.55 * math.sqrt(d) + 0.7 * m + 12.0) * step
    profile_slope = (0.4 * m + 0.001 * d + 4.0) * step
    profile_form = (0.55 * m + 5.0) * step
    helix_slope = (0.05 * math.sqrt(d) + 0.35 * math.sqrt(b) + 4.0) * step
    helix_form = (0.07 * math.sqrt(d) + 0.45 * math.sqrt(b) + 4.0) * step
    exact = {
        "pitch_tolerance": pitch,
        "total_pitch_tolerance": total_pitch,
        "profile_slope_tolerance": profile_slope,
        "profile_form_tolerance": profile_form,
        "profile_tolerance": math.hypot(profile_slope, profile_form),
        "helix_slope_tolerance": helix_slope,
        "helix_form_tolerance": helix_form,
        "helix_tolerance": math.hypot(helix_slope, helix_form),
        "runout_tolerance": 0.9 * total_pitch,
        "adjacent_pitch_tolerance": math.sqrt(2.0) * pitch,
    }
    if v["sector_pitches"] is not None:
        k = whole(CALC_ID, v["sector_pitches"], "the number of pitches in the sector", 2)
        if k > z / 2.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: {k} pitches are more than half of the {z} teeth.",
                hint=f"Give sector_pitches of at most {z // 2}.",
            )
        exact["sector_pitch_tolerance"] = pitch + 4.0 * k / z * (0.001 * d + 0.55 * math.sqrt(d) + 0.3 * m + 7.0) * step
    return {name: rounded(value) for name, value in exact.items()} | {"reference_diameter": d, "class_factor": step}


register(
    Calculation(
        id=CALC_ID,
        name="Gear flank tolerances by class: pitch, profile, helix and runout (ISO 1328-1)",
        version="1.0.0",
        summary="Permitted deviations of pitch, tooth profile, helix and runout of a cylindrical gear for the tolerance classes 1 to 11, from the "
        "module, the number of teeth and the face width.",
        keywords=(
            "gear accuracy",
            "gear tolerance class",
            "gear quality grade",
            "single pitch tolerance",
            "cumulative pitch tolerance",
            "profile tolerance",
            "helix tolerance",
            "gear runout",
            "ISO 1328",
            "ISO 1328-1:2013",
            "GB/T 10095.1",
            "齿轮精度等级",
            "齿距累积总公差",
            "单个齿距公差",
            "齿廓总公差",
            "螺旋线总公差",
            "齿轮径向跳动",
        ),
        inputs=(
            positive("module", "Normal module.", "mm", "m_n"),
            positive("teeth", "Number of teeth.", None, "z"),
            positive("face_width", "Face width.", "mm", "b"),
            Param(
                "helix_angle",
                "Helix angle; 0 for a spur gear.",
                unit="deg",
                symbol="β",
                default=0.0,
                default_reason="spur gear",
                hard_min=0.0,
                hard_max=45.0,
                range_reason="the standard covers helix angles up to 45°",
            ),
            Param(
                "tolerance_class",
                "Flank tolerance class from 1 (finest) to 11.",
                unit="1",
                symbol="A",
                default=8,
                default_reason="usual hobbed gears",
                hard_min=1,
                hard_max=11,
                range_reason="the standard has the classes 1 to 11",
            ),
            optional("sector_pitches", "Number of pitches in a sector, for the tolerance over the sector.", None, "k"),
        ),
        outputs=(
            Output("pitch_tolerance", "Single pitch tolerance, plus or minus.", "um", "f_pT"),
            Output("total_pitch_tolerance", "Tolerance of the total cumulative pitch deviation.", "um", "F_pT"),
            Output("profile_tolerance", "Total profile tolerance.", "um", "F_αT"),
            Output("profile_slope_tolerance", "Profile slope tolerance, plus or minus.", "um", "f_HαT"),
            Output("profile_form_tolerance", "Profile form tolerance.", "um", "f_fαT"),
            Output("helix_tolerance", "Total helix tolerance.", "um", "F_βT"),
            Output("helix_slope_tolerance", "Helix slope tolerance, plus or minus.", "um", "f_HβT"),
            Output("helix_form_tolerance", "Helix form tolerance.", "um", "f_fβT"),
            Output("runout_tolerance", "Runout tolerance.", "um", "F_rT"),
            Output("adjacent_pitch_tolerance", "Tolerance of the difference of two adjacent pitches.", "um", "f_uT"),
            Output("sector_pitch_tolerance", "Cumulative pitch tolerance over the sector.", "um", "F_pkT"),
            Output("reference_diameter", "Reference diameter.", "mm", "d"),
            Output("class_factor", "Factor of the class against class 5.", "1", "q", intermediate=True),
        ),
        formulas=(
            "d = m_n·z/cos β, q = √2^(A − 5); mm in, µm out",
            "f_pT = (0.001·d + 0.4·m_n + 5)·q, F_pT = (0.002·d + 0.55·√d + 0.7·m_n + 12)·q",
            "f_HαT = (0.4·m_n + 0.001·d + 4)·q, f_fαT = (0.55·m_n + 5)·q, F_αT = √(f_HαT² + f_fαT²)",
            "f_HβT = (0.05·√d + 0.35·√b + 4)·q, f_fβT = (0.07·√d + 0.45·√b + 4)·q, F_βT = √(f_HβT² + f_fβT²)",
            "F_rT = 0.9·F_pT, f_uT = √2·f_pT",
            "F_pkT = f_pT + 4·(k/z)·(0.001·d + 0.55·√d + 0.3·m_n + 7)·q",
        ),
        assumptions=(
            "Results are rounded last: to 0.1 µm below 5 µm, to 0.5 µm up to 10 µm, to 1 µm above.",
            "The same class holds for all parameters.",
        ),
        limitations=(
            "The runout, the sector and the adjacent pitch tolerances only count when they are agreed.",
            "Classes of ISO 1328-1:1995, DIN 3962 and AGMA 2000 give other values. Name the edition on the drawing.",
            "The 2013 edition replaced the one of 1995 and its grade 0 and 12 are gone.",
        ),
        sources=(ISO_1328_1, FORMULAS),
        related=("mechanical/M-4105", "mechanical/M-4106", "mechanical/M-4108"),
        formula=_formula,
    )
)
