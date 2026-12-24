"""mechanical/C-8208 — Unbalance and short circuit forces of a turbine-generator (IS 2974 Part 3)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import is2974_3, positive

CALC_ID = "mechanical/C-8208"
SCOPE = "Follows IS 2974 (Part 3):1992, clause 9 and Annexes B and C."
NEXT_GRADE = {"G1": 2.5, "G2.5": 6.3, "G6.3": 16.0}


def torque_factor(time: float, circle: float) -> float:
    """Torque after a short circuit over the normal torque."""
    fade = math.exp(-time / 0.4)
    return 10.0 * fade * math.sin(circle * time) - 5.0 * fade * math.sin(2.0 * circle * time) + math.exp(-time / 0.15)


def _formula(v, ctx):
    turn = v["speed"] * 2.0 * math.pi / 60.0
    grade = NEXT_GRADE[v["balance_grade"]]
    result = {"operating_frequency": v["speed"] / 60.0, "design_grade": grade, "eccentricity": 1000.0 * grade / turn}
    if v["rotor_mass"] is not None:
        force = v["rotor_mass"] * grade / 1000.0 * turn / 1000.0
        result |= {"unbalance_force": force, "design_force": v["fatigue_factor"] * force}
    if v["generator_power"] is not None:
        normal = v["generator_power"] / turn
        circle = 2.0 * math.pi * v["mains_frequency"]
        period = 1.0 / v["mains_frequency"]
        steps = [period * n / 2000.0 for n in range(3001)]
        values = [torque_factor(t, circle) for t in steps]
        spots = []
        for sign in (1.0, -1.0):
            near = max(range(len(steps)), key=lambda n: sign * values[n])
            low, high = steps[max(near - 1, 0)], steps[min(near + 1, len(steps) - 1)]
            for _ in range(80):
                left, right = low + (high - low) / 3.0, high - (high - low) / 3.0
                if sign * torque_factor(left, circle) < sign * torque_factor(right, circle):
                    low = left
                else:
                    high = right
            spots.append((low + high) / 2.0)
        peaks = [torque_factor(t, circle) for t in spots]
        largest = max(abs(p) for p in peaks) * normal
        result |= {"normal_torque": normal, "short_circuit_torque": largest, "torque_ratio": largest / normal}
        if v["seat_distance"] is not None:
            result["seat_force"] = largest / v["seat_distance"]
    if v["frequencies"]:
        speed = v["speed"] / 60.0
        ratios = [row["frequency"] / speed for row in v["frequencies"]]
        near = min(ratios, key=lambda r: abs(r - 1.0))
        result |= {"nearest_ratio": near, "highest_ratio": max(ratios)}
        if 0.8 * (1.0 + 1e-12) < near < 1.2 * (1.0 - 1e-12):
            ctx.warn(
                "resonance_near",
                f"A natural frequency is {near:.4g} times the operating frequency. IS 2974 asks for less than 0.8 or more than 1.2.",
            )
        elif 0.5 * (1.0 + 1e-12) < near < 1.5 * (1.0 - 1e-12):
            ctx.warn(
                "margin_below_preferred", "IS 2974 allows this distance but prefers 50 % from the operating frequency."
            )
        if max(ratios) < 1.1 * (1.0 - 1e-12):
            ctx.warn(
                "more_modes_needed",
                "The highest computed frequency must be at least 1.1 times the operating frequency. Compute more modes.",
            )
    if v["soil_pressure"] is not None and v["allowed_pressure"] is not None:
        use = 100.0 * v["soil_pressure"] / (0.8 * v["allowed_pressure"])
        result["soil_utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("soil_overloaded", f"The soil pressure is {use:.4g} % of 0.8 times the allowed pressure.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Unbalance and short circuit forces of a turbine-generator (IS 2974 Part 3)",
        version="1.0.0",
        summary="Unbalance force of a turbine or generator rotor from its balance grade, torque of a short circuit at the generator, and the rules for the natural frequencies of the foundation.",
        keywords=(
            "汽轮机转子 扰力",
            "turbine rotor shakes its foundation",
            "turbine generator",
            "turbo generator",
            "turbine foundation",
            "unbalance force",
            "balance grade",
            "G2.5",
            "G6.3",
            "short circuit torque",
            "natural frequency",
            "high tuned",
            "low tuned",
            "汽轮发电机基础",
            "汽轮发电机",
            "不平衡力",
            "平衡等级",
            "短路力矩",
            "自振频率",
            "扰力",
            "IS 2974",
        ),
        inputs=(
            positive("speed", "Operating speed.", "rpm", "n"),
            Param(
                "balance_grade",
                "Balance grade of the rotor. The force uses the next coarser grade, as Annex C does.",
                kind="choice",
                choices=("G1", "G2.5", "G6.3"),
                default="G2.5",
                default_reason="grade of turbine generators in Annex C",
            ),
            positive("rotor_mass", "Mass of the rotor.", "kg", "m_r", False),
            positive(
                "fatigue_factor",
                "Factor on the unbalance force for the strength of the foundation.",
                "1",
                "k_f",
                default=2.0,
                default_reason="value of IS 2974 Part 3, 12.3",
            ),
            positive(
                "generator_power", "Power of the generator, for the torque of a short circuit.", "kW", "P_g", False
            ),
            positive(
                "mains_frequency", "Frequency of the mains.", "Hz", "f_e", default=50.0, default_reason="mains of 50 Hz"
            ),
            positive(
                "seat_distance",
                "Distance between the two rows of generator supports, to turn the torque into a pair of forces.",
                "m",
                "b_g",
                False,
            ),
            Param(
                "frequencies",
                "Natural frequencies of the foundation with the machine.",
                kind="table",
                min_rows=1,
                max_rows=200,
                required=False,
                fields=(
                    Param(
                        "frequency",
                        "Natural frequency.",
                        unit="Hz",
                        symbol="f_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            positive("soil_pressure", "Largest pressure on the soil, or load of a pile.", "kPa", "p_max", False),
            positive(
                "allowed_pressure",
                "Net allowed pressure of the soil, or safe load of a pile in the same way.",
                "kPa",
                "q_a",
                False,
            ),
        ),
        outputs=(
            Output("operating_frequency", "Operating frequency.", "Hz", "f_m"),
            Output("design_grade", "Balance grade for the foundation.", "mm/s", "G_d"),
            Output("eccentricity", "Eccentricity of the rotor mass.", "um", "e"),
            Output("unbalance_force", "Amplitude of the unbalance force.", "kN", "F_u"),
            Output("design_force", "Unbalance force with the fatigue factor.", "kN", "F_d"),
            Output("normal_torque", "Torque at normal power.", "kN*m", "T_n"),
            Output("short_circuit_torque", "Largest torque after a short circuit.", "kN*m", "M_max"),
            Output("torque_ratio", "Largest torque over the normal torque.", "1", "r_T"),
            Output("seat_force", "Force up and down on the two rows of supports.", "kN", "F_s"),
            Output(
                "nearest_ratio",
                "Natural frequency nearest to the operating frequency, over the operating frequency.",
                "1",
                "r_n",
            ),
            Output("highest_ratio", "Highest given frequency over the operating frequency.", "1", "r_h"),
            Output("soil_utilization", "Pressure over 0.8 times the allowed pressure.", "percent", "η"),
        ),
        formulas=(
            "e = G_d/ω",
            "F_u = m_r·e·ω²",
            "F_d = k_f·F_u",
            "M(t) = T_n·(10·e^(−t/0.4)·sin(ω_e·t) − 5·e^(−t/0.4)·sin(2·ω_e·t) + e^(−t/0.15))",
            "r_n < 0.8 or r_n > 1.2",
        ),
        assumptions=(
            "The rotor is balanced to the given grade, and the foundation takes the next coarser one.",
            "The torque holds for a short circuit between two lines or from line to ground at the generator, with the coefficients of Annex B for missing data of the maker.",
        ),
        limitations=(
            SCOPE,
            "Forces of the maker come first. These rules are for missing data.",
            "The static use of the peak torque is on the safe side for a stiff foundation. A dynamic analysis gives less.",
            "The loss of a turbine blade needs the data of the maker.",
        ),
        sources=(
            is2974_3("9.2 and 9.3", "Distance of the natural frequencies and forced vibration."),
            is2974_3("Annex B and C", "Short circuit torque and unbalance force."),
            is2974_3("11.1 and 12.3", "Pressure on the soil and fatigue factor."),
        ),
        related=(
            "mechanical/C-8202",
            "mechanical/C-8203",
            "mechanical/C-8204",
            "mechanical/C-8209",
            "mechanical/C-8115",
        ),
        formula=_formula,
    )
)
