"""mechanical/N-3401 — air tightness of a building."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_51350, own, scope_error

CALC_ID = "mechanical/N-3401"


def _fit(points):
    """Factor and exponent of the power law through the points (pressure, flow)."""
    x = [math.log(abs(p)) for p, _ in points]
    y = [math.log(q) for _, q in points]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    spread = sum((a - mx) ** 2 for a in x)
    if spread < 1e-9:
        return None
    n = sum((a - mx) * (b - my) for a, b in zip(x, y, strict=True)) / spread
    return math.exp(my - n * mx), n


def _formula(v, ctx):
    points = [(row["pressure"], row["flow"]) for row in v["points"]]
    if any(p == 0.0 for p, _ in points):
        raise scope_error(CALC_ID, "a point has no pressure.", "Leave out the reading at zero pressure.")
    fits = {}
    for name, sign in (("n50_over", 1.0), ("n50_under", -1.0)):
        side = [(p, q) for p, q in points if p * sign > 0.0]
        if side:
            fits[name] = _fit(side)
            if fits[name] is None:
                raise scope_error(CALC_ID, "a series has only one pressure.", "Measure at two or more pressures.")
    volume, other = v["volume"], v["other_pressure"]
    out = {name: factor * 50.0**n / volume for name, (factor, n) in fits.items()}
    n50 = sum(out.values()) / len(out)
    exponent = sum(n for _, n in fits.values()) / len(fits)
    if len(fits) == 1:
        ctx.warn("one_side", "Only over- or underpressure was measured. The standard takes the mean of both.")
    if any(not 0.45 <= n <= 1.05 for _, n in fits.values()):
        ctx.warn("exponent", "The exponent lies outside 0.5 to 1: check the measured points.")
    flow = sum(factor * other**n for factor, n in fits.values()) / len(fits)
    out |= {
        "n50": n50,
        "flow_50": n50 * volume,
        "exponent": exponent,
        "other_flow": flow,
        "other_changes": flow / volume,
        "leakage_area": 1e4 * flow / 3600.0 * math.sqrt(v["density"] / (2.0 * other)),
    }
    if v["envelope_area"] is not None:
        out["area_flow"] = n50 * volume / v["envelope_area"]
    if v["limit"] is not None:
        out["utilization"] = n50 / v["limit"]
        if n50 > v["limit"]:
            ctx.warn("not_tight", "The building is less tight than the limit asks for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Blower door test: air changes at 50 Pa and leakage",
        version="1.0.0",
        summary=(
            "Evaluation of a pressure test of a house or room: exponent and flow of the leaks from the measured "
            "points, air changes at 50 Pa as the mean of over- and underpressure, flow per envelope area, "
            "equivalent hole, and the flow at another pressure."
        ),
        keywords=(
            "blower door test",
            "air tightness",
            "n50 air changes",
            "air leakage at 50 Pa",
            "equivalent leakage area",
            "气密性检测",
            "鼓风门",
            "N50",
            "换气次数50帕",
            "渗透风量",
            "近零能耗建筑气密性",
        ),
        inputs=(
            Param(
                "points",
                "Measured points; pressure above 0 for overpressure in the house, below 0 for underpressure.",
                kind="table",
                min_rows=2,
                max_rows=40,
                fields=(
                    Param(
                        "pressure",
                        "Pressure inside against outdoors.",
                        unit="Pa",
                        symbol="p_j",
                        hard_min=-1000.0,
                        hard_max=1000.0,
                    ),
                    Param(
                        "flow",
                        "Air flow of the fan.",
                        unit="m**3/h",
                        symbol="L_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "volume",
                "Volume of air in the tested space.",
                unit="m**3",
                symbol="V_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "envelope_area",
                "Area of the envelope of the tested space.",
                unit="m**2",
                symbol="A_e",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "other_pressure",
                "Another pressure difference, for example the mean one in winter.",
                unit="Pa",
                symbol="p_x",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                default=4.0,
                default_reason="usual reference for the equivalent leakage area",
            ),
            Param(
                "limit",
                "Limit for the air changes at 50 Pa.",
                unit="1/h",
                symbol="N_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
        ),
        outputs=(
            Output("n50", "Air changes at 50 Pa, mean of over- and underpressure.", "1/h", "N_50"),
            Output("flow_50", "Air flow at 50 Pa.", "m**3/h", "L_50"),
            Output("n50_over", "Air changes at +50 Pa.", "1/h", "N_o"),
            Output("n50_under", "Air changes at −50 Pa.", "1/h", "N_u"),
            Output("exponent", "Exponent of the flow, mean of both series.", "1", "n"),
            Output("area_flow", "Flow at 50 Pa per envelope area.", "m**3/(m**2*h)", "q_50"),
            Output("other_flow", "Flow at the other pressure.", "m**3/h", "L_x"),
            Output("other_changes", "Air changes at the other pressure.", "1/h", "N_x"),
            Output(
                "leakage_area",
                "Equivalent leakage area at the other pressure, for a flow coefficient of 1.",
                "cm**2",
                "A_L",
            ),
            Output("utilization", "Air changes at 50 Pa over the limit.", "1", "u_N"),
        ),
        formulas=(
            "ln L = ln C + n·ln|p| (least squares, each series by itself)",
            "L(p) = C·|p|ⁿ",
            "N_o = L_o(50 Pa)/V_r, N_u = L_u(50 Pa)/V_r",
            "N_50 = (N_o + N_u)/2, L_50 = N_50·V_r",
            "q_50 = L_50/A_e",
            "L_x = [L_o(p_x) + L_u(p_x)]/2, N_x = L_x/V_r",
            "A_L = L_x/3600·√[ρ/(2·p_x)]",
            "u_N = N_50/N_l",
        ),
        assumptions=(
            "The leaks follow a power law of the pressure.",
            "With points on one side only, that side counts for both.",
        ),
        limitations=(
            (
                "A test needs still air: wind above about 6 m/s and large differences of temperature spoil it. "
                "Subtract the pressure at zero flow before entering the points."
            ),
            "The correction of the fan flow for temperature and air pressure is not included.",
            "The flow in use depends on wind and temperature. The value at another pressure is only a guide.",
            "The exponent lies between 0.5 and 1; other values point to an error in the test.",
        ),
        sources=(
            GB_51350,
            own("Power law fit of a pressure test", "Least squares of the logarithms of flow and pressure."),
        ),
        related=(
            "mechanical/H-7408",
            "mechanical/N-3004",
        ),
        formula=_formula,
    )
)
