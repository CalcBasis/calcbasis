"""mechanical/M-1306 — fatigue damage of a stress spectrum by Miner's rule on a straight log-log S-N line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._shaft import nasa_rp1123

CALC_ID = "mechanical/M-1306"

ORIGINAL = Source(
    title="Linear damage accumulation (Palmgren-Miner) with and without a cut-off at the fatigue limit",
    license_status="own_derivation",
    note="With the line extended below the fatigue limit every cycle counts, n/N with N = N_f·(σ_f/σ_a)^(1/b); the "
    "reserve factor on stress follows from D ∝ σ^(1/b). With a cut-off, cycles below the fatigue limit do no "
    "damage, which holds only while no larger cycle has started a crack.",
)


def _formula(v, ctx):
    limit, limit_cycles = v["fatigue_limit"], v["limit_cycles"]
    coefficient = v["strength_coefficient"]
    if coefficient <= limit:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: strength_coefficient must be above fatigue_limit.",
            hint="It is the stress amplitude that breaks the part in one cycle, above the tensile strength.",
        )
    b = math.log(coefficient / limit) / math.log(limit_cycles)
    spectrum = v["spectrum"]
    total = sum(row["cycles"] for row in spectrum)
    if total <= 0.0 or max(row["amplitude"] for row in spectrum) <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the spectrum has no loaded cycles.",
            hint="Give at least one row with an amplitude and a number of cycles above zero.",
        )
    largest = max(row["amplitude"] for row in spectrum if row["cycles"] > 0.0)
    if largest >= coefficient:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the largest amplitude {largest:g} MPa reaches the strength for one cycle.",
            hint="The part fails at once by this estimate; check it for static strength.",
        )
    extended = v["below_limit"] == "extended_line"
    damage = [
        row["cycles"] / limit_cycles * (row["amplitude"] / limit) ** (1.0 / b)
        if extended or row["amplitude"] > limit
        else 0.0
        for row in spectrum
    ]
    whole = sum(damage)
    out = {
        "damage": whole,
        "slope": b,
        "inverse_slope": 1.0 / b,
        "equivalent_amplitude": (sum(row["cycles"] * row["amplitude"] ** (1.0 / b) for row in spectrum) / total) ** b,
    }
    if whole > 0.0:
        out["repeats_to_failure"] = 1.0 / whole
        out["largest_damage_share"] = max(damage) / whole * 100.0
        if extended:
            out["stress_reserve_factor"] = whole**-b
    if whole > 1.0:
        ctx.warn("damage_above_one", f"The damage sum is {whole:.3g}: failure is expected before the spectrum ends.")
    if limit_cycles * (limit / largest) ** (1.0 / b) < 1e3:
        ctx.warn(
            "low_cycle_range",
            "At the largest amplitude the line gives fewer than 1000 cycles. Plastic strain governs there and "
            "the straight line is not reliable.",
        )
    if not extended and largest > limit and any(0.0 < row["amplitude"] <= limit for row in spectrum):
        ctx.warn(
            "cycles_ignored",
            "Cycles at or below the fatigue limit are ignored although larger cycles occur. Once a crack has "
            "started they do damage; extended_line is on the safe side.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fatigue damage of a stress spectrum (Miner's rule)",
        version="1.0.0",
        summary=(
            "Damage sum of a table of stress amplitudes and cycle numbers by Miner's rule, on a straight S-N line "
            "in log-log scale between the strength for one cycle and the fatigue limit of the part, with the "
            "repeats to failure, the reserve on stress and the equivalent constant amplitude."
        ),
        keywords=(
            "Miner rule",
            "cumulative damage",
            "damage sum",
            "S-N curve",
            "Basquin",
            "stress spectrum",
            "variable amplitude",
            "finite life",
            "累积损伤",
            "疲劳累积损伤",
            "载荷谱",
            "变幅疲劳",
            "有限寿命",
            "疲劳寿命",
        ),
        inputs=(
            Param(
                "spectrum",
                "Stress spectrum, one row per block of cycles with the same amplitude.",
                kind="table",
                fields=(
                    Param("amplitude", "Nominal stress amplitude.", unit="MPa", symbol="σ_a,i", hard_min=0.0),
                    Param("cycles", "Number of cycles at this amplitude.", symbol="n_i", hard_min=0.0),
                ),
                min_rows=1,
            ),
            Param(
                "fatigue_limit",
                "Fatigue limit of the part as a stress amplitude, notch, size and mean stress included; from "
                "mechanical/M-1301 for a steel shaft.",
                unit="MPa",
                symbol="σ_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "strength_coefficient",
                "Stress amplitude that breaks the part in one cycle; for steel below 500 HB about the tensile "
                "strength plus 345 MPa.",
                unit="MPa",
                symbol="σ_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "limit_cycles",
                "Number of cycles at which the line reaches the fatigue limit.",
                symbol="N_f",
                default=1e6,
                default_reason="NASA RP-1123: 10⁶ cycles for steel (10⁷ if applicable)",
                hard_min=1e4,
                hard_max=1e9,
            ),
            Param(
                "below_limit",
                "extended_line: smaller amplitudes do damage too, on the same line. cut_off: amplitudes up to the "
                "fatigue limit do none.",
                kind="choice",
                choices=("extended_line", "cut_off"),
                default="extended_line",
                default_reason="as in NASA RP-1123, on the safe side",
            ),
        ),
        outputs=(
            Output("damage", "Damage sum of the spectrum; failure is expected at 1.", "1", "D"),
            Output("repeats_to_failure", "How often the spectrum can be repeated until D = 1.", "1", "1/D"),
            Output(
                "stress_reserve_factor",
                "Factor on all amplitudes that brings the damage sum to 1 (extended line only).",
                "1",
                "FS",
            ),
            Output(
                "equivalent_amplitude",
                "Constant amplitude with the same damage in the same number of cycles, on the extended line.",
                "MPa",
                "σ_eq",
            ),
            Output("largest_damage_share", "Share of the most damaging row in the damage.", "percent"),
            Output("slope", "Slope b of the S-N line, taken as positive.", "1", "b"),
            Output("inverse_slope", "Slope exponent 1/b.", "1", "1/b"),
        ),
        formulas=(
            "b = log(σ_1/σ_f)/log(N_f)",
            "N_i = N_f·(σ_f/σ_a,i)^(1/b)",
            "D = Σ n_i/N_i",
            "FS = D^(−b)",
            "σ_eq = (Σ n_i·σ_a,i^(1/b)/Σ n_i)^b",
        ),
        assumptions=(
            "Damage adds up linearly and does not depend on the order of the loads.",
            "The amplitudes are fully reversed, or the fatigue limit already allows for the mean stress.",
        ),
        limitations=(
            "Test results scatter around D = 1, often between 0.3 and 3; use a margin on stress.",
            "Counting cycles from a load record (rainflow) has to be done before.",
            "For welds use the S-N curves of the welding codes instead.",
        ),
        sources=(
            nasa_rp1123(
                "Eqs. (27), (29) to (31), Fig. 6, application example",
                "Straight line from σ_f' at one cycle to σ_f at N_f = 10⁶ (or 10⁷) cycles, b = "
                "log(σ_f'/σ_f)/log N_f, Miner's rule Σ n/N = 1, and σ_f' ≈ σ_u + 345 MPa for steels below 500 BHN.",
            ),
            ORIGINAL,
        ),
        related=("mechanical/M-1301", "mechanical/M-2007"),
        formula=_formula,
    )
)
