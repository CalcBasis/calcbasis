"""mechanical/M-4511 — pitch and runout tolerances of bevel gears by accuracy grade (ISO 17485)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive, whole
from ._strength import need, optional

CALC_ID = "mechanical/M-4511"
ISO_17485 = Source(
    title="ISO 17485:2006, Bevel gears — ISO system of accuracy",
    publisher="ISO, 2006 (confirmed 2021)",
    license_status="method_cited",
    section="Clause 1, 3.1.8 with equations (2) and (3), table 1",
    url="https://cdn.standards.iteh.ai/samples/33094/c8862975b8d64d589fc6789af8217b7a/ISO-17485-2006.pdf",
    note="The public preview was read for the range of application, the symbols and the tolerance diameter. It ends before the "
    "tolerance formulas. GB/T 11365-2019 and JIS B 1704:2010 are based on this standard.",
)
LIN = Source(
    title="C. Lin, C. Huang, X.-J. Cao, Y. Fan, Geometric error detection of curve-face gear pairs",
    publisher="Advances in Mechanical Engineering 8 (11), 2016",
    license_status="method_cited",
    section="Equations (17) and (18)",
    url="https://journals.sagepub.com/doi/pdf/10.1177/1687814016679311",
    note="Open-access paper that quotes the formulas of ISO 17485 for the single pitch and the total cumulative pitch.",
)
REPORT = Source(
    title="Bevel gear pair S01 (ISO 10300, sample 1), calculation report",
    publisher="KADKRAFT, 2022",
    license_status="method_cited",
    section="Tolerances by ISO 17485",
    url="https://www.kadkraft.com/wp-content/uploads/2022/11/Bevel-Gear.pdf",
    note="Lists the tolerances of a pinion of grade 6 and a wheel of grade 8. Both pitch formulas agree with it after rounding. The "
    "runout tolerance, 0.8 times the total cumulative pitch tolerance, comes from its two gears.",
)
MODULE, DIAMETER, TEETH = (1.0, 50.0), (5.0, 2500.0), (5, 400)
RUNOUT = 0.8  # runout tolerance over total cumulative pitch tolerance


def _formula(v, ctx):
    m, z = v["mean_normal_module"], whole(CALC_ID, v["teeth"], "the number of teeth", TEETH[0])
    grade = whole(CALC_ID, v["accuracy_grade"], "the accuracy grade", 2)
    dm, own, mate = v["mean_pitch_diameter"], v["mean_addendum"], v["mate_addendum"]
    d = dm
    if own is not None or mate is not None or v["pitch_angle"] is not None:
        names = ("mean_addendum", "mate_addendum", "pitch_angle")
        need(CALC_ID, v, "the tolerance diameter of a gear with a different addendum than its mate", *names)
        d = dm + (own - mate) * math.cos(math.radians(v["pitch_angle"]))
    for value, (low, high), what in (
        (m, MODULE, "the mean normal module in mm"),
        (d, DIAMETER, "the tolerance diameter in mm"),
        (z, TEETH, "the number of teeth"),
    ):
        if not low <= value <= high:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: {what} is {value:.6g}; the standard covers {low:g} to {high:g}.",
                hint="Agree the tolerances with the manufacturer.",
            )
    if dm < z * m * (1.0 - 1e-3):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mean pitch diameter of {dm:.6g} mm is smaller than teeth times mean normal module, {z * m:.6g} mm.",
            hint="Use the module and the diameter in the middle of the face, d_m = z·m_mn/cos β_m.",
        )
    step = math.sqrt(2.0) ** (grade - 4)
    total = (0.025 * d + 0.3 * m + 19.0) * step
    return {
        "pitch_tolerance": (0.003 * d + 0.3 * m + 5.0) * step,
        "total_pitch_tolerance": total,
        "runout_tolerance": RUNOUT * total,
        "tolerance_diameter": d,
        "grade_factor": step,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Bevel gear tolerances by accuracy grade: pitch and runout (ISO 17485)",
        version="1.0.0",
        summary="Permitted single pitch deviation, total cumulative pitch deviation and runout of a bevel or hypoid gear for the accuracy "
        "grades 2 to 11, from the module and the diameter in the middle of the face.",
        keywords=(
            "bevel gear accuracy",
            "bevel gear tolerance",
            "bevel gear quality grade",
            "hypoid gear accuracy",
            "bevel gear runout",
            "bevel gear pitch deviation",
            "ISO 17485",
            "GB/T 11365",
            "JIS B 1704",
            "tolerance diameter",
            "锥齿轮精度",
            "锥齿轮公差",
            "锥齿轮精度等级",
            "准双曲面齿轮精度",
            "锥齿轮径向跳动",
        ),
        inputs=(
            positive("mean_normal_module", "Normal module in the middle of the face.", "mm", "m_mn"),
            positive("teeth", "Number of teeth of this gear.", None, "z"),
            positive("mean_pitch_diameter", "Pitch diameter in the middle of the face.", "mm", "d_m"),
            Param(
                "accuracy_grade",
                "Accuracy grade from 2 (finest) to 11.",
                unit="1",
                symbol="B",
                hard_min=2,
                hard_max=11,
                range_reason="the standard has the grades 2 to 11",
            ),
            optional(
                "mean_addendum",
                "Addendum of this gear in the middle of the face. Only needed if the two gears have different addenda.",
                "mm",
                "h_am",
            ),
            optional("mate_addendum", "Addendum of the mating gear in the middle of the face.", "mm", "h_am2"),
            Param(
                "pitch_angle",
                "Pitch angle of this gear, with the addenda.",
                unit="deg",
                symbol="δ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
                range_reason="from a slim pinion to a crown gear",
            ),
        ),
        outputs=(
            Output("pitch_tolerance", "Single pitch tolerance, plus or minus.", "um", "f_ptT"),
            Output("total_pitch_tolerance", "Tolerance of the total cumulative pitch deviation.", "um", "F_pT"),
            Output("runout_tolerance", "Runout tolerance.", "um", "F_rT"),
            Output(
                "tolerance_diameter", "Diameter at the middle of the working depth, where it is measured.", "mm", "d_T"
            ),
            Output("grade_factor", "Factor of the grade against grade 4.", "1", "q", intermediate=True),
        ),
        formulas=(
            "d_T = d_m + (h_am − h_am2)·cos δ; d_T = d_m with equal addenda",
            "q = √2^(B − 4); mm in, µm out",
            "f_ptT = (0.003·d_T + 0.3·m_mn + 5)·q",
            "F_pT = (0.025·d_T + 0.3·m_mn + 19)·q",
            "F_rT = 0.8·F_pT",
        ),
        assumptions=(
            "Pitch and runout are measured on the tolerance diameter in the transverse section, against the axis of the bore or shaft.",
            "Results are not rounded. The report used for comparison rounds to whole micrometres.",
        ),
        limitations=(
            "The tolerance formulas were read in a paper that quotes the standard, and the runout in a calculation report. Compare a "
            "drawing for a contract with the text of the standard.",
            "The composite (single-flank) tolerances and the contact pattern are not covered. For the contact pattern see mechanical/M-4107.",
            "Grades of JIS B 1704:1978 (0 to 8), DIN 3965 and AGMA 390 give other values. Name the edition on the drawing.",
            "ISO plans to replace ISO 17485 by ISO 1328-3.",
        ),
        sources=(ISO_17485, LIN, REPORT),
        related=("mechanical/M-4501", "mechanical/M-4104", "mechanical/M-4108", "mechanical/M-4504"),
        formula=_formula,
    )
)
