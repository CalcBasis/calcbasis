"""mechanical/C-5110 — Deflection of a raft and settlement step to a podium (GB 50007)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj6, positive

CALC_ID = "mechanical/C-5110"


def _formula(v, ctx):
    first, last, middle, length = v["end_settlement_1"], v["end_settlement_2"], v["middle_settlement"], v["length"]
    bend = middle - (first + last) / 2.0
    ratio = bend / length
    result = {
        "deflection": bend,
        "deflection_ratio": ratio,
        "tilt": abs(first - last) / length,
    }
    uses = [100.0 * abs(ratio) / 0.5]
    if uses[0] > 100.0 * (1.0 + 1e-9):
        ctx.warn("raft_bends_too_much", f"The relative deflection is {abs(ratio):.4g} per mille, above 0.5.")
    if bend < 0.0:
        ctx.warn(
            "hogging",
            "The ends settle more than the middle. The limit was set for rafts that sag; at 0.45 per mille of hogging, columns have cracked.",
        )
    trio = (v["tower_column_settlement"], v["podium_column_settlement"], v["podium_span"])
    if any(x is not None for x in trio):
        if None in trio:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the podium check needs the settlement of both columns and podium_span.",
                hint="Leave all three out for a tower without a podium.",
            )
        step = abs(trio[0] - trio[1])
        result["podium_step"], result["podium_ratio"] = step, step / trio[2]
        uses.append(100.0 * step / trio[2])
        if uses[1] > 100.0 * (1.0 + 1e-9):
            ctx.warn(
                "podium_step_too_large",
                f"The settlement difference is {step / trio[2]:.4g} per mille of the span, above 1.",
            )
    result["utilization"] = max(uses)
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Deflection of a raft and settlement step to a podium (GB 50007)",
        version="1.0.0",
        summary="Relative deflection of the raft below a tower, tilt of the tower and settlement difference to the first podium column, against the limits of GB 50007-2011, 8.4.22.",
        keywords=(
            "raft bends too much below the tower",
            "raft deflection",
            "relative deflection",
            "podium",
            "differential settlement",
            "tower and podium",
            "settlement step",
            "筏板挠度",
            "整体挠曲",
            "主裙楼",
            "差异沉降",
            "大底盘基础",
            "裙房",
            "GB 50007",
        ),
        inputs=(
            Param("end_settlement_1", "Settlement of the raft at one end of the tower.", unit="mm", symbol="s_1"),
            Param("end_settlement_2", "Settlement at the other end.", unit="mm", symbol="s_2"),
            Param("middle_settlement", "Largest settlement in the middle part of the tower.", unit="mm", symbol="s_m"),
            positive("length", "Distance between both ends.", "m", "L"),
            Param(
                "tower_column_settlement",
                "Settlement of the outer column of the tower.",
                unit="mm",
                symbol="s_t",
                required=False,
            ),
            Param(
                "podium_column_settlement",
                "Settlement of the podium column beside it.",
                unit="mm",
                symbol="s_p",
                required=False,
            ),
            positive("podium_span", "Distance of these two columns.", "m", "l_p", False),
        ),
        outputs=(
            Output("utilization", "Largest use of the limits.", "percent", "η"),
            Output("deflection", "Middle against the mean of both ends.", "mm", "Δ"),
            Output("deflection_ratio", "Relative deflection.", "mm/m", "Δ_L"),
            Output("tilt", "Tilt of the tower between both ends.", "mm/m", "i"),
            Output("podium_step", "Settlement difference to the podium column.", "mm", "δ"),
            Output("podium_ratio", "The same over the span.", "mm/m", "δ_l"),
        ),
        formulas=(
            "Δ = s_m − (s_1 + s_2)/2, Δ_L = Δ/L ≤ 0.5 ‰",
            "i = |s_1 − s_2|/L",
            "δ_l = |s_t − s_p|/l_p ≤ 1 ‰",
        ),
        assumptions=(
            "The settlements come from one calculation of tower, podium and ground together, or from measurement.",
        ),
        limitations=(
            SCOPE,
            "The allowed tilt depends on the height of the building; see mechanical/C-3301.",
            "The limits hold for one raft below tower and podium.",
            "A pouring strip between tower and podium lowers the difference that counts to the part that follows after it is closed.",
        ),
        sources=(
            gb50007("8.4.22", "Limits and definition of the relative deflection."),
            jgj6("6.2.16", "The same limits."),
        ),
        related=(
            "mechanical/C-3301",
            "mechanical/C-3007",
            "mechanical/C-3003",
        ),
        formula=_formula,
    )
)
