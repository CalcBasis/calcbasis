"""mechanical/Q-2102 — largest installation height of a water pump."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..piping.p122_water_properties import density, vapour_pressure
from ._common import ATMOSPHERIC_PRESSURE, BALANCE, PSYCHROLIB, WATER, G, altitude_input, scope_error, site_pressure

CALC_ID = "mechanical/Q-2102"


def _formula(v, ctx):
    t = v["water_temperature"]
    rho, pv = density(t), vapour_pressure(t)
    site = site_pressure(CALC_ID, v, ctx)
    surface = site + v["surface_pressure"]
    if surface < pv:
        raise scope_error(
            CALC_ID,
            f"the water boils: its vapour pressure of {pv:.4g} kPa is above the pressure on its surface.",
            "Lower the temperature or raise the pressure on the water.",
        )
    column = rho * G / 1000.0
    height = (surface - pv) / column - v["suction_loss"] - v["npsh_required"] - v["margin"]
    if height < 0.0:
        ctx.warn("flooded_suction", f"The pump must stand at least {-height:.3g} m below the water level.")
    return {
        "installation_height": height,
        "atmospheric_head": surface / column,
        "vapor_head": pv / column,
        "site_pressure": site,
        "density_used": rho,
        "vapor_pressure": pv,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Largest installation height of a water pump",
        version="1.0.0",
        summary="Largest height of a pump above the water level so that it does not cavitate, from the NPSH it needs, the friction of the suction pipe, the water temperature and the altitude.",
        keywords=(
            "maximum suction lift",
            "pump installation height",
            "NPSH altitude",
            "NPSH water temperature",
            "cavitation height",
            "允许安装高度",
            "吸上高度",
            "吸上扬程",
            "海拔对水泵的影响",
            "汽蚀",
        ),
        inputs=(
            Param(
                "npsh_required",
                "NPSH that the pump needs at the largest flow.",
                unit="m",
                symbol="NPSH_r",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "suction_loss",
                "Friction loss of the suction pipe with foot valve and fittings.",
                unit="m",
                symbol="h_f",
                hard_min=0.0,
            ),
            Param(
                "water_temperature",
                "Highest temperature of the water.",
                unit="degC",
                symbol="t",
                hard_min=0.0,
                hard_max=150.0,
            ),
            Param(
                "margin",
                "Margin over the needed NPSH.",
                unit="m",
                symbol="m_N",
                required=False,
                default=0.5,
                default_reason="a common first value; the maker or the standard may ask for more",
                hard_min=0.0,
            ),
            Param(
                "surface_pressure",
                "Gauge pressure on the water, zero for an open tank, negative under vacuum.",
                unit="kPa",
                symbol="p_g",
                required=False,
                default=0.0,
                default_reason="open tank or well",
            ),
            altitude_input("Altitude of the site, to estimate the atmospheric pressure."),
            ATMOSPHERIC_PRESSURE,
        ),
        outputs=(
            Output(
                "installation_height",
                "Largest height of the pump above the water. A negative value is the least depth of water over the pump.",
                "m",
                "z_max",
            ),
            Output("atmospheric_head", "Pressure on the water surface as a head.", "m", "H_a"),
            Output("vapor_head", "Vapour pressure as a head.", "m", "H_v"),
            Output("site_pressure", "Atmospheric pressure used.", "kPa", "p_s"),
            Output("density_used", "Density of the water.", "kg/m**3", "ρ"),
            Output("vapor_pressure", "Vapour pressure of the water.", "kPa", "p_v"),
        ),
        formulas=(
            "p_s = p_a or 101.325·(1 − 2.25577·10⁻⁵·Z)^5.2559",
            "H_a = (p_s + p_g)/(ρ·g), H_v = p_v(t)/(ρ·g)",
            "z_max = H_a − H_v − h_f − NPSH_r − m_N",
        ),
        assumptions=(
            "The height counts from the water level to the reference level of the NPSH, for small horizontal pumps the shaft.",
            "The water holds no more dissolved gas than usual.",
        ),
        limitations=(
            "The weather lowers the pressure by up to about 3 kPa below the mean.",
            "For another liquid use mechanical/P-337 with its density and vapour pressure.",
        ),
        sources=(
            BALANCE,
            PSYCHROLIB,
            WATER,
        ),
        related=(
            "mechanical/P-337",
            "mechanical/P-122",
            "mechanical/P-345",
        ),
        formula=_formula,
    )
)
