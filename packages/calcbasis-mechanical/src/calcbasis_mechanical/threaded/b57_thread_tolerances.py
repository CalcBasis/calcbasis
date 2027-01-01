"""mechanical/B-57 — ISO metric thread tolerances and limits of size (ISO 965-1 formulas)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Check, Output, Param, Source, register

from ._common import pitch_diameter, pitch_plausible, resolve_pitch

ISO_965_1 = Source(
    title="ISO 965-1, ISO general purpose metric screw threads — Tolerances — Part 1: Principles and basic data",
    publisher="ISO",
    license_status="method_cited",
    note="Tolerances and fundamental deviations are calculated from the formulas on which the standard's "
    "tables are based. The tables themselves, which hold rounded values, are not reproduced.",
)

# Ratio of a tolerance grade to grade 6.
_GRADE = {"3": 0.5, "4": 0.63, "5": 0.8, "6": 1.0, "7": 1.25, "8": 1.6, "9": 2.0}
# Pitch diameter tolerance of an internal thread as a multiple of T_d2(6). The standard gives these
# multiples directly; they are not 1.32 times the ratios above.
_INTERNAL_PITCH = {"4": 0.85, "5": 1.06, "6": 1.32, "7": 1.7, "8": 2.12}
# Fundamental deviation in µm as (constant, factor on the pitch in mm); sign applied by the caller.
_DEVIATION = {
    "h": (0.0, 0.0),
    "g": (15.0, 11.0),
    "f": (30.0, 11.0),
    "e": (50.0, 11.0),
    "H": (0.0, 0.0),
    "G": (15.0, 11.0),
}
# Diameter steps of the standard (mm); tolerances use the geometric mean of the step.
_STEPS = (0.99, 1.4, 2.8, 5.6, 11.2, 22.4, 45.0, 90.0, 180.0, 355.0)
_ALLOWED = {
    "external": {"position": "efgh", "pitch": "3456789", "crest": "468"},
    "internal": {"position": "GH", "pitch": "45678", "crest": "45678"},
}


def _mean_diameter(d: float) -> float:
    for low, high in zip(_STEPS, _STEPS[1:], strict=False):
        if low <= d <= high:
            return math.sqrt(low * high)
    raise CalcError(
        "out_of_scope",
        "mechanical/B-57 does not apply to these inputs: the nominal diameter is outside 1 mm to 355 mm. "
        "No result is returned.",
        hint="Check the diameter and its unit.",
    )


def _formula(v, ctx):
    d = v["nominal_diameter"]
    pitch = resolve_pitch(d, v["pitch"], ctx)
    kind, position = v["thread"], v["position"]
    allowed = _ALLOWED[kind]
    problems = []
    if position not in allowed["position"]:
        problems.append(f'position "{position}" is not used for an {kind} thread')
    if v["pitch_diameter_grade"] not in allowed["pitch"]:
        problems.append(f"pitch_diameter_grade {v['pitch_diameter_grade']} is not defined for an {kind} thread")
    if v["crest_diameter_grade"] not in allowed["crest"]:
        problems.append(f"crest_diameter_grade {v['crest_diameter_grade']} is not defined for an {kind} thread")
    if problems:
        raise CalcError(
            "out_of_scope",
            "mechanical/B-57 does not apply to these inputs: " + "; ".join(problems) + ". No result is returned.",
            hint="External threads (bolts): positions e, f, g, h; pitch diameter grades 3 to 9; major diameter "
            "grades 4, 6, 8. Internal threads (nuts): positions G, H; grades 4 to 8.",
            details={"violations": problems},
        )
    constant, factor = _DEVIATION[position]
    deviation = (constant + factor * pitch) / 1000.0 if constant else 0.0  # mm, magnitude
    d2 = pitch_diameter(d, pitch)
    td2_6 = 90.0 * pitch**0.4 * _mean_diameter(d) ** 0.1  # µm
    k_pitch, k_crest = _GRADE[v["pitch_diameter_grade"]], _GRADE[v["crest_diameter_grade"]]
    out = {"pitch": pitch, "basic_pitch_diameter": d2}
    if kind == "external":
        t_pitch = k_pitch * td2_6 / 1000.0
        t_crest = k_crest * (180.0 * pitch ** (2.0 / 3.0) - 3.15 / math.sqrt(pitch)) / 1000.0
        out.update(
            fundamental_deviation=-deviation,
            pitch_diameter_tolerance=t_pitch,
            crest_diameter_tolerance=t_crest,
            pitch_diameter_max=d2 - deviation,
            pitch_diameter_min=d2 - deviation - t_pitch,
            crest_diameter_max=d - deviation,
            crest_diameter_min=d - deviation - t_crest,
        )
    else:
        d1 = d - 1.25 * math.sqrt(3.0) / 2.0 * pitch
        td1_6 = 433.0 * pitch - 190.0 * pitch**1.22 if pitch < 1.0 else 230.0 * pitch**0.7
        t_pitch = _INTERNAL_PITCH[v["pitch_diameter_grade"]] * td2_6 / 1000.0
        t_crest = k_crest * td1_6 / 1000.0
        out.update(
            fundamental_deviation=deviation,
            pitch_diameter_tolerance=t_pitch,
            crest_diameter_tolerance=t_crest,
            pitch_diameter_min=d2 + deviation,
            pitch_diameter_max=d2 + deviation + t_pitch,
            crest_diameter_min=d1 + deviation,
            crest_diameter_max=d1 + deviation + t_crest,
        )
    return out


_GRADES = tuple(_GRADE)

register(
    Calculation(
        id="mechanical/B-57",
        name="ISO metric thread tolerances and limits of size",
        version="1.0.1",
        summary=(
            "Tolerances and limits of size of an ISO metric thread for a tolerance class such as 6g (bolt) or "
            "6H (nut): the fundamental deviation, the tolerances on the pitch diameter and on the crest diameter "
            "(major diameter of a bolt, minor diameter of a nut), and the largest and smallest sizes. Values "
            "come from the formulas behind ISO 965-1; the standard's tables round them, so they can differ from "
            "the tabulated values by a few micrometres."
        ),
        keywords=(
            "thread tolerance",
            "ISO 965",
            "6g",
            "6H",
            "tolerance class",
            "pitch diameter tolerance",
            "fundamental deviation",
            "limits of size",
            "螺纹公差",
            "公差带",
            "中径公差",
        ),  # fmt: skip
        inputs=(
            Param(
                "nominal_diameter",
                "Nominal thread diameter.",
                unit="mm",
                symbol="d",
                hard_min=0.99,
                hard_max=355.0,
                metric_thread=True,
                thread_pitch_input="pitch",
            ),
            Param(
                "pitch",
                "Thread pitch. Optional for ISO coarse sizes: defaults to the ISO coarse pitch.",
                unit="mm",
                symbol="P",
                required=False,
                hard_min=0.2,
                hard_max=8.0,
            ),
            Param(
                "thread",
                "external: bolt or screw. internal: nut or tapped hole. No default.",
                kind="choice",
                choices=("external", "internal"),
            ),
            Param(
                "position",
                "Tolerance position (the letter of the class): e, f, g or h for external threads, G or H for "
                "internal ones. No default; the usual general-purpose classes are 6g and 6H.",
                kind="choice",
                choices=("e", "f", "g", "h", "G", "H"),
            ),
            Param(
                "pitch_diameter_grade",
                "Tolerance grade of the pitch diameter (the number of the class). External threads: 3 to 9; "
                "internal threads: 4 to 8.",
                kind="choice",
                choices=_GRADES,
                default="6",
                default_reason="Grade 6 is the medium quality used for general-purpose fasteners.",
            ),
            Param(
                "crest_diameter_grade",
                "Tolerance grade of the crest diameter: major diameter of an external thread, minor diameter "
                "of an internal one. Equal to the pitch diameter grade unless the class names two, as in 4g6g. "
                "External threads: 4, 6 or 8; internal threads: 4 to 8.",
                kind="choice",
                choices=_GRADES,
                default="6",
                default_reason="Grade 6 is the medium quality used for general-purpose fasteners.",
            ),
        ),  # fmt: skip
        checks=(
            Check(
                "pitch_too_large",
                "hard",
                "pitch is larger than 0.3 of the nominal diameter, which is not a fastener thread",
                pitch_plausible,
                hint="Check the pitch and its unit.",
            ),
        ),
        outputs=(
            Output("pitch_diameter_max", "Largest pitch diameter.", "mm"),
            Output("pitch_diameter_min", "Smallest pitch diameter.", "mm"),
            Output("crest_diameter_max", "Largest major diameter (external) or minor diameter (internal).", "mm"),
            Output("crest_diameter_min", "Smallest major diameter (external) or minor diameter (internal).", "mm"),
            Output("fundamental_deviation", "es (external, zero or negative) or EI (internal).", "mm"),
            Output("pitch_diameter_tolerance", "T_d2 or T_D2.", "mm"),
            Output("crest_diameter_tolerance", "T_d or T_D1.", "mm"),
            Output("pitch", "Pitch used.", "mm", "P", intermediate=True),
            Output("basic_pitch_diameter", "Basic pitch diameter d_2.", "mm", "d_2", intermediate=True),
        ),
        formulas=(
            "T_d2(6) = 90 · P^0.4 · d_m^0.1 µm,   d_m = geometric mean of the diameter step",
            "T_D2 = 0.85, 1.06, 1.32, 1.7, 2.12 × T_d2(6) for grades 4 to 8",
            "T_d(6) = 180 · P^(2/3) − 3.15 / √P µm",
            "T_D1(6) = 433 · P − 190 · P^1.22 µm (P < 1 mm),   230 · P^0.7 µm (P ≥ 1 mm)",
            "T_d2, T_d and T_D1 in other grades: × 0.5, 0.63, 0.8, 1, 1.25, 1.6, 2 of grade 6 for grades 3 to 9",
            "es = −(15 + 11 · P) µm for g, −(30 + 11 · P) for f, −(50 + 11 · P) for e, 0 for h;   EI = +(15 + 11 · P) for G, 0 for H",
        ),
        assumptions=("Normal length of thread engagement.",),
        limitations=(
            "Calculated from the formulas, not read from the tables: the standard rounds its values to "
            "preferred numbers, so tabulated tolerances can differ by up to about 5 % and deviations by a "
            "micrometre or two. For gauging and drawings use the standard.",
            "The minor diameter of external threads, root radii, coated threads and the short and long "
            "engagement groups are not covered.",
            "Not every combination of pitch and position exists in the standard (for example e and f are not "
            "given for the finest pitches).",
        ),
        sources=(ISO_965_1,),
        related=("mechanical/B-01", "mechanical/B-07", "mechanical/B-27"),
        formula=_formula,
    )
)
