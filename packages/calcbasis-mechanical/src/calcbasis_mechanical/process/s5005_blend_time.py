"""mechanical/S-5005 — blend time of a stirred tank."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import BLENDING, positive

CALC_ID = "mechanical/S-5005"

TURBULENT = 6370.0


def _formula(v, ctx):
    n, d, tank = v["speed"] / 60.0, v["impeller_diameter"] / 1000.0, v["tank_diameter"]
    mu, rho = v["viscosity"] / 1000.0, v["density"]
    re = rho * n * d**2 / mu
    group = v["power_number"] ** (1.0 / 3.0) * re
    fourier = 5.2 / group if group >= TURBULENT else (183.0 / group) ** 2
    base = rho * tank**1.5 * math.sqrt(v["liquid_height"]) / mu * fourier
    factor = math.log(1.0 - v["homogeneity"]) / math.log(0.05)
    if group < TURBULENT:
        ctx.warn("transitional", "The flow is not fully turbulent: the time falls with the square of the speed.")
    if re < 100.0:
        ctx.warn("laminar", "At this Reynolds number the flow nears laminar and the time is longer than shown.")
    time = base * factor
    return {
        "blend_time": time,
        "blend_time_95": base,
        "revolutions": n * time,
        "reynolds": re,
        "regime_group": group,
        "power_per_volume": v["power_number"] * rho * n**3 * d**5 / (math.pi / 4.0 * tank**2 * v["liquid_height"]),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Blend time of a stirred tank",
        version="1.0.0",
        summary=(
            "Time until an added liquid is spread evenly in a stirred tank with baffles, for a wanted degree of "
            "uniformity. From the power number, size and speed of the impeller, in turbulent and transitional "
            "flow."
        ),
        keywords=(
            "blend time",
            "mixing time stirred tank",
            "homogenization time",
            "95 percent mixing time",
            "agitator mixing time",
            "混合时间",
            "搅拌均匀时间",
            "均化时间",
            "混匀时间",
            "搅拌多久",
        ),
        inputs=(
            positive("speed", "Speed of the impeller.", "rpm", "N"),
            positive("impeller_diameter", "Diameter of the impeller.", "mm", "D"),
            positive("tank_diameter", "Inside diameter of the tank.", "m", "T_k"),
            positive("liquid_height", "Height of the liquid.", "m", "H"),
            positive("density", "Density of the liquid.", "kg/m**3", "ρ"),
            positive("viscosity", "Dynamic viscosity of the liquid (water at 20 °C: 1 mPa·s).", "mPa*s", "μ"),
            positive(
                "power_number",
                "Power number of the impeller, for example 1.27 for a pitched blade turbine.",
                "1",
                "N_p",
            ),
            Param(
                "homogeneity",
                "Degree of uniformity wanted, between 0 and 1 or in percent with the unit %.",
                symbol="x_m",
                required=False,
                default=0.95,
                default_reason="the usual definition of the blend time",
                hard_min=0.5,
                hard_max=0.999999,
            ),
        ),
        outputs=(
            Output("blend_time", "Time to the wanted uniformity.", "s", "t_m"),
            Output("blend_time_95", "Time to 95 % uniformity.", "s", "t_95"),
            Output("revolutions", "Turns of the impeller in that time.", "1", "n_t"),
            Output("reynolds", "Reynolds number of the impeller.", "1", "Re"),
            Output("regime_group", "Group that tells the regime; turbulent from 6370.", "1", "x_g"),
            Output("power_per_volume", "Power of the impeller per volume of liquid.", "W/m**3", "P_V"),
        ),
        formulas=(
            "Re = ρ·N·D²/μ, x_g = N_p^(1/3)·Re",
            "Fo = 5.2/x_g for x_g ≥ 6370, (183/x_g)² below",
            "t_95 = Fo·ρ·T_k^1.5·H^0.5/μ",
            "t_m = t_95·ln(1 − x_m)/ln 0.05, n_t = N·t_m",
            "P_V = 4·N_p·ρ·N³·D⁵/(π·T_k²·H)",
        ),
        assumptions=(("Tank with baffles, one impeller, liquids of similar density and viscosity."),),
        limitations=(
            ("A light or thick addition that floats or sinks as a lump takes far longer."),
            ("For thick liquids in laminar flow use a helical ribbon, mechanical/S-5010."),
            ("Chemical reactions faster than the blend time depend on where the liquid is added."),
        ),
        sources=(BLENDING,),
        related=(
            "mechanical/S-5001",
            "mechanical/S-5004",
            "mechanical/S-5011",
            "mechanical/S-5010",
        ),
        formula=_formula,
    )
)
