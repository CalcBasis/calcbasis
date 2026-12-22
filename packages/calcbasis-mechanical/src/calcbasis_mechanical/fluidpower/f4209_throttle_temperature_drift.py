"""mechanical/F-4209 — flow drift of a throttle with the oil temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._oil import positive
from ._reynolds_cd import SHORT_TUBE, WU_ORIFICE, flow_of, ideal_velocity, reynolds, sharp_edge_cd, short_tube_cd

CALC_ID = "mechanical/F-4209"


def _flow(v, d, viscosity):
    speed = ideal_velocity(v["pressure_difference"], v["density"])
    ideal_re = reynolds(speed, d, viscosity, v["density"])
    cd = sharp_edge_cd(ideal_re) if v["shape"] == "sharp_edge" else short_tube_cd(ideal_re, v["length_ratio"])
    return flow_of(cd, d, speed), cd * ideal_re


def _formula(v, ctx):
    if (v["shape"] == "drilled_hole") != (v["length_ratio"] is not None):
        given = v["length_ratio"] is not None
        raise CalcError(
            "invalid_value" if given else "missing_input",
            f"{CALC_ID}: length_ratio goes with the shape drilled_hole.",
            hint="Give the length over the diameter for a drilled hole, and leave it out for a sharp edge.",
        )
    low, high = 1.0e-4, 1.0e3
    for _ in range(200):
        mid = math.sqrt(low * high)
        if _flow(v, mid, v["viscosity_setting"])[0] < v["flow"]:
            low = mid
        else:
            high = mid
    d = math.sqrt(low * high)
    if not 1.01e-4 < d < 0.99e3:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: no hole between 0.0001 mm and 1 m gives this flow. No result is returned.",
            hint="Check the units of the flow, the pressure drop and the viscosity.",
        )
    other, re = _flow(v, d, v["viscosity_other"])
    out = {
        "opening_diameter": d,
        "other_flow": other,
        "flow_change": other / v["flow"] - 1.0,
        "reynolds_at_setting": _flow(v, d, v["viscosity_setting"])[1],
        "reynolds_other": re,
        "gap_flow_change": v["viscosity_setting"] / v["viscosity_other"] - 1.0,
    }
    if v["smallest_opening"] is not None:
        out["least_flow"] = _flow(v, v["smallest_opening"], v["viscosity_setting"])[0]
        if d < v["smallest_opening"] * (1.0 - 1e-9):
            ctx.warn(
                "can_clog", "The opening is smaller than the one that stays free of dirt: the flow will not be steady."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Throttle setting: flow drift with the oil temperature and least steady flow",
        version="1.0.0",
        summary=(
            "How much the flow of a throttle, and with it the speed of a cylinder, changes when the oil gets "
            "warmer or colder than at the setting, for a sharp edge and for a drilled hole, with the opening it "
            "needs and the least flow that does not clog."
        ),
        keywords=(
            "throttle flow temperature drift",
            "throttle warm oil",
            "flow control valve viscosity influence",
            "minimum steady flow throttle",
            "throttle opening clogging",
            "节流阀温度影响",
            "最小稳定流量",
            "油温升高速度变化",
            "节流口堵塞",
            "调速阀温度漂移",
        ),
        inputs=(
            Param(
                "shape",
                "sharp_edge: thin edge, as in good flow control valves. drilled_hole: hole of some length.",
                kind="choice",
                choices=("sharp_edge", "drilled_hole"),
            ),
            positive("flow", "Flow at the setting.", "L/min", "Q_1"),
            positive("pressure_difference", "Pressure drop over the hole.", "bar", "Δp", hard_max=5000.0),
            positive("viscosity_setting", "Dynamic viscosity of the oil at the setting.", "mPa*s", "μ_1"),
            positive("viscosity_other", "Dynamic viscosity at the other temperature.", "mPa*s", "μ_2"),
            positive(
                "length_ratio", "Drilled hole: length over diameter.", "1", "l_d", required=False, hard_max=1000.0
            ),
            positive(
                "smallest_opening",
                "Smallest diameter that does not clog with the filter in use.",
                "mm",
                "d_m",
                required=False,
            ),
            positive(
                "density",
                "Density of the oil.",
                "kg/m**3",
                "ρ",
                required=False,
                default=870.0,
                default_reason="mineral oil",
            ),
        ),
        outputs=(
            Output("opening_diameter", "Diameter of a round opening for the flow at the setting.", "mm", "d"),
            Output("other_flow", "Flow at the other temperature with the same opening.", "L/min", "Q_2"),
            Output("flow_change", "Change of the flow; negative means less.", "1", "x_Q"),
            Output("reynolds_at_setting", "Reynolds number at the setting.", "1", "Re_1"),
            Output("reynolds_other", "Reynolds number at the other temperature.", "1", "Re_2"),
            Output("gap_flow_change", "For comparison: change of a purely laminar gap or long hole.", "1", "x_l"),
            Output("least_flow", "Flow through the smallest opening, the least steady flow.", "L/min", "Q_m"),
        ),
        formulas=(
            "Q_i = C_d(Re_i)·(π·d²/4)·√(2·Δp/ρ), Re_i = 4·ρ·Q_i/(π·d·μ_i)",
            "sharp edge: C_d = 0.61·[1 − e^(−0.2·√Re/0.61)]",
            "drilled hole, Z = Re/l_d ≥ 50: C_d = 1/√(1.5 + 13.74/√Z)",
            "drilled hole, Z < 50: C_d = 1/√(2.28 + 64/Z)",
            "d: Q_1(d) = Q_1",
            "x_Q = Q_2/Q_1 − 1, x_l = μ_1/μ_2 − 1",
            "Q_m = Q(d_m, μ_1)",
        ),
        assumptions=(
            ("The pressure drop over the throttle stays the same at both temperatures."),
            ("The opening acts like one round hole; the density is taken as constant."),
        ),
        limitations=(
            ("A narrow slot of the same area has a smaller hydraulic diameter and drifts more."),
            ("The thermal expansion of the valve parts, which some valves use to balance the drift, is not included."),
        ),
        sources=(
            WU_ORIFICE,
            SHORT_TUBE,
        ),
        related=(
            "mechanical/F-1402",
            "mechanical/F-1404",
            "mechanical/F-4203",
            "mechanical/F-1103",
        ),
        formula=_formula,
    )
)
