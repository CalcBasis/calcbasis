"""mechanical/M-5110 — presetting (scragging) of a compression spring."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import positive
from ._spring import SHEAR_MODULUS, active, coil, index, rate, wire
from ._strength import optional

CALC_ID = "mechanical/M-5110"
YIELDED = Source(
    title="Twisted round wire that yields from the outside",
    license_status="own_derivation",
    note="The shear strain grows in a line from the middle of the wire. Where G times the strain passes the shear yield strength τ_S the stress stays at "
    "τ_S. With the yielded part outside the radius ρ the torque is (2/3)·π·r³·τ_S·[1 − (ρ/r)³/4]. When the spring is let go it springs back "
    "elastically, so a stress against the later load stays at the surface. The curvature of the coil is left out.",
)


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    index(CALC_ID, ctx, d, big_d)
    stiff = rate(v["shear_modulus"], d, big_d, n)
    limit, travel = v["shear_yield_strength"], v["set_deflection"]
    per_force = 8.0 * big_d / (math.pi * d**3)
    virtual = per_force * stiff * travel  # stress if the wire stayed elastic
    if virtual <= limit:
        load, core = stiff * travel, 1.0
        ctx.warn("no_set", "The wire does not yield. The spring keeps its length and gains nothing from presetting.")
    else:
        core = limit / virtual
        load = 4.0 / 3.0 * limit * (1.0 - core**3 / 4.0) / per_force
    lost = travel - load / stiff
    residual = min(virtual, limit) - per_force * load
    out = {
        "set_load": load,
        "length_loss": max(lost, 0.0),
        "residual_stress": residual if core < 1.0 else 0.0,
        "elastic_core": 100.0 * core,
        "virtual_stress": virtual,
        "spring_rate": stiff,
        "elastic_deflection": load / stiff,
        "load_gain": 100.0 * (load * per_force / min(limit, virtual) - 1.0) if core < 1.0 else 0.0,
    }
    if v["free_length"] is not None:
        if travel >= v["free_length"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the spring cannot be pressed by more than its length.",
                hint="set_deflection is the travel from the wound length, often down to the solid length.",
            )
        out["preset_length"] = v["free_length"] - out["length_loss"]
    if v["working_load"] is not None:
        plain = per_force * v["working_load"]
        out["working_stress"] = plain
        out["working_stress_preset"] = plain + out["residual_stress"]
        out["yield_safety"] = load / v["working_load"] if core < 1.0 else limit / plain
        if v["working_load"] > load * (1.0 + 1e-9):
            ctx.warn(
                "above_set_load",
                "The working load is above the load of presetting. The spring will get shorter in service.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Presetting of a compression spring",
        version="1.0.0",
        summary="How much shorter a compression spring gets when it is pressed beyond yield before use, the residual stress this leaves in the wire, "
        "and the load it then carries without further set.",
        keywords=(
            "spring presetting",
            "scragging",
            "spring set removal",
            "residual stress in spring wire",
            "spring loses length",
            "强压处理",
            "立定处理",
            "弹簧强压",
            "弹簧立定",
            "弹簧残余应力",
            "弹簧永久变形",
        ),
        inputs=(
            wire(),
            coil(),
            active(),
            SHEAR_MODULUS,
            positive("shear_yield_strength", "Shear yield strength of the wire.", "MPa", "τ_S"),
            positive("set_deflection", "Travel of presetting from the wound length, often down to solid.", "mm", "s_v"),
            optional("free_length", "Length of the spring as wound.", "mm", "L_w"),
            optional("working_load", "Largest load in service.", "N", "F"),
        ),
        outputs=(
            Output("length_loss", "Length that the spring loses.", "mm", "Δ L"),
            Output("preset_length", "Free length after presetting.", "mm", "L_0"),
            Output("set_load", "Load of presetting. Up to here the spring is elastic afterwards.", "N", "F_v"),
            Output("residual_stress", "Shear stress left at the surface against the load, negative.", "MPa", "τ_r"),
            Output("working_stress", "Shear stress at the working load without presetting.", "MPa", "τ_0"),
            Output("working_stress_preset", "Shear stress at the working load after presetting.", "MPa", "τ_v"),
            Output("yield_safety", "Load at which the spring yields again over working load.", "1", "S"),
            Output("load_gain", "Gain of elastic load over a spring without presetting.", "percent", "g"),
            Output(
                "elastic_core",
                "Radius of the part of the wire that stays elastic over the wire radius.",
                "percent",
                "κ",
            ),
            Output("virtual_stress", "Stress that a wire without yield would have.", "MPa", "τ_e"),
            Output("spring_rate", "Spring rate.", "N/mm", "c"),
            Output("elastic_deflection", "Travel after presetting down to the same length.", "mm", "s_e"),
        ),
        formulas=(
            "c = G·d⁴/(8·D³·n), τ_e = 8·D·c·s_v/(π·d³), κ = τ_S/τ_e",
            "F_v = (4/3)·τ_S·(1 − κ³/4)·π·d³/(8·D)",
            "s_e = F_v/c, ΔL = s_v − s_e, L_0 = L_w − ΔL",
            "τ_r = τ_S − 8·D·F_v/(π·d³)",
            "τ_0 = 8·D·F/(π·d³), τ_v = τ_0 + τ_r, S = F_v/F",
        ),
        assumptions=(
            "The wire yields at a fixed stress and does not harden.",
            "Curvature of the coils and direct shear are left out, so the stresses are those of a straight twisted wire.",
        ),
        limitations=(
            "Real wire hardens and yields gradually. Set the wound length by a trial.",
            "Shot peening, heat and repeated pressing change the residual stress.",
        ),
        sources=(YIELDED,),
        related=("mechanical/M-5101", "mechanical/M-5103", "mechanical/M-5105"),
        formula=_formula,
    )
)
