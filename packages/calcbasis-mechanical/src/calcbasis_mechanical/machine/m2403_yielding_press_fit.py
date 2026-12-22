"""mechanical/M-2403 — press fit whose hub yields at the bore."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Source, register

from ._drive import exactly_one, positive
from ._press_fit import GEOMETRY, LAME, MATERIAL, friction, joint_pressure, ratios
from ._strength import bisect, optional

CALC_ID = "mechanical/M-2403"
YIELDING = Source(
    title="Hub that yields from the bore outwards (Tresca, ideal plastic, plane stress)",
    license_status="own_derivation",
    note="Inside the radius c the hub yields with σ_t − σ_r = R_e, outside it stays elastic. Equilibrium gives "
    "p/R_e = [1 − (c/r_a)²]/2 + ln(c/r_i). With the flow rule the thickness changes elastically only, so the sum of the strains gives the widening of "
    "the bore 2·u = d·[R_e·(c/r_i)² − (1 − ν)·p]/E. Valid while the hoop stress at the bore is positive, p ≤ R_e.",
)


def _formula(v, ctx):
    big, small = ratios(CALC_ID, v)
    d, limit, e, nu = v["joint_diameter"], v["hub_yield_strength"], v["hub_modulus"], v["hub_poisson_ratio"]
    core = ((1.0 + small**2) / (1.0 - small**2) - v["shaft_poisson_ratio"]) / v["shaft_modulus"]

    def pressure(c: float) -> float:  # c = plastic radius over the radius of the bore
        return limit * ((1.0 - (c * big) ** 2) / 2.0 + math.log(c))

    def fit(c: float) -> float:
        p = pressure(c)
        return d * ((limit * c * c - (1.0 - nu) * p) / e + p * core)

    first, full = fit(1.0), fit(1.0 / big)
    given = exactly_one(CALC_ID, v, "interference", "plastic_share")
    if given == "plastic_share":
        # share of the hub section that yields
        c = math.sqrt(1.0 + v["plastic_share"] / 100.0 * (1.0 / big**2 - 1.0))
        gap = fit(c)
    else:
        gap = v["interference"] * 1e-3
        if gap > full * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the whole hub yields at an interference of {full * 1e3:.4g} µm.",
                hint="Use less interference, a thicker hub or a stronger material.",
            )
        c = 1.0 if gap <= first else bisect(lambda x: gap - fit(x), 1.0, 1.0 / big)
    elastic = gap < first * (1.0 - 1e-12)
    p = joint_pressure(v, big, small, gap * 1e3) if elastic else pressure(c)
    if p > limit * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the pressure passes the yield strength of the hub; the hoop stress at the bore would turn negative.",
            hint="The formulas end at p = R_e. Use less interference.",
        )
    if elastic:
        ctx.warn("stays_elastic", "The hub does not yield. mechanical/M-2401 gives the same pressure.")
    area = math.pi * d * v["joint_length"]
    share = (c * c - 1.0) / (1.0 / big**2 - 1.0)
    out = {
        "pressure": p,
        "interference_used": gap * 1e3,
        "plastic_diameter": c * d,
        "plastic_share_result": 100.0 * share,
        "first_yield_interference": first * 1e3,
        "first_yield_pressure": pressure(1.0),
        "full_yield_interference": full * 1e3,
        "full_yield_pressure": pressure(1.0 / big),
        "axial_capacity": v["friction"] * p * area / 1e3,
        "torque_capacity": v["friction"] * p * area * d / 2e3,
        "elastic_pressure": joint_pressure(v, big, small, gap * 1e3),
        "bore_strain": 100.0 * (gap / d - p * core),
    }
    shaft = p * 2.0 / (1.0 - small**2) if small > 0.0 else p
    out["shaft_stress"] = shaft
    if v["shaft_yield_strength"] is not None and shaft > v["shaft_yield_strength"] * (1.0 + 1e-9):
        ctx.warn("shaft_yields", "The shaft yields as well, so the pressure is lower than calculated.")
    if share > 0.3 + 1e-9:
        ctx.warn("large_plastic_zone", "More than 30 % of the hub section yields. Such joints are rarely used.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Press fit with a yielding hub",
        version="1.0.0",
        summary="Pressure, torque and size of the yielded zone of a press fit whose interference is so large that the hub yields at its bore, and the "
        "interference at which this starts.",
        keywords=(
            "elastic-plastic press fit",
            "elastoplastic interference fit",
            "yielding hub",
            "plastic zone hub",
            "autofrettage of hub",
            "maximum interference",
            "弹塑性过盈",
            "过盈配合屈服",
            "塑性区直径",
            "轮毂屈服",
            "最大过盈量",
        ),
        inputs=(
            *GEOMETRY,
            optional(
                "interference",
                "Interference on the diameter that is left after the surfaces are smoothed.",
                "um",
                "δ_i",
            ),
            positive(
                "plastic_share",
                "Share of the hub section that may yield, to find the interference for it.",
                "percent",
                "q_A",
                required=False,
                hard_max=100.0,
            ),
            positive("hub_yield_strength", "Yield strength of the hub.", "MPa", "R_e"),
            *MATERIAL,
            optional("shaft_yield_strength", "Yield strength of the shaft.", "MPa", "R_es"),
            friction("friction", "Friction coefficient against slipping.", "μ", required=True),
        ),
        outputs=(
            Output("pressure", "Joint pressure.", "MPa", "p"),
            Output("torque_capacity", "Torque at which the joint slips.", "N*m", "T"),
            Output("axial_capacity", "Axial force at which the joint slips.", "kN", "F"),
            Output("interference_used", "Interference on the diameter.", "um", "δ"),
            Output("plastic_diameter", "Diameter up to which the hub yields.", "mm", "D_c"),
            Output("plastic_share_result", "Share of the hub section that yields.", "percent", "q"),
            Output("first_yield_interference", "Interference at which the bore starts to yield.", "um", "δ_1"),
            Output("first_yield_pressure", "Pressure at which the bore starts to yield.", "MPa", "p_1"),
            Output("full_yield_interference", "Interference at which the whole hub yields.", "um", "δ_2"),
            Output("full_yield_pressure", "Pressure at which the whole hub yields.", "MPa", "p_2"),
            Output("elastic_pressure", "Pressure if the hub stayed elastic.", "MPa", "p_e"),
            Output("bore_strain", "Hoop strain at the bore of the hub.", "percent", "ε"),
            Output("shaft_stress", "Largest stress in the shaft.", "MPa", "σ_s"),
        ),
        formulas=(
            "p = R_e·{[1 − (D_c/D)²]/2 + ln(D_c/d)}",
            "δ = d·{[R_e·(D_c/d)² − (1 − ν_h)·p]/E_h + p·(K_s − ν_s)/E_s}, K_s = (d² + d_i²)/(d² − d_i²)",
            "δ_1, p_1 with D_c = d; δ_2, p_2 with D_c = D",
            "q = (D_c² − d²)/(D² − d²), ε = δ/d − p·(K_s − ν_s)/E_s",
            "F = μ·p·π·d·l, T = F·d/2, σ_s = p (solid) or 2·p/[1 − (d_i/d)²]",
        ),
        assumptions=(
            "The hub yields without hardening and the shaft stays elastic.",
            "Hub and shaft are equally long, so there are no pressure peaks at the ends.",
        ),
        limitations=(
            "The hub must be tough; do not use this for grey cast iron.",
            "Loss of interference by speed, heat or smoothing of the surfaces is not included.",
            "The standards limit the yielded share, often to 30 %; check the one that applies.",
        ),
        sources=(YIELDING, LAME),
        related=("mechanical/M-2401", "mechanical/M-2407", "mechanical/M-2409"),
        formula=_formula,
    )
)
