"""mechanical/C-8110 — Foundation of a crusher, mill, pump or motor generator (IS 2974 Part 4)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is2974_4, positive
from ._machine import SPEED, angular

CALC_ID = "mechanical/C-8110"
SCOPE = (
    "Follows IS 2974 (Part 4):1979, for speeds up to 1500 rev/min. Use the values of the maker of the machine first."
)
_LOAD = {
    "flat_cone_1650": (240.0, 1.5),
    "flat_cone_2100": (220.0, 8.2),
    "jaw_1200x900": (170.0, 6.0),
    "jaw_1500x1200": (135.0, 9.0),
    "jaw_2100x1500": (100.0, 12.0),
}
_CRUSHER = 5.0


def _formula(v, ctx):
    kind, speed = v["machine"], v["speed"]
    if speed > 1500.0 * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: IS 2974 (Part 4) ends at 1500 rev/min.",
            hint="Faster machines belong to Part 3.",
        )
    omega = angular(speed)
    rotor = v["rotor_mass"]
    result = {}

    def needed(name: str, value: float | None) -> float:
        if value is None:
            raise CalcError(
                "missing_input", f"{CALC_ID}: {kind} needs {name}.", hint="See the description of the input."
            )
        return value

    limit, factor, force = 0.2, _CRUSHER, None
    if kind in _LOAD:
        base_speed, load = _LOAD[kind]
        force = load * 9.80665 * (speed / base_speed) ** 2
    elif kind == "steep_cone":
        force = needed("mass_moment", v["mass_moment"]) * omega**2 / 1000.0
    elif kind in ("hammer_one_way", "hammer_reversible"):
        away = 1.0 if kind == "hammer_one_way" else 2.0
        force = needed("rotor_mass", rotor) * away / 1000.0 * omega**2
        limit = 0.3 if speed <= 300.0 * (1.0 + 1e-9) else 0.1
        result["eccentricity"] = away
    elif kind == "tube_mill":
        long = needed("drum_length", v["drum_length"]) > 2.0 * needed("drum_diameter", v["drum_diameter"]) * (
            1.0 + 1e-9
        )
        force = (0.2 if long else 0.1) * needed("rotor_mass", rotor) * 9.80665
    elif kind == "pump":
        factor = 3.0
        if v["blade_count"] is not None:
            result["pressure_frequency"] = speed * v["blade_count"] / 60.0
    else:
        factor = 2.0
        limit = 0.04 if speed >= 750.0 * (1.0 - 1e-9) else 0.08
        if v["rotor_inertia"] is not None:
            result["torque"] = (
                2.0 * 2.0 * math.pi / 60.0 * v["rotor_inertia"] * needed("speed_change", v["speed_change"])
            )
    if v["common_mat"] == "yes":
        limit *= 1.3
    machine, block = v["machine_mass"], v["foundation_mass"]
    pressure = 9.80665 * (machine + block) / v["base_area"]
    checks = {
        "mass_ratio": block / machine,
        "dead_pressure": pressure,
        "pressure_utilization": 100.0 * pressure / (0.8 * v["allowable_pressure"]),
    }
    if checks["mass_ratio"] < 2.5 * (1.0 - 1e-9):
        ctx.warn(
            "light_block",
            f"The block has {checks['mass_ratio']:.3g} times the mass of the machine. IS 2974 advises at least 2.5 times (5.2.3).",
        )
    if checks["pressure_utilization"] > 100.0 * (1.0 + 1e-9):
        ctx.warn("pressure_too_high", "The pressure from dead load is above 80 % of the allowable pressure (5.5.2).")
    if force is not None:
        result["dynamic_force"] = force
    natural = v["natural_frequency"]
    if natural is not None:
        gap = 100.0 * abs(natural / (speed / 60.0) - 1.0)
        checks["frequency_gap"] = gap
        if gap < 20.0 * (1.0 - 1e-9):
            ctx.warn(
                "near_resonance",
                f"The natural frequency is only {gap:.3g} % away from the speed of the machine. Keep at least 20 % (5.3).",
            )
    if v["amplitude"] is not None:
        use = 100.0 * v["amplitude"] / 1000.0 / limit
        checks["amplitude_utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("amplitude_too_large", f"The vibration is {use:.4g} % of the limit.")
    return (
        result
        | checks
        | {"amplitude_limit": limit * 1000.0, "load_factor": factor, "machine_design_load": factor * machine * 9.80665}
    )


register(
    Calculation(
        id=CALC_ID,
        name="Foundation of a crusher, mill, pump or motor generator (IS 2974 Part 4)",
        version="1.0.0",
        summary="Dynamic force, load factor, allowed vibration and basic checks of the block foundation of a rotary machine of low speed, to IS 2974 (Part 4):1979.",
        keywords=(
            "crusher foundation",
            "jaw crusher",
            "gyratory crusher",
            "hammer crusher",
            "ball mill",
            "tube mill",
            "pump foundation",
            "motor generator",
            "low speed machine",
            "IS 2974",
            "破碎机基础",
            "颚式破碎机",
            "锤式破碎机",
            "球磨机基础",
            "管磨机",
            "低频旋转机器",
            "印度规范",
            "电动发电机组",
        ),
        inputs=(
            Param(
                "machine",
                "Kind of machine. flat_cone: gyratory crusher with a flat cone, by its diameter in mm. jaw: jaw crusher, by its mouth in mm. steep_cone: gyratory crusher with a steep cone. hammer: hammer crusher that turns one way, or both ways or grinds. tube_mill: ball or tube mill. motor_generator: also motor drives.",
                kind="choice",
                choices=(
                    "flat_cone_1650",
                    "flat_cone_2100",
                    "jaw_1200x900",
                    "jaw_1500x1200",
                    "jaw_2100x1500",
                    "steep_cone",
                    "hammer_one_way",
                    "hammer_reversible",
                    "tube_mill",
                    "pump",
                    "motor_generator",
                ),
            ),
            SPEED,
            positive("machine_mass", "Mass of the whole machine.", "t", "m_m"),
            positive("foundation_mass", "Mass of the foundation block.", "t", "m_f"),
            positive("base_area", "Area of the base.", "m**2", "A"),
            positive("allowable_pressure", "Allowable bearing pressure for static load.", "kPa", "p_a"),
            positive(
                "rotor_mass",
                "Hammer crusher: mass of the rotor. Tube mill: mass of the mill without balls and stone.",
                "t",
                "m_r",
                False,
            ),
            positive(
                "mass_moment", "Steep cone: unbalanced mass times radius, m_1·r_1 − m_2·r_2.", "kg*m", "S_u", False
            ),
            positive("drum_length", "Length of the drum of a mill.", "m", "L_d", False),
            positive("drum_diameter", "Diameter of the drum of a mill.", "m", "D_d", False),
            Param(
                "blade_count",
                "Number of blades of the pump wheel.",
                unit="1",
                symbol="N_b",
                whole=True,
                hard_min=1.0,
                required=False,
            ),
            positive("rotor_inertia", "Motor generator: mass moment of inertia of the rotor.", "t*m**2", "I_r", False),
            positive(
                "speed_change",
                "Motor generator: change of the speed per second, in rev/min. Makers give 2.8 to 10.4.",
                "rpm/s",
                "α_n",
                False,
            ),
            positive(
                "natural_frequency",
                "Natural frequency of the foundation that is closest to the speed.",
                "Hz",
                "f_n",
                False,
            ),
            positive("amplitude", "Calculated vibration of the top edge, for example from C-8109.", "um", "a", False),
            Param(
                "common_mat",
                "Do several equal machines stand on one common mat, and was each part calculated alone?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the lower limit",
            ),
        ),
        outputs=(
            Output("dynamic_force", "Amplitude of the dynamic force.", "kN", "P_o"),
            Output("amplitude_limit", "Allowed vibration.", "um", "a_lim"),
            Output("amplitude_utilization", "Vibration over the limit.", "percent", "η_a"),
            Output(
                "load_factor",
                "Factor on the weight of the machine for the design of parts of the foundation.",
                "1",
                "k_d",
            ),
            Output("machine_design_load", "Weight of the machine with this factor.", "kN", "W_d"),
            Output("mass_ratio", "Mass of the foundation over that of the machine.", "1", "r_m"),
            Output("dead_pressure", "Pressure below the base from dead load.", "kPa", "p"),
            Output("pressure_utilization", "Pressure over 80 % of the allowable one.", "percent", "η_p"),
            Output("frequency_gap", "Distance of the natural frequency from the speed.", "percent", "δ_f"),
            Output("eccentricity", "Eccentricity of the rotor from wear.", "mm", "e_r"),
            Output("pressure_frequency", "Frequency of the pressure waves of the pump.", "Hz", "f_p"),
            Output("torque", "Torque on the foundation with the dynamic factor 2.", "kN*m", "M_t"),
        ),
        formulas=(
            "flat cone and jaw crushers: P_o = P_t·(n/n_t)², P_t and n_t from the table of 6.2.1.1",
            "steep cone: P_o = S_u·ω², ω = 2·π·n/60",
            "hammer crushers: P_o = m_r·e_r·ω², e_r = 1 mm one way, 2 mm reversible",
            "tube mill: P_o = 0.1·m_r·g for L_d ≤ 2·D_d, else 0.2·m_r·g",
            "pump: f_p = N_b·n/60",
            "motor generator: M_t = 2·(2·π/60)·I_r·α_n",
            "W_d = k_d·m_m·g, k_d = 5 crushers and mills, 3 pumps, 2 motor generators",
            "r_m = m_f/m_m ≥ 2.5, p = (m_m + m_f)·g/A ≤ 0.8·p_a",
            "δ_f = |60·f_n/n − 1| ≥ 20 %",
        ),
        assumptions=(
            "Allowed vibration: 0.2 mm in general; hammer crushers 0.3 mm up to 300 rev/min, else 0.1 mm; motor generators 0.04 mm from 750 rev/min, else 0.08 mm, the lower values of the ranges.",
            "A common mat raises the limit by 30 %.",
        ),
        limitations=(
            SCOPE,
            "The force of a crusher acts where Note 3 of the table says: at the main shaft of a jaw crusher in its direction of motion.",
            "A flat cone crusher of 1200 mm at 270 rev/min has no force that counts. For sizes between those of the table interpolate by hand.",
            "Hammer crushers also need a check for the loss of one hammer. Take that force from the maker.",
            "A tube mill needs no vibration analysis; use the force for the soil pressure.",
            "Table and clauses are those of 1979. Newer machines may run faster; the force grows with the square of the speed.",
        ),
        sources=(
            is2974_4(
                "5.2 to 5.5 and 6.2",
                "Mass, frequency distance, amplitudes, pressures, loads of crushers, mills, pumps and motor generators.",
            ),
        ),
        related=(
            "mechanical/C-8405",
            "mechanical/C-8108",
            "mechanical/C-8109",
            "mechanical/C-8116",
        ),
        formula=_formula,
    )
)
