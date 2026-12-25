"""mechanical/Q-7106 — two compressors side by side on one gas line."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import GAS_NETWORK, bisect, scope_error

CALC_ID = "mechanical/Q-7106"


def _flow(rows, ratio):
    """Flow of a machine at a pressure ratio inside its falling curve."""
    for a, b in zip(rows, rows[1:], strict=False):
        if ratio >= b["pressure_ratio"]:
            span = a["pressure_ratio"] - b["pressure_ratio"]
            return a["flow"] + (a["pressure_ratio"] - ratio) / span * (b["flow"] - a["flow"])
    return rows[-1]["flow"]


def _formula(v, ctx):
    first, second, count = v["first_curve"], v["second_curve"], v["first_count"]
    for rows in (first, second):
        if any(
            b["flow"] <= a["flow"] or b["pressure_ratio"] >= a["pressure_ratio"]
            for a, b in zip(rows, rows[1:], strict=False)
        ):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the flow must rise and the pressure ratio fall from row to row.",
                hint="Begin at the surge limit and leave out points on its left.",
            )
    before, end, known = v["suction_pressure"], v["end_pressure"], v["known_pressure"]
    if known <= end:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the line needs a pressure drop in the known state.",
            hint="Check known_pressure.",
        )

    def line(ratio):
        over = (ratio * before) ** 2 - end**2
        return v["known_flow"] * math.sqrt(over / (known**2 - end**2)) if over > 0.0 else 0.0

    def solve(machines, who):
        high = min(rows[0]["pressure_ratio"] for rows, _ in machines)
        low = max(rows[-1]["pressure_ratio"] for rows, _ in machines)

        def missing(ratio):  # rises with the ratio: the line takes more and the machines give less
            return line(ratio) - sum(n * _flow(rows, ratio) for rows, n in machines)

        if low >= high:
            raise scope_error(
                CALC_ID, f"the curves of {who} share no pressure ratio.", "Such machines cannot work side by side."
            )
        if missing(high) < -1e-9 * v["known_flow"]:
            raise scope_error(
                CALC_ID,
                f"the line holds back so much that {who} would surge.",
                "Run fewer machines or open a recycle valve.",
            )
        if missing(low) > 1e-9 * v["known_flow"]:
            raise scope_error(
                CALC_ID, f"the line takes more than the curves of {who} show.", "Throttle, or add points to the curves."
            )
        return bisect(missing, low, high)

    ratio = solve([(first, count), (second, 1.0)], "both machines")
    flows = _flow(first, ratio), _flow(second, ratio)
    total = count * flows[0] + flows[1]
    margins = [1.0 - rows[0]["flow"] / q for rows, q in zip((first, second), flows, strict=True)]
    out = {
        "discharge_pressure": ratio * before,
        "total_flow": total,
        "first_flow": flows[0],
        "second_flow": flows[1],
        "first_surge_margin": margins[0],
        "second_surge_margin": margins[1],
    }
    if min(margins) < 0.1:
        ctx.warn("close_to_surge", "One of the machines works within 10 % of its surge flow.")
    try:
        alone = solve([(first, count)], "the first machines alone")
    except CalcError:
        ctx.warn("not_alone", "The first machines alone would leave their curve on this line, so no gain is given.")
    else:
        out["alone_flow"] = count * _flow(first, alone)
        out["flow_gain"] = total / out["alone_flow"] - 1.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two compressors side by side on one gas line",
        version="1.0.0",
        summary="Working point of one or more centrifugal compressors together with a second kind of machine on a common gas line, the flow of each, the gain over the first machines alone, and how far each one stays from surge.",
        keywords=(
            "compressors in parallel",
            "system curve gas line",
            "load sharing compressors",
            "surge of the weaker machine",
            "压缩机并联",
            "工作点",
            "管网特性",
            "喘振",
            "负荷分配",
        ),
        inputs=(
            Param(
                "first_curve",
                "Curve of the first machine from the surge limit on: flow rising, pressure ratio falling.",
                kind="table",
                fields=(
                    Param("flow", "Flow at the inlet.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("pressure_ratio", "Pressure ratio.", hard_min=1.0, hard_min_exclusive=True, hard_max=50.0),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "first_count",
                "Number of machines of the first kind.",
                symbol="n_1",
                required=False,
                default=1,
                default_reason="one machine",
                hard_min=1.0,
                whole=True,
                hard_max=50.0,
            ),
            Param(
                "second_curve",
                "Curve of the second machine from the surge limit on, for the same gas and suction state.",
                kind="table",
                fields=(
                    Param("flow", "Flow at the inlet.", unit="m**3/h", hard_min=0.0, hard_min_exclusive=True),
                    Param("pressure_ratio", "Pressure ratio.", hard_min=1.0, hard_min_exclusive=True, hard_max=50.0),
                ),
                min_rows=2,
                max_rows=50,
            ),
            Param(
                "suction_pressure",
                "Absolute pressure before the compressors.",
                unit="kPa",
                symbol="p_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "end_pressure",
                "Absolute pressure at the end of the line.",
                unit="kPa",
                symbol="p_e",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "known_flow",
                "Flow, in the same measure as the curves, of a known state of the line.",
                unit="m**3/h",
                symbol="Q_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "known_pressure",
                "Absolute pressure behind the compressors in that state.",
                unit="kPa",
                symbol="p_k",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("discharge_pressure", "Pressure behind the compressors.", "kPa", "p_2"),
            Output("total_flow", "Flow of all machines.", "m**3/h", "Q"),
            Output("first_flow", "Flow of one machine of the first kind.", "m**3/h", "Q_1"),
            Output("second_flow", "Flow of the second machine.", "m**3/h", "Q_2"),
            Output("alone_flow", "Flow of the first machines alone.", "m**3/h", "Q_s"),
            Output("flow_gain", "Flow that the second machine adds, over that of the first ones alone.", "1", "g"),
            Output(
                "first_surge_margin", "Distance of the first machine from its surge flow, over its flow.", "1", "m_1"
            ),
            Output(
                "second_surge_margin", "Distance of the second machine from its surge flow, over its flow.", "1", "m_2"
            ),
        ),
        formulas=(
            "p_2² = p_e² + (p_k² − p_e²)·(Q/Q_k)²",
            "Q = n_1·Q_1(p_2/p_1) + Q_2(p_2/p_1)",
            "m = 1 − Q_surge/Q",
        ),
        assumptions=(
            "All machines draw from one suction header at the same temperature and pressure.",
            "The points of a curve are joined by straight lines.",
            "The gas in the line keeps its temperature, and heights are small.",
        ),
        limitations=(
            "Curves hold for one speed and one state at the suction; convert them with mechanical/Q-7103 first.",
            "Pipes between machine and header are not included.",
            "During the start of the second machine the state differs from the final one.",
        ),
        sources=(GAS_NETWORK,),
        related=(
            "mechanical/Q-7103",
            "mechanical/Q-7201",
            "mechanical/Q-2009",
            "mechanical/P-402",
        ),
        formula=_formula,
    )
)
