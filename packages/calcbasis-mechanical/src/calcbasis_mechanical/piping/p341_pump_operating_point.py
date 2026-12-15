"""mechanical/P-341 — operating point of a pump: where the pump curve meets the system curve."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-341"
G = 9.80665

OPERATING_POINT = Source(
    title="Operating point of a centrifugal pump as the intersection of pump and system head curves",
    license_status="public_domain",
    note="Standard construction in pump texts and manufacturers' handbooks. The pump curve is interpolated "
    "linearly between the given points and the system curve is H_static + h_ref·(Q/Q_ref)^n "
    "(mechanical/P-322); the intersection is found numerically.",
)

PUMP_CURVE = Param(
    "pump_curve",
    "Points of the head-flow curve of one pump at the running speed and impeller diameter, from the "
    "manufacturer's curve, starting at or near shut-off (zero flow). Five or more points are recommended; the "
    "curve is interpolated linearly between them and not extended beyond the last point.",
    kind="table",
    fields=(
        Param("flow", "Flow of the point.", unit="m**3/h", hard_min=0.0),
        Param("head", "Total head of the pump at that flow.", unit="m", hard_min=0.0),
    ),
    min_rows=2,
    max_rows=50,
)
STATIC_HEAD = Param(
    "static_head",
    "Static head of the system: elevation difference plus the pressure difference between the vessels expressed "
    "as head of liquid (mechanical/P-322). Zero for a closed circulating loop.",
    unit="m",
    symbol="H_s",
)
REFERENCE_FLOW = Param(
    "reference_flow",
    "Flow at which the friction head of the system is known.",
    unit="m**3/h",
    symbol="Q_ref",
    hard_min=0.0,
    hard_min_exclusive=True,
)
REFERENCE_FRICTION_HEAD = Param(
    "reference_friction_head",
    "Friction head of the suction and discharge piping together at the reference flow (mechanical/P-320).",
    unit="m",
    symbol="h_ref",
    hard_min=0.0,
)
EXPONENT = Param(
    "exponent",
    "Exponent of flow in the friction term of the system curve.",
    symbol="n",
    default=2.0,
    default_reason="fully turbulent flow with constant friction factor and fitting coefficients; use 1.85 with "
    "Hazen-Williams, and about 1.75 to 1.9 for smooth pipe at moderate Reynolds number",
    hard_min=1.0,
    hard_max=2.0,
)
DENSITY = Param(
    "density",
    "Liquid density; give it to get the hydraulic power.",
    unit="kg/m**3",
    symbol="ρ",
    required=False,
    hard_min=0.0,
    hard_min_exclusive=True,
)


def curve_points(rows, calc_id: str, flow_factor: float = 1.0, head_factor: float = 1.0):
    """Sorted (flow, head) points of a pump curve, scaled; rejects repeated flows."""
    points = sorted((row["flow"] * flow_factor, row["head"] * head_factor) for row in rows)
    for (q0, _), (q1, _) in zip(points, points[1:], strict=False):
        if q1 - q0 <= 1e-12 * max(q1, 1.0):
            raise CalcError(
                "invalid_value",
                f"{calc_id}: the pump curve has two points at the same flow ({q0 / flow_factor:g} m³/h).",
                hint="Give each flow once.",
            )
    return points


def system_head(q: float, static: float, h_ref: float, q_ref: float, n: float) -> float:
    return static + h_ref * (q / q_ref) ** n


def intersect(points, static: float, h_ref: float, q_ref: float, n: float):
    """All crossings of the piecewise-linear pump curve with the system curve, as (flow, head), by rising flow.

    Also returns the head margin (pump minus system) at the first and at the last curve point.
    """

    def margin(q: float, q0: float, h0: float, q1: float, h1: float) -> float:
        return h0 + (h1 - h0) * (q - q0) / (q1 - q0) - system_head(q, static, h_ref, q_ref, n)

    crossings = []
    for (q0, h0), (q1, h1) in zip(points, points[1:], strict=False):
        m0, m1 = margin(q0, q0, h0, q1, h1), margin(q1, q0, h0, q1, h1)
        if m0 == 0.0:
            crossings.append(q0)
        if m0 * m1 < 0.0:
            low, high = q0, q1
            for _ in range(200):
                mid = 0.5 * (low + high)
                if margin(mid, q0, h0, q1, h1) * m0 > 0.0:
                    low = mid
                else:
                    high = mid
                if high - low <= 1e-13 * max(high, 1.0):
                    break
            crossings.append(0.5 * (low + high))
    first = points[0][1] - system_head(points[0][0], static, h_ref, q_ref, n)
    last = points[-1][1] - system_head(points[-1][0], static, h_ref, q_ref, n)
    if last == 0.0:
        crossings.append(points[-1][0])
    return [(q, system_head(q, static, h_ref, q_ref, n)) for q in crossings], first, last


def operating_point(points, v, calc_id: str, ctx, what: str = "pump"):
    """Highest-flow crossing, or a CalcError explaining why there is none."""
    static, h_ref, q_ref, n = v["static_head"], v["reference_friction_head"], v["reference_flow"], v["exponent"]
    crossings, first, last = intersect(points, static, h_ref, q_ref, n)
    if not crossings:
        if first < 0.0:
            raise CalcError(
                "out_of_scope",
                f"{calc_id} does not apply to these inputs: the {what} curve lies below the system curve over "
                f"its whole range (at {points[0][0]:g} m³/h the {what} gives {points[0][1]:g} m but the system "
                f"needs {points[0][1] - first:g} m), so there is no operating point. No result is returned.",
                hint="The pump cannot overcome the static head: check static_head, or use a pump with more head, "
                "a higher speed or pumps in series (mechanical/P-342).",
            )
        raise CalcError(
            "out_of_scope",
            f"{calc_id} does not apply to these inputs: at the last curve point ({points[-1][0]:g} m³/h) the "
            f"{what} still gives {last:g} m more head than the system needs, so the operating point lies beyond "
            "the end of the given curve (run-out). The curve is not extrapolated. No result is returned.",
            hint="Add curve points at higher flow if the manufacturer's curve extends further; otherwise the "
            "system needs throttling or the pump is too large.",
        )
    if len(crossings) > 1:
        ctx.warn(
            "multiple_intersections",
            f"The {what} curve crosses the system curve {len(crossings)} times, at "
            + ", ".join(f"{q:.4g}" for q, _ in crossings)
            + " m³/h; the highest flow is reported. A curve that rises from shut-off (drooping curve) can run "
            "unstably or fail to start against this static head.",
        )
    return crossings[-1]


def _formula(v, ctx):
    ratio = v["speed_ratio"]
    points = curve_points(v["pump_curve"], CALC_ID, ratio, ratio**2)
    q, head = operating_point(points, v, CALC_ID, ctx)
    out = {
        "operating_flow": q,
        "operating_head": head,
        "friction_head": head - v["static_head"],
        "curve_position": (q - points[0][0]) / (points[-1][0] - points[0][0]),
    }
    if v["density"] is not None:
        out["hydraulic_power"] = v["density"] * G * q / 3600.0 * head / 1e3
    bep = v["best_efficiency_flow"]
    if bep is not None:
        fraction = q / (bep * ratio)
        out["flow_to_best_efficiency"] = fraction
        if fraction < 0.7 or fraction > 1.2:
            ctx.warn(
                "far_from_best_efficiency",
                f"The operating flow is {fraction:.0%} of the best-efficiency flow. Continuous operation is "
                "usually kept within roughly 70 % to 120 % of it; outside, efficiency drops and vibration, "
                "recirculation or cavitation risk grows. Check the manufacturer's allowable operating region.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump operating point: pump curve against system curve",
        version="1.0.0",
        summary=(
            "Flow and head at which a centrifugal pump runs in a given system: the intersection of the pump's "
            "head-flow curve (given as points, interpolated linearly) with the system curve "
            "H = H_s + h_ref·(Q/Q_ref)^n. A speed ratio scales the pump curve by the affinity laws. No "
            "operating point is reported when the curves do not cross within the given points."
        ),
        keywords=(
            "pump operating point",
            "duty point",
            "pump curve system curve intersection",
            "pump flow in system",
            "variable speed pump operating point",
            "泵工作点",
            "泵曲线与管路特性曲线",
            "工况点",
        ),
        inputs=(
            PUMP_CURVE,
            STATIC_HEAD,
            REFERENCE_FLOW,
            REFERENCE_FRICTION_HEAD,
            EXPONENT,
            Param(
                "speed_ratio",
                "Running speed over the speed the curve was given at; flows scale with it and heads with its "
                "square (mechanical/P-339).",
                symbol="N_2/N_1",
                default=1.0,
                default_reason="the pump runs at the speed of the given curve",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.5,
                soft_max=1.2,
                range_reason="the affinity laws hold well for moderate speed changes; far from the curve speed "
                "efficiency and curve shape shift, and overspeed is limited by the pump design.",
            ),
            Param(
                "best_efficiency_flow",
                "Best-efficiency flow of the pump at the curve speed; give it to see how far from it the pump runs.",
                unit="m**3/h",
                symbol="Q_BEP",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            DENSITY,
        ),
        outputs=(
            Output("operating_flow", "Flow at the operating point.", "m**3/h", "Q"),
            Output("operating_head", "Pump head, equal to the system head, at the operating point.", "m", "H"),
            Output("friction_head", "Friction part of the system head at the operating point.", "m", "h_f"),
            Output("hydraulic_power", "Power delivered to the liquid, ρ·g·Q·H; needs density.", "kW", "P_h"),
            Output(
                "flow_to_best_efficiency",
                "Operating flow over the best-efficiency flow at the running speed.",
                "1",
            ),
            Output(
                "curve_position",
                "Position of the operating flow within the given curve: 0 at the first point, 1 at the last.",
                "1",
                intermediate=True,
            ),
        ),
        formulas=(
            "H_pump(Q) = H_s + h_ref·(Q/Q_ref)^n",
            "Q' = Q·(N_2/N_1), H' = H·(N_2/N_1)²",
            "P_h = ρ·g·Q·H",
        ),
        assumptions=(
            "Steady operation of one pump; the pump curve is for the liquid pumped (water curves need viscosity "
            "correction for viscous liquids).",
            "Straight-line interpolation between curve points; the result is as good as the spacing of the points.",
            "System friction follows one power of the flow; static head is constant.",
        ),
        limitations=(
            "NPSH is not checked (mechanical/P-337); a pump short of NPSH does not reach this point.",
            "Control valves, changing tank levels and several duty points need a system curve for each state.",
            "Pumps in series or parallel are mechanical/P-342.",
        ),
        sources=(OPERATING_POINT,),
        related=("mechanical/P-322", "mechanical/P-342", "mechanical/P-339", "mechanical/P-338", "mechanical/P-337"),
        formula=_formula,
    )
)
