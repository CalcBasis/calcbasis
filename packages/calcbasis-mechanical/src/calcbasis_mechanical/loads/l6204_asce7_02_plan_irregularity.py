"""mechanical/L-6204 — plan structural irregularities, ASCE 7-02 Table 9.5.2.3.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6204"

EPS = 1e-9


def _formula(v, ctx):
    warn_edition(ctx)
    out, count = {}, 0
    first, second = v["first_drift"], v["second_drift"]
    if (first is None) != (second is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the torsion check needs the drift at both ends.",
            hint="Give first_drift and second_drift, both with accidental torsion.",
        )
    if first is not None:
        if first + second <= 0.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: both drifts are zero.", hint="Give the drifts of the analysis."
            )
        ratio = 2.0 * max(first, second) / (first + second)
        out["drift_ratio"] = ratio
        if ratio > 1.4 + EPS:
            count += 1
            ctx.warn(
                "extreme_torsional", "Type 1b, extreme torsional irregularity: not permitted in categories E and F."
            )
        elif ratio > 1.2 + EPS:
            count += 1
            ctx.warn(
                "torsional", "Type 1a, torsional irregularity: amplify the accidental torsion (mechanical/L-6108)."
            )
    corner = min(v["corner_ratio_x"], v["corner_ratio_y"])
    if corner > 0.15 + EPS:
        count += 1
        ctx.warn("reentrant_corner", "Type 2, re-entrant corner.")
    if v["opening_ratio"] > 0.5 + EPS or v["diaphragm_stiffness_change"] > 0.5 + EPS:
        count += 1
        ctx.warn("diaphragm_discontinuity", "Type 3, diaphragm discontinuity.")
    if v["out_of_plane_offset"] == "yes":
        count += 1
        ctx.warn(
            "out_of_plane_offset", "Type 4, out-of-plane offset: supporting members need the special seismic load."
        )
    if v["nonparallel_system"] == "yes":
        count += 1
        ctx.warn("nonparallel_system", "Type 5, nonparallel system: combine two directions (mechanical/L-6207).")
    return {"irregularity_count": float(count), "corner_ratio": corner, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Plan irregularities of a building for earthquake loads (ASCE 7-02)",
        version="1.0.0",
        summary="Check of a building against the plan structural irregularities of ASCE 7-02: torsion, re-entrant corners, diaphragm discontinuity, out-of-plane offsets and nonparallel systems.",
        keywords=(
            "ASCE 7-02",
            "plan irregularity",
            "torsional irregularity",
            "re-entrant corner",
            "diaphragm discontinuity",
            "nonparallel system",
            "irregular building seismic",
            "美标地震",
            "平面不规则",
            "扭转不规则",
            "凹角",
        ),
        inputs=(
            Param(
                "first_drift",
                "Storey drift at one end of the building, with accidental torsion.",
                unit="mm",
                symbol="Δ_1",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "second_drift", "Storey drift at the other end.", unit="mm", symbol="Δ_2", required=False, hard_min=0.0
            ),
            Param(
                "corner_ratio_x",
                "Projection beyond a re-entrant corner over the plan dimension, direction x.",
                symbol="c_x",
                default=0.0,
                default_reason="No re-entrant corner.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "corner_ratio_y",
                "The same in direction y.",
                symbol="c_y",
                default=0.0,
                default_reason="No re-entrant corner.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "opening_ratio",
                "Cutout or open area over the gross enclosed area of the diaphragm.",
                symbol="A_o/A",
                default=0.0,
                default_reason="No openings.",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "diaphragm_stiffness_change",
                "Change of the effective diaphragm stiffness from one storey to the next, as a fraction.",
                symbol="Δk/k",
                default=0.0,
                default_reason="Same diaphragm in all storeys.",
                hard_min=0.0,
            ),
            Param(
                "out_of_plane_offset",
                "Vertical elements offset out of their plane.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Vertical elements run through.",
            ),
            Param(
                "nonparallel_system",
                "Vertical elements not parallel to or not symmetric about the main axes.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="Parallel, symmetric system.",
            ),
        ),
        outputs=(
            Output("irregularity_count", "Number of irregularity types found; 0 means regular in plan.", "1", "n"),
            Output("drift_ratio", "Larger drift over the mean of both ends.", "1", "Δ_max/Δ_avg"),
            Output("corner_ratio", "Smaller of the two projection ratios.", "1", "c"),
        ),
        formulas=(
            "1a: Δ_max/Δ_avg > 1.2; 1b: > 1.4",
            "2: both projections > 15 % of the plan dimension",
            "3: openings > 50 % of the area or stiffness change > 50 %",
            "4: out-of-plane offset; 5: nonparallel system",
        ),
        assumptions=("Types 1a and 1b count only for rigid or semirigid diaphragms.",),
        limitations=(
            "The consequences depend on the design category; the messages name the main ones only.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(asce7_02("9.5.2.3.2, Table 9.5.2.3.2", "Limits of the plan irregularities and their references."),),
        related=(
            "mechanical/L-6205",
            "mechanical/L-6108",
        ),
        formula=_formula,
    )
)
