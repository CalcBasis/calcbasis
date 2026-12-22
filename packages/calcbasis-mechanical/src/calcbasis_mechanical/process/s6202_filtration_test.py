"""mechanical/S-6202 — cake and cloth resistance from a filtration test."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import HOLDICH_FILTRATION, MECHANICS, positive

CALC_ID = "mechanical/S-6202"


def _formula(v, ctx):
    rows = v["readings"]
    xs = [row["filtrate"] / 1000.0 for row in rows]
    ys = [row["time"] * 60.0 / x for row, x in zip(rows, xs, strict=True)]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx <= 1e-18 * mx**2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the readings need different filtrate volumes.",
            hint="Read time and total filtrate at several moments of the same test.",
        )
    slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys, strict=True)) / sxx
    start = my - slope * mx
    if slope <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: time over volume does not rise with the volume, so no cake builds up. No result is returned.",
            hint="Enter the total time and the total filtrate since the start, not the steps.",
        )
    area, mu, dp = v["filter_area"], v["viscosity"] / 1000.0, v["pressure_drop"] * 1e5
    alpha = 2.0 * slope * area**2 * dp / (mu * v["solids_per_filtrate"])
    medium = start * area * dp / mu
    total = sum((y - my) ** 2 for y in ys)
    miss = sum((y - start - slope * x) ** 2 for x, y in zip(xs, ys, strict=True))
    fit = 1.0 - miss / total if total > 0.0 else 1.0
    out = {"cake_resistance": alpha, "medium_resistance": medium, "slope": slope, "intercept": start, "fit": fit}
    if medium < 0.0:
        ctx.warn(
            "negative_cloth", "The cloth gets a negative resistance; the first readings are probably late or rough."
        )
    if len(rows) > 2 and fit < 0.95:
        ctx.warn("poor_line", "The readings do not form a straight line; the pressure or the slurry changed.")
    if (v["other_resistance"] is None) != (v["other_pressure"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: other_resistance and other_pressure go together.",
            hint="Give the result of the second test and its pressure drop, or neither.",
        )
    if v["other_resistance"] is not None:
        if v["other_pressure"] == v["pressure_drop"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the two tests need different pressures.",
                hint="Repeat the test at two or four times the pressure.",
            )
        ratio = v["other_pressure"] / v["pressure_drop"]
        out["compressibility"] = math.log(v["other_resistance"] / alpha) / math.log(ratio)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Filtration test: specific cake resistance and cloth resistance",
        version="1.0.0",
        summary=(
            "Specific resistance of the cake and resistance of the filter cloth from readings of time and "
            "filtrate at constant pressure. With a second test at another pressure also the compressibility of "
            "the cake. The results feed the sizing of the filter."
        ),
        keywords=(
            "filtration test",
            "specific cake resistance from test",
            "t/V versus V plot",
            "filter leaf test",
            "cake compressibility index",
            "Buchner test",
            "过滤试验",
            "滤饼比阻测定",
            "恒压过滤常数",
            "可压缩性指数",
            "过滤常数",
        ),
        inputs=(
            Param(
                "readings",
                "Readings of one test, counted from its start.",
                kind="table",
                fields=(
                    positive("time", "Time since the start.", "min", "t_i"),
                    positive("filtrate", "Filtrate collected up to then.", "L", "V_i"),
                ),
                min_rows=2,
                max_rows=100,
            ),
            positive("filter_area", "Area of the test filter.", "m**2", "A"),
            positive("pressure_drop", "Pressure drop over cake and cloth.", "bar", "Δp"),
            positive("viscosity", "Dynamic viscosity of the filtrate (water at 20 °C: 1 mPa·s).", "mPa*s", "μ"),
            positive("solids_per_filtrate", "Dry cake solids per volume of filtrate.", "kg/m**3", "c"),
            positive(
                "other_resistance",
                "Specific cake resistance from a test at another pressure.",
                "m/kg",
                "α_2",
                required=False,
            ),
            positive("other_pressure", "Pressure drop of that other test.", "bar", "Δp_2", required=False),
        ),
        outputs=(
            Output("cake_resistance", "Specific resistance of the cake.", "m/kg", "α"),
            Output("medium_resistance", "Resistance of the filter cloth.", "1/m", "R_m"),
            Output("compressibility", "Exponent of the cake resistance with pressure.", "1", "n"),
            Output("slope", "Slope of the line t/V over V.", "s/m**6", "k_p"),
            Output("intercept", "Value of the line at zero volume.", "s/m**3", "b_p"),
            Output("fit", "Coefficient of determination of the line.", "1", "r_f"),
        ),
        formulas=(
            "y_i = t_i/V_i, straight line y = k_p·V + b_p by least squares",
            "α = 2·k_p·A²·Δp/(μ·c)",
            "R_m = b_p·A·Δp/μ",
            "n = ln(α_2/α)/ln(Δp_2/Δp)",
        ),
        assumptions=(
            ("The pressure is constant from the first reading on."),
            ("The cake grows evenly and the slurry keeps its content."),
        ),
        limitations=(
            (
                "If the pressure was raised slowly at the start, count time and filtrate from the moment it was "
                "constant; the cloth resistance then includes the first cake."
            ),
            ("The resistance varies by powers of ten between slurries and with the flocculant. Repeat the test."),
        ),
        sources=(
            HOLDICH_FILTRATION,
            MECHANICS,
        ),
        related=(
            "mechanical/S-6201",
            "mechanical/S-6301",
        ),
        formula=_formula,
    )
)
