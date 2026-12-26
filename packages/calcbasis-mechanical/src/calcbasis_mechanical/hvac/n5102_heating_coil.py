"""mechanical/N-5102 — hot water heating coil."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import missing, own, scope_error

CALC_ID = "mechanical/N-5102"


def _formula(v, ctx):
    t1, t2, hot, back = v["air_inlet"], v["air_outlet"], v["water_supply"], v["water_return"]
    if t2 <= t1:
        raise scope_error(CALC_ID, "the air does not get warmer.", "Use mechanical/N-5101 for cooling.")
    if back >= hot:
        raise scope_error(CALC_ID, "the water does not get colder.", "water_return must be below water_supply.")
    first, second = hot - t2, back - t1
    if first <= 0.0 or second <= 0.0:
        raise scope_error(CALC_ID, "the water is not warmer than the air at both ends.", "Use warmer water.")
    mass = v["air_volume_flow"] * v["air_density"] / 3600.0
    heat = mass * 1.01 * (t2 - t1)
    flow = 3600.0 * heat / (4.187 * 1000.0 * (hot - back))
    even = abs(first - second) < 1e-6 * second
    mean = v["correction"] * (first if even else (first - second) / math.log(first / second))
    out = {"heat": heat, "water_flow": flow, "mean_difference": mean}
    if v["transmittance"] is not None:
        needed = (1.0 + v["margin"]) * 1000.0 * heat / (v["transmittance"] * mean)
        out["needed_surface"] = needed
        if v["surface"] is not None:
            out["utilization"] = needed / v["surface"]
            if out["utilization"] > 1.0 + 1e-9:
                ctx.warn("coil_too_small", "The chosen coil is too small.")
    elif v["surface"] is not None:
        raise missing(CALC_ID, "the surface cannot be checked.", "Give transmittance.")
    if v["face_area"] is not None:
        out["face_velocity"] = v["air_volume_flow"] / 3600.0 / v["face_area"]
        out["mass_velocity"] = out["face_velocity"] * v["air_density"]
    if v["tube_area"] is not None:
        out["water_velocity"] = flow / 3600.0 / v["tube_area"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating coil: heat, hot water flow and surface",
        version="1.0.0",
        summary=(
            "Heat that an air heating coil must give, the flow of hot water, the mean temperature difference and "
            "the surface of the coil, with the face velocity of the air and the check of a chosen coil."
        ),
        keywords=(
            "heating coil sizing",
            "hot water coil",
            "air heater surface",
            "coil face velocity",
            "log mean temperature difference coil",
            "air heating battery",
            "加热盘管",
            "空气加热器",
            "热水盘管选型",
            "加热器面积",
            "热水流量",
            "迎面风速",
        ),
        inputs=(
            Param(
                "air_volume_flow",
                "Air flow at the density below.",
                unit="m**3/h",
                symbol="V_a",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "air_density",
                "Density of the air.",
                unit="kg/m**3",
                symbol="ρ_a",
                hard_min=0.5,
                hard_max=2.0,
                default=1.2,
                default_reason="air at about 20 °C at sea level",
            ),
            Param("air_inlet", "Air before the coil.", unit="degC", symbol="t_1", hard_min=-60.0, hard_max=80.0),
            Param("air_outlet", "Air behind the coil.", unit="degC", symbol="t_2", hard_min=-40.0, hard_max=120.0),
            Param("water_supply", "Water at the inlet.", unit="degC", symbol="t_w1", hard_min=0.0, hard_max=200.0),
            Param("water_return", "Water at the outlet.", unit="degC", symbol="t_w2", hard_min=0.0, hard_max=200.0),
            Param(
                "transmittance",
                "Heat transfer coefficient of the coil on its outer surface at this air and water flow.",
                unit="W/(m**2*K)",
                symbol="K",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "correction",
                "Factor for flow that is not pure counterflow.",
                symbol="F_c",
                hard_min=0.3,
                hard_max=1.0,
                default=1.0,
                default_reason="counterflow, three and more rows",
            ),
            Param(
                "margin",
                "Allowance on the surface for fouling and tolerance.",
                symbol="m_g",
                hard_min=0.0,
                hard_max=1.0,
                default=0.1,
                default_reason="10 %, an assumption",
            ),
            Param(
                "surface",
                "Outer surface of the chosen coil.",
                unit="m**2",
                symbol="A_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "face_area",
                "Face area of the coil.",
                unit="m**2",
                symbol="A_y",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "tube_area",
                "Free area of the tubes of one water pass.",
                unit="m**2",
                symbol="f_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("heat", "Heat of the coil.", "kW", "Q"),
            Output("water_flow", "Flow of the hot water.", "m**3/h", "G"),
            Output("mean_difference", "Mean temperature difference.", "delta_degC", "Δt_m"),
            Output("needed_surface", "Surface needed with the allowance.", "m**2", "A_n"),
            Output("utilization", "Surface needed over the chosen one.", "1", "u"),
            Output("face_velocity", "Face velocity of the air.", "m/s", "v_y"),
            Output("mass_velocity", "Mass velocity in the face area.", "kg/(m**2*s)", "v_ρ"),
            Output("water_velocity", "Velocity of the water in the tubes.", "m/s", "w"),
        ),
        formulas=(
            "Q = V_a·ρ_a·c_p·(t_2 − t_1)/3600, c_p = 1.01 kJ/(kg·K)",
            "G = 3600·Q/[4.187·1000·(t_w1 − t_w2)]",
            "Δt_m = F_c·[(t_w1 − t_2) − (t_w2 − t_1)]/ln[(t_w1 − t_2)/(t_w2 − t_1)]",
            "A_n = (1 + m_g)·1000·Q/(K·Δt_m)",
            "u = A_n/A_g",
            "v_y = V_a/(3600·A_y), v_ρ = v_y·ρ_a",
            "w = G/(3600·f_w)",
        ),
        assumptions=(
            "Water has 1000 kg/m³ and 4.187 kJ/(kg·K).",
            "The heat transfer coefficient is the same all over the coil.",
        ),
        limitations=(
            (
                "The heat transfer coefficient depends on both flows. Take it from the maker for your mass velocity "
                "and water velocity."
            ),
            (
                "For steam use the condensing temperature for both water temperatures minus 0.1 K, and find the steam "
                "flow elsewhere."
            ),
            "In winter a coil with slow water and air below 0 °C can freeze: see mechanical/N-5009.",
        ),
        sources=(
            own(
                "Heat balance and logarithmic mean temperature difference",
                "Heat taken up by the air equals heat given off by the water and heat passed through the surface.",
            ),
        ),
        related=(
            "mechanical/N-5007",
            "mechanical/N-5009",
            "mechanical/N-7109",
        ),
        formula=_formula,
    )
)
