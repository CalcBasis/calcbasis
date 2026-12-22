"""mechanical/L-6106 — vertical distribution of seismic forces, ASCE 7-02 9.5.5.4 to 9.5.5.6."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6106"


def exponent(period):
    return min(max(1.0 + (period - 0.5) / 2.0, 1.0), 2.0)


def distribution(rows, k):
    parts = [r["weight"] * r["height"] ** k for r in rows]
    return [p / sum(parts) for p in parts]


def _formula(v, ctx):
    warn_edition(ctx)
    rows, n = v["levels"], int(v["level"])
    heights = [r["height"] for r in rows]
    if any(b <= a for a, b in zip(heights, heights[1:], strict=False)):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the levels must rise from row to row.",
            hint="List the levels from the lowest up to the roof.",
        )
    if n > len(rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: level {n} was asked for, but there are {len(rows)} levels.",
            hint="Count the levels from 1, the lowest one above the base.",
        )
    k = exponent(v["period"])
    shares = distribution(rows, k)
    forces = [c * v["base_shear"] for c in shares]
    i = n - 1
    base = sum(f * h for f, h in zip(forces, heights, strict=True))
    return {
        "level_force": forces[i],
        "distribution_factor": shares[i],
        "storey_shear": sum(forces[i:]),
        "overturning_moment": sum(f * (h - heights[i]) for f, h in zip(forces[i:], heights[i:], strict=True)),
        "base_moment": base,
        "foundation_moment": 0.75 * base,
        "roof_force": forces[-1],
        "exponent": k,
        "total_weight": sum(r["weight"] for r in rows),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Vertical distribution of seismic forces and overturning (ASCE 7-02)",
        version="1.0.0",
        summary="Distributes the seismic base shear over the levels of a building with C_vx = w h^k / Σ w h^k to ASCE 7-02, and gives storey shear and overturning moments.",
        keywords=(
            "ASCE 7-02",
            "vertical distribution of seismic forces",
            "Cvx",
            "exponent k",
            "storey shear",
            "overturning moment seismic",
            "美标地震",
            "侧向力竖向分布",
            "楼层剪力",
            "倾覆力矩",
        ),
        inputs=(
            Param(
                "base_shear",
                "Seismic base shear (mechanical/L-6104).",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("period", "Fundamental period.", unit="s", symbol="T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "levels",
                "Levels from the lowest above the base up to the roof.",
                kind="table",
                min_rows=1,
                max_rows=100,
                fields=(
                    Param(
                        "weight",
                        "Seismic weight at the level.",
                        unit="kN",
                        symbol="w_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "height",
                        "Height of the level above the base.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "level",
                "Level for the detailed results, counted from 1.",
                symbol="x",
                whole=True,
                hard_min=1.0,
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("level_force", "Seismic force at the level.", "kN", "F_x"),
            Output("distribution_factor", "Vertical distribution factor of the level.", "1", "C_vx"),
            Output("storey_shear", "Shear in the storey below the level.", "kN", "V_x"),
            Output("overturning_moment", "Overturning moment at the level.", "kN*m", "M_x"),
            Output("base_moment", "Overturning moment at the base.", "kN*m", "M_0"),
            Output("foundation_moment", "Moment permitted for the foundation-soil interface.", "kN*m", "M_f"),
            Output("roof_force", "Seismic force at the top level.", "kN", "F_n"),
            Output("exponent", "Exponent of the height.", "1", "k"),
            Output("total_weight", "Sum of the weights.", "kN", "W"),
        ),
        formulas=(
            "F_x = C_vx V, C_vx = w_x h_x^k / Σ w_i h_i^k",
            "k = 1 (T ≤ 0.5 s), 2 (T ≥ 2.5 s), straight line between",
            "V_x = Σ F_i, M_x = Σ F_i (h_i − h_x), i ≥ x",
            "M_f = 0.75 M_0",
        ),
        assumptions=("Between 0.5 s and 2.5 s the standard also permits k = 2.",),
        limitations=(
            "The reduction to 75 % is not for inverted pendulum structures.",
            "Torsion is not included; see mechanical/L-6108.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.5.5.4, 9.5.5.5, 9.5.5.6, Eq. 9.5.5.4-1 to 9.5.5.6",
                "Vertical distribution, storey shear, overturning and the reduction for foundations.",
            ),
        ),
        related=(
            "mechanical/L-6104",
            "mechanical/L-6108",
            "mechanical/L-6208",
        ),
        formula=_formula,
    )
)
