"""mechanical/F-1404 — flow through a short round hole."""

from __future__ import annotations

from calcbasis import Calculation, Check, Output, register

from ._oil import LAMINAR_RE_MAX, positive
from ._reynolds_cd import SHORT_TUBE, flow_of, ideal_velocity, reynolds, short_tube_cd

CALC_ID = "mechanical/F-1404"


def _formula(v, ctx):
    d, mu, rho = v["diameter"], v["dynamic_viscosity"], v["density"]
    slender = v["length"] / d
    speed = ideal_velocity(v["pressure_difference"], rho)
    ideal_re = reynolds(speed, d, mu, rho)
    cd = short_tube_cd(ideal_re, slender)
    re = cd * ideal_re
    friction_only = ideal_re / (64.0 * slender)
    if re > LAMINAR_RE_MAX:
        ctx.warn("may_be_turbulent", "Above a Reynolds number of 2300 the flow in the hole can turn turbulent.")
    return {
        "flow": flow_of(cd, d, speed),
        "discharge_coefficient": cd,
        "reynolds_number": re,
        "entrance_figure": re / slender,
        "long_tube_flow": flow_of(friction_only, d, speed),
        "friction_share": cd / friction_only,
        "mean_velocity": cd * speed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flow through a short drilled hole (short tube orifice)",
        version="1.0.0",
        summary=(
            "Flow and discharge coefficient of a round hole that is longer than a sharp-edged orifice but too "
            "short for the pipe laws, such as a damping hole or a drilled throttle, from its length, diameter, "
            "pressure drop and the viscosity."
        ),
        keywords=(
            "short tube orifice",
            "drilled hole flow",
            "damping orifice flow",
            "discharge coefficient of a short tube",
            "thick orifice",
            "短孔流量",
            "厚壁小孔",
            "阻尼孔流量",
            "细长孔 短孔",
            "长径比 流量系数",
        ),
        inputs=(
            positive("diameter", "Diameter of the hole.", "mm", "d"),
            positive("length", "Length of the hole.", "mm", "L"),
            positive("pressure_difference", "Pressure drop over the hole.", "bar", "Δp", hard_max=5000.0),
            positive(
                "dynamic_viscosity", "Dynamic viscosity of the oil: kinematic viscosity times density.", "mPa*s", "μ"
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
        checks=(
            Check(
                "not_a_plate",
                "soft",
                "The length should be at least the diameter.",
                lambda v: v["length"] >= v["diameter"],
                hint="A thinner plate is a sharp-edged orifice.",
            ),
        ),
        outputs=(
            Output("flow", "Flow through the hole.", "L/min", "Q"),
            Output("discharge_coefficient", "Discharge coefficient.", "1", "C_d"),
            Output("reynolds_number", "Reynolds number in the hole.", "1", "Re"),
            Output(
                "entrance_figure", "Reynolds number times diameter over length; above 50 the entrance rules.", "1", "Z"
            ),
            Output("long_tube_flow", "Flow if there were only the friction of a long tube.", "L/min", "Q_HP"),
            Output("friction_share", "Real flow over that flow.", "1", "x_Q"),
            Output("mean_velocity", "Mean velocity in the hole.", "m/s", "v"),
        ),
        formulas=(
            "Q = C_d·(π·d²/4)·√(2·Δp/ρ), v = C_d·√(2·Δp/ρ)",
            "Re = ρ·v·d/μ, Z = Re·d/L",
            "Z ≥ 50: C_d = 1/√(1.5 + 13.74/√Z)",
            "Z < 50: C_d = 1/√(2.28 + 64/Z)",
            "Q_HP = π·d⁴·Δp/(128·μ·L), x_Q = Q/Q_HP",
        ),
        assumptions=(
            ("The entrance has a sharp edge and the jet fills the hole again before its end."),
            ("The flow in the hole is laminar."),
        ),
        limitations=(
            (
                "In holes shorter than about one to two diameters the jet can stay loose from the wall and the "
                "flow is lower; use mechanical/F-1401 or mechanical/F-1402 there."
            ),
            ("At the change between the two laws the flow jumps by less than 2 percent."),
            ("Cavitation is not checked."),
        ),
        sources=(SHORT_TUBE,),
        related=(
            "mechanical/F-1402",
            "mechanical/F-1403",
            "mechanical/F-1401",
        ),
        formula=_formula,
    )
)
