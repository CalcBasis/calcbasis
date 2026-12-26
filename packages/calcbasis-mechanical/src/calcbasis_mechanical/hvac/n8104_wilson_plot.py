"""mechanical/N-8104 — Wilson plot: the two heat transfer coefficients."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import NPTEL_WILSON

CALC_ID = "mechanical/N-8104"


def _formula(v, ctx):
    rows = v["tests"]
    exponent = v["exponent"]
    if len(rows) < 2:
        raise CalcError(
            "out_of_scope",
            "A straight line needs at least two tests at different velocities.",
            hint="Give the overall coefficient at two or more velocities of the water.",
        )
    xs = [1.0 / r["velocity"] ** exponent for r in rows]
    ys = [1.0 / r["overall"] for r in rows]
    n = float(len(rows))
    mean_x, mean_y = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mean_x) ** 2 for x in xs)
    if sxx <= 0.0:
        raise CalcError(
            "out_of_scope",
            "Every test is at the same velocity, so no line can be drawn.",
            hint="Give tests at velocities that differ.",
        )
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True)) / sxx
    intercept = mean_y - slope * mean_x
    if slope <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The measured points fall the wrong way: a faster flow has to lower the resistance.",
            hint="Check that the overall coefficients rise with the velocity.",
        )
    if intercept <= 0.0:
        raise CalcError(
            "out_of_scope",
            "The line meets the axis below zero, so no outside coefficient can be read from it.",
            hint="Check the measured coefficients; the method needs points that lie on a rising straight line.",
        )
    total = sum((y - mean_y) ** 2 for y in ys)
    predicted = [intercept + slope * x for x in xs]
    residual = sum((y - p) ** 2 for y, p in zip(ys, predicted, strict=True))
    out = {"intercept": intercept, "slope": slope, "fit_quality": 1.0 - residual / total if total > 0.0 else 1.0}
    ratio = 1.0
    wall = 0.0
    if v["outer_diameter"] is not None and v["inner_diameter"] is not None and v["wall_conductivity"] is not None:
        outer, inner = v["outer_diameter"] / 1000.0, v["inner_diameter"] / 1000.0
        if inner >= outer:
            raise CalcError(
                "out_of_scope",
                "The inside diameter of the tube is not smaller than the outside one.",
                hint="Give the two diameters of the same tube, the inside one smaller.",
            )
        ratio = outer / inner
        wall = outer * math.log(outer / inner) / (2.0 * v["wall_conductivity"])
        out["wall_resistance"] = wall
        if wall >= intercept:
            raise CalcError(
                "out_of_scope",
                "The wall alone takes up the whole intercept, so nothing is left for the outside film.",
                hint="Check the conductivity and the diameters of the tube against the measured coefficients.",
            )
        out["outside_coefficient"] = 1.0 / (intercept - wall)
    else:
        ctx.warn(
            "wall_unknown", "Without the diameters and the conductivity the wall cannot be taken out of the intercept."
        )
    speed = v["report_velocity"] if v["report_velocity"] is not None else max(r["velocity"] for r in rows)
    inside_resistance = slope / speed**exponent
    out["inside_resistance"] = inside_resistance
    out["inside_coefficient"] = ratio / inside_resistance
    out["overall_at_velocity"] = 1.0 / (intercept + inside_resistance)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wilson plot: outside and inside heat transfer coefficients from tests at several water velocities",
        version="1.0.0",
        summary=(
            "Wilson's plot after section 23.13 of the NPTEL lecture: the overall coefficient of a condenser or an "
            "evaporator at each measured water velocity, the straight line of 1/U against 1/vⁿ by least squares, "
            "the intercept that holds the outside coefficient and the wall, and the inside coefficient at any "
            "velocity."
        ),
        keywords=(
            "Wilson plot",
            "separate heat transfer coefficients",
            "condensing coefficient from tests",
            "overall coefficient from measurements",
            "least squares of a Wilson plot",
            "威尔逊图解法",
            "分离传热系数",
            "冷凝换热系数",
            "总传热系数试验",
            "最小二乘拟合",
        ),
        inputs=(
            Param(
                "tests",
                "Tests at different velocities of the water in the tubes. Each row holds the velocity and the overall coefficient that was measured at it.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "velocity",
                        "Velocity of the water in the tubes.",
                        unit="m/s",
                        symbol="v",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "overall",
                        "Overall coefficient that was measured, on the outside area.",
                        unit="W/(m**2*K)",
                        symbol="U_o",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "exponent",
                "Exponent of the velocity in the inside coefficient. The lecture uses 0.8 for turbulent water in tubes and 0.65 for air over a finned surface.",
                unit="1",
                symbol="n",
                hard_min=0.3,
                hard_max=1.0,
                default=0.8,
                default_reason="turbulent water in tubes",
            ),
            Param(
                "outer_diameter",
                "Outside diameter of the tube, for the wall and for the areas.",
                unit="mm",
                symbol="d_o",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
                required=False,
            ),
            Param(
                "inner_diameter",
                "Inside diameter of the tube.",
                unit="mm",
                symbol="d_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
                required=False,
            ),
            Param(
                "wall_conductivity",
                "Thermal conductivity of the tube wall.",
                unit="W/(m*K)",
                symbol="k_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
                required=False,
            ),
            Param(
                "report_velocity",
                "Velocity to report the inside coefficient at. Leave it out to use the fastest test.",
                unit="m/s",
                symbol="v_r",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "outside_coefficient",
                "Heat transfer coefficient on the outside, where the refrigerant condenses or boils.",
                "W/(m**2*K)",
                "h_o",
            ),
            Output(
                "intercept",
                "Intercept of the straight line: the outside film and the wall together.",
                "m**2*K/W",
                "C_1",
            ),
            Output(
                "slope",
                "Slope of the line, which is the resistance of the inside film at a velocity of 1 m/s.",
                "m**2*K/W",
                "C_4",
            ),
            Output("wall_resistance", "Resistance of the tube wall, referred to the outside area.", "m**2*K/W", "R_w"),
            Output(
                "inside_coefficient",
                "Inside coefficient at the velocity that is reported, referred to the inside area.",
                "W/(m**2*K)",
                "h_i",
            ),
            Output(
                "inside_resistance",
                "Resistance of the inside film at that velocity, referred to the outside area.",
                "m**2*K/W",
                "R_i",
            ),
            Output(
                "fit_quality", "How well the points lie on the line, as the coefficient of determination.", "1", "r2"
            ),
            Output("overall_at_velocity", "Overall coefficient the line gives at that velocity.", "W/(m**2*K)", "U_r"),
        ),
        formulas=(
            "U_o from the measured duty: Q = m·c_p·Δt = U_o·A_o·LMTD",
            "1/U_o = C_1 + C_4/vⁿ",
            "C_1 = 1/h_o + (A_o/A_i)·r_i·ln(d_o/d_i)/k_w",
            "h_i = (A_o/A_i)/(C_4/vⁿ) at the velocity that is reported",
        ),
        assumptions=(
            (
                "Nothing changes on the refrigerant side over the tests, so the outside coefficient and the wall stay "
                "the same, which is what the method assumes."
            ),
            (
                "The inside coefficient follows the velocity raised to the exponent, which holds for turbulent flow "
                "with properties that hardly change."
            ),
            (
                "The tubes are clean, so no fouling resistance is in the line. A fouled tube puts its resistance into "
                "the intercept, which then makes the outside coefficient look worse than it is."
            ),
        ),
        limitations=(
            (
                "The intercept holds the outside film and the wall together. Without the two diameters and the "
                "conductivity the wall cannot be taken out, and only the intercept itself is reported."
            ),
            (
                "Extending the line to an infinite velocity is the weak step of the method, as the lecture says: it "
                "assumes the outside coefficient does not change with the velocity inside."
            ),
            (
                "At least two tests are needed, and they should spread over a wide range of velocities; points that "
                "lie close together make the intercept uncertain."
            ),
            (
                "The method separates the coefficients of the tests that were made. It does not say how the "
                "coefficients change with the temperature or with the load."
            ),
        ),
        sources=(NPTEL_WILSON,),
        related=(
            "mechanical/N-8103",
            "mechanical/N-8105",
            "mechanical/N-8102",
            "mechanical/H-2101",
        ),
        formula=_formula,
    )
)
