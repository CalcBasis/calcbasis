"""mechanical/G-2503 — GB 50017 effective length factor of frame columns."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2503"

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.3.1, expressions (8.3.1-1) and (8.3.1-7); Annex E, E.0.1 and E.0.2 with the notes to "
    "Tables E.0.1 and E.0.2",
    note="Effective length factor μ of a uniform frame column from K_1 and K_2, the ratios of the sum of beam "
    "line stiffnesses to the sum of column line stiffnesses at the top and bottom joints. The notes to the two "
    "tables give the equations the tabulated values were computed from; these are solved here, so the tables "
    "themselves are not stored. Simplified expressions: sway frames "
    "μ = √((7.5·K_1·K_2 + 4·(K_1 + K_2) + 1.52)/(7.5·K_1·K_2 + K_1 + K_2)); braced frames "
    "μ = √((1 + 0.41·K_1)·(1 + 0.41·K_2)/((1 + 0.82·K_1)·(1 + 0.82·K_2))). Method cited; text and tables not "
    "reproduced. Checked against a public online copy of the text of GB 50017-2017 on 2026-12-19.",
)

FRAMES = ("sway", "braced")


def _sway(x, k_1, k_2):
    # note to Table E.0.2, divided by π/μ to remove the root at zero
    return (36.0 * k_1 * k_2 / x - x) * math.sin(x) + 6.0 * (k_1 + k_2) * math.cos(x)


def _braced(x, k_1, k_2):
    # note to Table E.0.1
    return (
        (x * x + 2.0 * (k_1 + k_2) - 4.0 * k_1 * k_2) * x * math.sin(x)
        - 2.0 * ((k_1 + k_2) * x * x + 4.0 * k_1 * k_2) * math.cos(x)
        + 8.0 * k_1 * k_2
    )


def length_factor(frame: str, k_1: float, k_2: float) -> float:
    """μ from the equations in the notes to Tables E.0.1 and E.0.2; math.inf for a sway column with no restraint."""
    if frame == "sway":
        if k_1 == 0.0 and k_2 == 0.0:
            return math.inf
        lo, hi, fn = 1e-9, math.pi, _sway
    elif frame == "braced":
        if k_1 == 0.0 and k_2 == 0.0:
            return 1.0
        lo, hi, fn = math.pi, 2.0 * math.pi, _braced
    else:
        raise CalcError("invalid_value", f"Unknown frame {frame!r}.", hint="Use one of: " + ", ".join(FRAMES) + ".")
    # the function is positive at lo and negative at hi; take the first sign change
    steps = 400
    prev = lo
    for i in range(1, steps + 1):
        x = lo + (hi - lo) * i / steps
        if fn(x, k_1, k_2) <= 0.0:
            lo, hi = prev, x
            break
        prev = x
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if fn(mid, k_1, k_2) > 0.0:
            lo = mid
        else:
            hi = mid
    return math.pi / (0.5 * (lo + hi))


def simplified_factor(frame: str, k_1: float, k_2: float) -> float:
    """(8.3.1-1) for sway frames and (8.3.1-7) for braced frames."""
    if frame == "sway":
        return math.sqrt((7.5 * k_1 * k_2 + 4.0 * (k_1 + k_2) + 1.52) / (7.5 * k_1 * k_2 + k_1 + k_2))
    return math.sqrt((1.0 + 0.41 * k_1) * (1.0 + 0.41 * k_2) / ((1.0 + 0.82 * k_1) * (1.0 + 0.82 * k_2)))


def _formula(v, ctx):
    frame, k_1, k_2 = v["frame"], v["stiffness_ratio_top"], v["stiffness_ratio_bottom"]
    if frame == "sway" and k_1 == 0.0 and k_2 == 0.0:
        raise CalcError(
            "out_of_scope",
            "A sway column with no rotational restraint at either end is unstable; μ is infinite.",
            hint="Give at least one of K_1 and K_2 a positive value, or use a braced frame.",
        )
    mu = length_factor(frame, k_1, k_2)
    simple = simplified_factor(frame, k_1, k_2)
    out = {
        "length_factor": mu,
        "simplified_factor": simple,
        "difference": simple / mu - 1.0,
    }
    if v["column_height"] is not None:
        out["effective_length"] = mu * v["column_height"]
    if max(k_1, k_2) > 10.0:
        ctx.warn(
            "beyond_table",
            "A stiffness ratio is above 10, the last column of the table; the equation is still solved as it stands.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length factor of frame columns (GB 50017)",
        version="1.0.0",
        summary=(
            "Effective length factor μ of a uniform column in a sway or braced frame from the beam-to-column "
            "stiffness ratios K_1 and K_2 at its ends, by solving the equations behind Tables E.0.1 and E.0.2 "
            "of GB 50017 Annex E, together with the simplified expressions of clause 8.3.1."
        ),
        keywords=(
            "GB 50017 effective length factor frame column",
            "column effective length sway frame K1 K2",
            "braced frame column effective length factor",
            "Annex E effective length factor table",
            "框架柱计算长度系数",
            "有侧移框架柱计算长度",
            "无侧移框架柱计算长度",
            "附录E 计算长度系数 μ",
        ),
        inputs=(
            Param(
                "frame",
                "sway (unbraced frame, Table E.0.2) or braced (strongly braced frame, Table E.0.1).",
                kind="choice",
                choices=FRAMES,
            ),
            Param(
                "stiffness_ratio_top",
                "Sum of beam line stiffnesses I/l over sum of column line stiffnesses I/h at the top joint, "
                "after the corrections of Annex E.",
                symbol="K_1",
                hard_min=0.0,
            ),
            Param(
                "stiffness_ratio_bottom",
                "The same ratio at the bottom joint. At a base: 0 pinned, 10 fixed, 0.1 for a flat bearing.",
                symbol="K_2",
                hard_min=0.0,
            ),
            Param(
                "column_height",
                "Storey height of the column, to get the effective length.",
                unit="mm",
                symbol="H",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("length_factor", "Effective length factor from the Annex E equation.", "1", "μ"),
            Output("simplified_factor", "Factor from the simplified expression of clause 8.3.1.", "1", "μ_s"),
            Output("effective_length", "μ·H.", "mm", "H_0"),
            Output("difference", "μ_s/μ − 1.", "1", "Δ", intermediate=True),
        ),
        formulas=(
            "x = π/μ, a = K_1 + K_2, b = K_1·K_2",
            "sway: (36·b − x²)·sin x + 6·a·x·cos x = 0",
            "braced: (x² + 2·a − 4·b)·x·sin x − 2·(a·x² + 4·b)·cos x + 8·b = 0",
            "sway, simplified: μ = √((7.5·K_1·K_2 + 4·(K_1 + K_2) + 1.52)/(7.5·K_1·K_2 + K_1 + K_2))",
            "braced, simplified: μ = √((1 + 0.41·K_1)·(1 + 0.41·K_2)/((1 + 0.82·K_1)·(1 + 0.82·K_2)))",
        ),
        assumptions=(
            "Elastic material, loads at the joints only, all columns of the storey buckling together, and beam "
            "end rotations equal and opposite (braced) or equal and in the same direction (sway).",
        ),
        limitations=(
            "K_1 and K_2 must already include the Annex E corrections. A beam pinned to the column counts as "
            "zero. Sway frames: multiply the line stiffness of a beam by 0.5 if its far end is pinned and by "
            "2/3 if it is fixed. Braced frames: by 1.5 if pinned and by 2 if fixed. A beam with a large axial "
            "compression is reduced further by the factor α_N of Annex E.",
            "The braced case applies only to a strongly braced frame (G-9106).",
            "With second-order elastic analysis and notional forces, the standard allows μ = 1.0 instead.",
            "Columns of a storey with different N/I, and frames with leaning columns, are covered in G-2508.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2508", "mechanical/G-9106", "mechanical/G-2502", "mechanical/G-2302"),
        formula=_formula,
    )
)
