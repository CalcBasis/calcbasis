"""mechanical/Q-4301 — pump as turbine: which pump fits a site."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import PUMP_AS_TURBINE, G, bisect, scope_error

CALC_ID = "mechanical/Q-4301"


FLOW_SPREAD, HEAD_SPREAD = 0.15, 0.20  # error bands of the two fits


def _factors(n):
    return 0.000221 * n**2 - 0.022823 * n + 1.963005, -0.000025 * n**3 + 0.003615 * n**2 - 0.177396 * n + 4.369965


def _turbine(n):
    """Specific speed as a turbine of a pump with specific speed n."""
    flow, head = _factors(n)
    return n * math.sqrt(flow) / head**0.75


def _formula(v, ctx):
    flow, head = v["site_flow"] / 3600.0, v["site_head"]
    site = v["speed"] * math.sqrt(flow) / head**0.75
    if not _turbine(10.0) <= site <= _turbine(70.0):
        raise scope_error(
            CALC_ID,
            f"the specific speed of the site is {site:.3g}, and the fits hold from {_turbine(10.0):.3g} to {_turbine(70.0):.3g}.",
            "Change the speed, split the flow between machines or use several stages.",
        )
    pump = bisect(lambda n: _turbine(n) - site, 10.0, 70.0)
    by_flow, by_head = _factors(pump)
    power = v["density"] * G * flow * head * v["efficiency"] * v["electrical_efficiency"] / 1000.0
    ctx.warn(
        "scatter",
        "Real pumps scatter by about 15 % in flow and 20 % in head around the fits: ask the maker for a turbine test.",
    )
    out = {
        "pump_flow": v["site_flow"] / by_flow,
        "pump_head": head / by_head,
        "pump_flow_low": v["site_flow"] / (by_flow * (1.0 + FLOW_SPREAD)),
        "pump_flow_high": v["site_flow"] / (by_flow * (1.0 - FLOW_SPREAD)),
        "pump_head_low": head / (by_head * (1.0 + HEAD_SPREAD)),
        "pump_head_high": head / (by_head * (1.0 - HEAD_SPREAD)),
        "flow_factor": by_flow,
        "head_factor": by_head,
        "pump_specific_speed": pump,
        "turbine_specific_speed": site,
        "power": power,
    }
    if v["hours"] is not None:
        out["annual_energy"] = power * v["hours"] / 1000.0
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pump as turbine: which pump fits a site",
        version="1.0.0",
        summary="Best point that a centrifugal pump must have in pump mode so that it runs as a turbine at the flow and head of a site, with the spread of the fits, the shaft power and the energy per year.",
        keywords=(
            "pump as turbine",
            "PAT",
            "reverse running pump",
            "micro hydropower",
            "energy recovery",
            "pressure reducing",
            "泵作水轮机",
            "反转泵",
            "微型水电",
            "余压回收",
            "透平",
        ),
        inputs=(
            Param("site_flow", "Flow of the site.", unit="m**3/h", symbol="Q_T", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "site_head",
                "Head that the turbine may use.",
                unit="m",
                symbol="H_T",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "speed",
                "Speed of the machine, the same in both modes.",
                unit="rpm",
                symbol="n",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency of the machine as a turbine.",
                symbol="η_T",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "electrical_efficiency",
                "Efficiency of the generator.",
                symbol="η_g",
                required=False,
                default=1.0,
                default_reason="shaft power only",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=1000.0,
                default_reason="cold water",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hours",
                "Running hours per year.",
                unit="hour",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pump_flow", "Best flow in pump mode.", "m**3/h", "Q_P"),
            Output("pump_head", "Head at that flow in pump mode.", "m", "H_P"),
            Output("pump_flow_low", "Least pump flow within the spread of the fit.", "m**3/h", "Q_1"),
            Output("pump_flow_high", "Largest pump flow within the spread.", "m**3/h", "Q_2"),
            Output("pump_head_low", "Least pump head within the spread.", "m", "H_1"),
            Output("pump_head_high", "Largest pump head within the spread.", "m", "H_2"),
            Output("flow_factor", "Best flow as a turbine over that as a pump.", "1", "C_Q"),
            Output("head_factor", "The same for the head.", "1", "C_H"),
            Output("pump_specific_speed", "Specific speed in pump mode, in rpm, m³/s and m.", "1", "n_P"),
            Output("turbine_specific_speed", "Specific speed of the site.", "1", "n_T"),
            Output("power", "Power after the generator.", "kW", "P"),
            Output("annual_energy", "Energy per year.", "MWh", "W"),
        ),
        formulas=(
            "C_H = −0.000025·n_P³ + 0.003615·n_P² − 0.177396·n_P + 4.369965",
            "C_Q = 0.000221·n_P² − 0.022823·n_P + 1.963005",
            "n_T = n·√Q_T/H_T^(3/4) = n_P·√C_Q/C_H^(3/4)",
            "Q_P = Q_T/C_Q, H_P = H_T/C_H",
            "P = ρ·g·Q_T·H_T·η_T·η_g",
        ),
        assumptions=(
            "The site flow and head are the best point of the machine as a turbine.",
            "The machine turns at the same speed in both modes.",
            "The pump has one stage and one suction side.",
        ),
        limitations=(
            "The fits rest on 27 pumps with specific speeds from 10 to 70.",
            "Flow control, the runaway speed after a lost load and water hammer are not covered.",
            "The shaft, the bearings and screwed impellers must be fit for the reversed torque and the higher pressure.",
        ),
        sources=(PUMP_AS_TURBINE,),
        related=(
            "mechanical/Q-4303",
            "mechanical/Q-9004",
            "mechanical/Q-2010",
        ),
        formula=_formula,
    )
)
