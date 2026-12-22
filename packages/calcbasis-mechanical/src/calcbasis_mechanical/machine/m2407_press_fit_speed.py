"""mechanical/M-2407 — interference fit at speed and at temperature."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._press_fit import GEOMETRY, INTERFERENCE_LOSS, LAME, MATERIAL, effective, friction, joint_pressure, ratios

CALC_ID = "mechanical/M-2407"
SPIN = Source(
    title="Growth of a spinning hub and shaft (plane stress)",
    license_status="own_derivation",
    note="From the equilibrium of a spinning ring with free edges at the radii a < b: hoop stress at the inside "
    "ρ·ω²/4·[(3 + ν)·b² + (1 − ν)·a²], at the outside ρ·ω²/4·[(3 + ν)·a² + (1 − ν)·b²]. Stress over modulus times diameter is "
    "the growth. Growth from speed, from heat and from the joint pressure add up.",
)


def _density(name: str, text: str, symbol: str) -> Param:
    return Param(
        name,
        text,
        unit="kg/m**3",
        symbol=symbol,
        default=7850.0,
        default_reason="steel",
        hard_min=0.0,
        hard_min_exclusive=True,
    )


def _expansion(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="1/K", symbol=symbol, default=1.2e-5, default_reason="steel", hard_min=0.0)


def _warming(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="delta_degC", symbol=symbol, default=0.0, default_reason="room temperature")


def _formula(v, ctx):
    big, small = ratios(CALC_ID, v)
    d = v["joint_diameter"]
    start = effective(CALC_ID, v, "interference")
    heat = (
        1e3 * d * (v["shaft_expansion"] * v["shaft_temperature_rise"] - v["hub_expansion"] * v["hub_temperature_rise"])
    )
    # Growth of the joint diameter in µm per (rad/s)²; density in t/mm³ gives MPa.
    outer, inner = v["hub_diameter"] / 2.0, v["shaft_bore"] / 2.0
    middle = d / 2.0
    hub_hoop = v["hub_density"] * 1e-12 / 4.0
    hub_hoop *= (3.0 + v["hub_poisson_ratio"]) * outer**2 + (1.0 - v["hub_poisson_ratio"]) * middle**2
    shaft_hoop = v["shaft_density"] * 1e-12 / 4.0
    shaft_hoop *= (3.0 + v["shaft_poisson_ratio"]) * inner**2 + (1.0 - v["shaft_poisson_ratio"]) * middle**2
    loss_rate = 1e3 * d * (hub_hoop / v["hub_modulus"] - shaft_hoop / v["shaft_modulus"])
    omega = v["speed"] * math.pi / 30.0
    left = start + heat - loss_rate * omega**2
    at_rest = joint_pressure(v, big, small, start)
    pressure = joint_pressure(v, big, small, max(left, 0.0))
    out = {
        "pressure": pressure,
        "pressure_at_rest": at_rest,
        "remaining_interference": left,
        "loss_from_speed": loss_rate * omega**2,
        "loss_from_heat": -heat,
        "hub_hoop_stress": pressure * (1.0 + big**2) / (1.0 - big**2) + hub_hoop * omega**2,
    }
    if start + heat > 0.0 and loss_rate > 0.0:
        out["release_speed"] = math.sqrt((start + heat) / loss_rate) * 30.0 / math.pi
    out["hub_equivalent_stress"] = math.sqrt(
        out["hub_hoop_stress"] ** 2 + out["hub_hoop_stress"] * pressure + pressure**2
    )
    if left <= 0.0:
        ctx.warn("joint_opens", "The hub comes loose: no interference is left at this speed and temperature.")
    if v["friction_coefficient"] is not None:
        out["torque_capacity"] = v["friction_coefficient"] * pressure * math.pi * d**2 * v["joint_length"] / 2e3
        if v["torque"] is not None:
            out["slip_safety"] = out["torque_capacity"] / v["torque"]
            if out["slip_safety"] < 1.0:
                ctx.warn("joint_slips", "The joint slips under the torque at this speed and temperature.")
    elif v["torque"] is not None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: a torque needs friction_coefficient.",
            hint="Give the friction coefficient of the joint.",
        )
    if v["hub_yield_strength"] is not None:
        out["hub_yield_safety"] = v["hub_yield_strength"] / out["hub_equivalent_stress"]
        if out["hub_yield_safety"] < 1.0:
            ctx.warn("hub_yields", "The hub yields at the bore; the elastic formulas no longer hold.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Interference fit at speed and temperature",
        version="1.0.0",
        summary="Pressure, torque capacity and hub stress of a press or shrink fit at running speed and temperature, and the speed at "
        "which the hub comes loose.",
        keywords=(
            "press fit speed",
            "shrink fit centrifugal force",
            "release speed",
            "hub loosens at speed",
            "interference at temperature",
            "impeller shrink fit",
            "过盈配合离心力",
            "松脱转速",
            "过盈配合温度",
            "高速过盈连接",
        ),
        inputs=(
            *GEOMETRY,
            Param(
                "interference",
                "Interference of the joint at rest and room temperature; use the smallest.",
                unit="um",
                symbol="U",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            INTERFERENCE_LOSS,
            Param("speed", "Speed.", unit="rpm", symbol="n", default=0.0, default_reason="at rest", hard_min=0.0),
            _warming("hub_temperature_rise", "Hub temperature above room temperature.", "Δt_h"),
            _warming("shaft_temperature_rise", "Shaft temperature above room temperature.", "Δt_s"),
            *MATERIAL,
            _density("hub_density", "Density of the hub.", "ρ_h"),
            _density("shaft_density", "Density of the shaft.", "ρ_s"),
            _expansion("hub_expansion", "Expansion coefficient of the hub.", "α_h"),
            _expansion("shaft_expansion", "Expansion coefficient of the shaft.", "α_s"),
            friction("friction_coefficient", "Friction coefficient of the joint.", "μ"),
            Param(
                "torque",
                "Torque of the joint.",
                unit="N*m",
                symbol="T",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "hub_yield_strength",
                "Yield strength of the hub.",
                unit="MPa",
                symbol="R_e",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure", "Joint pressure at speed and temperature.", "MPa", "p"),
            Output("pressure_at_rest", "Joint pressure at rest and room temperature.", "MPa", "p_0"),
            Output("remaining_interference", "Interference left; below zero is a gap.", "um", "U_n"),
            Output("loss_from_speed", "Interference lost by the growth from speed.", "um", "Δ_n"),
            Output("loss_from_heat", "Interference lost by heat; below zero it grows.", "um", "Δ_t"),
            Output(
                "release_speed", "Speed at which the joint has no pressure left, at this temperature.", "rpm", "n_0"
            ),
            Output("torque_capacity", "Torque at which the joint slips.", "N*m", "T_max"),
            Output("slip_safety", "Slip torque over torque.", "1", "S_r"),
            Output("hub_hoop_stress", "Hoop stress at the bore of the hub.", "MPa", "σ_h"),
            Output("hub_equivalent_stress", "Von Mises stress at the bore of the hub.", "MPa", "σ_v"),
            Output("hub_yield_safety", "Yield strength over von Mises stress.", "1", "S_F"),
        ),
        formulas=(
            "Q = d/D, q = d_i/d, ω = π·n/30",
            "σ_1 = ρ_h/4·ω²·[(3 + ν_h)·D² + (1 − ν_h)·d²]/4",
            "σ_2 = ρ_s/4·ω²·[(3 + ν_s)·d_i² + (1 − ν_s)·d²]/4",
            "Δ_n = d·(σ_1/E_h − σ_2/E_s), Δ_t = d·(α_h·Δt_h − α_s·Δt_s)",
            "U_n = U − G − Δ_t − Δ_n",
            "K = [(1 + Q²)/(1 − Q²) + ν_h]/E_h + [(1 + q²)/(1 − q²) − ν_s]/E_s",
            "p = U_n/(d·K), T_max = μ·p·π·d²·l/2",
            "n_0 = n·√((U − G − Δ_t)/Δ_n)",
            "σ_h = p·(1 + Q²)/(1 − Q²) + σ_1, σ_v = √(σ_h² + σ_h·p + p²)",
        ),
        assumptions=(
            "Hub and shaft are plain rings of even thickness and stay elastic; each has one temperature.",
            "Shaft and hub have the same length in the axial direction under stress (plane stress, no end effects).",
        ),
        limitations=(
            "Blades, webs and collars change the growth; use a finite element model for impellers.",
            "Start-up can be the worst case, when the hub is warmer than the shaft.",
            "Moduli are taken at one value; they fall with temperature.",
        ),
        sources=(LAME, SPIN),
        related=("mechanical/M-2401", "mechanical/M-1014", "mechanical/M-7311"),
        formula=_formula,
    )
)
