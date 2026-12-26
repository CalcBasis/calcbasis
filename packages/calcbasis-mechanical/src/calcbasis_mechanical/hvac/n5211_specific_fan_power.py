"""mechanical/N-5211 — fan power per air flow."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50189, MEASURES_2009, missing

CALC_ID = "mechanical/N-5211"


def _formula(v, ctx):
    factor = 3600.0 * v["drive_efficiency"] * v["fan_efficiency"]
    specific = v["pressure"] / factor
    out = {"specific_power": specific}
    if v["air_flow"] is not None:
        out["power"] = specific * v["air_flow"] / 1000.0
        if v["hours"] is not None:
            out["energy"] = out["power"] * v["hours"]
    elif v["hours"] is not None:
        raise missing(CALC_ID, "the energy of a year needs the air flow.", "Give air_flow.")
    if v["limit"] is not None:
        out["pressure_limit"] = factor * v["limit"]
        out["use"] = specific / v["limit"]
        if out["use"] > 1.0 + 1e-9:
            ctx.warn("limit_exceeded", "The power per air flow is above the limit.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Specific fan power of an air system (GB 50189)",
        version="1.0.0",
        summary=(
            "Power of a fan per air flow from its pressure and efficiencies, after the Chinese standard GB 50189, "
            "with the power and the energy of a year and the highest pressure for a given limit."
        ),
        keywords=(
            "specific fan power",
            "fan power per air flow",
            "SFP",
            "Ws GB 50189",
            "air system energy efficiency",
            "duct system power",
            "单位风量耗功率",
            "风道系统单位风量耗功率",
            "风机耗电",
            "空调机组余压",
        ),
        inputs=(
            Param(
                "pressure",
                "Pressure of the fan: external pressure of an air handling unit, or total pressure of a ventilation fan.",
                unit="Pa",
                symbol="P_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fan_efficiency",
                "Efficiency of the fan at the design point. Between 0 and 1.",
                symbol="η_F",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "drive_efficiency",
                "Efficiency of motor and drive. Between 0 and 1.",
                symbol="η_CD",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=0.855,
                default_reason="value of GB 50189-2015",
            ),
            Param(
                "air_flow",
                "Volume flow of the air.",
                unit="m**3/h",
                symbol="V_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "hours",
                "Hours of operation in a year at this flow.",
                unit="h",
                symbol="n_h",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "limit",
                "Highest power per air flow allowed, in W per m³/h.",
                unit="W/(m**3/h)",
                symbol="W_l",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("specific_power", "Power per air flow, in W per m³/h.", "W/(m**3/h)", "W_s"),
            Output("power", "Electric power.", "kW", "N_f"),
            Output("energy", "Electric energy in a year.", "kWh", "E_f"),
            Output("pressure_limit", "Highest pressure that keeps the limit.", "Pa", "P_l"),
            Output("use", "Power per air flow over its limit.", "1", "u_W"),
        ),
        formulas=(
            "W_s = P_f/(3600·η_CD·η_F)",
            "N_f = W_s·V_a, E_f = N_f·n_h",
            "P_l = 3600·η_CD·η_F·W_l",
            "u_W = W_s/W_l",
        ),
        assumptions=(
            "Pressure in Pa and air flow in m³/h.",
            "The flow is constant over the hours.",
        ),
        limitations=(
            (
                "GB 50189-2015 sets limits for air flows above 10 000 m³/h, by kind of system. Its table is not "
                "reproduced: give the limit yourself."
            ),
            (
                "The technical measures of 2009 use the total pressure with one efficiency for fan, motor and drive: "
                "give that efficiency as fan_efficiency and 1 as drive_efficiency."
            ),
            "A fan with a variable speed needs less energy at part load.",
        ),
        sources=(
            GB_50189,
            MEASURES_2009,
        ),
        related=(
            "mechanical/V-9406",
            "mechanical/N-5110",
        ),
        formula=_formula,
    )
)
