"""mechanical/M-2401 — cylindrical interference fit in the elastic range."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._press_fit import GEOMETRY, INTERFERENCE_LOSS, LAME, MATERIAL, effective, friction, joint_pressure, ratios

CALC_ID = "mechanical/M-2401"

STRENGTH = Source(
    title="Slip load and equivalent stress of a pressed joint",
    license_status="own_derivation",
    note="Friction force μ·p·π·d·l against the resultant of the tangential force 2·T/d and the axial force. The "
    "equivalent stress is that of von Mises for plane stress at the hub bore and at the inside of the shaft, "
    "where it is highest.",
)


def _formula(v, ctx):
    big, small = ratios(CALC_ID, v)
    d, length = v["joint_diameter"], v["joint_length"]
    low = effective(CALC_ID, v, "min_interference")
    high = low
    if v["max_interference"] is not None:
        if v["max_interference"] < v["min_interference"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: max_interference is below min_interference.",
                hint="Give the smallest and the largest interference of the fit, for example from mechanical/M-1003.",
            )
        high = effective(CALC_ID, v, "max_interference")
    weak, strong = (joint_pressure(v, big, small, u) for u in (low, high))
    hub_stress = strong * math.sqrt(3.0 + big**4) / (1.0 - big**2)
    shaft_stress = strong if small == 0.0 else 2.0 * strong / (1.0 - small**2)
    out = {
        "min_pressure": weak,
        "max_pressure": strong,
        "hub_hoop_stress": strong * (1.0 + big**2) / (1.0 - big**2),
        "hub_equivalent_stress": hub_stress,
        "shaft_equivalent_stress": shaft_stress,
    }
    torque, axial, mu = v["torque"], v["axial_load"], v["friction_coefficient"]
    if mu is not None:
        slip = mu * weak * math.pi * d * length  # N
        out["axial_capacity"] = slip / 1e3
        out["torque_capacity"] = slip * d / 2e3
        load = math.hypot(2e3 * torque / d, axial * 1e3)
        if load > 0.0:
            out["slip_safety"] = slip / load
            if slip < load:
                ctx.warn(
                    "joint_slips",
                    f"With the smallest interference the joint slips: it holds {slip / load * 100:.0f} % of the load.",
                )
    elif torque > 0.0 or axial > 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a load needs friction_coefficient.",
            hint="Give the friction coefficient of the joint; it depends on the materials, on oil and on the way of "
            "joining.",
        )
    for part, stress in (("hub", hub_stress), ("shaft", shaft_stress)):
        strength = v[f"{part}_yield_strength"]
        if strength is None:
            continue
        out[f"{part}_yield_safety"] = strength / stress
        if stress > strength:
            ctx.warn(
                f"{part}_yields",
                f"With the largest interference the {part} yields ({stress:.4g} MPa against {strength:g} MPa). The "
                "elastic formulas then give too high a pressure.",
            )
    return out


def _interference(name: str, text: str, symbol: str, required: bool) -> Param:
    return Param(
        name, text, unit="um", symbol=symbol, required=required, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


def _yield(name: str, text: str, symbol: str) -> Param:
    return Param(
        name, text, unit="MPa", symbol=symbol, required=False, hard_min=0.0, hard_min_exclusive=True
    )  # fmt: skip


register(
    Calculation(
        id=CALC_ID,
        name="Interference fit: joint pressure, torque capacity and stress",
        version="1.0.0",
        summary=(
            "Joint pressure of a cylindrical press or shrink fit between a hub and a solid or hollow shaft in the "
            "elastic range, the torque and axial force it carries by friction with the smallest interference, and "
            "the stresses in hub and shaft with the largest interference."
        ),
        keywords=(
            "interference fit",
            "press fit",
            "shrink fit",
            "joint pressure",
            "torque capacity",
            "Lamé equations",
            "DIN 7190",
            "GB/T 5371",
            "过盈配合",
            "过盈连接",
            "结合压力",
            "传递扭矩",
            "压装",
            "热装",
        ),
        inputs=(
            *GEOMETRY,
            _interference("min_interference", "Smallest interference of the fit, on the diameter.", "U_min", True),
            _interference(
                "max_interference",
                "Largest interference of the fit, on the diameter; left out, the smallest is used for the stresses.",
                "U_max",
                False,
            ),
            INTERFERENCE_LOSS,
            friction("friction_coefficient", "Friction coefficient against slip (needed for the capacity).", "μ"),
            Param(
                "torque",
                "Torque the joint has to carry.",
                unit="N*m",
                symbol="T",
                default=0.0,
                default_reason="no torque",
                hard_min=0.0,
            ),
            Param(
                "axial_load",
                "Axial force the joint has to carry.",
                unit="kN",
                symbol="F_a",
                default=0.0,
                default_reason="no axial force",
                hard_min=0.0,
            ),
            _yield("hub_yield_strength", "Yield strength of the hub (optional).", "R_h"),
            _yield("shaft_yield_strength", "Yield strength of the shaft (optional).", "R_s"),
            *MATERIAL,
        ),
        outputs=(
            Output("min_pressure", "Joint pressure with the smallest interference.", "MPa", "p_min"),
            Output("max_pressure", "Joint pressure with the largest interference.", "MPa", "p_max"),
            Output("torque_capacity", "Torque at which the joint slips, without axial force.", "N*m", "T_s"),
            Output("axial_capacity", "Axial force at which the joint slips, without torque.", "kN", "F_s"),
            Output("slip_safety", "Safety against slip under torque and axial force together.", "1", "S_R"),
            Output("hub_hoop_stress", "Hoop stress at the hub bore.", "MPa", "σ_t"),
            Output("hub_equivalent_stress", "Equivalent stress at the hub bore.", "MPa", "σ_h"),
            Output("shaft_equivalent_stress", "Equivalent stress in the shaft.", "MPa", "σ_s"),
            Output("hub_yield_safety", "Yield strength of the hub over its stress.", "1", "S_h"),
            Output("shaft_yield_safety", "Yield strength of the shaft over its stress.", "1", "S_s"),
        ),
        formulas=(
            "Q = d/D, q = d_i/d",
            "K = [(1 + Q²)/(1 − Q²) + ν_h]/E_h + [(1 + q²)/(1 − q²) − ν_s]/E_s",
            "p = (U − G)/(d·K)",
            "F_s = μ·p_min·π·d·l, T_s = F_s·d/2",
            "S_R = F_s/√[(2·T/d)² + F_a²]",
            "σ_t = p_max·(1 + Q²)/(1 − Q²)",
            "σ_h = p_max·√(3 + Q⁴)/(1 − Q²)",
            "σ_s = p_max (solid) or 2·p_max/(1 − q²) (hollow)",
        ),
        assumptions=(
            "Hub and shaft are elastic, round and equally long; the pressure is the same everywhere in the joint.",
            "Room temperature and standstill, or the change of the interference is already in the values given.",
        ),
        limitations=(
            "A shaft longer than the hub raises the pressure at the edges of the hub; that peak is not included.",
            "Speed, bending moment and different heating of hub and shaft lower the capacity and are not covered. "
            "For temperature see mechanical/M-1014.",
            "The loss of interference and the friction coefficient have to come from a standard or from tests.",
        ),
        sources=(LAME, STRENGTH),
        related=("mechanical/M-1003", "mechanical/M-1014", "mechanical/M-2404", "mechanical/M-2405"),
        formula=_formula,
    )
)
