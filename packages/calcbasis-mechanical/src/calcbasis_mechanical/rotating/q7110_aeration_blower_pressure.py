"""mechanical/Q-7110 — discharge pressure of an aeration blower."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ATMOSPHERIC_PRESSURE, BALANCE, PSYCHROLIB, G, altitude_input, scope_error, site_pressure

CALC_ID = "mechanical/Q-7110"


def _formula(v, ctx):
    site = site_pressure(CALC_ID, v, ctx)
    inlet = site - v["inlet_loss"]
    if inlet <= 0.0:
        raise scope_error(CALC_ID, "the inlet loss exceeds the atmospheric pressure.", "Check the unit of the loss.")
    water = v["density"] * G * v["water_depth"] / 1000.0
    gauge = water + v["diffuser_loss"] + v["pipe_loss"] + v["margin"]
    return {
        "discharge_pressure": gauge,
        "water_pressure": water,
        "pressure_ratio": (site + gauge) / inlet,
        "inlet_pressure": inlet,
        "absolute_discharge": site + gauge,
        "water_share": water / gauge,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Discharge pressure of an aeration blower",
        version="1.0.0",
        summary="Pressure that a blower must give for diffused aeration from the water depth over the diffusers and the losses of diffusers, pipes and inlet filter, with the pressure ratio at the altitude of the site.",
        keywords=(
            "aeration blower pressure",
            "diffuser submergence",
            "wastewater blower",
            "blower pressure ratio altitude",
            "fine bubble diffuser",
            "曝气鼓风机",
            "出口风压",
            "曝气池水深",
            "曝气器阻力",
            "污水处理风机",
        ),
        inputs=(
            Param(
                "water_depth",
                "Depth of water over the diffusers at the highest level.",
                unit="m",
                symbol="h_w",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "diffuser_loss",
                "Pressure loss of the diffusers, for old and partly clogged ones.",
                unit="kPa",
                symbol="Δp_d",
                hard_min=0.0,
            ),
            Param(
                "pipe_loss",
                "Pressure loss of pipes, valves and meters at the largest flow.",
                unit="kPa",
                symbol="Δp_l",
                hard_min=0.0,
            ),
            Param(
                "inlet_loss",
                "Pressure loss of filter and silencer at the inlet.",
                unit="kPa",
                symbol="Δp_i",
                required=False,
                default=0.0,
                default_reason="not counted",
                hard_min=0.0,
            ),
            Param(
                "margin",
                "Added pressure.",
                unit="kPa",
                symbol="Δp_m",
                required=False,
                default=0.0,
                default_reason="losses already hold for the worst case",
                hard_min=0.0,
            ),
            Param(
                "density",
                "Density of the water.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="fresh or waste water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            altitude_input("Altitude of the site, to estimate the atmospheric pressure."),
            ATMOSPHERIC_PRESSURE,
        ),
        outputs=(
            Output("discharge_pressure", "Gauge pressure at the blower outlet.", "kPa", "p_2"),
            Output("water_pressure", "Part from the water depth.", "kPa", "p_h"),
            Output("pressure_ratio", "Discharge over inlet pressure, both absolute.", "1", "r"),
            Output("inlet_pressure", "Absolute pressure at the blower inlet.", "kPa", "p_1"),
            Output("absolute_discharge", "Absolute pressure at the outlet.", "kPa", "p_2a"),
            Output("water_share", "Share of the pressure from the water depth.", "1", "y_h"),
        ),
        formulas=(
            "p_h = ρ·g·h_w/1000",
            "p_2 = p_h + Δp_d + Δp_l + Δp_m",
            "p_1 = p_a − Δp_i, p_2a = p_a + p_2, p_a = 101.325·(1 − 2.25577·10⁻⁵·Z)^5.2559 from the altitude",
            "r = p_2a/p_1, y_h = p_h/p_2",
        ),
        assumptions=("The air bubbles do not lighten the water over the diffusers.",),
        limitations=(
            "The air demand and the oxygen transfer are not calculated.",
            "The loss of fine bubble diffusers grows with age; ask the maker for the value at the end of their life.",
        ),
        sources=(
            BALANCE,
            PSYCHROLIB,
        ),
        related=(
            "mechanical/Q-7001",
            "mechanical/Q-8101",
            "mechanical/Q-7008",
        ),
        formula=_formula,
    )
)
