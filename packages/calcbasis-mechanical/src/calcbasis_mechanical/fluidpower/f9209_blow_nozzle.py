"""mechanical/F-9209 — thrust and air use of a blow nozzle."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._air import GAS_CONSTANT, KELVIN, M_AIR, gauge
from ._oil import ATMOSPHERE, positive

CALC_ID = "mechanical/F-9209"

G = 9.81
KAPPA = 1.4

NOZZLE = Source(
    title="CalcBasis derivation: isentropic flow of air through a converging nozzle",
    license_status="own_derivation",
    note="Momentum of the jet plus the pressure left at the mouth when the flow is choked.",
)
EXAIR = Source(
    title="Part ejection: force to slide a part",
    publisher="EXAIR blog",
    license_status="method_cited",
    url="https://blog.exair.com/tag/part-ejection/",
    note="Read for the sliding force as friction coefficient × weight, with the example 0.354 × 766 g = 271 g.",
)


def _formula(v, ctx):
    patm = v["atmospheric_pressure"] * 1e5
    supply = v["pressure"] * 1e5 + patm
    kelvin = v["air_temperature"] + KELVIN
    r_air = GAS_CONSTANT / M_AIR
    critical = (2.0 / (KAPPA + 1.0)) ** (KAPPA / (KAPPA - 1.0))
    mouth = max(critical * supply, patm)
    temperature = kelvin * (mouth / supply) ** ((KAPPA - 1.0) / KAPPA)
    velocity = math.sqrt(2.0 * KAPPA / (KAPPA - 1.0) * r_air * (kelvin - temperature))
    area = v["nozzle_count"] * v["discharge_coefficient"] * math.pi * v["nozzle_diameter"] ** 2 / 4e6
    mass_flow = area * mouth / (r_air * temperature) * velocity
    thrust = mass_flow * velocity + (mouth - patm) * area
    out = {
        "thrust": thrust,
        "air_consumption": mass_flow * r_air * 293.15 / 1e5 * 6e4,
        "mass_flow": 1000.0 * mass_flow,
        "mouth_velocity": velocity,
        "choked": 1.0 if critical * supply >= patm else 0.0,
    }
    if v["friction_coefficient"] is not None:
        out["movable_mass"] = thrust / (v["friction_coefficient"] * G)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air blow nozzle: thrust, air consumption and part it can push",
        version="1.0.0",
        summary=(
            "Thrust and air consumption of round blow-off nozzles or open tubes at a given pressure, and the mass "
            "of the part that the jet can just push along a level surface."
        ),
        keywords=(
            "blow off nozzle",
            "air jet force",
            "nozzle thrust",
            "part ejection",
            "blowing force",
            "air nozzle consumption",
            "吹气喷嘴",
            "喷嘴推力",
            "吹气力",
            "气嘴耗气量",
            "吹料",
            "吹除工件",
        ),
        inputs=(
            gauge("pressure", "Pressure right in front of the nozzle, while it blows.", "p"),
            positive("nozzle_diameter", "Diameter of the hole.", "mm", "d"),
            Param(
                "nozzle_count",
                "Number of equal holes.",
                symbol="z",
                required=False,
                default=1,
                default_reason="one nozzle",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "discharge_coefficient",
                "Share of the hole that the jet fills.",
                symbol="C_d",
                required=False,
                default=1.0,
                default_reason="well-rounded nozzle; a sharp-edged hole passes less",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "air_temperature",
                "Temperature of the air in front of the nozzle.",
                unit="degC",
                symbol="T",
                required=False,
                default=20.0,
                default_reason="air of a common network",
                hard_min=-KELVIN,
                hard_min_exclusive=True,
                soft_min=-20.0,
                soft_max=80.0,
                range_reason="usual limits of pneumatic components; check the unit",
            ),
            Param(
                "friction_coefficient",
                "Friction between the part and the surface it lies on, to get the mass.",
                symbol="μ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            ATMOSPHERE,
        ),
        outputs=(
            Output("thrust", "Thrust of all jets.", "N", "F"),
            Output("air_consumption", "Free air (20 °C, 1 bar) per minute.", "L/min", "Q"),
            Output("mass_flow", "Mass flow of the air.", "g/s", "q_m"),
            Output("movable_mass", "Mass of a part that the full thrust just pushes along.", "kg", "m"),
            Output("mouth_velocity", "Speed of the air at the mouth.", "m/s", "v_e"),
            Output(
                "choked", "1 when the air leaves at the speed of sound, 0 when slower.", "1", "k_c", intermediate=True
            ),
        ),
        formulas=(
            "p_s = p + p_atm",
            "p_e = max(0.528·p_s, p_atm)",
            "T_e = T·(p_e/p_s)^(0.4/1.4)",
            "v_e = √[7·R·(T − T_e)]",
            "A = z·C_d·π·d²/4, q_m = A·p_e·v_e/(R·T_e)",
            "F = q_m·v_e + (p_e − p_atm)·A",
            "m = F/(μ·g)",
        ),
        assumptions=(
            ("The part catches the whole jet and turns it aside at right angles."),
            ("Dry air as an ideal gas, without heat exchange."),
        ),
        limitations=(
            ("The jet widens with the distance: a small part that is far away catches only a part of the thrust."),
            ("Nozzles that draw in surrounding air give the same thrust with less compressed air and less noise."),
            ("Safety rules limit the pressure of air guns that a hand can cover."),
        ),
        sources=(
            NOZZLE,
            EXAIR,
        ),
        related=(
            "mechanical/F-9201",
            "mechanical/F-9204",
            "mechanical/F-9307",
            "mechanical/F-9210",
        ),
        formula=_formula,
    )
)
