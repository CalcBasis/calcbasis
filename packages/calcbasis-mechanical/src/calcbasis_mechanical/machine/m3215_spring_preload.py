"""mechanical/M-3215 — bearing pair that springs hold under constant preload."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-3215"
SPRING = Source(
    title="Shaft between a fixed bearing and a bearing that springs push",
    license_status="own_derivation",
    note="The springs are much softer than the bearings, so their force hardly changes when the shaft is loaded: bearing B always carries the spring force, bearing A the spring force plus "
    "the load of the shaft. Friction of the pushed ring in its seat takes part of the force.",
)
HALF_LOADED = Source(
    title="Axial force that keeps half of the balls loaded",
    license_status="own_derivation",
    note="With the ball loads in proportion to cos ψ to the power 1.5 over half of the ring, the axial force is tan α times the ratio of the sums of cos^1.5 and cos^2.5, which is "
    "Γ(1.25)·Γ(2.25)/Γ(1.75)² = 1.216.",
)
HALF = math.gamma(1.25) * math.gamma(2.25) / math.gamma(1.75) ** 2


def _formula(v, ctx):
    rate = v["spring_count"] * v["spring_rate"]
    preload = rate * v["compression"]
    growth = 0.0
    if v["temperature_difference"] != 0.0:
        need(CALC_ID, v, "a temperature difference", "bearing_distance")
        growth = v["expansion_coefficient"] * v["temperature_difference"] * v["bearing_distance"]
    if v["spring_position"] == "between":
        growth = -growth  # a longer shaft takes the outer rings apart
    slack = rate * v["length_tolerance"]
    low, high = preload + rate * min(growth, 0.0) - slack, preload + rate * max(growth, 0.0) + slack
    rub = v["housing_friction"] * v["radial_load_b"]
    shake = v["shaft_mass"] * v["axial_acceleration"]
    axial = v["axial_load"]
    out = {
        "preload": preload,
        "lowest_preload": max(low, 0.0),
        "highest_preload": high,
        "thermal_change": rate * growth,
        "load_a": max(preload + axial, 0.0),
        "load_b": preload,
        "lowest_load_a": max(low + axial - shake, 0.0),
        "highest_load_a": max(high + axial + shake, 0.0),
        "lowest_load_b": max(low - rub, 0.0),
        "highest_load_b": high + rub,
        "lift_off_force": max(low - shake, 0.0),
        "total_rate": rate,
        "needed_a": 0.0,
        "needed_b": 0.0,
    }
    if v["radial_load_a"] > 0.0 or v["radial_load_b"] > 0.0:
        need(CALC_ID, v, "radial loads", "contact_angle")
        slope = HALF * math.tan(math.radians(v["contact_angle"]))
        out["needed_a"], out["needed_b"] = slope * v["radial_load_a"], slope * v["radial_load_b"]
    out["needed_preload"] = max(out["needed_a"] - axial + shake, out["needed_b"] + rub, shake - axial, 0.0)
    out["needed_compression"] = (out["needed_preload"] + preload - low) / rate
    if low + axial - shake <= 0.0:
        ctx.warn(
            "bearing_a_free",
            "The outside force is larger than the springs. The shaft leaves bearing A and moves against the springs.",
        )
    elif low + axial - shake < out["needed_a"] * (1.0 - 1e-9) or low - rub < out["needed_b"] * (1.0 - 1e-9):
        ctx.warn(
            "few_balls_loaded",
            "In the worst case less than half of the balls carry in one bearing. It can get noisy and skid.",
        )
    if low <= 0.0:
        ctx.warn("springs_loose", "With tolerance and heat the springs can lose their whole force.")
    return out


def _zero(name: str, text: str, unit: str, symbol: str, reason: str, **more) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, default=0.0, default_reason=reason, **more)


register(
    Calculation(
        id=CALC_ID,
        name="Spring preload of a bearing pair",
        version="1.0.0",
        summary="Loads of two bearings that springs hold under constant preload, the change by heat and tolerances, the force that lifts the shaft off and the preload needed.",
        keywords=(
            "spring preload bearing",
            "constant pressure preload",
            "wave washer preload",
            "spring loaded bearing",
            "spindle bearing spring preload",
            "motor bearing preload spring",
            "定压预紧",
            "弹簧预紧轴承",
            "轴承弹簧预紧力",
            "波形垫圈预紧",
        ),
        inputs=(
            positive("spring_rate", "Rate of one spring.", "N/mm", "c_s"),
            Param(
                "spring_count",
                "Springs that press side by side.",
                symbol="z_s",
                whole=True,
                default=1,
                default_reason="one wave spring",
                hard_min=1,
                hard_max=100,
            ),
            positive("compression", "Compression of the springs after assembly.", "mm", "s"),
            _zero(
                "length_tolerance",
                "Tolerance of the compression, plus and minus.",
                "mm",
                "t_s",
                "exact length",
                hard_min=0.0,
            ),
            _zero(
                "axial_load",
                "Axial force on the shaft, positive towards the fixed bearing A.",
                "N",
                "F_ax",
                "no outside force",
            ),
            _zero("radial_load_a", "Radial load of bearing A.", "N", "F_rA", "no radial load", hard_min=0.0),
            _zero(
                "radial_load_b",
                "Radial load of bearing B, the one the springs push.",
                "N",
                "F_rB",
                "no radial load",
                hard_min=0.0,
            ),
            Param(
                "contact_angle",
                "Contact angle of the ball bearings.",
                unit="deg",
                symbol="α",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
            Param(
                "housing_friction",
                "Friction coefficient of the pushed ring in its seat.",
                symbol="μ_h",
                default=0.15,
                default_reason="oiled steel",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "spring_position",
                "outside: the springs push the outer ring of B from the end cover towards A; between: they stand between the outer rings and push them apart.",
                kind="choice",
                choices=("outside", "between"),
                default="outside",
                default_reason="the usual electric motor",
            ),
            optional("bearing_distance", "Distance of the bearings.", "mm", "l"),
            _zero(
                "temperature_difference",
                "Temperature of the shaft over that of the housing.",
                "delta_degC",
                "Δ T",
                "same temperature",
            ),
            Param(
                "expansion_coefficient",
                "Thermal expansion of shaft and housing.",
                unit="1/K",
                symbol="α_T",
                default=12e-6,
                default_reason="steel",
                hard_min=0.0,
            ),
            _zero("shaft_mass", "Mass of the shaft with all parts on it.", "kg", "m", "no shaking", hard_min=0.0),
            _zero(
                "axial_acceleration",
                "Largest axial acceleration from shaking.",
                "m/s**2",
                "a",
                "no shaking",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("preload", "Force of the springs.", "N", "F_0"),
            Output("lowest_preload", "Lowest spring force with tolerance and heat.", "N", "F_min"),
            Output("highest_preload", "Highest spring force with tolerance and heat.", "N", "F_max"),
            Output("thermal_change", "Change of the spring force by heat.", "N", "Δ F"),
            Output("load_a", "Axial load of bearing A.", "N", "F_A"),
            Output("load_b", "Axial load of bearing B.", "N", "F_B"),
            Output("lowest_load_a", "Lowest axial load of bearing A.", "N", "F_A1"),
            Output("highest_load_a", "Highest axial load of bearing A.", "N", "F_A2"),
            Output("lowest_load_b", "Lowest axial load of bearing B.", "N", "F_B1"),
            Output("highest_load_b", "Highest axial load of bearing B.", "N", "F_B2"),
            Output("needed_a", "Axial load of A that keeps half of its balls loaded.", "N", "F_nA"),
            Output("needed_b", "The same for bearing B.", "N", "F_nB"),
            Output("needed_preload", "Spring force that is always enough.", "N", "F_n"),
            Output("needed_compression", "Compression for this force with tolerance and heat.", "mm", "s_n"),
            Output("lift_off_force", "Force away from A that frees bearing A.", "N", "F_L"),
            Output("total_rate", "Rate of all springs.", "N/mm", "c"),
        ),
        formulas=(
            "c = z_s·c_s, F_0 = c·s, ΔF = ±c·α_T·ΔT·l, + for springs outside",
            "F_min = F_0 + min(ΔF, 0) − c·t_s, F_max = F_0 + max(ΔF, 0) + c·t_s",
            "F_A = F_0 + F_ax, F_B = F_0, F_L = F_min − m·a",
            "F_A1 = F_min + F_ax − m·a, F_A2 = F_max + F_ax + m·a",
            "F_B1 = F_min − μ_h·F_rB, F_B2 = F_max + μ_h·F_rB",
            "F_nA = 1.216·F_rA·tan α, F_nB = 1.216·F_rB·tan α",
            "F_n = max(F_nA − F_ax + m·a, F_nB + μ_h·F_rB, m·a − F_ax), s_n = (F_n + F_0 − F_min)/c",
        ),
        assumptions=(
            "The springs are much softer than the bearings, so the travel of the shaft does not change their force.",
            "The outer ring of bearing B can slide in its seat, and the inner rings sit firmly on the shaft.",
            "Shaft and housing have the same expansion coefficient; for others, give the temperature difference that has the same effect.",
        ),
        limitations=(
            "The preload that bearing makers advise against noise and skidding at high speed is not contained; compare with their catalogue.",
            "The rule of half of the balls holds for ball bearings with a constant contact angle.",
            "A spring preload does not make the shaft stiffer against forces away from bearing A.",
        ),
        sources=(SPRING, HALF_LOADED),
        related=("mechanical/M-3214", "mechanical/M-5409", "mechanical/M-3101"),
        formula=_formula,
    )
)
