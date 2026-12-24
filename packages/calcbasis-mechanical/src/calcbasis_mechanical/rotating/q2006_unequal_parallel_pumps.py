"""mechanical/Q-2006 — different pumps in parallel on one system."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import CURVE, bisect, scope_error

CALC_ID = "mechanical/Q-2006"


def _formula(v, ctx):
    static, k = v["static_head"], v["system_loss"] / v["system_flow"] ** 2
    pumps = []
    for i, p in enumerate(v["pumps"], 1):
        if p["head"] >= p["shutoff_head"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the head of pump {i} must fall with the flow.",
                hint="Give the head at zero flow and a second point with a lower head.",
            )
        pumps.append((p["shutoff_head"], (p["shutoff_head"] - p["head"]) / p["flow"] ** 2, p["flow"]))

    def flows(head: float, group) -> list[float]:
        return [math.sqrt(max(0.0, top - head) / a) for top, a, _ in group]

    def solve(group) -> float:
        top = max(p[0] for p in group)
        if top <= static:
            return 0.0
        # In the flow the difference of pump head and system head falls steadily.
        head = bisect(lambda h: math.sqrt((h - static) / k) - sum(flows(h, group)), static, top)
        return math.sqrt((head - static) / k)

    total = solve(pumps)
    if total <= 0.0:
        raise scope_error(CALC_ID, "no pump reaches the static head.", "Use pumps with a larger head.")
    head = static + k * total * total
    each = flows(head, pumps)
    weakest = min(range(len(pumps)), key=lambda i: pumps[i][0])
    closed = sum(1 for p in pumps if p[0] <= head)
    ratios = [q / p[2] for q, p in zip(each, pumps, strict=True)]
    if closed:
        ctx.warn(
            "check_valve_closed",
            f"{closed} of the pumps cannot reach the common head: the check valve stays shut and the pump heats up.",
        )
    elif v["least_share"] is not None and min(ratios) < v["least_share"]:
        ctx.warn("below_least_flow", "A pump runs below its least flow; switch it off or use a bypass.")
    return {
        "flow": total,
        "head": head,
        "first_pump_flow": each[0],
        "last_pump_flow": each[-1],
        "weakest_pump_flow": each[weakest],
        "closed_pumps": closed,
        "flow_without_weakest": solve(pumps[:weakest] + pumps[weakest + 1 :]),
        "smallest_share": min(ratios),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Different pumps in parallel on one system",
        version="1.0.0",
        summary="Flow of each of several different pumps that feed one line, the common head, and a warning when the head of the others closes the check valve of a weak pump.",
        keywords=(
            "pumps in parallel different sizes",
            "unequal parallel pumps",
            "check valve closed by stronger pump",
            "flow split between pumps",
            "水泵并联",
            "不同型号泵并联",
            "流量分配",
            "止回阀关闭",
        ),
        inputs=(
            Param(
                "pumps",
                "One row for each pump, all at the speed they run at.",
                kind="table",
                fields=(
                    Param("shutoff_head", "Head at zero flow.", unit="m", hard_min=0.0, hard_min_exclusive=True),
                    Param(
                        "flow",
                        "Flow of a second point of the curve.",
                        unit="m**3/h",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param("head", "Head at that flow.", unit="m", hard_min=0.0),
                ),
                min_rows=2,
                max_rows=20,
            ),
            Param("static_head", "Static head of the system.", unit="m", symbol="H_s", hard_min=0.0),
            Param(
                "system_flow",
                "Flow for which the friction loss of the common line is known.",
                unit="m**3/h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "system_loss",
                "Friction loss of the common line at that flow.",
                unit="m",
                symbol="H_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "least_share",
                "Least flow of a pump over the flow of its given point.",
                symbol="x_min",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("flow", "Flow of all pumps together.", "m**3/h", "Q"),
            Output("head", "Common head.", "m", "H"),
            Output("first_pump_flow", "Flow of the first pump in the table.", "m**3/h", "Q_a"),
            Output("last_pump_flow", "Flow of the last pump in the table.", "m**3/h", "Q_z"),
            Output("weakest_pump_flow", "Flow of the pump with the smallest head at zero flow.", "m**3/h", "Q_w"),
            Output("closed_pumps", "Number of pumps that deliver nothing.", "1", "n_0"),
            Output("flow_without_weakest", "Flow when the weakest pump is off.", "m**3/h", "Q'"),
            Output("smallest_share", "Smallest flow over the flow of the given point.", "1", "x"),
        ),
        formulas=(
            "H_j = H_0j − a_j·Q_j², a_j = (H_0j − H_1j)/Q_1j²",
            "Q_j = √[(H_0j − H)/a_j] for H < H_0j, else 0",
            "Σ Q_j = Q, H = H_s + H_f·(Q/Q_s)²",
        ),
        assumptions=(
            "Each pump has a check valve, and the loss of its own branch is small or taken off its curve.",
            "Head curves are parabolas with their top at zero flow.",
        ),
        limitations=(
            "Curves with a hump can meet the common head twice; this is not covered.",
            "Thin liquids only.",
        ),
        sources=(CURVE,),
        related=(
            "mechanical/P-342",
            "mechanical/P-341",
            "mechanical/Q-2003",
            "mechanical/P-344",
        ),
        formula=_formula,
    )
)
