"""mechanical/N-7109 — control valve of a coil."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, MEASURES_WATER, scope_error
from ._hydronic import CHARACTERISTIC, FLOW, RANGEABILITY, valve_share

CALC_ID = "mechanical/N-7109"


def _formula(v, ctx):
    circuit, target = v["circuit_loss"], v["target_authority"]
    wanted = circuit * target / (1.0 - target)
    out = {
        "needed_loss": wanted,
        "needed_coefficient": 316.0 * v["flow"] / math.sqrt(1000.0 * wanted),
    }
    if v["full_coefficient"] is None:
        return out
    loss = (316.0 * v["flow"] / v["full_coefficient"]) ** 2 / 1000.0
    if loss > 1000.0:
        raise scope_error(CALC_ID, f"the valve would take {loss:.0f} kPa.", "Choose a valve with a larger Kvs.")
    authority = loss / (loss + circuit)
    if authority < 0.3 * (1.0 - 1e-9):
        ctx.warn("low_authority", "The authority is below 0.3: the valve is too large and controls badly.")
    if authority > 0.7 * (1.0 + 1e-9):
        ctx.warn("high_authority", "The authority is above 0.7: the valve costs much pump energy.")
    share = valve_share(v["opening"] / 100.0, v["characteristic"], v["rangeability"])
    part = 0.0 if share <= 0.0 else 100.0 / math.sqrt(1.0 - authority + authority / share**2)
    out.update(authority=authority, valve_loss=loss, total_loss=loss + circuit, part_flow=part)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Control valve of a coil: flow coefficient, authority and flow at part opening",
        version="1.0.0",
        summary=(
            "Flow coefficient Kv of a two-way or three-way water control valve for a wanted authority, the "
            "authority of a chosen valve after clause 9.2.5 of GB 50736, and the flow that it lets through when "
            "partly open."
        ),
        keywords=(
            "control valve sizing",
            "valve authority",
            "Kvs",
            "two-way valve",
            "three-way valve",
            "installed characteristic",
            "阀权度",
            "电动二通阀",
            "三通阀",
            "调节阀选型",
            "流通能力",
        ),
        inputs=(
            FLOW,
            Param(
                "circuit_loss",
                "Loss at design flow of the circuit whose flow the valve changes, without the valve.",
                unit="kPa",
                symbol="ΔP_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "target_authority",
                "Authority that the valve shall have.",
                symbol="S_t",
                hard_min=0.05,
                hard_max=0.95,
                soft_min=0.3,
                soft_max=0.7,
                range_reason="clause 9.2.5 of GB 50736",
                default=0.5,
                default_reason="middle of 0.3 to 0.7 in clause 9.2.5 of GB 50736",
            ),
            Param(
                "full_coefficient",
                "Kvs of the chosen valve, in m³/h at 1 bar.",
                unit="1",
                symbol="K_vs",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
            CHARACTERISTIC,
            RANGEABILITY,
            Param(
                "opening",
                "Opening of the valve for the part flow.",
                unit="percent",
                symbol="l_v",
                hard_min=0.0,
                hard_max=100.0,
                default=50.0,
                default_reason="half open",
            ),
        ),
        outputs=(
            Output("needed_coefficient", "Kv for the wanted authority, in m³/h at 1 bar.", "1", "K_v"),
            Output("needed_loss", "Loss of the valve for the wanted authority.", "kPa", "ΔP_t"),
            Output("authority", "Authority of the chosen valve.", "1", "S"),
            Output("valve_loss", "Loss of the chosen valve when fully open.", "kPa", "ΔP_min"),
            Output("total_loss", "Loss of the circuit with the valve.", "kPa", "ΔP"),
            Output("part_flow", "Flow at the opening over the design flow.", "percent", "q_l"),
        ),
        formulas=(
            "ΔP_t = ΔP_c·S_t/(1 − S_t)",
            "K_v = 316·G/√(1000·ΔP_t)",
            "ΔP_min = (316·G/K_vs)²/1000",
            "ΔP = ΔP_min + ΔP_c, S = ΔP_min/ΔP",
            "φ = R_v^(l_v/100 − 1), or l_v/100 for a linear valve",
            "q_l = 100/√(1 − S + S/φ²)",
        ),
        assumptions=(
            "The pressure across valve and circuit stays the same at every opening.",
            "Water of about 1000 kg/m³ in turbulent flow. The valve follows its ideal characteristic.",
        ),
        limitations=(
            (
                "For a two-way valve the circuit is the branch between the points of constant pressure. For a "
                "three-way valve it is the part with changing flow, usually the coil."
            ),
            (
                "The next Kvs in the list of the maker is seldom equal to the needed one. Take the smaller one if the "
                "pump can cover it."
            ),
            "Check that the actuator closes against the full pressure and that the valve does not cavitate.",
            ("Clause 9.2.5 advises equal percentage for two-way valves and linear or parabolic for three-way valves."),
        ),
        sources=(
            GB_50736_WATER,
            MEASURES_WATER,
        ),
        related=(
            "mechanical/N-7107",
            "mechanical/P-314",
            "mechanical/Q-2008",
        ),
        formula=_formula,
    )
)
