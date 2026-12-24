"""mechanical/C-8306 — Foundation of a press, jolter or crusher: vibration and dynamic force (IS 2974-5)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is2974_5, positive, statics

CALC_ID = "mechanical/C-8306"
SCOPE = "Follows IS 2974 (Part 5):1987. Hammers have their own part (C-8305)."
GRAVITY = 9.80665


def magnification(pulse: str, ratio: float) -> float:
    """Largest displacement of a mass on a spring over the static one, for a pulse of ratio natural periods."""
    if pulse == "rectangular":
        return 2.0 if ratio >= 0.5 else 2.0 * math.sin(math.pi * ratio)
    w = 2.0 * math.pi * ratio
    if pulse == "triangular":
        # load falls from its peak to zero; w is the angle of the natural vibration at the end of the pulse
        peak = 2.0 * math.atan(w)
        if peak <= w:
            return 1.0 - math.cos(peak) - peak / w + math.sin(peak) / w
        x = math.sin(w) / w - math.cos(w)
        y = math.sin(w) + (math.cos(w) - 1.0) / w
        return math.hypot(x, y)
    if abs(ratio - 0.5) < 1e-6:
        return math.pi / 2.0
    share = 1.0 / (2.0 * ratio)
    after = 2.0 * share * math.cos(math.pi * ratio) / (share**2 - 1.0)
    best = abs(after)
    count = 1
    while ratio > 0.5 and count <= ratio + 0.5:
        angle = 2.0 * math.pi * count / (1.0 + share)
        if angle <= w:
            best = max(best, abs((math.sin(share * angle) - share * math.sin(angle)) / (1.0 - share**2)))
        count += 1
    return best


def _formula(v, ctx):
    method = v["method"]
    needs = {
        "repeated_blows": ("stiffness", "mass", "blow_rate"),
        "single_blow": ("stiffness", "mass", "peak_force", "pulse", "pulse_time"),
        "press_on_columns": (
            "peak_force",
            "machine_weight",
            "column_height",
            "column_area",
            "column_modulus",
            "stroke",
            "blow_rate",
        ),
    }[method]
    lacking = [n for n in needs if v[n] is None]
    if lacking:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {method} needs {', '.join(lacking)}.", hint="See the choice for method."
        )
    result = {}
    if method == "press_on_columns":
        short = v["machine_weight"] * v["column_height"] / (1000.0 * v["column_modulus"] * v["column_area"])
        speed = 2.0 * math.pi * v["blow_rate"] / 60.0 * v["stroke"]
        factor = speed / math.sqrt(GRAVITY * short)
        force = v["fatigue_factor"] * factor * v["peak_force"]
        result = {"dynamic_force": force, "dynamic_factor": factor}
    else:
        natural = math.sqrt(v["stiffness"] / v["mass"])
        period = 2.0 * math.pi / natural
        result["natural_frequency"] = 1.0 / period
        if method == "repeated_blows":
            momentum = v["impulse"]
            if momentum is None:
                if v["falling_weight"] is None or v["impact_speed"] is None:
                    raise CalcError(
                        "missing_input",
                        f"{CALC_ID}: give impulse, or falling_weight and impact_speed.",
                        hint="The momentum of one blow is weight/g times speed.",
                    )
                momentum = v["falling_weight"] / GRAVITY * v["impact_speed"]
            turns = 60.0 / v["blow_rate"] / period
            wave = abs(math.sin(math.pi * turns))
            if wave < 1e-3:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the natural frequency is {turns:.4g} times the rate of the blows. Every blow adds to the last one.",
                    hint="Change the mass or the stiffness.",
                )
            size = momentum / (2.0 * math.sqrt(v["stiffness"] * v["mass"]) * wave)
            force = v["fatigue_factor"] * v["stiffness"] * size
            result |= {"displacement": 1000.0 * size, "frequency_ratio": turns}
            if 0.7 * (1.0 + 1e-9) < turns < 1.5 * (1.0 - 1e-9):
                ctx.warn(
                    "near_resonance",
                    "The natural frequency should be below 0.7 or above 1.5 times the rate of the blows.",
                )
            elif turns > 1.5 and abs(turns - round(turns)) < 0.1:
                ctx.warn(
                    "multiple_of_rate", "The natural frequency is close to a whole multiple of the rate of the blows."
                )
        else:
            ratio = v["pulse_time"] / 1000.0 / period
            factor = magnification(v["pulse"], ratio)
            force = v["fatigue_factor"] * factor * v["peak_force"]
            result |= {
                "dynamic_factor": factor,
                "pulse_ratio": ratio,
                "displacement": 1000.0 * factor * v["peak_force"] / v["stiffness"],
            }
        result["dynamic_force"] = force
    if v["base_area"] is not None:
        if v["total_weight"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the ground pressure needs total_weight.",
                hint="Weight of machine, foundation and soil on it.",
            )
        pressure = (v["total_weight"] + force) / v["base_area"]
        result["ground_pressure"] = pressure
        if v["allowed_pressure"] is not None:
            use = 100.0 * pressure / (0.8 * v["allowed_pressure"])
            result["utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    "pressure_too_high",
                    f"The ground pressure is {use:.4g} % of the limit, which is 80 % of the allowable pressure for static load.",
                )
    limit = v["allowed_displacement"]
    if limit is not None and "displacement" in result and result["displacement"] > limit * (1.0 + 1e-9):
        ctx.warn("vibration_too_large", f"The displacement is {result['displacement']:.4g} mm, above {limit:.4g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Foundation of a press, jolter or crusher: vibration and dynamic force (IS 2974-5)",
        version="1.0.0",
        summary="Vibration of the foundation of an impact machine under repeated short blows, the dynamic force of one longer blow by its shape and length, or the dynamic factor of a press on columns, to IS 2974 (Part 5):1987, 4.2 to 4.5.",
        keywords=(
            "冲床 基础",
            "冲床下面的基础",
            "block below a stamping press",
            "impact machine",
            "press foundation",
            "stamping press",
            "jolter",
            "drop crusher",
            "pig breaker",
            "repeated blows",
            "pulse",
            "dynamic magnification",
            "shock spectrum",
            "冲击机器基础",
            "压力机基础",
            "振实台",
            "冲压机",
            "落锤破碎",
            "动力放大系数",
            "冲击荷载",
            "脉冲",
            "IS 2974",
        ),
        inputs=(
            Param(
                "method",
                "repeated_blows: very short blows that follow each other. single_blow: one longer blow with a known shape. press_on_columns: a press with anchor columns on hard rock, without a record of the force.",
                kind="choice",
                choices=("repeated_blows", "single_blow", "press_on_columns"),
            ),
            positive(
                "stiffness", "Vertical stiffness of the ground or of the pads below the foundation.", "kN/m", "k", False
            ),
            positive("mass", "Mass of machine and foundation.", "t", "m", False),
            positive("blow_rate", "Blows or strokes per minute.", "rpm", "n_m", False),
            positive("impulse", "Momentum of one blow.", "kN*s", "I", False),
            positive("falling_weight", "Falling weight, if the momentum is not known.", "kN", "W_0", False),
            positive("impact_speed", "Speed of the falling weight at the blow.", "m/s", "v_0", False),
            positive("peak_force", "Largest force of the machine in one blow.", "kN", "P_d", False),
            Param(
                "pulse",
                "Shape of the force over time. triangular starts at its peak and falls to zero.",
                kind="choice",
                choices=("rectangular", "half_sine", "triangular"),
                required=False,
            ),
            positive("pulse_time", "Duration of the blow.", "ms", "t_1", False),
            positive("machine_weight", "Weight of the machine without the cross head.", "kN", "W", False),
            positive("column_height", "Height of the anchor columns.", "m", "h", False),
            positive("column_area", "Section area of all anchor columns.", "m**2", "A", False),
            positive("column_modulus", "Elastic modulus of the columns.", "MPa", "E", False),
            positive("stroke", "Stroke of the cross head.", "m", "S", False),
            Param(
                "fatigue_factor",
                "Fatigue factor on the dynamic force.",
                unit="1",
                symbol="ξ",
                hard_min=1.0,
                hard_max=4.0,
                default=2.0,
                default_reason="value of the standard for normal machines",
            ),
            positive("total_weight", "Weight of machine, foundation and soil on it.", "kN", "G", False),
            positive("base_area", "Area of the base.", "m**2", "A_b", False),
            positive("allowed_pressure", "Allowable pressure of the ground for static load.", "kPa", "q_a", False),
            positive("allowed_displacement", "Allowed vibration displacement.", "mm", "[A]", False),
        ),
        outputs=(
            Output("dynamic_force", "Dynamic force for the design, with the fatigue factor.", "kN", "F_d"),
            Output("displacement", "Vibration displacement of the foundation.", "mm", "A_z"),
            Output("dynamic_factor", "Dynamic factor on the peak force.", "1", "η"),
            Output("natural_frequency", "Natural frequency of the foundation.", "Hz", "f_n"),
            Output("frequency_ratio", "Natural frequency over the rate of the blows.", "1", "r_f"),
            Output("pulse_ratio", "Duration of the blow over the natural period.", "1", "t_1/T"),
            Output("ground_pressure", "Ground pressure with the dynamic force.", "kPa", "p"),
            Output("utilization", "Ground pressure over 80 % of the allowable one.", "percent", "r_p"),
        ),
        formulas=(
            "T = 2·π·√(m/k), T_1 = 60/n_m",
            "I = W_0/g·v_0",
            "repeated blows: A_z = I/(2·√(k·m)·|sin(π·T_1/T)|), F_d = ξ·k·A_z",
            "one blow: η = largest value of the response of a mass on a spring to the pulse",
            "A_z = η·P_d/k, F_d = ξ·η·P_d",
            "press on columns: η = V/√(g·δ), V = 2·π·n_m/60·S, δ = W·h/(E·A)",
            "p = (G + F_d)/A_b",
        ),
        assumptions=(
            "The foundation is a rigid block on a spring without damping. The dynamic factor is calculated and agrees with Figure 1 of the standard.",
            "The short form of the standard for the falling weight prints the same letter W above and below the line. The momentum of the falling weight and the mass of the whole foundation are used here.",
            "The standard gives the force only for one blow. For repeated blows the spring force with the same fatigue factor is used.",
            "For a crank press the true speed at the middle of the stroke is half of 2·π·f·S. The formula of the standard is kept.",
        ),
        limitations=(
            SCOPE,
            "Machine and foundation should have their centres on one vertical line.",
            "The concrete needs at least 25 kg of steel in each cubic metre, bars of 12 mm or more, 200 mm apart or less.",
            "For large eccentric presses the standard also asks for a moment of five times the normal torque and five times the centrifugal force at the fly wheel.",
            "Natural frequency and stiffness of the ground come from C-8001 and C-8002.",
        ),
        sources=(
            is2974_5("4.2.3, 4.3, 4.4, 4.5 and Figure 1", "Repeated blows, one long blow, presses on columns."),
            statics,
        ),
        related=(
            "mechanical/C-8305",
            "mechanical/C-8307",
            "mechanical/C-8303",
        ),
        formula=_formula,
    )
)
