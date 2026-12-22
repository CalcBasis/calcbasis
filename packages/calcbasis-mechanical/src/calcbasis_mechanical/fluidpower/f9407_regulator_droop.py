"""mechanical/F-9407 — outlet pressure of a regulator with flow and inlet pressure."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

TESCOM_CURVES = Source(
    title="Flow curves and calculations",
    publisher="Emerson (TESCOM)",
    license_status="method_cited",
    url="https://emerson.com/documents/automation/flow-curves-calculations-bulletin-en-176368.pdf",
    note="Read for the meaning of droop and of the decaying inlet characteristic, and for the examples: 4 psi per 100 psi "
    "turn 200 into 320 psi when the inlet falls by 3000 psi, 0.75 psi per 100 psi give 22.5 psi.",
)
REGULATOR_BALANCE = Source(
    title="CalcBasis derivation: forces on the diaphragm and the poppet of a regulator",
    license_status="own_derivation",
    note="The inlet pressure pushes the poppet shut on the area of the seat, the outlet pressure pushes on the diaphragm, and "
    "the spring holds against both.",
)

CALC_ID = "mechanical/F-9407"


def _formula(v, ctx):
    effect = v["supply_effect"]
    seat, plate = v["seat_diameter"], v["diaphragm_diameter"]
    out = {}
    net = None
    if seat is not None and plate is not None:
        if seat >= plate:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the seat must be smaller than the diaphragm. No result is returned.",
                hint="Check that the two diameters were not swapped.",
            )
        net = math.pi * (plate**2 - seat**2) / 40.0  # N per bar
        if effect is None:
            effect = seat**2 / (plate**2 - seat**2)
        inlet = v["inlet_pressure"]
        out["spring_force"] = net * v["set_pressure"] + math.pi * seat**2 / 40.0 * inlet
    if effect is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give supply_effect, or the diameters of seat and diaphragm.",
            hint="supply_effect is the rise of the outlet per bar the inlet falls, for example 0.04.",
        )
    low = v["lowest_inlet_pressure"]
    rise = effect * (v["inlet_pressure"] - low) if low is not None else 0.0
    droop = v["droop"]
    if droop is None:
        droop = 0.0
        if v["spring_rate"] is not None and v["valve_lift"] is not None:
            if net is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: the droop from the spring needs the diameters of seat and diaphragm.",
                    hint="Or give droop from the flow curve of the regulator.",
                )
            droop = v["spring_rate"] * v["valve_lift"] / net
    flowing = v["set_pressure"] + rise - droop
    if flowing <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the droop is larger than the set pressure. No result is returned.",
            hint="The regulator is too small, or its spring too stiff.",
        )
    out |= {
        "supply_effect_used": effect,
        "outlet_rise": rise,
        "outlet_without_flow": v["set_pressure"] + rise,
        "droop_used": droop,
        "outlet_with_flow": flowing,
        "relative_change": flowing / v["set_pressure"] - 1.0,
    }
    if low is not None and flowing > low:
        ctx.warn("inlet_too_low", "The inlet falls below the outlet pressure: the regulator stands fully open.")
    if v["allowed_change"] is not None:
        worst = max(rise, droop)
        out["use_of_change"] = worst / v["allowed_change"]
        if worst > v["allowed_change"] * (1.0 + 1e-9):
            ctx.warn(
                "outlet_not_steady",
                "The outlet pressure moves more than you accept: take a larger or a two-stage regulator.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pressure regulator droop and supply pressure effect",
        version="1.0.0",
        summary=(
            "How far the outlet pressure of a pressure regulator falls when air or gas flows (droop) and how far "
            "it rises when the inlet pressure falls, from data sheet values or from its seat, diaphragm and "
            "spring."
        ),
        keywords=(
            "regulator droop calculation",
            "supply pressure effect regulator",
            "decaying inlet characteristic",
            "pressure regulator outlet rises when bottle empties",
            "regulator seat diaphragm area",
            "减压阀 流量特性",
            "减压阀 压力特性",
            "减压器 出口压力 升高",
            "减压阀 出口压力 下降",
            "气瓶减压器 出口变化",
        ),
        inputs=(
            positive("set_pressure", "Outlet pressure set without flow. Gauge pressure.", "bar", "p_2"),
            positive("inlet_pressure", "Inlet pressure while it was set. Gauge pressure.", "bar", "p_1"),
            Param(
                "lowest_inlet_pressure",
                "Lowest inlet pressure later on, for example of an almost empty bottle. Gauge pressure.",
                unit="bar",
                symbol="p_1b",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "supply_effect",
                "Rise of the outlet for each bar the inlet falls, from the data sheet.",
                symbol="k_p",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("seat_diameter", "Diameter of the seat, for an unbalanced poppet.", "mm", "d_s", required=False),
            positive(
                "diaphragm_diameter", "Effective diameter of the diaphragm or piston.", "mm", "d_m", required=False
            ),
            Param(
                "droop",
                "Fall of the outlet at your flow, from the flow curve.",
                unit="bar",
                symbol="Δp_Q",
                required=False,
                hard_min=0.0,
            ),
            positive("spring_rate", "Or: rate of the setting spring.", "N/mm", "c", required=False),
            positive("valve_lift", "Lift of the poppet at your flow.", "mm", "h", required=False),
            positive("allowed_change", "Change of the outlet you accept.", "bar", "Δp_a", required=False),
        ),
        outputs=(
            Output("outlet_with_flow", "Outlet pressure at the lowest inlet with flow.", "bar", "p_2Q"),
            Output("outlet_without_flow", "Outlet pressure at the lowest inlet without flow.", "bar", "p_2b"),
            Output("outlet_rise", "Rise because the inlet falls.", "bar", "Δp_1"),
            Output("droop_used", "Fall because of the flow.", "bar", "Δp_2"),
            Output("supply_effect_used", "Rise per bar of inlet pressure.", "1", "k_1"),
            Output("spring_force", "Force of the setting spring.", "N", "F"),
            Output("relative_change", "Change of the outlet against the set pressure.", "1", "δ"),
            Output("use_of_change", "Larger of both changes over the accepted one.", "1", "x"),
        ),
        formulas=(
            "F = p_2·(A_m − A_s) + p_1·A_s, A = π·d²/4",
            "k_1 = A_s/(A_m − A_s) = d_s²/(d_m² − d_s²), or k_p",
            "Δp_1 = k_1·(p_1 − p_1b), p_2b = p_2 + Δp_1",
            "Δp_2 = c·h/(A_m − A_s), or Δp_Q",
            "p_2Q = p_2b − Δp_2, δ = p_2Q/p_2 − 1",
            "x = max(Δp_1, Δp_2)/Δp_a",
        ),
        assumptions=(
            (
                "The inlet pressure pushes the poppet shut, as in most single-stage regulators. The spring keeps "
                "its rate over the lift."
            ),
        ),
        limitations=(
            (
                "A balanced poppet has almost no supply effect, and in some designs the inlet pressure opens the "
                "poppet: then the outlet falls with the inlet. Take the value of the data sheet."
            ),
            (
                "Friction adds a difference between rising and falling flow. At rest the outlet stands a little "
                "higher still, because the seat must be pressed shut."
            ),
        ),
        sources=(
            TESCOM_CURVES,
            REGULATOR_BALANCE,
        ),
        related=(
            "mechanical/F-9405",
            "mechanical/F-9201",
            "mechanical/F-9206",
        ),
        formula=_formula,
    )
)
