"""mechanical/F-2009 — torque losses of a pump or motor at another working point."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-2009"

LOSS_LINE = Source(
    title="CalcBasis derivation: torque loss as a straight line over the pressure",
    license_status="own_derivation",
    note="Two tests at one speed and one oil give the part that grows with the pressure and the part that is there "
    "without pressure. The second part is split into dry friction and oil shear, which grows with viscosity and speed.",
)


def _loss(v, which: str) -> float:
    # loss torque divided by displacement/(2·π), in bar
    p, eta = v[f"{which}_pressure"], v[f"{which}_efficiency"]
    return p * (1.0 / eta - 1.0) if v["machine"] == "pump" else p * (1.0 - eta)


def _formula(v, ctx):
    p1, p2 = v["low_pressure"], v["high_pressure"]
    if p2 <= p1:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the two tests need different pressures, the lower one first. No result is returned.",
            hint="Take one test at a low pressure and one near the rated pressure.",
        )
    l1, l2 = _loss(v, "low"), _loss(v, "high")
    share = (l2 - l1) / (p2 - p1)
    idle = l1 - share * p1
    if share < 0.0 or idle < 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the two efficiencies do not fit a loss that starts above zero and grows with the pressure. "
            "No result is returned.",
            hint="Read both values from the same curve: one speed, one viscosity, hydromechanical efficiency.",
        )
    shear = v["shear_share"]
    factor = v["speed"] / v["tested_speed"] * v["viscosity"] / v["tested_viscosity"]
    idle_now = idle * (1.0 - shear + shear * factor)
    p = v["pressure"]
    loss = idle_now + share * p
    if v["machine"] == "pump":
        eta = p / (p + loss)
    else:
        if loss >= p:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the losses of {loss:.4g} bar use up the whole pressure, the motor does not turn. No result "
                "is returned.",
                hint="Raise the pressure, or check speed and viscosity.",
            )
        eta = 1.0 - loss / p
    unit = v["displacement"] / (20.0 * math.pi)  # N·m per bar
    return {
        "hydromechanical_efficiency": eta,
        "loss_torque": unit * loss,
        "shaft_torque": unit * (p + loss if v["machine"] == "pump" else p - loss),
        "idle_torque": unit * idle_now,
        "loss_power": unit * loss * 2.0 * math.pi * v["speed"] / 6e4,
        "pressure_loss_share": share,
        "idle_pressure": idle_now,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Hydromechanical efficiency of a pump or motor at another pressure, speed and viscosity",
        version="1.0.0",
        summary=(
            "Torque loss of a hydraulic pump or motor from two efficiencies of its data sheet, split into a part "
            "that grows with the pressure and a part that is always there, and from it the torque and the "
            "hydromechanical efficiency at another pressure, speed or viscosity."
        ),
        keywords=(
            "hydromechanical efficiency",
            "torque loss model",
            "pump friction torque",
            "mechanical efficiency at low pressure",
            "idle torque pump",
            "机械效率",
            "扭矩损失模型",
            "机械液压效率",
            "泵空载扭矩",
            "马达摩擦扭矩",
        ),
        inputs=(
            Param("machine", "pump or motor.", kind="choice", choices=("pump", "motor")),
            positive("displacement", "Displacement per revolution.", "cm**3/rev", "V_g"),
            positive("low_pressure", "Pressure difference of the first test.", "bar", "p_1"),
            Param(
                "low_efficiency",
                "Hydromechanical efficiency there.",
                symbol="η_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("high_pressure", "Pressure difference of the second test.", "bar", "p_2"),
            Param(
                "high_efficiency",
                "Hydromechanical efficiency there.",
                symbol="η_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            positive("tested_speed", "Speed of both tests.", "rpm", "n_1"),
            positive("tested_viscosity", "Kinematic viscosity in both tests.", "mm**2/s", "ν_1"),
            positive("pressure", "Pressure difference at the new working point.", "bar", "Δp"),
            positive("speed", "Speed there.", "rpm", "n"),
            positive("viscosity", "Kinematic viscosity there.", "mm**2/s", "ν"),
            Param(
                "shear_share",
                "Share of the pressure-free loss that is oil shear and grows with speed and viscosity; the "
                "rest is dry friction. Compare two speeds in the data sheet to find it.",
                symbol="x_s",
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("hydromechanical_efficiency", "Hydromechanical efficiency at the new point.", "1", "η_hm"),
            Output("shaft_torque", "Torque at the shaft.", "N*m", "T"),
            Output("loss_torque", "Torque lost.", "N*m", "T_L"),
            Output("idle_torque", "Torque lost without pressure, at the new speed and viscosity.", "N*m", "T_0"),
            Output("loss_power", "Power lost in friction.", "kW", "P_L"),
            Output("pressure_loss_share", "Loss that grows with the pressure, per pressure.", "1", "c_p"),
            Output("idle_pressure", "Pressure-free loss, written as a pressure.", "bar", "p_f"),
        ),
        formulas=(
            "pump: L_i = p_i·(1/η_i − 1); motor: L_i = p_i·(1 − η_i)",
            "c_p = (L_2 − L_1)/(p_2 − p_1), L_0 = L_1 − c_p·p_1",
            "p_f = L_0·[1 − x_s + x_s·n·ν/(n_1·ν_1)]",
            "T_L = V_g/(2·π)·(p_f + c_p·Δp), T_0 = V_g/(2·π)·p_f, P_L = 2·π·n·T_L",
            "pump: T = V_g·Δp/(2·π) + T_L, η_hm = V_g·Δp/(2·π·T)",
            "motor: T = V_g·Δp/(2·π) − T_L, η_hm = 2·π·T/(V_g·Δp)",
        ),
        assumptions=(
            ("Full displacement in the tests and at the new point."),
            ("The loss is a straight line over the pressure at one speed."),
        ),
        limitations=(
            (
                "At very low speed the oil film breaks down and friction rises again: the starting torque of a "
                "motor is lower than shown."
            ),
            ("For the leakage side see mechanical/F-2008."),
        ),
        sources=(LOSS_LINE,),
        related=(
            "mechanical/F-2008",
            "mechanical/F-2002",
            "mechanical/F-2202",
            "mechanical/F-1410",
        ),
        formula=_formula,
    )
)
