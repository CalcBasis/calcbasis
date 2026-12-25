"""mechanical/P-342 — identical pumps in series or parallel: combined curve and operating point."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p341_pump_operating_point import (
    EXPONENT,
    PUMP_CURVE,
    REFERENCE_FLOW,
    REFERENCE_FRICTION_HEAD,
    STATIC_HEAD,
    curve_points,
    intersect,
    operating_point,
)

CALC_ID = "mechanical/P-342"

COMBINED = Source(
    title="Combined head curve of pumps in parallel and in series",
    license_status="public_domain",
    note="Parallel pumps share one head and their flows add; pumps in series share one flow and their heads "
    "add. Standard construction in pump texts and manufacturers' handbooks. The combined curve is met with the "
    "system curve as in mechanical/P-341.",
)


def _formula(v, ctx):
    count = v["number_of_pumps"]
    if abs(count - round(count)) > 1e-9:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: number_of_pumps must be a whole number, not {count:g}.",
            hint="Give 2, 3, ...",
        )
    count = int(round(count))
    parallel = v["arrangement"] == "parallel"
    single = curve_points(v["pump_curve"], CALC_ID)
    combined = curve_points(v["pump_curve"], CALC_ID, count if parallel else 1.0, 1.0 if parallel else count)
    q, head = operating_point(combined, v, CALC_ID, ctx, what="pump set")
    out = {
        "operating_flow": q,
        "operating_head": head,
        "flow_per_pump": q / count if parallel else q,
        "head_per_pump": head if parallel else head / count,
    }
    static, h_ref, q_ref, n = v["static_head"], v["reference_friction_head"], v["reference_flow"], v["exponent"]
    crossings, first, last = intersect(single, static, h_ref, q_ref, n)
    if crossings:
        q_one, h_one = crossings[-1]
        out["single_pump_flow"] = q_one
        out["single_pump_head"] = h_one
        if q_one > 0.0:
            out["flow_gain"] = q / q_one
    elif first < 0.0:
        ctx.warn(
            "single_pump_cannot_deliver",
            "One pump alone cannot overcome the system head (its curve lies below the system curve), so there is "
            "no single-pump operating point to compare with."
            + (
                " In parallel a pump that is started against the others must still open its check valve."
                if parallel
                else ""
            ),
        )
    else:
        ctx.warn(
            "single_pump_beyond_curve",
            f"With one pump running alone the operating point lies beyond the last curve point "
            f"({single[-1][0]:g} m³/h): the pump would run out to the right of its curve, with risk of motor "
            "overload and cavitation. Throttle or limit single-pump operation, or give more of the curve.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pumps in series and parallel",
        version="1.0.1",
        summary=(
            "Operating point of several identical pumps working together: in parallel the flows add at equal "
            "head, in series the heads add at equal flow. The combined curve is met with the system curve "
            "H = H_s + h_ref·(Q/Q_ref)^n, and the result is compared with one pump running alone, which shows "
            "how much flow the extra pumps really add."
        ),
        keywords=(
            "pumps in parallel",
            "pumps in series",
            "combined pump curve",
            "parallel pump flow gain",
            "booster pump series",
            "泵并联",
            "泵串联",
            "并联工作点",
        ),
        inputs=(
            PUMP_CURVE,
            Param(
                "number_of_pumps",
                "Number of identical pumps running together.",
                symbol="N",
                hard_min=2.0,
                hard_max=10.0,
            ),
            Param(
                "arrangement",
                "parallel (flows add) or series (heads add). No default.",
                kind="choice",
                choices=("parallel", "series"),
            ),
            STATIC_HEAD,
            REFERENCE_FLOW,
            REFERENCE_FRICTION_HEAD,
            EXPONENT,
        ),
        outputs=(
            Output("operating_flow", "Total flow at the operating point.", "m**3/h", "Q"),
            Output("operating_head", "Total head at the operating point.", "m", "H"),
            Output("flow_per_pump", "Flow through each pump.", "m**3/h"),
            Output("head_per_pump", "Head developed by each pump.", "m"),
            Output("single_pump_flow", "Flow with one pump running alone in the same system.", "m**3/h"),
            Output("single_pump_head", "Head with one pump running alone.", "m", intermediate=True),
            Output("flow_gain", "Total flow with all pumps over the flow of one pump alone.", "1"),
        ),
        formulas=(
            "parallel: Q_N(H) = N·Q_1(H)",
            "series: H_N(Q) = N·H_1(Q)",
            "H_N(Q) = H_s + h_ref·(Q/Q_ref)^n",
        ),
        assumptions=(
            "Identical pumps at the same speed, each with its own equal share; suction and discharge manifold "
            "losses are part of the system curve.",
            "Straight-line interpolation between curve points, as in mechanical/P-341.",
        ),
        limitations=(
            "Unequal pumps or speeds are not covered: in parallel the weaker pump can be pushed to shut-off.",
            "In series the later pumps see the discharge pressure of the earlier ones; casing and seal pressure "
            "ratings are not checked.",
            "The system curve must include the losses common to all pumps at the total flow; friction in each "
            "pump's own branch is not modelled separately.",
        ),
        sources=(COMBINED,),
        related=("mechanical/P-341", "mechanical/P-322", "mechanical/P-339", "mechanical/P-337"),
        formula=_formula,
    )
)
