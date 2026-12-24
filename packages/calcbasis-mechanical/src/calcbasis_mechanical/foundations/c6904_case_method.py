"""mechanical/C-6904 — Pile capacity from a hammer blow: Case method (JGJ 106)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import jgj106, positive

CALC_ID = "mechanical/C-6904"
SCOPE = "Follows JGJ 106-2014. The damping factor must come from static load tests or from signal matching on the same site."


def _formula(v, ctx):
    c, area = v["wave_speed"], v["area"]
    modulus = v["density"] * c**2  # kPa
    z = modulus * area / c
    first, second = v["force_1"], v["force_2"]
    down, up = (first + z * v["speed_1"]) / 2.0, (second - z * v["speed_2"]) / 2.0
    j = v["damping_factor"]
    capacity = (1.0 - j) * down + (1.0 + j) * up
    result = {
        "capacity": max(capacity, 0.0),
        "characteristic_capacity": max(capacity, 0.0) / 2.0,
        "total_resistance": down + up,
        "down_wave": down,
        "up_wave": up,
        "impedance": z,
        "elastic_modulus": modulus / 1000.0,
        "travel_time": 2000.0 * v["length"] / c,
        "first_peak_ratio": first / (z * v["speed_1"]),
    }
    if capacity <= 0.0:
        ctx.warn(
            "no_capacity", "The formula gives no capacity: the damping factor or the readings do not fit this pile."
        )
    if not 0.9 <= result["first_peak_ratio"] <= 1.1:
        ctx.warn(
            "peaks_differ",
            "Force and Z·V differ by more than 10 % at the first peak. Find the reason: soil near the top, a change of the section, a bad sensor or a slow blow.",
        )
    if v["load"] is not None:
        result["utilization"] = 200.0 * v["load"] / capacity if capacity > 0.0 else 0.0
        if capacity <= 0.0:
            result.pop("utilization")
        elif 2.0 * v["load"] > capacity * (1.0 + 1e-9):
            ctx.warn("overloaded", "The load is above half of the measured capacity.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile capacity from a hammer blow: Case method (JGJ 106)",
        version="1.0.0",
        summary="Capacity of a pile from force and speed at its head during a blow, at the first peak and one wave trip later, by the Case method of JGJ 106-2014, 9.4.8.",
        keywords=(
            "打一锤测承载力",
            "打一锤测桩的承载力",
            "one hammer blow pile capacity",
            "case method",
            "high strain dynamic test",
            "dynamic load test",
            "pile driving analyzer",
            "PDA",
            "impedance",
            "damping factor",
            "wave speed",
            "高应变",
            "凯司法",
            "动力试桩",
            "桩身阻抗",
            "阻尼系数",
            "单桩承载力检测",
            "JGJ 106",
        ),
        inputs=(
            positive("force_1", "Force at the pile head at the first peak of the speed.", "kN", "F_1"),
            positive("speed_1", "Speed of the pile head at that time.", "m/s", "V_1"),
            Param("force_2", "Force at the pile head 2L/c later. Pressure is positive.", unit="kN", symbol="F_2"),
            Param("speed_2", "Speed of the pile head 2L/c later. Downward is positive.", unit="m/s", symbol="V_2"),
            positive("area", "Area of the section of the pile.", "m**2", "A"),
            positive("density", "Density of the pile material.", "t/m**3", "ρ"),
            positive("wave_speed", "Speed of the wave in the pile.", "m/s", "c"),
            positive("length", "Length of the pile below the sensors.", "m", "L"),
            Param(
                "damping_factor",
                "Case damping factor for the soil at the toe, from tests on the site.",
                unit="1",
                symbol="J_c",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive("load", "Characteristic load on the pile for the check.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Capacity of the pile in the blow.", "kN", "R_c"),
            Output("characteristic_capacity", "Characteristic capacity: half of it.", "kN", "R_a"),
            Output("utilization", "Load over the characteristic capacity.", "percent", "η"),
            Output("total_resistance", "Resistance with damping, for a factor of zero.", "kN", "R_T"),
            Output("down_wave", "Wave that runs down at the first peak.", "kN", "F_d"),
            Output("up_wave", "Wave that runs up one trip later.", "kN", "F_u"),
            Output("impedance", "Impedance of the pile.", "kN*s/m", "Z"),
            Output("elastic_modulus", "Elastic modulus of the pile material.", "MPa", "E"),
            Output("travel_time", "Time for one trip to the toe and back.", "ms", "t_L"),
            Output("first_peak_ratio", "Force over Z·V at the first peak.", "1", "r_F"),
        ),
        formulas=(
            "E = ρ·c², Z = E·A/c",
            "F_d = (F_1 + Z·V_1)/2, F_u = (F_2 − Z·V_2)/2",
            "R_c = (1 − J_c)·F_d + (1 + J_c)·F_u",
            "R_T = F_d + F_u, R_a = 0.5·R_c, η = N_k/R_a",
            "t_L = 2·L/c, r_F = F_1/(Z·V_1)",
        ),
        assumptions=(
            "The section and the material are the same over the whole length.",
            "All damping sits at the toe, and it grows with the speed of the toe.",
            "The soil gives its full resistance at the time 2L/c after the peak.",
        ),
        limitations=(
            SCOPE,
            "For friction piles of small and medium size with an even section only (9.4.8).",
            "When the soil gives its resistance later or earlier, the standard moves the first time or corrects for the rebound.",
            "The factors of one site may not differ by more than 30 % of their mean (9.4.8, item 3).",
            "The blow must move the pile enough. Otherwise the capacity comes out too low.",
            "Force and speed must not be scaled to make the first peaks fit; GB 55003-2021 now has this rule.",
        ),
        sources=(jgj106("9.3.2, 9.4.8 and 9.4.10", "Modulus, Case formula and half of the capacity."),),
        related=(
            "mechanical/C-6901",
            "mechanical/C-6903",
            "mechanical/C-6210",
        ),
        formula=_formula,
    )
)
