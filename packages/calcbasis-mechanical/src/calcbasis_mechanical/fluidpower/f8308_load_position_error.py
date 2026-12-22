"""mechanical/F-8308 — position error of a servo axis under a load."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._oil import positive

CALC_ID = "mechanical/F-8308"

STIFFNESS = Source(
    title="CalcBasis derivation: position loop with leakage at rest",
    license_status="own_derivation",
    note="At rest the valve must feed the leakage that the load pressure drives. The controller opens it only for a "
    "position error, which is the drift speed over the loop gain.",
)


def _formula(v, ctx):
    area = v["piston_area"]
    load_pressure = 100.0 * v["external_force"] / area
    leak = v["leakage_flow"] / v["leakage_pressure"] * load_pressure  # L/min
    drift = 1000.0 * leak / (6.0 * area)  # mm/s
    error = drift / v["loop_gain"]
    # force that gives 1 mm of error
    stiffness = v["loop_gain"] * 6.0 * area**2 * v["leakage_pressure"] / (1e5 * v["leakage_flow"])
    out = {
        "position_error": error,
        "closed_loop_stiffness": stiffness,
        "drift_speed": drift,
        "load_pressure": load_pressure,
        "load_leakage": leak,
    }
    if v["allowed_error"] is not None:
        out["gain_needed"] = drift / v["allowed_error"]
        if error > 0.0:
            out["allowed_leakage"] = v["leakage_flow"] * v["allowed_error"] / error
        if error > v["allowed_error"]:
            ctx.warn("error_too_large", "The load moves the axis further than allowed.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Servo cylinder under an external force: how far it gives, and its stiffness",
        version="1.0.0",
        summary=(
            "How far a load pushes a hydraulic servo axis off its position at rest, the stiffness of the closed "
            "loop, how fast the axis would drift without control, and the loop gain an allowed error needs."
        ),
        keywords=(
            "closed loop stiffness",
            "load error servo axis",
            "static stiffness servo cylinder",
            "disturbance position error",
            "leakage position error",
            "闭环刚度",
            "外力位置误差",
            "负载扰动误差",
            "伺服缸静刚度",
            "伺服轴受力偏移",
        ),
        inputs=(
            Param("external_force", "Steady force on the axis.", unit="kN", symbol="F", hard_min=0.0),
            positive("piston_area", "Area of the piston, equal on both sides.", "cm**2", "A"),
            positive("loop_gain", "Loop gain of the position control, see mechanical/F-8306.", "1/s", "K_v"),
            positive(
                "leakage_flow",
                "Flow over piston and valve in the centre at the pressure below: leakage of the "
                "cylinder plus flow-pressure coefficient of the valve.",
                "L/min",
                "Q_L1",
            ),
            positive("leakage_pressure", "Load pressure that belongs to this flow.", "bar", "p_L1"),
            positive("allowed_error", "Position error allowed.", "mm", "e_all", required=False),
        ),
        outputs=(
            Output("position_error", "Error at rest under the force.", "mm", "e_F"),
            Output("closed_loop_stiffness", "Force that moves the axis by one millimetre.", "kN/mm", "c_F"),
            Output("gain_needed", "Loop gain at which the allowed error is just met.", "1/s", "K_vn"),
            Output(
                "allowed_leakage",
                "Leakage at the given pressure at which the allowed error is just met.",
                "L/min",
                "Q_Lz",
            ),
            Output("drift_speed", "Speed at which the load would push the axis away without control.", "mm/s", "v_d"),
            Output("load_pressure", "Pressure difference from the force.", "bar", "p_L"),
            Output("load_leakage", "Leakage at that pressure.", "L/min", "Q_L"),
        ),
        formulas=(
            "p_L = F/A",
            "Q_L = Q_L1·p_L/p_L1, v_d = Q_L/A",
            "e_F = v_d/K_v",
            "c_F = K_v·A²·p_L1/Q_L1",
            "K_vn = v_d/e_all, Q_Lz = Q_L1·e_all/e_F",
        ),
        assumptions=(
            ("Proportional control without an integral part, axis at rest."),
            ("The leakage grows in proportion to the pressure."),
        ),
        limitations=(
            ("A quick blow moves the axis further, up to the give of the oil spring: see mechanical/F-8301."),
            ("Friction and the hysteresis of the valve add their own error, see mechanical/F-8306."),
            ("An integral part removes this error, but can make the axis hunt."),
        ),
        sources=(STIFFNESS,),
        related=(
            "mechanical/F-8306",
            "mechanical/F-8301",
            "mechanical/F-4403",
            "mechanical/F-4409",
        ),
        formula=_formula,
    )
)
