"""mechanical/H-4008 — radiation coefficient and combined surface coefficient."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import own, scope_error, temperature
from ._radiation import AHTT_ENCLOSURE, SIGMA, ZERO, emissivity

CALC_ID = "mechanical/H-4008"


LINEAR = own(
    "Radiation as a coefficient",
    "Derived by splitting T_s⁴ − T_r⁴ into the difference of the temperatures and the remaining factor.",
)


def _formula(v, ctx):
    ts, air = v["surface_temperature"], v["fluid_temperature"]
    tr = v["radiant_temperature"] if v["radiant_temperature"] is not None else air
    a, b, e, hc = ts + ZERO, tr + ZERO, v["emissivity"], v["convection_coefficient"]
    hr = e * SIGMA * (a * a + b * b) * (a + b)
    total = hc + hr
    if total <= 0.0:
        raise scope_error(CALC_ID, "no heat passes the surface.", "Check the temperatures.")
    return {
        "radiation_coefficient": hr,
        "combined_coefficient": total,
        "operative_temperature": (hc * air + hr * tr) / total,
        "heat_flux": hc * (ts - air) + hr * (ts - tr),
        "convective_flux": hc * (ts - air),
        "radiant_flux": hr * (ts - tr),
        "surface_resistance": 1.0 / total,
        "cubic_estimate": 4.0 * e * SIGMA * ((a + b) / 2.0) ** 3,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Combined surface coefficient of convection and radiation",
        version="1.0.0",
        summary=(
            "Coefficient of radiation of a surface in its surroundings, the sum with convection for use in walls "
            "and insulation, and the heat flux when air and surrounding surfaces have different temperatures."
        ),
        keywords=(
            "radiation heat transfer coefficient",
            "combined convection and radiation coefficient",
            "linearised radiation",
            "total surface coefficient",
            "mean of air and radiant temperature",
            "辐射换热系数",
            "综合换热系数",
            "复合换热",
            "对流加辐射",
            "表面总换热系数",
        ),
        inputs=(
            temperature("surface_temperature", "Temperature of the surface.", "t_s"),
            temperature("fluid_temperature", "Temperature of the air or gas.", "t_f"),
            temperature(
                "radiant_temperature",
                "Mean temperature of the surrounding surfaces; that of the air when left out.",
                "t_r",
                required=False,
            ),
            emissivity("emissivity", "Emissivity of the surface.", "ε"),
            Param(
                "convection_coefficient", "Coefficient of convection.", unit="W/(m**2*K)", symbol="h_c", hard_min=0.0
            ),
        ),
        outputs=(
            Output(
                "radiation_coefficient",
                "Coefficient of radiation, on the difference to the surrounding surfaces.",
                "W/(m**2*K)",
                "h_r",
            ),
            Output(
                "combined_coefficient",
                "Sum of both coefficients, on the difference to the operative temperature.",
                "W/(m**2*K)",
                "h",
            ),
            Output(
                "operative_temperature", "One temperature that stands for air and surrounding surfaces.", "degC", "t_o"
            ),
            Output("heat_flux", "Heat flux given off by the surface.", "W/m**2", "q_A"),
            Output("convective_flux", "Part of convection.", "W/m**2", "q_c"),
            Output("radiant_flux", "Part of radiation.", "W/m**2", "q_r"),
            Output("surface_resistance", "Film resistance for a wall calculation.", "m**2*K/W", "R_s"),
            Output("cubic_estimate", "Usual estimate 4·ε·σ·T_a³ with the mean temperature.", "W/(m**2*K)", "h_e"),
        ),
        formulas=(
            "h_r = ε·σ·(T_s² + T_r²)·(T_s + T_r)",
            "h = h_c + h_r, R_s = 1/h",
            "t_o = (h_c·t_f + h_r·t_r)/h",
            "q_c = h_c·(t_s − t_f), q_r = h_r·(t_s − t_r), q_A = q_c + q_r",
            "h_e = 4·ε·σ·T_a³, T_a = (T_s + T_r)/2",
        ),
        assumptions=(
            "The surroundings are large against the surface, so their emissivity does not matter.",
            "The surface sees only surroundings of the one temperature t_r.",
        ),
        limitations=(
            (
                "The coefficient changes with the surface temperature: repeat with the surface temperature that the "
                "wall calculation gives."
            ),
            "Between two near surfaces use mechanical/V-9017.",
        ),
        sources=(
            AHTT_ENCLOSURE,
            LINEAR,
        ),
        related=(
            "mechanical/V-9017",
            "mechanical/H-1001",
            "mechanical/H-4303",
        ),
        formula=_formula,
    )
)
