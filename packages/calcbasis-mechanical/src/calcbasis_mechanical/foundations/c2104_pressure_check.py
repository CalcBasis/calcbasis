"""mechanical/C-2104 — soil pressure against the bearing capacity (GB 50007, 5.2.1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._gb import SCOPE, gb50007, gb55003, positive

CALC_ID = "mechanical/C-2104"


def _formula(v, ctx):
    mean, peak, fa = v["mean_pressure"], v["maximum_pressure"], v["bearing_capacity"]
    if peak is not None and peak < mean * (1.0 - 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the largest pressure is below the mean pressure.",
            hint="Take both from the same load case, for example from mechanical/C-2001.",
        )
    first = 100.0 * mean / fa
    second = 100.0 * peak / (1.2 * fa) if peak is not None else None
    use = max(first, second or 0.0)
    if use > 100.0 * (1.0 + 1e-9):
        which = "mean" if first >= (second or 0.0) else "largest"
        ctx.warn("capacity_exceeded", f"The {which} pressure uses {use:.4g} % of what the soil may carry.")
    result = {"mean_utilization": first, "utilization": use, "needed_capacity": max(mean, (peak or 0.0) / 1.2)}
    if second is not None:
        result["edge_limit"] = 1.2 * fa
        result["edge_utilization"] = second
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Soil pressure against the bearing capacity (GB 50007)",
        version="1.0.0",
        summary=(
            "Check of the mean pressure under a footing against the corrected bearing capacity f_a, and of the edge pressure "
            "against 1.2·f_a, with the bearing capacity that is needed, to GB 50007-2011, 5.2.1."
        ),
        keywords=(
            "bearing check",
            "soil pressure check",
            "footing utilization",
            "edge pressure",
            "地基承载力验算",
            "基底压力验算",
            "1.2fa",
            "pkmax",
            "GB 50007",
        ),
        inputs=(
            positive("mean_pressure", "Mean pressure under the base, characteristic combination.", "kPa", "p_k"),
            positive(
                "maximum_pressure", "Largest pressure at the edge, where the load is eccentric.", "kPa", "p_kmax", False
            ),
            positive("bearing_capacity", "Bearing capacity after the correction for width and depth.", "kPa", "f_a"),
        ),
        outputs=(
            Output("utilization", "Larger of the two utilizations.", "percent", "η"),
            Output("mean_utilization", "Mean pressure over bearing capacity.", "percent", "η_1"),
            Output("edge_utilization", "Edge pressure over 1.2 times the bearing capacity.", "percent", "η_2"),
            Output("edge_limit", "Largest edge pressure allowed.", "kPa", "p_lim"),
            Output("needed_capacity", "Bearing capacity that these pressures need.", "kPa", "f_req"),
        ),
        formulas=(
            "η_1 = p_k/f_a",
            "η_2 = p_kmax/p_lim, p_lim = 1.2·f_a",
            "η = max(η_1, η_2), f_req = max(p_k, p_kmax/1.2)",
        ),
        assumptions=("Pressures and bearing capacity are characteristic values, without partial factors.",),
        limitations=(
            SCOPE,
            "Load combinations with earthquakes use another bearing capacity.",
            "Settlement and a weak layer below the base need checks of their own.",
        ),
        sources=(
            gb50007("5.2.1, expressions (5.2.1-1) and (5.2.1-2)", "Limits of the mean and the edge pressure."),
            gb55003("4.2.1 and 4.2.2", "The same two checks as mandatory rules."),
        ),
        related=("mechanical/C-2001", "mechanical/C-2008", "mechanical/C-2101", "mechanical/C-2105"),
        formula=_formula,
    )
)
