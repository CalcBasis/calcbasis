"""mechanical/M-4602 — forces, efficiency and self-locking of a worm gear."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._bevel_worm import AXIAL_MODULE, WHEEL_TEETH, WORM_PRESSURE, WORM_STARTS
from ._drive import exactly_one, positive, whole
from ._gear_train import nasa

CALC_ID = "mechanical/M-4602"

WEDGE = Source(
    title="Forces on a worm thread with friction",
    license_status="own_derivation",
    note="Normal force F_n on the flank and friction μ·F_n along the thread, split along and around the worm. With "
    "tan ρ' = μ/cos α_n the thread acts as a wedge with the angle γ + ρ' when the worm drives and γ − ρ' when the wheel "
    "drives.",
)


def _formula(v, ctx):
    starts = whole(CALC_ID, v["starts"], "the number of starts", 1)
    teeth = whole(CALC_ID, v["wheel_teeth"], "the number of teeth of the wheel", starts)
    d1, d2 = v["worm_diameter"], v["module"] * teeth
    gamma = math.atan(starts * v["module"] / d1)
    alpha = math.radians(v["pressure_angle"])
    rho = math.atan(v["friction"] / math.cos(alpha))
    ratio = teeth / starts
    if gamma + rho >= math.pi / 2.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with this lead angle and friction the worm cannot turn the wheel.",
            hint="Check module, starts, worm diameter and friction.",
        )
    forward = math.tan(gamma) / math.tan(gamma + rho)
    backward = math.tan(gamma - rho) / math.tan(gamma)
    by_worm = v["driver"] == "worm"
    if not by_worm and backward <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the wheel cannot drive the worm: the lead angle ({math.degrees(gamma):.2f}°) is not above the friction "
            f"angle ({math.degrees(rho):.2f}°).",
            hint="The gear is self-locking with this friction. Choose the worm as driver.",
        )
    # torque of the wheel over torque of the worm
    step = ratio * forward if by_worm else ratio / backward
    given = exactly_one(CALC_ID, v, "worm_torque", "wheel_torque", "worm_power")
    if given == "worm_power":
        if v["worm_speed"] is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: power needs a speed.", hint="Give worm_speed as well, or a torque."
            )
        t1 = 30000.0 * v["worm_power"] / (math.pi * v["worm_speed"])
    else:
        t1 = v["worm_torque"] if given == "worm_torque" else v["wheel_torque"] / step
    t2 = t1 * step
    around, along = 2000.0 * t1 / d1, 2000.0 * t2 / d2
    normal = math.hypot(around, along) * math.cos(rho) / math.cos(alpha)
    result = {
        "efficiency": 100.0 * (forward if by_worm else backward),
        "efficiency_backward": 100.0 * max(0.0, backward),
        "worm_tangential_force": around,
        "worm_axial_force": along,
        "radial_force": normal * math.sin(alpha),
        "normal_force": normal,
        "worm_torque_result": t1,
        "wheel_torque_result": t2,
        "lead_angle": math.degrees(gamma),
        "friction_angle": math.degrees(rho),
        "locking_friction": math.tan(gamma) * math.cos(alpha),
        "gear_ratio": ratio,
    }
    if backward <= 0.0:
        ctx.warn(
            "self_locking",
            "With this friction the wheel cannot drive the worm. Do not rely on it for holding a load: friction falls with sliding "
            "speed and vibration, so a brake is needed where a load must not run back.",
        )
    if v["worm_speed"] is not None:
        omega = math.pi * v["worm_speed"] / 30.0
        result["sliding_speed"] = omega * d1 / (2000.0 * math.cos(gamma))
        entering, leaving = (t1 * omega, t2 * omega / ratio) if by_worm else (t2 * omega / ratio, t1 * omega)
        result["input_power"] = entering / 1000.0
        result["power_loss"] = (entering - leaving) / 1000.0
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Worm gear forces, efficiency and self-locking",
        version="1.0.0",
        summary=(
            "Tangential, axial and radial forces, torques and mesh efficiency of a worm gear with friction, driven by the worm or by "
            "the wheel, with the friction from which the gear is self-locking."
        ),
        keywords=(
            "worm gear efficiency",
            "worm gear self-locking",
            "worm forces",
            "worm wheel torque",
            "back driving",
            "sliding speed worm",
            "worm axial force",
            "蜗杆传动效率",
            "蜗杆自锁",
            "蜗杆受力",
            "蜗轮扭矩",
            "滑动速度",
        ),
        inputs=(
            AXIAL_MODULE,
            WORM_STARTS,
            WHEEL_TEETH,
            positive("worm_diameter", "Reference diameter of the worm.", "mm", "d_1"),
            WORM_PRESSURE,
            Param(
                "friction",
                "Coefficient of friction in the mesh at the sliding speed. It depends on materials, oil, finish and speed, so take it "
                "from the maker or from a test.",
                unit="1",
                symbol="μ",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "driver",
                "Member that drives.",
                kind="choice",
                choices=("worm", "wheel"),
                default="worm",
                default_reason="reduction gear",
            ),
            positive(
                "worm_torque", "Torque on the worm. Give one of the torques or the power.", "N*m", "T_1", required=False
            ),
            positive("wheel_torque", "Torque on the wheel.", "N*m", "T_2", required=False),
            positive("worm_power", "Power at the worm shaft.", "kW", "P_1", required=False),
            positive("worm_speed", "Speed of the worm, for sliding speed and power.", "rpm", "n_1", required=False),
        ),
        outputs=(
            Output("efficiency", "Efficiency of the mesh in the chosen direction.", "percent", "η"),
            Output("efficiency_backward", "Efficiency with the wheel driving; zero if self-locking.", "percent", "η'"),
            Output("worm_torque_result", "Torque on the worm.", "N*m", "T_1"),
            Output("wheel_torque_result", "Torque on the wheel.", "N*m", "T_2"),
            Output("worm_tangential_force", "Tangential force on the worm, axial force on the wheel.", "N", "F_t1"),
            Output("worm_axial_force", "Axial force on the worm, tangential force on the wheel.", "N", "F_x1"),
            Output("radial_force", "Radial force that pushes worm and wheel apart.", "N", "F_r"),
            Output("normal_force", "Force normal to the flank.", "N", "F_n"),
            Output("lead_angle", "Lead angle.", "deg", "γ"),
            Output("friction_angle", "Friction angle in the wedge.", "deg", "ρ'"),
            Output("locking_friction", "Friction from which the gear is self-locking.", "1", "μ_s"),
            Output("sliding_speed", "Sliding speed along the thread.", "m/s", "v_g"),
            Output("input_power", "Power entering.", "kW", "P_in"),
            Output("power_loss", "Power lost in the mesh.", "kW", "P_v"),
            Output("gear_ratio", "Ratio, z_2/z_1.", "1", "i"),
        ),
        formulas=(
            "tan γ = z_1·m/d_1, tan ρ' = μ/cos α_n",
            "worm drives: η = tan γ/tan(γ + ρ'), T_2 = T_1·i·η",
            "wheel drives: η' = tan(γ − ρ')/tan γ, T_1 = T_2·η'/i",
            "F_t1 = 2·T_1/d_1, F_x1 = 2·T_2/(z_2·m)",
            "F_n = √(F_t1² + F_x1²)·cos ρ'/cos α_n, F_r = F_n·sin α_n",
            "self-locking for μ ≥ μ_s = tan γ·cos α_n",
            "v_g = π·n_1·d_1/(60·cos γ), P_v = P_in·(1 − η)",
        ),
        assumptions=(
            "Shafts at right angles, all forces in one point on the reference cylinder, wheel without profile shift.",
            "Only the friction in the mesh is counted.",
        ),
        limitations=(
            "Bearings, seals and churned oil lower the efficiency of the gearbox further.",
            "Self-locking at rest does not mean that a running gear stops by itself.",
        ),
        sources=(
            WEDGE,
            nasa(
                "2.3",
                "Read for the forces without friction, W_t = W_N·cos φ_n·sin λ, W_x = W_N·cos φ_n·cos λ, W_r = W_N·sin φ_n, and "
                "for the remark that lead angles below 5° count as self-locking.",
            ),
        ),
        related=("mechanical/M-4601", "mechanical/M-4604", "mechanical/M-4605", "mechanical/B-54"),
        formula=_formula,
    )
)
