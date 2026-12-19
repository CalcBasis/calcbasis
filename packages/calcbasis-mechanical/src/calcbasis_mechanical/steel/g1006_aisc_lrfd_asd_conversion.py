"""mechanical/G-1006 — LRFD and ASD available strength and the φ–Ω relation, AISC 360 B3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-1006"

AISC_B3 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, section B3.1 and B3.2, with Commentary "
    "section B3",
    publisher="AISC",
    license_status="method_cited",
    section="Equations B3-1 and B3-2; Commentary equations C-B3-3 to C-B3-5",
    note="LRFD: R_u ≤ φ·R_n; ASD: R_a ≤ R_n/Ω. The Commentary relates the two factors by equating the "
    "nominal strength needed under 1.2D + 1.6L (LRFD) and D + L (ASD) at L = 3D, which gives Ω = 1.5/φ. "
    "Method cited; text not reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, "
    "2016) on 2026-12-19; the 2022 edition was not read.",
)


def omega_from_phi(phi: float) -> float:
    """Safety factor that gives the same design as φ at a live-to-dead ratio of 3 (C-B3-5)."""
    return 1.5 / phi


def _formula(v, ctx):
    rn, phi = v["nominal_strength"], v["resistance_factor"]
    omega_cal = omega_from_phi(phi)
    omega = v["safety_factor"] if v["safety_factor"] is not None else omega_cal
    if v["safety_factor"] is not None and abs(omega / omega_cal - 1.0) > 0.01:
        ctx.warn(
            "omega_not_matched",
            f"Ω = {omega:.3g} differs from 1.5/φ = {omega_cal:.3g} by more than 1 %; the tabulated pairs in "
            "AISC 360 differ from 1.5/φ only by rounding.",
        )
    out = {
        "design_strength": phi * rn,
        "allowable_strength": rn / omega,
        "calibrated_safety_factor": omega_cal,
        "safety_factor_used": omega,
    }
    d, live = v["dead_effect"], v["live_effect"]
    if d is not None and live is not None:
        if d <= 0.0 and live <= 0.0:
            return out
        ru = 1.2 * d + 1.6 * live
        ra = d + live
        out["required_lrfd"] = ru
        out["required_asd"] = ra
        out["utilization_lrfd"] = ru / out["design_strength"]
        out["utilization_asd"] = ra / out["allowable_strength"]
        out["asd_to_lrfd_ratio"] = out["utilization_asd"] / out["utilization_lrfd"]
        if d > 0.0:
            out["live_dead_ratio"] = live / d
        if max(out["utilization_lrfd"], out["utilization_asd"]) > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"Utilization is {out['utilization_lrfd']:.2f} by LRFD and {out['utilization_asd']:.2f} by ASD.",
            )
    elif (d is None) != (live is None):
        ctx.warn("load_incomplete", "Give both the dead and the live load effect to compare the two methods.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="LRFD and ASD available strength and the φ–Ω relation (AISC 360 B3)",
        version="1.0.0",
        summary=(
            "Converts a nominal strength R_n into the LRFD design strength φ·R_n and the ASD allowable strength "
            "R_n/Ω by AISC 360 section B3, gives the safety factor Ω = 1.5/φ that the Commentary derives by "
            "making both methods give the same member at a live-to-dead load ratio of 3, and, with dead and live "
            "load effects, compares the utilization under 1.2D + 1.6L (LRFD) and D + L (ASD) to show which "
            "method is more demanding at that load ratio."
        ),
        keywords=(
            "AISC 360",
            "B3",
            "LRFD",
            "ASD",
            "resistance factor",
            "safety factor",
            "phi omega",
            "design strength",
            "allowable strength",
            "nominal strength",
            "美标",
            "荷载抗力系数设计法",
            "容许强度设计法",
            "抗力系数",
            "安全系数",
            "设计方法换算",
        ),
        inputs=(
            Param(
                "nominal_strength",
                "Nominal strength R_n of the limit state, from Chapters D to K. Give it in kN (or the moment in "
                "kN·m entered as the same number); the outputs are in the same unit.",
                unit="kN",
                symbol="R_n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance_factor",
                "Resistance factor φ of the limit state, for example 0.90 for yielding, 0.75 for rupture.",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                soft_min=0.6,
                range_reason="The resistance factors in AISC 360 Chapters D to K run from about 0.6 to 1.0.",
            ),
            Param(
                "safety_factor",
                "Safety factor Ω of the same limit state as tabulated in the Specification (for example 1.67 "
                "with φ = 0.90). Optional: when left out, Ω = 1.5/φ is used.",
                symbol="Ω",
                required=False,
                hard_min=1.0,
                hard_max=5.0,
            ),
            Param(
                "dead_effect",
                "Load effect from dead load D, in the unit of R_n. Optional, with the live load effect.",
                unit="kN",
                symbol="D",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "live_effect",
                "Load effect from live load L, in the unit of R_n. Optional, with the dead load effect.",
                unit="kN",
                symbol="L",
                required=False,
                hard_min=0.0,
            ),
        ),  # fmt: skip
        outputs=(
            Output("design_strength", "LRFD design strength φ·R_n.", "kN", "φR_n"),
            Output("allowable_strength", "ASD allowable strength R_n/Ω.", "kN", "R_n/Ω"),
            Output("calibrated_safety_factor", "Ω = 1.5/φ from the Commentary calibration.", "1", "Ω_cal"),
            Output("safety_factor_used", "Ω used for the allowable strength.", "1", "Ω"),
            Output("required_lrfd", "Required strength 1.2D + 1.6L.", "kN", "R_u"),
            Output("required_asd", "Required strength D + L.", "kN", "R_a"),
            Output("utilization_lrfd", "R_u/(φ·R_n).", "1"),
            Output("utilization_asd", "R_a/(R_n/Ω).", "1"),
            Output(
                "asd_to_lrfd_ratio",
                "ASD utilization divided by LRFD utilization; above 1 ASD is more demanding at this load ratio.",
                "1",
            ),
            Output("live_dead_ratio", "L/D.", "1", "L/D", intermediate=True),
        ),  # fmt: skip
        formulas=(
            "LRFD: R_u ≤ φ·R_n   (B3-1);   ASD: R_a ≤ R_n/Ω   (B3-2)",
            "φ·R_n = 1.2D + 1.6L = 6D  and  R_n/Ω = D + L = 4D  at L = 3D",
            "Ω = (6D/φ)/(4D) = 1.5/φ   (C-B3-5)",
            "R_u = 1.2D + 1.6L;   R_a = D + L",
            "ratio = (R_a/(R_n/Ω))/(R_u/(φ·R_n)) = Ω·φ·(D + L)/(1.2D + 1.6L)",
        ),
        assumptions=(
            "The nominal strength and φ, Ω belong to the same limit state.",
            "The comparison uses only the dead plus live combinations of the Commentary derivation, 1.2D + 1.6L "
            "and D + L.",
        ),
        limitations=(
            "Other load combinations of the applicable building code (wind, snow, earthquake, dead load alone) "
            "are not checked and may govern.",
            "Converts strengths only; it does not compute R_n for any limit state.",
        ),
        sources=(AISC_B3,),
        related=("mechanical/G-3001", "mechanical/G-2101"),
        formula=_formula,
    )
)
