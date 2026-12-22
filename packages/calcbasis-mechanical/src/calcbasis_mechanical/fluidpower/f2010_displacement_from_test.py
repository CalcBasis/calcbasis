"""mechanical/F-2010 — displacement of a pump or motor from measured flows."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

LEAST_SQUARES = Source(
    title="CalcBasis derivation: line of least squares through the measured flow over the speed",
    license_status="own_derivation",
    note="At a constant pressure difference the flow grows by one displacement with each revolution, so the slope of the "
    "line is the displacement. ISO 8426, the standard for this test, was not read; follow it for an official rating.",
)

CALC_ID = "mechanical/F-2010"


def _formula(v, ctx):
    rows = v["points"]
    speeds, flows = [r["speed"] for r in rows], [1000.0 * r["flow"] for r in rows]
    count = len(rows)
    n_mean, q_mean = sum(speeds) / count, sum(flows) / count
    spread = sum((n - n_mean) ** 2 for n in speeds)
    if spread <= 1e-12 * n_mean**2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: all points have the same speed, so no slope can be found. No result is returned.",
            hint="Measure at two or more different speeds.",
        )
    slope = sum((n - n_mean) * (q - q_mean) for n, q in zip(speeds, flows, strict=True)) / spread
    if slope <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the flow does not grow with the speed. No result is returned.",
            hint="Check that the speeds and the flows belong together.",
        )
    start = q_mean - slope * n_mean
    errors = [q - start - slope * n for n, q in zip(speeds, flows, strict=True)]
    total = sum((q - q_mean) ** 2 for q in flows)
    out = {
        "displacement": slope,
        "lost_flow": -start / 1000.0,
        "largest_deviation": max(abs(e) for e in errors) / 1000.0,
        "coefficient_of_determination": 1.0 - sum(e * e for e in errors) / total,
        "single_point_displacement": flows[-1] / speeds[-1],
    }
    rated = v["rated_displacement"]
    if rated is not None:
        out["difference_to_rated"] = slope / rated - 1.0
        if abs(slope / rated - 1.0) > v["allowed_difference"] * (1.0 + 1e-9):
            ctx.warn("off_rating", "The measured displacement differs from the rated one by more than allowed.")
    if count == 2:
        ctx.warn("two_points", "With two points the line fits exactly and says nothing about the scatter.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Displacement of a pump or motor from measured flow and speed",
        version="1.0.0",
        summary=(
            "Finds the true displacement of a hydraulic pump or motor from flows measured at several speeds and "
            "one pressure difference: the slope of the line through the points, with the flow lost to leakage, "
            "the scatter and the difference to the rated displacement."
        ),
        keywords=(
            "derived displacement pump test",
            "measure displacement of hydraulic pump",
            "pump test flow over speed",
            "actual displacement from test data",
            "worn pump displacement check",
            "实测排量",
            "空载排量 试验",
            "泵的真实排量 转速 流量 实测",
            "由试验数据求排量",
            "排量 导出",
        ),
        inputs=(
            Param(
                "points",
                "Measured points, all at the same small pressure difference and oil temperature.",
                kind="table",
                fields=(
                    positive("speed", "Shaft speed.", "rpm", "n_i"),
                    positive("flow", "Measured flow.", "L/min", "Q_i"),
                ),
                min_rows=2,
                max_rows=60,
            ),
            positive(
                "rated_displacement", "Displacement on the name plate, to compare.", "cm**3/rev", "V_N", required=False
            ),
            Param(
                "allowed_difference",
                "Difference to the rated displacement that is accepted, as a share.",
                symbol="x_all",
                required=False,
                default=0.05,
                default_reason="assumption; use the figure of the maker",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("displacement", "Displacement: slope of the line through the points.", "cm**3/rev", "V_i"),
            Output(
                "lost_flow",
                "Flow lost at any speed: a pump gives less, a motor (negative value) takes more.",
                "L/min",
                "Q_L",
            ),
            Output("largest_deviation", "Largest distance of a point from the line.", "L/min", "e_max"),
            Output("coefficient_of_determination", "How well the line fits, 1 is a perfect fit.", "1", "R²"),
            Output(
                "single_point_displacement",
                "Flow over speed of the last point alone, with the leakage in it.",
                "cm**3/rev",
                "V_e",
            ),
            Output("difference_to_rated", "Measured over rated displacement, less one.", "1", "x_V"),
        ),
        formulas=(
            "n_m = Σn_i/z, Q_m = ΣQ_i/z",
            "V_i = Σ(n_i − n_m)·(Q_i − Q_m)/Σ(n_i − n_m)²",
            "Q_L = V_i·n_m − Q_m",
            "e_i = Q_i + Q_L − V_i·n_i, e_max = max |e_i|",
            "R² = 1 − Σe_i²/Σ(Q_i − Q_m)²",
            "V_e = Q_z/n_z, x_V = V_i/V_N − 1",
        ),
        assumptions=(
            (
                "The pressure difference and the oil temperature are the same at all points, so the leakage is "
                "the same too."
            ),
        ),
        limitations=(
            (
                "Measure at a small pressure difference: compression of the oil and leakage that changes with the "
                "speed otherwise enter the slope."
            ),
            ("The flow must be measured at the pressure of the port, or be corrected for compression."),
            ("This is not a rating after ISO 8426, whose test rules were not read."),
        ),
        sources=(LEAST_SQUARES,),
        related=(
            "mechanical/F-2002",
            "mechanical/F-2203",
            "mechanical/F-2008",
        ),
        formula=_formula,
    )
)
