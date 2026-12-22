"""mechanical/F-1301 — cleanliness code of oil from particle counts."""

from __future__ import annotations

import bisect

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

PETRO_CANADA_CODE = Source(
    title="Lube source handbook: cleanliness code of a lubricating oil",
    publisher="Petro-Canada Lubricants",
    license_status="method_cited",
    url="https://petrocanadalubricants.com/en-ae/lube-source-handbook/glossary-of-terms-and-conversion-tables/"
    "cleanliness-code-of-a-lubricating-oil",
    note="Read for the steps of the code (each limit is about twice the one before), the three sizes 4, 6 and 14 µm, the "
    "example 14/12/≥7 and the rule that below code 8 more than 20 particles must have been counted. ISO 4406 itself was "
    "not read.",
)
STEPS = (1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 130.0, 250.0, 500.0)
"""Ten doublings, rounded the way the code prints them; ten codes later the limits are 1000 times larger."""
LIMITS = tuple(STEPS[k % 10] * 1000.0 ** (k // 10) / 100.0 for k in range(29))

CALC_ID = "mechanical/F-1301"

SIZES = ("4", "6", "14")


def _formula(v, ctx):
    counts = {s: v[f"count_{s}"] for s in SIZES}
    given = [counts[s] for s in SIZES if counts[s] is not None]
    if any(a < b for a, b in zip(given, given[1:], strict=False)):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: there cannot be more large particles than small ones. No result is returned.",
            hint="Each count takes in all particles of that size and larger.",
        )
    if max(given) > LIMITS[-1]:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: more than 2.5 million particles per mL lie above code 28. No result is returned.",
            hint="Give the count per mL, not per 100 mL.",
        )
    out, above = {}, []
    for size in SIZES:
        count, target = counts[size], v[f"target_{size}"]
        if count is None:
            continue
        code = bisect.bisect_left(LIMITS, count * (1.0 - 1e-12))
        out[f"code_{size}"] = float(code)
        out[f"limit_{size}"] = LIMITS[code]
        if target is not None:
            above.append(max(code - target, 0.0))
            out["count_ratio"] = max(out.get("count_ratio", 0.0), count / LIMITS[int(target)])
        sample = v["counted_volume"]
        if sample is not None and code < 8 and count * sample <= 20.0:
            ctx.warn(
                f"few_particles_{size}",
                f"Only {count * sample:.0f} particles of {size} µm and larger were counted: write the code with ≥.",
            )
    if above:
        out["steps_above_target"] = max(above)
        if max(above) > 0.0:
            ctx.warn("dirtier_than_target", "The oil is dirtier than the target code.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Oil cleanliness code (4/6/14 µm) from particle counts",
        version="1.0.0",
        summary=(
            "Turns the particle counts per millilitre at 4, 6 and 14 µm into the three-part cleanliness code such "
            "as 18/16/13, with the upper limit of each step and, for a target code, how many steps and how many "
            "times the oil is too dirty."
        ),
        keywords=(
            "ISO 4406 code",
            "cleanliness code from particle count",
            "oil cleanliness 18/16/13",
            "particles per mL to ISO code",
            "contamination level hydraulic oil",
            "target cleanliness check",
            "污染度等级",
            "ISO 4406 代码 颗粒数",
            "油液清洁度 18/16/13",
            "颗粒计数 清洁度代码",
            "GB/T 14039",
        ),
        inputs=(
            Param(
                "count_4",
                "Particles of 4 µm and larger in one mL. Leave it out for a count under the microscope.",
                unit="1/mL",
                symbol="N_4",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "count_6",
                "Particles of 6 µm and larger in one mL (5 µm under the microscope).",
                unit="1/mL",
                symbol="N_6",
                hard_min=0.0,
            ),
            Param(
                "count_14",
                "Particles of 14 µm and larger in one mL (15 µm under the microscope).",
                unit="1/mL",
                symbol="N_14",
                hard_min=0.0,
            ),
            Param(
                "target_4", "Target code at 4 µm.", symbol="R_t4", required=False, whole=True, hard_min=0, hard_max=28
            ),
            Param(
                "target_6", "Target code at 6 µm.", symbol="R_t6", required=False, whole=True, hard_min=0, hard_max=28
            ),
            Param(
                "target_14",
                "Target code at 14 µm.",
                symbol="R_t14",
                required=False,
                whole=True,
                hard_min=0,
                hard_max=28,
            ),
            positive(
                "counted_volume",
                "Volume of oil in which the particles were counted, to see whether they were enough.",
                "mL",
                "V",
                required=False,
            ),
        ),
        outputs=(
            Output("code_4", "Code number at 4 µm.", "1", "R_4"),
            Output("code_6", "Code number at 6 µm.", "1", "R_6"),
            Output("code_14", "Code number at 14 µm.", "1", "R_14"),
            Output("limit_4", "Most particles of 4 µm and larger this code allows.", "1/mL", "N_max4"),
            Output("limit_6", "Most particles of 6 µm and larger this code allows.", "1/mL", "N_max6"),
            Output("limit_14", "Most particles of 14 µm and larger this code allows.", "1/mL", "N_max14"),
            Output("steps_above_target", "Largest number of steps above the target code.", "1", "ΔR"),
            Output("count_ratio", "Largest particle count over the most the target allows.", "1", "k"),
        ),
        formulas=(
            "N_max(R) ≈ 0.01·2^R, rounded to 1, 2, 4, 8, 16, 32, 64, 130, 250, 500 and their thousandfolds",
            "R: N_max(R − 1) < N ≤ N_max(R)",
            "ΔR = max(R − R_t), at least 0",
            "k = max[N/N_max(R_t)]",
        ),
        assumptions=(
            (
                "The counter is calibrated for the sizes 4, 6 and 14 µm; under the microscope the sizes 5 and 15 "
                "µm take the last two places."
            ),
        ),
        limitations=(
            (
                "One step of the code is a factor of two in the count, so counts near a limit jump easily between "
                "two codes."
            ),
            ("A bottle that was not clean, or water and air in the oil, can raise the code by several steps."),
        ),
        sources=(PETRO_CANADA_CODE,),
        related=(
            "mechanical/F-1305",
            "mechanical/F-1310",
            "mechanical/F-1308",
        ),
        formula=_formula,
    )
)
