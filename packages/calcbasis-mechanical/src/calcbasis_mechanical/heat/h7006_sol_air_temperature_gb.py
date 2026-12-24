"""mechanical/H-7006 — sol-air temperature to GB 50176."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import coefficient, fraction, gb50176, temperature

CALC_ID = "mechanical/H-7006"


GB_SOLAR = gb50176(
    "Clauses 3.3.2 and 3.4.11, table B.4.1-2",
    "Read for the sol-air temperature, the indoor temperature in summer and the summer surface coefficient.",
)


def _formula(v, ctx):
    rise = v["absorptance"] * v["irradiance"] / v["outer_coefficient"]
    out = {"sol_air_temperature": v["outdoor_temperature"] + rise, "solar_rise": rise}
    if v["transmittance"] is not None:
        out["heat_gain"] = v["transmittance"] * (out["sol_air_temperature"] - v["indoor_temperature"])
        out["solar_gain"] = v["transmittance"] * rise
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sol-air temperature of a sunlit wall or roof (GB 50176)",
        version="1.0.0",
        summary=(
            "Outdoor temperature that would heat a wall or roof in the shade as much as the air and the sun "
            "together do, and the heat that enters with it."
        ),
        keywords=(
            "GB 50176 sol-air temperature",
            "solar gain wall",
            "sunlit roof heat gain",
            "solar absorptance",
            "equivalent outdoor temperature",
            "室外综合温度",
            "太阳辐射吸收系数",
            "屋面得热",
            "外墙隔热",
            "日照墙面温度",
        ),
        inputs=(
            temperature("outdoor_temperature", "Outdoor air temperature.", "t_e"),
            Param(
                "irradiance",
                "Solar irradiance on the surface, beam and diffuse.",
                unit="W/m**2",
                symbol="I",
                hard_min=0.0,
                hard_max=1500.0,
            ),
            fraction("absorptance", "Solar absorptance of the surface, table B.5.", "ρ_s"),
            coefficient(
                "outer_coefficient",
                "Surface coefficient outside.",
                "α_e",
                required=False,
                default=19.0,
                default_reason="GB 50176-2016 table B.4.1-2: outer walls and roofs in summer",
            ),
            coefficient(
                "transmittance",
                "Heat transfer coefficient K of the wall or roof, for the heat gain.",
                "K",
                required=False,
            ),
            temperature(
                "indoor_temperature",
                "Indoor temperature, for the heat gain.",
                "t_i",
                required=False,
                default=26.0,
                default_reason="GB 50176-2016 clause 3.3.2: air conditioned rooms in summer",
            ),
        ),
        outputs=(
            Output("sol_air_temperature", "Sol-air temperature.", "degC", "t_se"),
            Output("solar_rise", "Rise above the air temperature by the sun.", "delta_degC", "Δt_s"),
            Output("heat_gain", "Steady heat flux into the room, negative when heat leaves.", "W/m**2", "q_A"),
            Output("solar_gain", "Part of it caused by the sun.", "W/m**2", "q_s"),
        ),
        formulas=(
            "Δt_s = ρ_s·I/α_e",
            "t_se = t_e + Δt_s (3.4.11)",
            "q_A = K·(t_se − t_i), q_s = K·Δt_s",
        ),
        assumptions=(
            ("The heat flux is the steady value or the mean of a day; the wall damps and delays the hourly values."),
        ),
        limitations=(
            ("The heat radiated to a clear sky is not included, as in the code; a flat roof stays somewhat cooler."),
        ),
        sources=(GB_SOLAR,),
        related=(
            "mechanical/H-7001",
            "mechanical/H-7005",
        ),
        formula=_formula,
    )
)
