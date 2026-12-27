"""mechanical/H-3007 — coefficient of wind on a cylinder by several equations."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import positive, scope_error, temperature
from ._convection import AHTT_CYLINDER, air, cylinder_nusselt, need_range
from ._gb50264 import gb50264, still_convection, wind_convection
from ._insulation import IS14164, is14164_coefficients

CALC_ID = "mechanical/H-3007"


WINDS = gb50264(
    "Clause 5.8.4",
    "Read for the two equations of convection in wind with their limit of 0.8 m²/s, and for that in still air.",
)


def _formula(v, ctx):
    size, wind = v["diameter"] / 1000.0, v["wind_speed"]
    surface, air_temperature = v["surface_temperature"], v["ambient_temperature"]
    if surface == air_temperature:
        raise scope_error(CALC_ID, "surface and air have the same temperature.", "Give two temperatures.")
    if not -80.0 <= min(surface, air_temperature) <= max(surface, air_temperature) <= 750.0:
        raise scope_error(CALC_ID, "the codes cover -80 to 750 °C.", "Check the temperatures.")
    gas = air((surface + air_temperature) / 2.0 + 273.15, v["pressure"] * 1000.0)
    re = wind * size / gas["kinematic"]
    need_range(CALC_ID, "the Reynolds number", re, 1.0, 1e7)
    nu = cylinder_nusselt(re, gas["prandtl"])
    values = (
        wind_convection(size, wind),
        is14164_coefficients(surface, air_temperature, 0.0, wind, min(size, 0.6))[0],
        nu * gas["conductivity"] / size,
    )
    out = {
        "coefficient_gb": values[0],
        "coefficient_is": values[1],
        "coefficient_cb": values[2],
        "reynolds": re,
        "nusselt": nu,
        "smallest": min(values),
        "largest": max(values),
        "spread": max(values) / min(values),
    }
    if size > 0.6:
        ctx.warn(
            "beyond_indian_equation",
            "IS 14164 limits the diameter in its equation to 0.6 m, so its coefficient is the one of 0.6 m.",
        )
    if surface > air_temperature:
        out["still_air"] = still_convection(size, surface, air_temperature)
        if out["still_air"] > values[0]:
            ctx.warn("light_wind", "Natural convection is stronger than this wind by the equations of GB 50264.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind on an insulated pipe: coefficient of convection by several equations",
        version="1.0.1",
        summary=(
            "Coefficient of convection of wind across a pipe or its insulation by the two equations of GB "
            "50264-2013, by IS 14164 and by the equation of Churchill and Bernstein with the properties of air, "
            "side by side, with their spread."
        ),
        keywords=(
            "wind convection coefficient pipe",
            "compare wind coefficient equations",
            "external convection coefficient wind speed",
            "Churchill Bernstein wind pipe",
            "室外风 换热系数",
            "有风对流换热系数对比",
            "管道外表面 风速 换热系数",
            "风吹管道 放热系数",
            "外掠圆管 工程公式",
        ),
        inputs=(
            positive("diameter", "Outer diameter of the pipe or its insulation.", "mm", "D"),
            positive("wind_speed", "Speed of the wind.", "m/s", "W"),
            temperature("surface_temperature", "Temperature of the surface.", "t_s"),
            temperature("ambient_temperature", "Temperature of the air.", "t_a"),
            Param(
                "pressure",
                "Pressure of the air.",
                unit="kPa",
                symbol="p",
                hard_min=20.0,
                hard_max=500.0,
                default=101.325,
                default_reason="air at sea level",
            ),
        ),
        outputs=(
            Output("coefficient_gb", "GB 50264-2013, clause 5.8.4.", "W/(m**2*K)", "h_GB"),
            Output("coefficient_is", "IS 14164:2008, annex B.", "W/(m**2*K)", "h_IS"),
            Output("coefficient_cb", "Churchill and Bernstein.", "W/(m**2*K)", "h_CB"),
            Output("reynolds", "Reynolds number.", "1", "Re"),
            Output("nusselt", "Nusselt number of Churchill and Bernstein.", "1", "Nu"),
            Output(
                "still_air",
                "Natural convection by GB 50264-2013, for a surface warmer than the air.",
                "W/(m**2*K)",
                "h_n",
            ),
            Output("smallest", "Smallest of the three.", "W/(m**2*K)", "h_1"),
            Output("largest", "Largest of the three.", "W/(m**2*K)", "h_2"),
            Output("spread", "Largest over smallest.", "1", "x_h"),
        ),
        formulas=(
            "GB, W·D ≤ 0.8 m²/s: h_GB = 0.08/D + 4.2·W^0.618/D^0.382",
            "GB, W·D > 0.8 m²/s: h_GB = 4.53·W^0.805/D^0.195",
            (
                "IS: h_IS = 1.163·2.71·1.15·[1/(39.37·D)]^0.2·(0.55/T_m)^0.181·|t_s − "
                "t_a|^0.266·1.8^1.266·√(196.85·W/68.9 + 1), D ≤ 0.6 m, T_m = (t_s + t_a)/2 + 273.15"
            ),
            (
                "CB: Nu = 0.3 + 0.62·Re^(1/2)·Pr^(1/3)/[1 + (0.4/Pr)^(2/3)]^(1/4)·[1 + (Re/282000)^(5/8)]^(4/5), with "
                "1 + (Re/282000)^(1/2) for 4·10⁴ < Re < 4·10⁵"
            ),
            "h_CB = Nu·k/D with air at t_m, Re = W·D/ν",
            "h_n = 26.4/√[297 + 0.5·(t_s + t_a)]·[(t_s − t_a)/D]^0.25",
            "x_h = h_2/h_1",
        ),
        assumptions=(
            "D is in m in the equations; the wind blows square to the pipe.",
            "Radiation is not part of any of the values.",
        ),
        limitations=(
            (
                "The equations of the two codes are fits for insulation work; the third is a fit to many tests in "
                "wind tunnels with a scatter of about 20 %."
            ),
            (
                "Turbulent wind near the ground and rough jackets raise the coefficient; walls and neighbouring pipes "
                "shield it."
            ),
            "For heat loss a large value is on the safe side, for the surface temperature a small one.",
            (
                "The Indian equation contains the natural convection and goes to zero with the temperature "
                "difference, whatever the wind: it does not suit surfaces close to the air temperature."
            ),
        ),
        sources=(
            WINDS,
            IS14164,
            AHTT_CYLINDER,
        ),
        related=(
            "mechanical/H-5013",
            "mechanical/H-5105",
            "mechanical/H-3003",
            "mechanical/P-802",
        ),
        formula=_formula,
    )
)
