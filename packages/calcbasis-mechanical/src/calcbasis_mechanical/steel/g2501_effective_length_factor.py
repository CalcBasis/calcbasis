"""mechanical/G-2501 — effective length factor K for idealised end conditions, and the Euler load."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2501"

# end conditions: (theoretical K, recommended design K)
K_VALUES = {
    "fixed_fixed": (0.5, 0.65),
    "fixed_pinned": (0.7, 0.80),
    "fixed_sway_guided": (1.0, 1.2),
    "pinned_pinned": (1.0, 1.0),
    "fixed_free": (2.0, 2.1),
    "pinned_sway_guided": (2.0, 2.0),
}

EULER = Source(
    title="Euler buckling of an elastic column with ideal end conditions (Euler, 1744)",
    license_status="public_domain",
    note="P_e = π²·E·I/(K·L)². The theoretical K is the ratio of the half wavelength of the buckled shape "
    "to the column length; the 0.7 of the fixed-pinned case is the rounded root 0.6992 of tan x = x.",
)
AISC_COMMENTARY = Source(
    title="ANSI/AISC 360, Commentary to Appendix 7, table of approximate values of the effective length factor K",
    publisher="AISC",
    license_status="method_cited",
    note="Recommended design values where ideal conditions are approximated (0.65, 0.80, 1.2, 1.0, 2.1, 2.0), "
    "after the Structural Stability Research Council. Checked against table C-A-7.1 of ANSI/AISC 360-16 on 2026-12-18.",
)


def _formula(v, ctx):
    theory, design = K_VALUES[v["end_conditions"]]
    k = design if v["k_basis"] == "recommended" else theory
    out = {"k_theoretical": theory, "k_recommended": design, "k_used": k}
    length = v["length"]
    if length is not None:
        out["effective_length"] = k * length
        if v["elastic_modulus"] is not None and v["moment_of_inertia"] is not None:
            out["euler_load"] = math.pi**2 * v["elastic_modulus"] * v["moment_of_inertia"] / (k * length) ** 2 / 1000.0
    if v["end_conditions"] in ("fixed_sway_guided", "fixed_free", "pinned_sway_guided"):
        ctx.warn(
            "sway_column",
            "One end of this column is free to move sideways. In a frame the sway stiffness comes from the "
            "other members, and K depends on them; an isolated-column value is only a starting point.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length factor K for ideal end conditions",
        version="1.0.0",
        summary=(
            "Effective length factor K of a column for the six textbook combinations of end restraint, as the "
            "theoretical value and as the larger value recommended for design where a fixed end is never "
            "perfectly rigid. With the column length it returns the effective length K·L, and with E and I the "
            "Euler buckling load π²·E·I/(K·L)². For columns in frames, where K depends on the stiffness of the "
            "connected beams, use an alignment-chart or code method instead."
        ),
        keywords=(
            "effective length factor",
            "K factor",
            "buckling length",
            "Euler load",
            "column end conditions",
            "fixed pinned",
            "cantilever column",
            "计算长度系数",
            "计算长度",
            "欧拉临界力",
            "压杆稳定",
            "端部约束",
            "悬臂柱",
        ),
        inputs=(
            Param(
                "end_conditions",
                "Restraint at the two ends. fixed: rotation and translation prevented; pinned: translation "
                "prevented, rotation free; sway_guided: rotation prevented, sideways translation free; "
                "free: nothing prevented.",
                kind="choice",
                choices=tuple(K_VALUES),
            ),
            Param(
                "k_basis",
                "recommended: design value that allows for imperfect fixity; theoretical: ideal restraint.",
                kind="choice",
                choices=("recommended", "theoretical"),
                default="recommended",
                default_reason="a real fixed end is never fully rigid, so design uses the larger recommended K",
            ),
            Param(
                "length",
                "Column length between the ends. Optional; needed for the effective length.",
                unit="mm",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity. Optional; with moment_of_inertia it gives the Euler load.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moment_of_inertia",
                "Second moment of area about the axis of buckling. Optional.",
                unit="mm**4",
                symbol="I",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("k_used", "Effective length factor on the chosen basis.", "1", "K"),
            Output("k_theoretical", "Theoretical K for ideal restraint.", "1"),
            Output("k_recommended", "Recommended design K.", "1"),
            Output("effective_length", "K · L (when the length is given).", "mm", "L_e"),
            Output("euler_load", "Elastic buckling load (when L, E and I are given).", "kN", "P_e"),
        ),
        formulas=(
            "K = tabulated value for the end conditions (theoretical or recommended)",
            "L_e = K·L",
            "P_e = π²·E·I/(K·L)²",
        ),
        assumptions=(
            "Straight prismatic column, constant axial force, restraint only at the two ends.",
            "The Euler load is elastic: no residual stress, crookedness or yielding.",
        ),
        limitations=(
            "Isolated column with idealised ends; not for columns whose restraint comes from frame members.",
            "The Euler load is not a design strength. Use the column curve of the design code with K·L.",
        ),
        sources=(EULER, AISC_COMMENTARY),
        related=("mechanical/G-2101", "mechanical/G-2202", "mechanical/G-2302"),
        formula=_formula,
    )
)
