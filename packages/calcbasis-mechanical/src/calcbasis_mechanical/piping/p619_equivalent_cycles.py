"""mechanical/P-619 — equivalent number of full displacement cycles and the stress range factor f (B31.3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-619"

B313 = Source(
    title="ASME B31.3, Process Piping, para. 302.3.5 — stress range factor and equivalent cycles",
    license_status="method_cited",
    note="N = N_E + Σ(r_i⁵·N_i), with r_i = S_i/S_E the ratio of each smaller displacement stress range to the "
    "largest, and f = 6·N^(−0.2) limited to f_m (1.0 in general, 1.2 for certain ferrous materials). Written "
    "from memory; the current edition was not read.",
)


def _formula(v, ctx):
    rows = v["stress_cycles"]
    largest = max(row["stress_range"] for row in rows)
    cycles = sum((row["stress_range"] / largest) ** 5 * row["cycles"] for row in rows)
    f_raw = 6.0 * cycles**-0.2
    f = max(min(f_raw, v["maximum_factor"]), 0.15)
    if f_raw < 0.15:
        ctx.warn(
            "very_high_cycles",
            f"6·N^-0.2 = {f_raw:.3f} for {cycles:.3g} equivalent cycles is below 0.15, the minimum of f in the "
            "code, which stands for an indefinitely large number of cycles; f = 0.15 was used.",
        )
    total = sum(row["cycles"] for row in rows)
    return {
        "equivalent_cycles": cycles,
        "stress_range_factor": f,
        "reference_stress_range": largest,
        "total_cycles": total,
        "unlimited_factor": f_raw,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent displacement cycles and stress range factor f (B31.3)",
        version="1.1.0",
        summary=(
            "Combines displacement cycles of different stress range into the equivalent number of full "
            "cycles of ASME B31.3, N = N_E + Σ(r_i⁵·N_i), and gives the stress range factor f = 6·N^(−0.2) "
            "used in the allowable displacement stress range."
        ),
        keywords=(
            "stress range factor f",
            "equivalent cycles B31.3",
            "cyclic reduction factor",
            "displacement stress cycles",
            "thermal cycling piping",
            "等效循环次数",
            "应力范围系数",
            "循环折减系数",
        ),
        inputs=(
            Param(
                "stress_cycles",
                "Operating cycles: for each, the computed displacement stress range and the number of times it "
                "occurs over the life of the piping. The row with the largest range is the reference.",
                kind="table",
                fields=(
                    Param(
                        "stress_range",
                        "Computed displacement stress range of this cycle (mechanical/P-605).",
                        unit="MPa",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("cycles", "Number of cycles of this range.", hard_min=0.0, hard_min_exclusive=True),
                ),
                min_rows=1,
                max_rows=20,
            ),
            Param(
                "maximum_factor",
                "Upper limit f_m on the factor.",
                symbol="f_m",
                default=1.0,
                default_reason="1.0 applies generally; 1.2 is allowed only for ferrous materials with tensile "
                "strength of 517 MPa or less at metal temperatures up to 371 °C",
                hard_min=1.0,
                hard_max=1.2,
            ),
        ),
        outputs=(
            Output("stress_range_factor", "Stress range factor.", "1", "f"),
            Output("equivalent_cycles", "Equivalent number of full displacement cycles.", "1", "N"),
            Output("reference_stress_range", "Largest displacement stress range, S_E.", "MPa", "S_E"),
            Output("total_cycles", "Plain sum of all cycles, for comparison.", "1", "ΣN_i", intermediate=True),
            Output("unlimited_factor", "6·N^(−0.2) before the upper limit.", "1", "f_raw", intermediate=True),
        ),
        formulas=(
            "r_i = S_i/S_E",
            "N = N_E + Σ(r_i⁵·N_i)",
            "f = 6·N^(−0.2), 0.15 ≤ f ≤ f_m",
        ),
        assumptions=(
            "Each row is a complete displacement cycle from one extreme to the other and back.",
            "The stress ranges are computed displacement stress ranges at the same point in the system.",
        ),
        limitations=(
            "The equation is meant for f down to 0.15 (about 10⁸ cycles); beyond that, and for vibration, use a "
            "fatigue analysis.",
            "Pressure cycling and thermal gradients through the wall are not displacement cycles and are not covered.",
            "Other codes (B31.1, EN 13480) have similar but not identical rules.",
        ),
        sources=(B313,),
        related=("mechanical/P-604", "mechanical/P-605"),
        formula=_formula,
    )
)
