"""mechanical/F-4005 — pressure drop curve of a valve from measured points."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CURVE_FIT = Source(
    title="CalcBasis derivation: least squares fit of a laminar and a turbulent loss",
    license_status="own_derivation",
    note="A loss in narrow gaps grows with the flow and the viscosity, a loss at edges and bends with the square of the "
    "flow and the density. The sum of the two is fitted through zero. ISO 4411, the test standard, was not read.",
)

CALC_ID = "mechanical/F-4005"


def _formula(v, ctx):
    rows = v["points"]
    top = max(r["flow"] for r in rows)
    x = [r["flow"] / top for r in rows]
    y = [r["pressure_drop"] for r in rows]
    s2, s3, s4 = (sum(q**k for q in x) for k in (2, 3, 4))
    t1 = sum(q * p for q, p in zip(x, y, strict=True))
    t2 = sum(q * q * p for q, p in zip(x, y, strict=True))
    det = s2 * s4 - s3 * s3
    if det <= 1e-10 * s2 * s4:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the points lie at one flow only, so two terms cannot be told apart. No result is returned.",
            hint="Give points at clearly different flows.",
        )
    linear, square = (t1 * s4 - t2 * s3) / det, (s2 * t2 - s3 * t1) / det
    if linear < 0.0 or square < 0.0:
        # One term would be negative: keep only the other one, which then fits best.
        linear, square = (0.0, t2 / s4) if linear < 0.0 else (t1 / s2, 0.0)
        ctx.warn("one_term_left", "The points fit best with one of the two terms alone; the other is set to zero.")
    error = max(abs(linear * q + square * q * q - p) for q, p in zip(x, y, strict=True))
    a, b = linear / top, square / top**2
    a_use, b_use = a * v["viscosity_ratio"], b * v["density_ratio"]
    out = {
        "linear_coefficient": a,
        "square_coefficient": b,
        "largest_deviation": error,
        "laminar_share": linear / (linear + square),
    }
    flow, drop = v["flow"], v["allowed_drop"]
    if flow is not None:
        out["pressure_drop"] = a_use * flow + b_use * flow**2
        if flow > top * (1.0 + 1e-9):
            ctx.warn("beyond_the_points", "The flow lies above the largest measured one: the curve is extended.")
    if drop is not None:
        reach = 2.0 * drop / (a_use + math.sqrt(a_use**2 + 4.0 * b_use * drop))
        out["flow_at_drop"] = reach
        if reach > top * (1.0 + 1e-9):
            ctx.warn("beyond_the_points", "The flow lies above the largest measured one: the curve is extended.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Valve pressure drop curve from measured points, with viscosity correction",
        version="1.0.0",
        summary=(
            "Fits the pressure drop of a valve, filter or cooler with one term that grows with the flow and one "
            "that grows with its square, from points of the data sheet, and gives the drop at another flow, "
            "viscosity and density or the flow at an allowed drop."
        ),
        keywords=(
            "valve pressure drop curve fit",
            "pressure drop at another viscosity",
            "viscosity correction valve pressure drop",
            "catalog curve interpolation",
            "linear and quadratic pressure drop",
            "阀压降曲线 拟合",
            "粘度修正 压降",
            "样本曲线 压降",
            "压降 流量 特性",
            "冷却器压降 粘度修正",
        ),
        inputs=(
            Param(
                "points",
                "Points of the curve in the data sheet.",
                kind="table",
                fields=(
                    positive("flow", "Flow.", "L/min", "Q_i"),
                    positive("pressure_drop", "Pressure drop at this flow.", "bar", "Δp_i"),
                ),
                min_rows=2,
                max_rows=60,
            ),
            positive("flow", "Flow to find the pressure drop for.", "L/min", "Q", required=False),
            positive("allowed_drop", "Pressure drop to find the flow for.", "bar", "Δp_all", required=False),
            positive(
                "viscosity_ratio",
                "Dynamic viscosity in service over that of the curve.",
                "1",
                "k_μ",
                required=False,
                default=1.0,
                default_reason="same oil and temperature as the curve",
            ),
            positive(
                "density_ratio",
                "Density in service over that of the curve.",
                "1",
                "k_ρ",
                required=False,
                default=1.0,
                default_reason="same oil as the curve",
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop at the flow and oil in service.", "bar", "Δp"),
            Output("flow_at_drop", "Flow at the allowed pressure drop, oil in service.", "L/min", "Q_all"),
            Output(
                "linear_coefficient", "Coefficient of the laminar term, for the oil of the curve.", "bar*min/L", "a"
            ),
            Output(
                "square_coefficient",
                "Coefficient of the turbulent term, for the oil of the curve.",
                "bar*min**2/L**2",
                "b",
            ),
            Output("laminar_share", "Laminar share of the drop at the largest flow of the points.", "1", "x_a"),
            Output("largest_deviation", "Largest distance of a point from the curve.", "bar", "e_max"),
        ),
        formulas=(
            "Δp = a·Q + b·Q², Σ(a·Q_i + b·Q_i² − Δp_i)² → min",
            "a = (ΣQ_iΔp_i·ΣQ_i⁴ − ΣQ_i²Δp_i·ΣQ_i³)/(ΣQ_i²·ΣQ_i⁴ − (ΣQ_i³)²)",
            "b = (ΣQ_i²·ΣQ_i²Δp_i − ΣQ_i³·ΣQ_iΔp_i)/(ΣQ_i²·ΣQ_i⁴ − (ΣQ_i³)²)",
            "Δp = k_μ·a·Q + k_ρ·b·Q²",
            "Q_all = 2·Δp_all/[k_μ·a + √((k_μ·a)² + 4·k_ρ·b·Δp_all)]",
            "x_a = a·Q_m/(a·Q_m + b·Q_m²), Q_m = max Q_i",
            "e_max = max |a·Q_i + b·Q_i² − Δp_i|",
        ),
        assumptions=(
            (
                "The linear term is laminar and grows with the viscosity; the square term is turbulent and grows "
                "with the density."
            ),
            ("The valve is fully open at all points."),
        ),
        limitations=(
            (
                "The correction for the viscosity is good for moderate changes. A flow that turns from turbulent "
                "to laminar follows another curve."
            ),
            (
                "A curve taken in the opening range of a check valve or a pressure valve does not go through zero "
                "and does not fit."
            ),
        ),
        sources=(CURVE_FIT,),
        related=(
            "mechanical/F-4002",
            "mechanical/F-1306",
            "mechanical/F-1402",
        ),
        formula=_formula,
    )
)
