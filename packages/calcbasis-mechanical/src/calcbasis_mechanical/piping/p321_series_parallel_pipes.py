"""mechanical/P-321 — pipes in series and in parallel by the equivalent-resistance method."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import FLOW

CALC_ID = "mechanical/P-321"
G = 9.80665

EQUIVALENT = Source(
    title="Equivalent resistance of pipes in series and in parallel (h = r·Q²)",
    license_status="public_domain",
    note="With Darcy-Weisbach, each pipe has h = r·Q², r = 8·(f·L/d + ΣK)/(π²·g·d⁴). In series the flow is "
    "common and the resistances add; in parallel the head loss is common, so 1/√r = Σ 1/√r_i and each branch "
    "carries Q·√(r/r_i). Standard in hydraulics texts.",
)


def resistance(row) -> float:
    """r in s²/m⁵ so that h (m) = r·Q² with Q in m³/s."""
    d = row["inside_diameter"] * 1e-3
    return 8.0 * (row["friction_factor"] * row["length"] / d + row["fittings_k"]) / (math.pi**2 * G * d**4)


def _formula(v, ctx):
    rows = v["pipes"]
    q = v["volumetric_flow"] / 3600.0
    r_each = [resistance(row) for row in rows]
    parallel = v["arrangement"] == "parallel"
    if parallel:
        r = 1.0 / sum(1.0 / math.sqrt(ri) for ri in r_each) ** 2
        flows = [q * math.sqrt(r / ri) for ri in r_each]
    else:
        r = sum(r_each)
        flows = [q] * len(rows)
    head = r * q**2
    velocities = [
        qi / (math.pi / 4.0 * (row["inside_diameter"] * 1e-3) ** 2) for qi, row in zip(flows, rows, strict=True)
    ]
    first = rows[0]
    d1 = first["inside_diameter"] * 1e-3
    out = {
        "head_loss": head,
        "equivalent_resistance": r,
        "equivalent_length": r * math.pi**2 * G * d1**5 / (8.0 * first["friction_factor"]),
        "highest_velocity": max(velocities),
        "first_pipe_flow": flows[0] * 3600.0,
    }
    if v["density"] is not None:
        out["pressure_drop"] = v["density"] * G * head / 1e3
    if parallel:
        out["largest_branch_share"] = max(flows) / q
        out["smallest_branch_share"] = min(flows) / q
        ctx.warn(
            "branch_flows",
            "Flow in each branch, in the order given: "
            + ", ".join(f"{qi * 3600.0:.4g} m³/h ({vi:.3g} m/s)" for qi, vi in zip(flows, velocities, strict=True))
            + ". The friction factors were taken as given; check them against these flows (mechanical/P-303).",
        )
    else:
        ctx.warn(
            "section_losses",
            "Head loss of each section, in the order given: "
            + ", ".join(f"{ri * q**2:.4g} m ({vi:.3g} m/s)" for ri, vi in zip(r_each, velocities, strict=True))
            + ".",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pipes in series and in parallel",
        version="1.0.0",
        summary=(
            "Head loss of several pipes in series, or flow split and common head loss of pipes in parallel, by "
            "the resistance of each pipe, r = 8·(f·L/d + ΣK)/(π²·g·d⁴) with h = r·Q². Series: r = Σ r_i. "
            "Parallel: 1/√r = Σ 1/√r_i and Q_i = Q·√(r/r_i). Also gives the length of the first pipe size that "
            "would have the same loss. Friction factors are inputs, one per pipe."
        ),
        keywords=(
            "pipes in parallel flow split",
            "pipes in series head loss",
            "equivalent pipe",
            "equivalent length parallel pipes",
            "looped pipe",
            "串联管路",
            "并联管路",
            "当量管",
        ),
        inputs=(
            Param(
                "pipes",
                "The pipes: sections one after another (series) or branches between the same two points (parallel).",
                kind="table",
                fields=(
                    Param("inside_diameter", "Inside diameter.", unit="mm", hard_min=0.0, hard_min_exclusive=True),
                    Param("length", "Length.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "friction_factor",
                        "Darcy friction factor at the expected flow (mechanical/P-303).",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                        soft_min=0.006,
                        soft_max=0.1,
                        range_reason="Darcy friction factors of turbulent pipe flow lie between about 0.006 and "
                        "0.1; a Fanning factor is a quarter of the Darcy value.",
                    ),
                    Param(
                        "fittings_k",
                        "Sum of fitting and valve resistance coefficients K of this pipe; 0 if none.",
                        hard_min=0.0,
                    ),
                ),
                min_rows=2,
                max_rows=20,
            ),
            Param(
                "arrangement",
                "series (same flow through every pipe) or parallel (same head loss across every pipe). No default.",
                kind="choice",
                choices=("series", "parallel"),
            ),
            FLOW,
            Param(
                "density",
                "Liquid density; give it to get the pressure drop.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("head_loss", "Head loss across the whole arrangement.", "m", "h"),
            Output("pressure_drop", "ρ·g·h; needs density.", "kPa", "Δp"),
            Output(
                "equivalent_length",
                "Length of a single pipe with the diameter and friction factor of the first row that has the "
                "same head loss at the total flow.",
                "m",
                "L_e",
            ),
            Output("highest_velocity", "Highest velocity in any pipe.", "m/s"),
            Output("largest_branch_share", "Largest share of the total flow in one branch (parallel).", "1"),
            Output("smallest_branch_share", "Smallest share of the total flow in one branch (parallel).", "1"),
            Output("first_pipe_flow", "Flow in the first pipe of the table.", "m**3/h", intermediate=True),
            Output(
                "equivalent_resistance",
                "Resistance r of the arrangement, h = r·Q².",
                "s**2/m**5",
                "r",
                intermediate=True,
            ),
        ),
        formulas=(
            "r_i = 8·(f_i·L_i/d_i + ΣK_i)/(π²·g·d_i⁴)",
            "series: r = Σ r_i",
            "parallel: 1/√r = Σ 1/√r_i, Q_i = Q·√(r/r_i)",
            "h = r·Q²",
            "L_e = r·π²·g·d_1⁵/(8·f_1)",
        ),
        assumptions=(
            "Incompressible flow with the friction factor of each pipe constant at the value given.",
            "Parallel branches join at common points with no elevation difference between branches; junction "
            "losses belong in the K of each branch.",
        ),
        limitations=(
            "The friction factor depends on the flow in each branch: after the first run, recalculate each f "
            "(mechanical/P-303) at the reported branch flow and repeat until it stops changing.",
            "Networks with loops and several supply points need a network solver (Hardy Cross or similar).",
            "Not for compressible flow with large pressure drops.",
        ),
        sources=(EQUIVALENT,),
        related=("mechanical/P-304", "mechanical/P-320", "mechanical/P-303", "mechanical/P-309"),
        formula=_formula,
    )
)
