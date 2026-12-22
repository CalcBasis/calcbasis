"""mechanical/M-8307 — press fit of a plastic hub, new and after creep."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._press_fit import LAME, friction
from ._strength import optional

CALC_ID = "mechanical/M-8307"
CREEP = Source(
    title="Press fit whose hub relaxes",
    license_status="own_derivation",
    note="The interference stays while the plastic creeps, so the pressure follows from the same Lamé equations with the modulus that is left after the "
    "time in question. Different expansion of hub and shaft changes the interference by d·(α_h − α_s)·Δt.",
)


def _formula(v, ctx):
    d, big, bore = v["joint_diameter"], v["hub_diameter"], v["shaft_bore"]
    if not bore < d < big:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the diameters do not rise from the shaft bore over the joint to the outside of the hub.",
            hint="shaft_bore < joint_diameter < hub_diameter.",
        )
    ring = (big**2 + d**2) / (big**2 - d**2)
    core = (d**2 + bore**2) / (d**2 - bore**2)
    nu, shaft_nu = v["hub_poisson"], v["shaft_poisson"]

    def pressure(gap: float, modulus: float) -> float:
        return gap / (d * ((ring + nu) / modulus + (core - shaft_nu) / v["shaft_modulus"]))

    if exactly_one(CALC_ID, v, "interference", "allowable_strain") == "interference":
        fit = v["interference"]
        first = pressure(fit, v["hub_modulus"])
    else:
        # hoop strain at the bore = p·(ring + ν)/E
        first = v["allowable_strain"] / 100.0 * v["hub_modulus"] / (ring + nu)
        fit = first / pressure(1.0, v["hub_modulus"])
    later = v["creep_modulus"] or v["hub_modulus"]
    if later > v["hub_modulus"] * (1.0 + 1e-12):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the creep modulus is above the modulus of the new part.",
            hint="The creep modulus falls with time; read it at the wanted life and temperature.",
        )
    left = fit - d * (v["hub_expansion"] - v["shaft_expansion"]) * v["temperature_change"]
    if left <= 0.0:
        ctx.warn("loose", "The hub grows more than the interference and becomes loose at this temperature.")
    last = pressure(max(left, 0.0), later)
    area = math.pi * d * v["joint_length"]
    out = {
        "interference_used": fit,
        "pressure_new": first,
        "pressure_later": last,
        "hoop_strain": 100.0 * first * (ring + nu) / v["hub_modulus"],
        "hoop_stress": first * ring,
        "hoop_stress_later": last * ring,
        "push_out_new": v["friction"] * first * area / 1e3,
        "push_out_later": v["friction"] * last * area / 1e3,
        "torque_later": v["friction"] * last * area * d / 2e3,
        "force_left": 100.0 * last / first,
    }
    if v["torque"] is not None or v["axial_force"] is not None:
        load = math.hypot(2e3 * (v["torque"] or 0.0) / d, (v["axial_force"] or 0.0) * 1e3)
        out["safety"] = v["friction"] * last * area / load
        if out["safety"] < 1.0:
            ctx.warn("slips", "The joint slips under the load at the end of its life.")
    if v["strain_limit"] is not None and out["hoop_strain"] > v["strain_limit"] * (1.0 + 1e-9):
        ctx.warn("strain_too_high", "The bore is stretched too far. The hub may crack, often only after weeks.")
    return out


def _expansion(name: str, text: str, symbol: str, value: float, reason: str) -> Param:
    return Param(
        name, text, unit="1/K", symbol=symbol, default=value, default_reason=reason, hard_min=0.0, hard_max=1e-3
    )


register(
    Calculation(
        id=CALC_ID,
        name="Press fit in a plastic hub with creep",
        version="1.0.0",
        summary="Pressure, hoop strain and holding force of a metal pin or bush pressed into a plastic part when new and after creep and warming up, or "
        "the interference for an allowable strain.",
        keywords=(
            "plastic press fit",
            "press fit creep",
            "polymer hub interference",
            "stress relaxation press fit",
            "metal pin in plastic boss",
            "interference plastic bushing",
            "塑料压配合",
            "塑料过盈配合",
            "塑料孔压入金属轴",
            "蠕变松弛",
            "蠕变模量",
            "塑料件压销",
        ),
        inputs=(
            positive("joint_diameter", "Diameter of the joint.", "mm", "d"),
            positive("hub_diameter", "Outside diameter of the plastic hub or boss.", "mm", "D"),
            positive("joint_length", "Length of the joint.", "mm", "L"),
            optional("interference", "Interference on the diameter.", "mm", "δ_i"),
            optional("allowable_strain", "Allowable hoop strain, to find the interference for it.", "percent", "ε_g"),
            optional("strain_limit", "Allowable hoop strain, to judge a given interference.", "percent", "ε_zul"),
            positive("hub_modulus", "Modulus of the plastic when new, at this strain.", "MPa", "E_0"),
            optional(
                "creep_modulus",
                "Creep modulus at the end of the life and at its temperature. Left out: no creep.",
                "MPa",
                "E_c",
            ),
            Param(
                "hub_poisson",
                "Poisson's ratio of the plastic.",
                symbol="ν_h",
                default=0.38,
                default_reason="hard plastics",
                hard_min=0.0,
                hard_max=0.5,
            ),
            friction("friction", "Friction coefficient of the joint.", "μ", required=True),
            Param(
                "shaft_bore",
                "Bore of a hollow shaft or bush.",
                unit="mm",
                symbol="d_h",
                default=0.0,
                default_reason="solid pin",
                hard_min=0.0,
            ),
            positive("shaft_modulus", "Modulus of the shaft.", "MPa", "E_s", default=206000.0, default_reason="steel"),
            Param(
                "shaft_poisson",
                "Poisson's ratio of the shaft.",
                symbol="ν_s",
                default=0.3,
                default_reason="steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "temperature_change",
                "Temperature in use less temperature at mounting.",
                unit="delta_degC",
                symbol="Δ t",
                default=0.0,
                default_reason="same temperature",
            ),
            _expansion(
                "hub_expansion",
                "Coefficient of thermal expansion of the plastic.",
                "α_h",
                100e-6,
                "typical for plastics without fibres",
            ),
            _expansion("shaft_expansion", "Coefficient of thermal expansion of the shaft.", "α_s", 12e-6, "steel"),
            optional("torque", "Torque to transmit.", "N*m", "T"),
            optional("axial_force", "Axial force to transmit.", "kN", "F_a"),
        ),
        outputs=(
            Output("hoop_strain", "Hoop strain at the bore when new.", "percent", "ε"),
            Output("interference_used", "Interference on the diameter.", "mm", "δ"),
            Output("pressure_new", "Pressure when new.", "MPa", "p_0"),
            Output("pressure_later", "Pressure after creep and warming up.", "MPa", "p_t"),
            Output("push_out_new", "Push-out force when new.", "kN", "F_0"),
            Output("push_out_later", "Push-out force at the end.", "kN", "F_t"),
            Output("torque_later", "Slipping torque at the end.", "N*m", "T_t"),
            Output("safety", "Holding force at the end over the load.", "1", "S"),
            Output("force_left", "Holding force that is left.", "percent", "R"),
            Output("hoop_stress", "Hoop stress at the bore when new.", "MPa", "σ_0"),
            Output("hoop_stress_later", "Hoop stress at the bore at the end.", "MPa", "σ_t"),
        ),
        formulas=(
            "K_h = (D² + d²)/(D² − d²), K_s = (d² + d_h²)/(d² − d_h²)",
            "p_0 = δ/{d·[(K_h + ν_h)/E_0 + (K_s − ν_s)/E_s]}",
            "ε = p_0·(K_h + ν_h)/E_0, σ_0 = p_0·K_h",
            "δ_t = δ − d·(α_h − α_s)·Δt, p_t with δ_t and E_c in place of δ and E_0, σ_t = p_t·K_h",
            "F = μ·p·π·d·L, T_t = F_t·d/2, R = p_t/p_0",
            "S = F_t/√[(2·T/d)² + F_a²]",
        ),
        assumptions=(
            "The hub is a plain cylinder and creeps evenly.",
            "The creep modulus for a constant load is used for a constant strain, which is a little on the safe side.",
        ),
        limitations=(
            "Swelling from moisture, weld lines and knurls are not included.",
            "Allowable strains and creep moduli come from the maker of the plastic.",
        ),
        sources=(LAME, CREEP),
        related=("mechanical/M-2401", "mechanical/M-8306", "mechanical/M-3409"),
        formula=_formula,
    )
)
