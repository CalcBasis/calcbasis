"""mechanical/N-7108 — flow and size of a differential pressure bypass valve."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MEASURES_CONTROL_VALVE

CALC_ID = "mechanical/N-7108"


def _formula(v, ctx):
    terminal = v["smallest_load_flow"] * v["design_flow"]
    bypass = max(v["minimum_flow"] - terminal, 0.0)
    if bypass <= 0.0:
        ctx.warn(
            "no_bypass",
            "The terminals themselves pass the least flow, so the bypass carries nothing at this condition.",
        )
    pressure = v["differential_pressure"]
    capacity = bypass / math.sqrt(pressure / 100.0)
    out = {
        "bypass_flow": bypass,
        "bypass_share": bypass / v["design_flow"],
        "flow_capacity": capacity,
        "cv": 1.167 * capacity,
        "terminal_flow": terminal,
    }
    if v["circuit_pressure"] is not None:
        out["authority"] = pressure / (pressure + v["circuit_pressure"])
        if out["authority"] < 0.3:
            ctx.warn("low_authority", "The valve holds under 0.3 of the pressure of the branch, so it controls poorly.")
    if v["diameter"] is not None and bypass > 0.0:
        area = math.pi * (v["diameter"] / 1000.0) ** 2 / 4.0
        out["velocity"] = bypass / 3600.0 / area
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Differential pressure bypass valve: the flow it carries, its flow capacity and its authority",
        version="1.0.0",
        summary=(
            "Bypass between the supply and the return that holds the pressure of a water system when the "
            "terminals close: the flow it has to carry so that the pumps and the chillers keep their least flow, "
            "the flow capacity the valve needs at the pressure it is set to, and the authority it has over the "
            "circuit."
        ),
        keywords=(
            "differential pressure bypass valve",
            "bypass flow",
            "flow capacity Kv",
            "valve authority",
            "least flow of a chiller",
            "压差旁通阀",
            "旁通流量",
            "流通能力",
            "阀权度",
            "最小流量",
        ),
        inputs=(
            Param(
                "design_flow",
                "Flow of the system at full load.",
                unit="m**3/h",
                symbol="G_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "minimum_flow",
                "Least flow the pumps and the chillers have to keep. Often the flow of the smallest chiller, or a share of the design flow.",
                unit="m**3/h",
                symbol="G_min",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "smallest_load_flow",
                "Smallest share of the design flow that the terminals themselves still pass. Zero when they can all close.",
                symbol="x_t",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="terminals that can all close",
            ),
            Param(
                "differential_pressure",
                "Pressure the valve is set to open at: the difference between the supply and the return where it sits.",
                unit="kPa",
                symbol="ΔP_v",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
            ),
            Param(
                "circuit_pressure",
                "Pressure the rest of the circuit loses at the bypass flow, to report the authority of the valve.",
                unit="kPa",
                symbol="ΔP_c",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            Param(
                "diameter",
                "Inside diameter of the bypass pipe, to report the velocity.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1000.0,
                required=False,
            ),
        ),
        outputs=(
            Output("bypass_flow", "Flow the valve has to carry.", "m**3/h", "G_p"),
            Output("bypass_share", "That flow over the design flow.", "1", "x_p"),
            Output(
                "flow_capacity",
                "Flow capacity the valve needs: the flow it passes at a difference of 1 bar.",
                "m**3/h",
                "K_v",
            ),
            Output("cv", "The same capacity in the American form, Cv = 1.167·Kv.", "1", "C_v"),
            Output(
                "authority",
                "Authority of the valve: its own pressure over the pressure of the whole branch.",
                "1",
                "P_v",
            ),
            Output("velocity", "Velocity in the bypass pipe at that flow.", "m/s", "w"),
            Output("terminal_flow", "Flow the terminals still pass when the bypass is wide open.", "m**3/h", "G_t"),
        ),
        formulas=(
            "G_t = x_t·G_0",
            "G_p = max(G_min − G_t, 0)",
            "K_v = 316·G_p/√(ΔP_v in Pa) = G_p/√(ΔP_v in bar)",
            "C_v = 1.167·K_v",
            "P_v = ΔP_v/(ΔP_v + ΔP_c)",
        ),
        assumptions=(
            (
                "The valve passes its flow capacity times the square root of the pressure across it, which is how the "
                "capacity is defined."
            ),
            "The water is near 1000 kg/m³, as the definition of the flow capacity assumes.",
            "The bypass makes up exactly the flow the terminals no longer pass.",
        ),
        limitations=(
            (
                "The capacity is the one the valve needs wide open. The valve that is chosen should have a capacity "
                "just over it, as clause 11.3.3 says, and not far over, or it will control badly."
            ),
            (
                "The authority is reported for the pressure of the branch that is given. Where the pump has a "
                "variable speed, that pressure moves and so does the authority."
            ),
            (
                "A bypass that carries a large share of the design flow mixes a lot of warm water back into the "
                "supply. Where that cannot be allowed, the plant has to be split into more and smaller machines "
                "instead."
            ),
            "Where the pressure is held by the speed of the pump, a bypass may not be needed at all.",
        ),
        sources=(MEASURES_CONTROL_VALVE,),
        related=(
            "mechanical/N-7107",
            "mechanical/N-7109",
            "mechanical/N-7110",
            "mechanical/N-5114",
        ),
        formula=_formula,
    )
)
