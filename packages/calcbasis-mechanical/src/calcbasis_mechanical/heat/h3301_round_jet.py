"""mechanical/H-3301 — air jet from a round nozzle on a plate."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import positive
from ._convection import need_range
from ._jets import JET_DISTANCE, JET_PRESSURE, JET_TEMPERATURE, JET_VELOCITY, PLATE_TEMPERATURE, Jet, survey

CALC_ID = "mechanical/H-3301"


ROUND_JET = survey(
    "Pages 7 to 10 and 16 (Chamberlain; Gardon and Akfirat; arrival velocity), page 22",
    "Read for the coefficient at the centre on both sides of 7 diameters, the mean coefficient, the velocity of "
    "arrival, and the opinion of the survey on their spread.",
)


def _formula(v, ctx):
    jet = Jet(CALC_ID, v, ctx)
    d, z = v["nozzle_diameter"] / 1000.0, v["distance"] / 1000.0
    re, far = jet.reynolds(jet.u, d), round(z / d, 9)
    need_range(CALC_ID, "the Reynolds number of the nozzle", re, 2000.0, 67000.0)
    need_range(CALC_ID, "distance over diameter", far, 1.0, 50.0)
    arrival = jet.u * min(1.0, 6.63 / far) if far > 7.0 else jet.u
    if far <= 7.0:
        nu = 1.16 * re**0.447 * jet.pr ** (1.0 / 3.0)
    else:
        nu = 0.384 * jet.reynolds(arrival, d) ** 0.569 * jet.pr ** (1.0 / 3.0)
    out = {
        "centre_coefficient": nu * jet.k / d,
        "air_flow": jet.density * jet.u * math.pi / 4.0 * d**2 * 3600.0,
        "reynolds": re,
        "arrival_velocity": arrival,
    }
    if v["cooled_diameter"] is not None:
        size = v["cooled_diameter"] / 1000.0
        need_range(CALC_ID, "for the mean, distance over diameter", far, 12.0, 50.0)
        need_range(CALC_ID, "cooled over nozzle diameter", size / d, 1.0, 24.0)
        there = jet.reynolds(arrival, size)
        if there < 1e4:
            ctx.warn("slow_arrival", "The Reynolds number of arrival is below 10 000: the mean was not measured there.")
        mean = 0.78 * there**0.55 * jet.k / size
        out["mean_coefficient"] = mean
        out["heat_flow"] = mean * math.pi / 4.0 * size**2 * (v["plate_temperature"] - v["jet_temperature"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Round air jet on a plate: coefficient at the centre and mean",
        version="1.0.0",
        summary=(
            "Surface coefficient where a round air jet hits a plate, its mean over a round area, and the heat "
            "taken off, for cooling, drying and heating with a nozzle."
        ),
        keywords=(
            "impinging jet heat transfer",
            "round jet impingement",
            "air nozzle cooling of a plate",
            "stagnation point heat transfer",
            "jet cooling",
            "compressed air cooling nozzle",
            "射流冲击冷却",
            "圆形射流冲击换热",
            "喷嘴吹风冷却",
            "滞止点换热系数",
            "冲击射流",
        ),
        inputs=(
            positive("nozzle_diameter", "Diameter of the nozzle.", "mm", "D"),
            JET_DISTANCE,
            JET_VELOCITY,
            JET_TEMPERATURE,
            PLATE_TEMPERATURE,
            JET_PRESSURE,
            positive(
                "cooled_diameter", "Diameter of the round area for the mean coefficient.", "mm", "d", required=False
            ),
        ),
        outputs=(
            Output("centre_coefficient", "Coefficient at the centre of the jet.", "W/(m**2*K)", "h_0"),
            Output("mean_coefficient", "Mean coefficient over the round area.", "W/(m**2*K)", "h_m"),
            Output("heat_flow", "Heat taken off the round area; negative if it is heated.", "W", "Q"),
            Output("air_flow", "Mass flow of the nozzle.", "kg/h", "m_a"),
            Output("reynolds", "Reynolds number of the nozzle.", "1", "Re_D"),
            Output("arrival_velocity", "Velocity at which the jet arrives.", "m/s", "U_a"),
        ),
        formulas=(
            "Nu_0 = h_0·D/k = 1.16·Re_D^0.447·Pr^(1/3), z/D ≤ 7",
            "Nu_0 = 0.384·(U_a·D/ν)^0.569·Pr^(1/3), z/D > 7",
            "U_a = U (z/D ≤ 7), U_a = min(1, 6.63·D/z)·U (z/D > 7)",
            "Nu_m = h_m·d/k = 0.78·(U_a·d/ν)^0.55, z/D > 12",
            "Q = h_m·π·d²/4·(t_w − t_j)",
        ),
        assumptions=(
            "Air blows at a right angle on a smooth flat plate, from a free nozzle at rest.",
            ("Properties are taken at the mean of jet and plate temperature; the mass flow at the jet temperature."),
            "The jet and the air of the room have the same temperature.",
        ),
        limitations=(
            (
                "The survey says that measurements for single round jets differ between authors and recommends none "
                "of the equations; take ±30 % or more."
            ),
            (
                "The mean is only given beyond 12 nozzle diameters, for 1 < d/D < 24 and Reynolds numbers above 10 "
                "000, where it was measured."
            ),
            (
                "A jet warmer or colder than the room takes in its air: use the temperature that the jet brings to "
                "the plate."
            ),
        ),
        sources=(ROUND_JET,),
        related=(
            "mechanical/H-3302",
            "mechanical/H-3001",
            "mechanical/H-3003",
        ),
        formula=_formula,
    )
)
