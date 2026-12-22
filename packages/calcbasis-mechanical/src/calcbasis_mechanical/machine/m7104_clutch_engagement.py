"""mechanical/M-7104 — slip time, friction work and heat of a clutch engagement."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-7104"

TWO_MASSES = Source(
    title="Two flywheels joined by a slipping clutch",
    license_status="own_derivation",
    note="J_1·dω_1/dt = T_1 − T_c and J_2·dω_2/dt = T_c − T_2 with constant torques. The slip falls evenly to zero, and the "
    "friction work is the clutch torque times the slip angle.",
)


def _formula(v, ctx):
    fast, slow = v["driving_speed"] * math.pi / 30.0, v["driven_speed"] * math.pi / 30.0
    clutch, drive, load = (v[name] * 1.0 for name in ("clutch_torque", "driving_torque", "load_torque"))
    if fast <= slow:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the driving side ({v['driving_speed']:g} rpm) is not faster than the driven side "
            f"({v['driven_speed']:g} rpm).",
            hint="Swap the two sides, or enter the opposite direction of rotation with a minus sign.",
        )
    j_1, j_2 = v["driving_inertia"], v["driven_inertia"]
    slope_1 = 0.0 if j_1 is None else (drive - clutch) / j_1
    slope_2 = (clutch - load) / j_2
    closing = slope_2 - slope_1
    if closing <= 0.0 or clutch <= load:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: with {clutch:g} N·m the clutch keeps slipping; the load of {load:g} N·m is not brought up to speed.",
            hint="Use a clutch torque well above the load torque.",
        )
    slip = fast - slow
    time = slip / closing
    work = clutch * slip * time / 2.0
    common = fast + slope_1 * time
    result = {
        "slip_time": time,
        "friction_work": work / 1000.0,
        "common_speed": common * 30.0 / math.pi,
        "peak_power": clutch * slip / 1000.0,
        "slip_turns": slip * time / 2.0 / (2.0 * math.pi),
        "work_without_load": j_2 * slip**2 / 2000.0 * (1.0 if j_1 is None else j_1 / (j_1 + j_2)),
    }
    if common < 0.0:
        ctx.warn("drive_reversed", "The driving side is pulled backwards before the clutch grips.")
    rate = v["engagements_per_hour"]
    if rate is not None:
        result["mean_heat"] = work * rate / 3600.0 / 1000.0
        if time * rate > 3600.0:
            ctx.warn("no_pause", "The engagements take longer than the time between them.")
    if v["friction_area"] is not None:
        result["work_per_area"] = work / v["friction_area"]
        result["power_per_area"] = clutch * slip / v["friction_area"]
    if v["heated_mass"] is not None:
        result["temperature_rise"] = work / (v["heated_mass"] * v["specific_heat"])
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Clutch engagement time and heat",
        version="1.0.0",
        summary=(
            "Slip time, common speed, friction work and heat when a clutch brings a driven mass up to speed, also when the drive "
            "slows down meanwhile."
        ),
        keywords=(
            "clutch engagement",
            "clutch slip time",
            "friction work",
            "clutch heat",
            "离合器接合",
            "滑摩功",
            "滑摩时间",
            "离合器发热",
        ),
        inputs=(
            positive("clutch_torque", "Friction torque of the slipping clutch.", "N*m", "T_c"),
            Param("driving_speed", "Speed of the driving side before engagement.", unit="rpm", symbol="n_1"),
            Param(
                "driven_speed",
                "Speed of the driven side before engagement; negative if it turns the other way.",
                unit="rpm",
                symbol="n_2",
                default=0.0,
                default_reason="load at rest",
            ),
            positive(
                "driving_inertia",
                "Moment of inertia of the driving side. Leave out if its speed does not drop.",
                "kg*m**2",
                "J_1",
                required=False,
            ),
            positive("driven_inertia", "Moment of inertia of the driven side, at the clutch shaft.", "kg*m**2", "J_2"),
            Param(
                "driving_torque",
                "Torque of the motor during engagement. Only used with driving_inertia.",
                unit="N*m",
                symbol="T_1",
                default=0.0,
                default_reason="drive coasts",
                hard_min=0.0,
            ),
            Param(
                "load_torque",
                "Torque of the load against the motion.",
                unit="N*m",
                symbol="T_2",
                default=0.0,
                default_reason="load without resistance",
                hard_min=0.0,
            ),
            positive("engagements_per_hour", "Number of engagements per hour.", "1/h", "z_h", required=False),
            positive("friction_area", "Area of all friction faces together.", "mm**2", "A", required=False),
            positive("heated_mass", "Mass of the metal parts that take up the heat.", "kg", "m", required=False),
            positive(
                "specific_heat",
                "Specific heat of these parts.",
                "J/(kg*K)",
                "c",
                required=False,
                default=480.0,
                default_reason="steel",
            ),
        ),
        outputs=(
            Output("slip_time", "Time until both sides turn together.", "s", "t_s"),
            Output("friction_work", "Heat produced in one engagement.", "kJ", "W"),
            Output("common_speed", "Speed when the slip ends.", "rpm", "n_s"),
            Output("peak_power", "Friction power at the first moment.", "kW", "P_max"),
            Output("mean_heat", "Mean heat with the given number of engagements.", "kW", "P_m"),
            Output("work_per_area", "Friction work per area.", "J/mm**2", "w_A"),
            Output("power_per_area", "First friction power per area.", "W/mm**2", "p_A"),
            Output(
                "temperature_rise", "Mean temperature rise of the heated mass in one engagement.", "delta_degC", "ΔT"
            ),
            Output("slip_turns", "Turns of slip between the two sides.", "1", "N_s"),
            Output("work_without_load", "Friction work with no outside torques, the least possible.", "kJ", "W_0"),
        ),
        formulas=(
            "Δω = π·(n_1 − n_2)/30",
            "t_s = Δω/[(T_c − T_2)/J_2 + (T_c − T_1)/J_1]",
            "W = T_c·Δω·t_s/2, P_max = T_c·Δω, W_0 = Δω²/2·J_1·J_2/(J_1 + J_2)",
            "n_s = n_1 + 30/π·(T_1 − T_c)/J_1·t_s, N_s = Δω·t_s/(4·π)",
            "P_m = W·z_h, w_A = W/A, p_A = P_max/A, ΔT = W/(m·c)",
        ),
        assumptions=(
            "Constant torques, and the clutch reaches its torque at once.",
            "All heat stays in the heated mass during one engagement.",
        ),
        limitations=(
            "A clutch that closes gently slips longer and produces more heat.",
            "The surface gets much hotter than the mean temperature of the discs.",
            "Allowable values for work and power per area come from the lining maker.",
        ),
        sources=(TWO_MASSES,),
        related=("mechanical/M-7101", "mechanical/M-7206", "mechanical/M-7207"),
        formula=_formula,
    )
)
