"""mechanical/Q-3106 — thrust of a vertical pump, running and at the start."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import PRESSURE_FORCE, G, circle, scope_error

CALC_ID = "mechanical/Q-3106"


def _formula(v, ctx):
    shaft = circle(v["shaft_diameter"])
    ring, eye = circle(v["seal_diameter"]) - shaft, circle(v["eye_diameter"]) - shaft
    if eye <= 0.0 or ring < eye:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters must rise from the shaft over the eye to the wear ring.",
            hint="The wear ring is at least as large as the eye.",
        )
    if v["rotor_density"] <= v["density"]:
        raise scope_error(CALC_ID, "the rotor would float.", "Check rotor_density and density.")
    rho = v["density"]
    pressure = v["stages"] * v["side_share"] * rho * G * v["stage_head"] * ring / 1000.0
    weight = v["rotor_mass"] * G * (1.0 - v["submerged_share"] * rho / v["rotor_density"]) / 1000.0

    def lift(flow):
        return v["stages"] * rho * (flow / 3600.0) ** 2 / eye / 1000.0

    down = pressure + weight - lift(v["flow"])
    holding = v["start_head_share"] * pressure + weight
    out = {
        "down_thrust": down,
        "hydraulic_thrust": pressure,
        "rotor_weight": weight,
        "inflow_force": lift(v["flow"]),
        "upthrust_flow": 3600.0 * math.sqrt(holding * 1000.0 * eye / (v["stages"] * rho)),
    }
    if down < 0.0:
        ctx.warn(
            "upthrust_at_duty",
            "The rotor is lifted at duty: the bearing and the shaft must hold upthrust all the time.",
        )
    if v["start_flow"] is not None:
        out["start_thrust"] = holding - lift(v["start_flow"])
        if out["start_thrust"] < 0.0:
            ctx.warn("upthrust_at_start", "The rotor is lifted at the start: the motor needs an upthrust bearing.")
    if v["bearing_capacity"] is not None:
        out["bearing_use"] = down / v["bearing_capacity"]
        if out["bearing_use"] > 1.0:
            ctx.warn("bearing_overload", "The thrust bearing of the motor is overloaded.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thrust of a vertical pump, running and at the start",
        version="1.0.0",
        summary="Axial load of a vertical line shaft pump on the bearing of its motor from the pressure on the impellers, the weight of the rotor and the momentum of the inflow, at duty and at the start, with the check for upthrust.",
        keywords=(
            "vertical turbine pump thrust",
            "upthrust",
            "line shaft pump",
            "motor thrust bearing",
            "down thrust",
            "立式泵推力",
            "上窜力",
            "长轴泵",
            "深井泵",
            "轴向力",
        ),
        inputs=(
            Param("stages", "Number of stages.", symbol="z", hard_min=1.0, whole=True, hard_max=100.0),
            Param(
                "stage_head",
                "Head of one stage at duty.",
                unit="m",
                symbol="H_1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "seal_diameter",
                "Diameter of the wear ring of the impeller.",
                unit="mm",
                symbol="D_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "eye_diameter",
                "Diameter of the impeller eye.",
                unit="mm",
                symbol="D_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shaft_diameter",
                "Diameter of shaft or hub in the eye.",
                unit="mm",
                symbol="d_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_share",
                "Mean pressure difference on the ring between shaft and wear ring, over the pressure of the stage head.",
                symbol="k_s",
                required=False,
                default=1.0,
                default_reason="full stage head, on the safe side",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param("flow", "Flow at duty.", unit="m**3/h", symbol="Q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "rotor_mass",
                "Mass of shaft and impellers.",
                unit="kg",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rotor_density",
                "Density of the rotor material.",
                unit="kg/m**3",
                symbol="ρ_r",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "submerged_share",
                "Share of the rotor that hangs in the liquid.",
                symbol="s_l",
                required=False,
                default=1.0,
                default_reason="shaft in the liquid",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "start_flow", "Flow just after the start.", unit="m**3/h", symbol="Q_a", required=False, hard_min=0.0
            ),
            Param(
                "start_head_share",
                "Head of a stage just after the start, over that at duty.",
                symbol="s_a",
                required=False,
                default=0.0,
                default_reason="empty column, no head yet",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "density",
                "Density of the liquid.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=998.0,
                default_reason="water at 20 °C",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing_capacity",
                "Downward load that the motor bearing may carry.",
                unit="kN",
                symbol="F_z",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("down_thrust", "Load on the bearing at duty, downward when positive.", "kN", "F_a"),
            Output("hydraulic_thrust", "Pressure force on all impellers at duty.", "kN", "F_h"),
            Output("rotor_weight", "Weight of the rotor less buoyancy.", "kN", "W"),
            Output("inflow_force", "Upward force of the inflow at duty.", "kN", "F_m"),
            Output("start_thrust", "Load at the start, upward when negative.", "kN", "F_s"),
            Output("upthrust_flow", "Flow above which the rotor lifts at the start.", "m**3/h", "Q_u"),
            Output("bearing_use", "Load at duty over what the bearing may carry.", "1", "y"),
        ),
        formulas=(
            "F_h = z·k_s·ρ·g·H_1·π/4·(D_s² − d_s²)",
            "W = m·g·(1 − s_l·ρ/ρ_r)",
            "F_m = z·ρ·Q²/A_0, A_0 = π/4·(D_0² − d_s²)",
            "F_a = F_h + W − F_m, F_s = s_a·F_h + W − z·ρ·Q_a²/A_0",
        ),
        assumptions=(
            "The liquid enters the impellers along the shaft and leaves them without axial velocity.",
            "The shaft ends in the open air at the top, and its lower end feels only the pressure of the well, which is neglected.",
        ),
        limitations=(
            "Mixed flow impellers send the liquid out with some axial velocity, which lowers the force of the inflow.",
            "Near the closed valve the thrust is larger: enter the head there as well.",
            "Cans with high suction pressure push the shaft up; add that force yourself.",
        ),
        sources=(PRESSURE_FORCE,),
        related=(
            "mechanical/Q-3101",
            "mechanical/Q-5107",
            "mechanical/M-3009",
        ),
        formula=_formula,
    )
)
