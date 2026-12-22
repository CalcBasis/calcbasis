"""mechanical/M-5505 — bent flat spring made from strip (IS 10878-1)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import MODULUS, optional

CALC_ID = "mechanical/M-5505"
IS_10878 = Source(
    title="IS 10878 (Part 1):1984, Flat form springs — Part 1: Design and calculation for springs made from rectangular cold-rolled strips",
    publisher="Bureau of Indian Standards, 1984 (reaffirmed 2006)",
    license_status="cite_only",
    section="4 to 9",
    url="https://law.resource.org/pub/in/bis/S13/is.10878.1.1984.pdf",
    note="Read for the three loading types, the permissible stresses and the smallest bending radii. Equation 4 is printed with l instead of l³; "
    "the beam formula is used.",
)
CURVED = Source(
    title="Stress at the inside of a bent strip",
    license_status="own_derivation",
    note="Winkler's theory of the curved beam for a rectangular section with the middle radius R. The chart of the standard for k is not "
    "reproduced. Read by eye it lies up to 0.08 higher between R/s = 1.5 and 3 and agrees within 0.03 elsewhere.",
)
# factor of the stress F·l/(b·s²) and of the stiffness E·b·s³/l³
TYPES = {"cantilever": (6.0, 0.25), "two_supports": (1.5, 4.0), "clamped_and_supported": (1.125, 64.0 / 7.0)}
STRIPS = ("soft_annealed", "hardened", "copper_alloy")


def _curved(ratio: float) -> float:
    """Stress at the inside of a bend over the stress of a straight strip; ratio = middle radius over thickness."""
    if ratio > 20.0:
        x = 1.0 / (2.0 * ratio)
        offset = ratio * (x**2 / 3.0 + 4.0 * x**4 / 45.0 + 44.0 * x**6 / 945.0)
    else:
        offset = ratio - 1.0 / math.log((2.0 * ratio + 1.0) / (2.0 * ratio - 1.0))
    return (0.5 - offset) / (6.0 * offset * (ratio - 0.5))


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "force", "deflection")
    length, width, thick = v["length"], v["width"], v["thickness"]
    stress_factor, rate_factor = TYPES[v["loading"]]
    rate = rate_factor * v["elastic_modulus"] * width * thick**3 / length**3
    force = v["force"] if given == "force" else rate * v["deflection"]
    way = force / rate
    stress = stress_factor * force * length / (width * thick**2)
    factor = 1.0
    if v["bend_radius"] is not None:
        ratio = v["bend_radius"] / thick
        if ratio <= 0.5:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a middle radius of {v['bend_radius']:g} mm is not possible for a strip {thick:g} mm thick.",
                hint="The radius counts to the middle of the strip, so it is larger than half the thickness.",
            )
        factor = _curved(ratio)
    out = {
        "spring_force": force,
        "spring_deflection": way,
        "spring_rate": rate,
        "straight_stress": stress,
        "bend_factor": factor,
        "bending_stress": factor * stress,
    }
    if v["tensile_strength"] is not None:
        limit = 0.75 * v["tensile_strength"]
        out["permissible_stress"] = limit
        out["utilization"] = 100.0 * out["bending_stress"] / limit
        out["largest_force"] = force * limit / out["bending_stress"]
        if out["utilization"] > 100.0:
            ctx.warn(
                "overstressed", "The stress is above 0.75 of the tensile strength. The spring will not return fully."
            )
    if v["preload_force"] is not None:
        if v["preload_force"] >= force:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the smallest force of the cycle has to be below the largest force of {force:.4g} N.",
                hint="Give preload_force as the lower end of the cycle.",
            )
        out["stroke_stress"] = out["bending_stress"] * (1.0 - v["preload_force"] / force)
        if v["tensile_strength"] is not None:
            out["permissible_stroke_stress"] = 0.6 * out["permissible_stress"]
            out["stroke_utilization"] = 100.0 * out["stroke_stress"] / out["permissible_stroke_stress"]
            if out["stroke_utilization"] > 100.0:
                ctx.warn("fatigue", "The stress changes too much for a spring that works many times.")
    if v["strip"] is not None:
        times = {"soft_annealed": 2.0, "copper_alloy": 1.0}.get(
            v["strip"], 8.0 if thick <= 0.25 else 7.0 if thick <= 0.5 else 6.0
        )
        out["smallest_inner_radius"] = times * thick
        if v["bend_radius"] is not None and v["bend_radius"] - thick / 2.0 < times * thick * (1.0 - 1e-9):
            ctx.warn(
                "bend_too_sharp",
                "The bend is sharper than the standard allows for this strip. It can crack when it is bent.",
            )
    if way > 0.25 * length:
        ctx.warn(
            "large_deflection", "The deflection is more than a quarter of the length. The beam formulas no longer hold."
        )
    if thick > 3.0:
        ctx.warn("thick_strip", "The standard covers strips up to 3 mm.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Flat strip spring with bends (IS 10878)",
        version="1.0.0",
        summary="Force, deflection and stress of a spring bent from flat strip, such as a contact, clip or detent spring, for three ways of "
        "holding it, with the extra stress in a bend, the permissible stress and the smallest bending radius.",
        keywords=(
            "flat spring",
            "flat form spring",
            "strip spring",
            "contact spring",
            "clip spring",
            "spring steel strip bending",
            "minimum bend radius spring strip",
            "cantilever spring stress",
            "IS 10878",
            "扁钢弹簧",
            "弹簧片",
            "片簧",
            "成形片弹簧",
            "弹片 受力",
            "弹簧钢带 折弯半径",
        ),
        inputs=(
            Param("loading", "How the strip is held.", kind="choice", choices=tuple(TYPES)),
            positive("length", "Length between clamp and force or between the supports.", "mm", "l"),
            positive("width", "Width of the strip.", "mm", "b"),
            positive("thickness", "Thickness of the strip.", "mm", "s"),
            MODULUS,
            optional("force", "Force on the spring. Give this or the deflection.", "N", "F"),
            optional("deflection", "Deflection at the force. Give this or the force.", "mm", "f"),
            optional("bend_radius", "Middle radius of a bend where the stress is largest.", "mm", "R"),
            optional("tensile_strength", "Tensile strength of the strip.", "MPa", "R_m"),
            optional("preload_force", "Smallest force of the cycle, for a spring that works many times.", "N", "F_1"),
            Param(
                "strip",
                "Condition of the strip, for the smallest radius.",
                kind="choice",
                choices=STRIPS,
                required=False,
            ),
        ),
        outputs=(
            Output("spring_force", "Force.", "N", "F_s"),
            Output("spring_deflection", "Deflection.", "mm", "f_s"),
            Output("spring_rate", "Spring rate.", "N/mm", "c"),
            Output("bending_stress", "Largest bending stress with the effect of the bend.", "MPa", "σ_k"),
            Output("utilization", "This stress over the permissible one.", "percent", "η"),
            Output("largest_force", "Force at the permissible stress.", "N", "F_zul"),
            Output("stroke_stress", "Change of the stress in a cycle.", "MPa", "σ_h"),
            Output("stroke_utilization", "This change over the permissible one.", "percent", "η_h"),
            Output("smallest_inner_radius", "Smallest inner radius when the strip is bent.", "mm", "r_min"),
            Output("straight_stress", "Bending stress of a straight strip.", "MPa", "σ_b", intermediate=True),
            Output("bend_factor", "Factor for the bend.", "1", "k", intermediate=True),
            Output("permissible_stress", "Permissible bending stress.", "MPa", "σ_zul", intermediate=True),
            Output(
                "permissible_stroke_stress", "Permissible change of the stress.", "MPa", "σ_hzul", intermediate=True
            ),
        ),
        formulas=(
            "cantilever: σ_b = 6·F·l/(b·s²), c = E·b·s³/(4·l³)",
            "two supports: σ_b = 3·F·l/(2·b·s²), c = 4·E·b·s³/l³",
            "clamped and supported: σ_b = 9·F·l/(8·b·s²), c = 64·E·b·s³/(7·l³)",
            "F = c·f, σ_k = k·σ_b, e = R − s/ln((2·R + s)/(2·R − s)), k = s·(s/2 − e)/(6·e·(R − s/2))",
            "σ_zul = 0.75·R_m, η = σ_k/σ_zul, F_zul = F/η",
            "σ_h = σ_k·(1 − F_1/F), σ_hzul = 0.6·σ_zul",
            "r_min = 2·s soft, s copper alloy; hardened 8·s, 7·s, 6·s for s up to 0.25, 0.5, 3 mm",
        ),
        assumptions=(
            "The strip has the same section all along and the force acts in the middle of the length for the two supported types.",
            "The stiffness is that of the straight strip of the same length.",
        ),
        limitations=(
            "The deflection must stay below a quarter of the length.",
            "The limit for changing load holds for rolled or dressed round edges without holes and sharp bends.",
            "The bend factor applies when the bend sits where the bending moment is largest.",
            "Springs of several leaves need the leaf spring calculation.",
        ),
        sources=(IS_10878, CURVED),
        related=("mechanical/M-5501", "mechanical/M-5504", "mechanical/M-1213", "mechanical/M-8305"),
        formula=_formula,
    )
)
