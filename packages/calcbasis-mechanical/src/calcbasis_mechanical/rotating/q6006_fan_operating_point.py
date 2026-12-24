"""mechanical/Q-6006 — operating point of a fan on a system curve."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, SIMILARITY, scope_error

CALC_ID = "mechanical/Q-6006"


def _formula(v, ctx):
    fixed = v["fixed_pressure"]
    if v["system_loss"] <= fixed:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the loss of the system must include the fixed pressure and exceed it.",
            hint="Give the whole pressure that the fan must overcome at that flow.",
        )
    number, r = v["parallel_fans"], v["speed_ratio"]
    curve = [(number * r * p["flow"], v["density_ratio"] * r * r * p["pressure"]) for p in v["fan_points"]]
    if any(b[0] <= a[0] for a, b in zip(curve, curve[1:], strict=False)):
        raise CalcError("invalid_value", f"{CALC_ID}: the flow must rise from point to point.", hint="Sort the points.")
    k = (v["system_loss"] - fixed) / v["system_flow"] ** 2

    def surplus(point: tuple[float, float]) -> float:
        return point[1] - fixed - k * point[0] ** 2

    found = [curve[0][0]] if surplus(curve[0]) == 0.0 else []
    for a, b in zip(curve, curve[1:], strict=False):
        # On a straight piece p = m·Q + c the system parabola k·Q² + fixed can be met twice.
        m = (b[1] - a[1]) / (b[0] - a[0])
        c = a[1] - m * a[0] - fixed
        root = m * m + 4.0 * k * c
        if root < 0.0:
            continue
        for sign in (-1.0, 1.0) if root > 0.0 else (1.0,):
            q = (m + sign * math.sqrt(root)) / (2.0 * k)
            if a[0] < q <= b[0] * (1.0 + 1e-12) and not (found and math.isclose(q, found[-1], rel_tol=1e-9)):
                found.append(q)
    if not found:
        side = "above" if surplus(curve[-1]) > 0.0 else "below"
        raise scope_error(
            CALC_ID,
            f"the fan curve lies {side} the system curve at the last point and they do not meet.",
            "Give more points of the fan curve, or choose another fan.",
        )
    flow = found[-1]
    pressure = fixed + k * flow * flow
    peak_flow, peak = max(curve, key=lambda x: (x[1], x[0]))
    out = {
        "flow": flow,
        "pressure": pressure,
        "flow_per_fan": flow / number,
        "air_power": flow / 3600.0 * pressure / 1000.0,
        "peak_pressure": peak,
        "crossings": len(found),
    }
    if peak_flow > 0.0:
        out["flow_over_peak"] = flow / peak_flow
        if flow < peak_flow * (1.0 - 1e-9):
            ctx.warn(
                "left_of_peak",
                "The fan works left of its largest pressure, where flow and pressure may swing. Use a smaller fan or "
                "reduce the resistance.",
            )
    if len(found) > 1:
        ctx.warn(
            "several_points",
            "The curves meet more than once. The largest flow is given; the fan may settle at another.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Operating point of a fan on a system curve",
        version="1.0.0",
        summary="Flow and pressure where the curve of a fan meets the curve of the ducts, from points of the fan curve, also at another speed or density and for equal fans side by side, with a warning when the fan works on the unstable part of its curve.",
        keywords=(
            "fan operating point",
            "fan system curve",
            "fan speed change",
            "parallel fans",
            "fan stall",
            "风机工作点",
            "管网特性曲线",
            "风机转速",
            "风机并联",
            "风机失速",
        ),
        inputs=(
            Param(
                "fan_points",
                "Points of the fan curve in the order of rising flow.",
                kind="table",
                fields=(
                    Param("flow", "Flow of the point.", unit="m**3/h", hard_min=0.0),
                    Param(
                        "pressure",
                        "Pressure at that flow, total or static, as for the system.",
                        unit="Pa",
                        hard_min=0.0,
                    ),
                ),
                min_rows=3,
                max_rows=50,
            ),
            Param(
                "system_flow",
                "Flow for which the loss of the system is known.",
                unit="m**3/h",
                symbol="Q_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "system_loss",
                "Loss of the system at that flow, at the density in operation.",
                unit="Pa",
                symbol="p_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fixed_pressure",
                "Pressure difference that does not depend on the flow, such as a bed held at pressure.",
                unit="Pa",
                symbol="p_0",
                required=False,
                default=0.0,
                default_reason="ducts only",
                hard_min=0.0,
            ),
            Param(
                "speed_ratio",
                "Speed over that of the curve.",
                symbol="r_N",
                required=False,
                default=1.0,
                default_reason="speed of the curve",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "density_ratio",
                "Density in operation over that of the curve.",
                symbol="r_ρ",
                required=False,
                default=1.0,
                default_reason="density of the curve",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "parallel_fans",
                "Equal fans side by side.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one fan",
                hard_min=1.0,
                whole=True,
                hard_max=50.0,
            ),
        ),
        outputs=(
            Output("flow", "Flow through the system.", "m**3/h", "Q"),
            Output("pressure", "Pressure of the fan at this flow.", "Pa", "p"),
            Output("flow_per_fan", "Flow of each fan.", "m**3/h", "Q_1"),
            Output("air_power", "Power given to the air by all fans.", "kW", "P_u"),
            Output("peak_pressure", "Largest pressure on the curve at this speed and density.", "Pa", "p_x"),
            Output("flow_over_peak", "Flow of each fan over the flow at the largest pressure.", "1", "r_x"),
            Output("crossings", "Points where the two curves meet.", "1", "n_x"),
        ),
        formulas=(
            "p_sys = p_0 + (p_s − p_0)·(Q/Q_s)²",
            "curve point: Q' = n·r_N·Q_i, p' = r_ρ·r_N²·p_i",
            "p_fan(Q) = p_sys(Q)",
            "P_u = Q·p, Q_1 = Q/n",
        ),
        assumptions=(
            "Straight lines between the points of the fan curve.",
            "Losses of the ducts rise with the square of the flow.",
            "Flow follows the speed and pressure the square of the speed and the density.",
        ),
        limitations=(
            "Fan and system must be given on the same basis, total or static pressure.",
            "Ducts close to the fan can lower its pressure; the maker's curve holds for a good inlet and outlet.",
            "With fans side by side one of them may stay out of its curve at the start.",
        ),
        sources=(
            SIMILARITY,
            BALANCE,
        ),
        related=(
            "mechanical/P-341",
            "mechanical/P-342",
            "mechanical/Q-6001",
            "mechanical/Q-6004",
        ),
        formula=_formula,
    )
)
