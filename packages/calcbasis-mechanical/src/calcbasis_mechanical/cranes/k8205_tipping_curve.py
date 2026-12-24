"""mechanical/K-8205 — tipping curve of a mobile crane from tests (ISO 11662-1)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import STATICS, iso, optional_zero, positive

CALC_ID = "mechanical/K-8205"


def _formula(v, ctx):
    head = v["head_mass"]
    points = [(1.0 / (r["load"] + head), r["radius"]) for r in v["tests"]]
    count = len(points)
    mean_x, mean_y = sum(x for x, _ in points) / count, sum(y for _, y in points) / count
    spread = sum((x - mean_x) ** 2 for x, _ in points)
    if spread <= 1e-12 * mean_x**2:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: all tests have the same load.",
            hint="Enter tests with different loads and radii.",
        )
    moment = sum((x - mean_x) * (y - mean_y) for x, y in points) / spread
    edge = mean_y - moment * mean_x
    if moment <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tipping radius does not fall when the load grows.",
            hint="Check the pairs of load and radius.",
        )
    out = {"moment": moment, "tipping_line": edge}
    errors = [100.0 * ((edge + moment * x) / y - 1.0) for x, y in points]
    out["largest_deviation"] = max(abs(e) for e in errors)
    if out["largest_deviation"] > 2.0:
        ctx.warn(
            "scatter",
            "A test lies more than 2 percent off the curve. Check wind, ground, tyres and the radius under load.",
        )
    if v["radius"] is not None:
        if v["radius"] <= edge:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: at this radius the load hangs inside the tipping line.",
                hint="Enter a radius larger than the tipping line of the crane.",
            )
        out["tipping_load"] = max(moment / (v["radius"] - edge) - head, 0.0)
        out["rated_load"] = out["tipping_load"] * v["rated_share"] / 100.0
        low, high = min(y for _, y in points), max(y for _, y in points)
        if not low * (1.0 - 1e-9) <= v["radius"] <= high * (1.0 + 1e-9):
            ctx.warn("outside_tests", "This radius lies outside the tested range. The curve is only a guess there.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tipping curve of a mobile crane from tests",
        version="1.0.0",
        summary="Fits the tipping line and tipping moment of a mobile crane to tipping tests, and gives the tipping load and rated load at any radius between the tests, for tests by ISO 11662-1.",
        keywords=(
            "tipping load test mobile crane",
            "ISO 11662-1 tipping loads and radii",
            "crane balance point curve fit",
            "倾翻载荷 试验 曲线",
            "流动式起重机 倾翻试验",
            "起重量曲线 实测 拟合",
        ),
        inputs=(
            Param(
                "tests",
                "Balance points for one jib length: load and radius just before the crane tips.",
                kind="table",
                min_rows=2,
                max_rows=30,
                fields=(
                    Param(
                        "load",
                        "Test load with hook block and slings.",
                        unit="t",
                        symbol="Q_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "radius",
                        "Radius from the slewing axis, measured with the load on.",
                        unit="m",
                        symbol="r_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            optional_zero("head_mass", "Mass of the jib brought to its head.", "t", "m_J", "left out of the fit"),
            positive("radius", "Radius for which you want the load.", "m", "r", required=False),
            positive(
                "rated_share",
                "Rated load in percent of the tipping load, from the code for your crane.",
                "percent",
                "k",
                default=75.0,
                default_reason="example, enter the value of your code",
                hard_max=100.0,
            ),
        ),
        outputs=(
            Output("tipping_load", "Tipping load at this radius.", "t", "Q_t"),
            Output("rated_load", "Share of it for the load chart.", "t", "Q_r"),
            Output("moment", "Tipping moment about the tipping line, as mass times distance.", "t*m", "M"),
            Output("tipping_line", "Tipping line from the slewing axis.", "m", "a"),
            Output(
                "largest_deviation",
                "Largest distance of a test from the curve, in percent of its radius.",
                "percent",
                "δ",
            ),
        ),
        formulas=(
            "r = a + M/(Q + m_J)",
            "u_i = 1/(Q_i + m_J), M = Σ(u_i − ū)·(r_i − r̄)/Σ(u_i − ū)², a = r̄ − M·ū",
            "Q_t = M/(r − a) − m_J, Q_r = k·Q_t",
            "δ = max|(a + M·u_i)/r_i − 1|",
        ),
        assumptions=(
            "The crane tips as a stiff body about one line, and its own moment without jib stays the same in all tests.",
            "All tests use the same jib length, counterweight and direction, the least stable one.",
        ),
        limitations=(
            "The standard asks for a curve through the test points. Fitting a formula to them is our addition.",
            "The standard asks for firm ground with a slope up to 1 percent, loads known within 1 percent, and no helpful wind.",
            "Leave out points where the strength of the crane or the hoist set the limit.",
            "Tipping tests are dangerous. Keep the load within 0.1 m of the ground, and let trained people do them.",
        ),
        sources=(
            iso(
                "11662-1",
                1995,
                "Mobile cranes: Experimental determination of crane performance, Part 1: Tipping loads and radii",
                "IS 14474 (Part 1):1997",
                "is.14474.1.1997",
                "clauses 3 to 8",
                "Test method, accuracy, and the curve of load over radius.",
            ),
            STATICS,
        ),
        related=("mechanical/K-7005", "mechanical/K-7003", "mechanical/K-8201", "mechanical/K-7011"),
        formula=_formula,
    )
)
