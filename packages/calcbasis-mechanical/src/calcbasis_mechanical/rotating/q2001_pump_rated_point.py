"""mechanical/Q-2001 — rated point of a pump with margins and the point it runs at."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import RATED_POINT, scope_error

CALC_ID = "mechanical/Q-2001"


def _formula(v, ctx):
    duty, static, friction = v["duty_flow"], v["static_head"], v["friction_head"]
    rated = v["flow_margin"] * duty
    head = v["head_margin"] * (static + friction * v["flow_margin"] ** 2)
    need = static + friction
    out = {"rated_flow": rated, "rated_head": head, "duty_head": need}
    best = v["best_flow"]
    if best is not None:
        out["duty_over_best"] = duty / best
    if (v["pump_head"] is None) != (v["shutoff_head"] is None):
        raise CalcError("missing_input", f"{CALC_ID}: a pump needs pump_head and shutoff_head.", hint="Give both.")
    if v["pump_head"] is None:
        return out
    top = v["shutoff_head"]
    if top <= v["pump_head"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the head must fall from zero flow to the rated flow.",
            hint="Check shutoff_head.",
        )
    if top <= static:
        raise scope_error(CALC_ID, "the pump does not overcome the static head.", "Choose a pump with more head.")
    drop = (top - v["pump_head"]) / rated**2
    running = math.sqrt((top - static) / (friction / duty**2 + drop))
    given = top - drop * duty**2
    out |= {"running_flow": running, "running_head": top - drop * running**2}
    if best is not None:
        out["running_over_best"] = running / best
    if given < need * (1.0 - 1e-9):
        ctx.warn("too_small", "The pump does not reach the duty flow.")
    else:
        out["throttled_head"] = max(0.0, given - need)
        out["throttled_share"] = out["throttled_head"] / given
        if out["throttled_share"] > 0.2:
            ctx.warn(
                "oversized",
                "More than a fifth of the head is throttled away: trim the impeller, slow the pump or cut the margins.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rated point of a pump with margins and the point it runs at",
        version="1.0.0",
        summary="Flow and head for which a centrifugal pump is to be bought from the duty and its margins, and for a pump on offer the flow at which it will really run, the head to throttle away and the distance to its best point.",
        keywords=(
            "pump selection",
            "rated point",
            "design margin",
            "oversized pump",
            "system curve",
            "best efficiency point",
            "水泵选型",
            "额定点",
            "选型余量",
            "系统曲线",
            "工作点",
            "最高效率点",
        ),
        inputs=(
            Param(
                "duty_flow",
                "Flow that the process needs.",
                unit="m**3/h",
                symbol="Q",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("static_head", "Static head: height and pressure difference.", unit="m", symbol="H_s", hard_min=0.0),
            Param(
                "friction_head",
                "Friction loss at the duty flow, without a control valve.",
                unit="m",
                symbol="H_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flow_margin",
                "Rated flow over duty flow.",
                symbol="k_Q",
                required=False,
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "head_margin",
                "Rated head over the head of the system at the rated flow.",
                symbol="k_H",
                required=False,
                default=1.0,
                default_reason="no margin",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "pump_head",
                "Head of the pump on offer at the rated flow.",
                unit="m",
                symbol="H_p",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shutoff_head",
                "Its head at zero flow.",
                unit="m",
                symbol="H_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "best_flow",
                "Its flow at the best efficiency.",
                unit="m**3/h",
                symbol="Q_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("rated_flow", "Flow to order the pump for.", "m**3/h", "Q_r"),
            Output("rated_head", "Head to order the pump for.", "m", "H_r"),
            Output("duty_head", "Head of the system at the duty flow.", "m", "H_d"),
            Output("running_flow", "Flow at which the pump runs without throttling.", "m**3/h", "Q_o"),
            Output("running_head", "Head there.", "m", "H_o"),
            Output("throttled_head", "Head to throttle away at the duty flow.", "m", "H_v"),
            Output("throttled_share", "The same over the pump head at the duty flow.", "1", "x"),
            Output("duty_over_best", "Duty flow over best flow.", "1", "r_d"),
            Output("running_over_best", "Flow without throttling over best flow.", "1", "r_o"),
        ),
        formulas=(
            "Q_r = k_Q·Q, H_r = k_H·(H_s + H_f·k_Q²)",
            "H(q) = H_0 − (H_0 − H_p)·(q/Q_r)²",
            "Q_o = √{(H_0 − H_s)/[H_f/Q² + (H_0 − H_p)/Q_r²]}",
            "H_v = H(Q) − H_s − H_f, x = H_v/H(Q)",
        ),
        assumptions=(
            "The friction loss grows with the square of the flow.",
            "The pump curve is a parabola through the head at zero flow and at the rated flow.",
        ),
        limitations=(
            "A pump curve with a flat or rising part near zero flow needs the real curve.",
            "NPSH, motor power at the largest flow and the least flow need their own checks.",
            "How large the margins should be is a matter of the process and of the buyer's standard.",
        ),
        sources=(RATED_POINT,),
        related=(
            "mechanical/P-341",
            "mechanical/Q-2102",
            "mechanical/Q-2009",
        ),
        formula=_formula,
    )
)
