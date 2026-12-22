"""mechanical/M-5201 — rate, initial tension and shear stress of an extension spring."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._drive import exactly_one, positive
from ._spring import IS_7907_1, SHEAR_MODULUS, active, coil, index, rate, shear, wire

CALC_ID = "mechanical/M-5201"


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    given = exactly_one(CALC_ID, v, "force", "deflection")
    w = index(CALC_ID, ctx, d, big_d)
    if n < 3.0 * (1.0 - 1e-9):
        ctx.warn("few_coils", f"Only {n:g} active coils; the standard asks for at least 3.")
    stiff = rate(v["shear_modulus"], d, big_d, n)
    start = v["initial_tension"]
    if given == "deflection":
        travel = v["deflection"]
        force = start + travel * stiff
    else:
        force = v["force"]
        travel = max(force - start, 0.0) / stiff
        if force <= start:
            ctx.warn(
                "coils_closed",
                f"The force of {force:g} N does not open the coils; the spring starts to move at {start:g} N.",
            )
    k = (4.0 * w + 2.0) / (4.0 * w - 3.0)
    stress = shear(force, d, big_d)
    result = {
        "spring_rate": stiff,
        "spring_force": force,
        "spring_deflection": travel,
        "shear_stress": stress,
        "corrected_stress": k * stress,
        "correction_factor": k,
        "spring_index": w,
        "initial_stress": shear(start, d, big_d),
        "body_length": (n + 1.0) * d,
        "energy": (force + start) * travel / 2000.0,
    }
    if v["allowable_stress"] is not None:
        result["utilization"] = 100.0 * stress / v["allowable_stress"]
        if stress > v["allowable_stress"] * (1.0 + 1e-9):
            ctx.warn(
                "stress_too_high",
                f"The shear stress of {stress:.4g} MPa is above the allowable {v['allowable_stress']:g} MPa.",
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Extension spring rate and stress",
        version="1.0.0",
        summary=(
            "Rate, deflection, force and shear stress of a helical extension spring of round wire with its initial tension."
        ),
        keywords=(
            "extension spring",
            "tension spring",
            "initial tension",
            "extension spring rate",
            "EN 13906-2",
            "拉伸弹簧",
            "拉簧",
            "初拉力",
        ),
        inputs=(
            wire(),
            coil(),
            active("Number of active coils; with open hooks all coils count."),
            Param(
                "initial_tension",
                "Force that holds the coils together before the spring moves. Hot coiled springs have none.",
                unit="N",
                symbol="F_0",
                default=0.0,
                default_reason="coils without tension",
                hard_min=0.0,
            ),
            positive("force", "Largest force on the spring. Give this or deflection.", "N", "F", required=False),
            positive("deflection", "Stretch beyond the free length.", "mm", "s", required=False),
            SHEAR_MODULUS,
            positive(
                "allowable_stress",
                "Allowable shear stress under a resting load, for example 0.45 times the tensile strength of cold drawn wire.",
                "MPa",
                "τ_zul",
                required=False,
            ),
        ),
        outputs=(
            Output("spring_rate", "Force per deflection once the coils are open.", "N/mm", "R"),
            Output("spring_force", "Largest force.", "N", "F"),
            Output("spring_deflection", "Stretch beyond the free length.", "mm", "s"),
            Output("shear_stress", "Shear stress without correction, for a resting load.", "MPa", "τ"),
            Output("corrected_stress", "Shear stress at the inner edge of the coil, for a moving load.", "MPa", "τ_k"),
            Output("initial_stress", "Shear stress from the initial tension.", "MPa", "τ_0"),
            Output("body_length", "Length of the coils without hooks, coils touching.", "mm", "L_K"),
            Output("utilization", "Shear stress over the allowable one.", "percent", "U"),
            Output("energy", "Work done while the spring is stretched.", "J", "W"),
            Output("spring_index", "Coil diameter over wire diameter.", "1", "w"),
            Output("correction_factor", "Stress correction for the curvature (Bergsträsser).", "1", "k"),
        ),
        formulas=(
            "R = G·d⁴/(8·D³·n), F = F_0 + R·s",
            "τ = 8·D·F/(π·d³), τ_0 = 8·D·F_0/(π·d³)",
            "w = D/d, k = (4·w + 2)/(4·w − 3), τ_k = k·τ",
            "L_K = (n + 1)·d, W = (F + F_0)·s/2",
        ),
        assumptions=("Round wire, coils that touch without load, force along the axis, room temperature.",),
        limitations=(
            "The hooks are often the weakest part; check them with mechanical/M-5202.",
            "How much initial tension can be wound in depends on wire, coil ratio and machine; ask the spring maker.",
            "Avoid extension springs for loads that change often.",
        ),
        sources=(IS_7907_1,),
        related=("mechanical/M-5202", "mechanical/M-5203", "mechanical/M-5101"),
        formula=_formula,
    )
)
