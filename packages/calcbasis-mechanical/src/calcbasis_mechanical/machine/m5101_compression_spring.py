"""mechanical/M-5101 — rate, deflection and shear stress of a helical compression spring."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._drive import exactly_one, positive
from ._spring import IS_7906_1, SHEAR_MODULUS, active, coil, index, rate, shear, wahl, wire

CALC_ID = "mechanical/M-5101"


def _formula(v, ctx):
    d, big_d, n = v["wire_diameter"], v["coil_diameter"], v["active_coils"]
    given = exactly_one(CALC_ID, v, "force", "deflection")
    w = index(CALC_ID, ctx, d, big_d)
    k = wahl(w)
    stiff = rate(v["shear_modulus"], d, big_d, n)
    force = v["force"] if given == "force" else v["deflection"] * stiff
    travel = force / stiff
    stress = shear(force, d, big_d)
    result = {
        "spring_rate": stiff,
        "spring_index": w,
        "spring_force": force,
        "spring_deflection": travel,
        "shear_stress": stress,
        "correction_factor": k,
        "corrected_stress": k * stress,
        "energy": force * travel / 2000.0,
    }
    low = v["preload_force"]
    if low is not None:
        if low > force:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: the preload of {low:g} N is larger than the highest force of {force:g} N.",
                hint="Give the lower force as preload_force and the higher one as force or deflection.",
            )
        result["stroke"] = (force - low) / stiff
        result["stress_range"] = k * (stress - shear(low, d, big_d))
    free, solid = v["free_length"], v["solid_length"]
    if (free is None) != (solid is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: only one of free_length and solid_length is given.",
            hint="Give both to get the stress of the fully closed spring; mechanical/M-5103 calculates them.",
        )
    if free is not None:
        if solid >= free:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the solid length of {solid:g} mm is not shorter than the free length of {free:g} mm.",
                hint="Check both lengths; mechanical/M-5103 calculates them.",
            )
        closed = (free - solid) * stiff
        result["solid_force"] = closed
        result["solid_stress"] = shear(closed, d, big_d)
        result["spring_length"] = free - travel
        if travel > (free - solid) * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the spring is solid after {free - solid:.4g} mm, but {travel:.4g} mm are asked for.",
                hint="Use more coils, a longer spring or a smaller force.",
            )
        if v["tensile_strength"] is not None:
            result["solid_utilization"] = 100.0 * result["solid_stress"] / (0.56 * v["tensile_strength"])
            if result["solid_utilization"] > 100.0 * (1.0 + 1e-9):
                ctx.warn(
                    "solid_stress",
                    f"Pressed solid, the wire reaches {result['solid_stress']:.4g} MPa, more than 0.56 times its strength. "
                    "A cold coiled spring then sets and gets shorter.",
                )
    elif v["tensile_strength"] is not None:
        ctx.warn("strength_not_used", "tensile_strength is only used together with free_length and solid_length.")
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
        name="Compression spring rate and stress",
        version="1.0.0",
        summary=(
            "Rate, deflection, force and shear stress of a helical compression spring of round wire, with the stress range of "
            "a moving spring and the stress of the spring pressed solid."
        ),
        keywords=(
            "compression spring",
            "helical spring",
            "coil spring",
            "spring rate",
            "spring constant",
            "spring stress",
            "Wahl factor",
            "EN 13906-1",
            "DIN 2089",
            "压缩弹簧",
            "弹簧刚度",
            "弹簧应力",
            "曲度系数",
        ),
        inputs=(
            wire(),
            coil(),
            active(),
            positive("force", "Highest force on the spring. Give this or deflection.", "N", "F", required=False),
            positive("deflection", "Highest deflection from the free length.", "mm", "s", required=False),
            positive(
                "preload_force",
                "Lowest force of a spring that moves to and fro; gives the stroke and the stress range.",
                "N",
                "F_1",
                required=False,
            ),
            SHEAR_MODULUS,
            positive("free_length", "Length without load.", "mm", "L_0", required=False),
            positive("solid_length", "Length with all coils in contact.", "mm", "L_c", required=False),
            positive(
                "allowable_stress",
                "Allowable shear stress under a resting load, without the correction factor.",
                "MPa",
                "τ_zul",
                required=False,
            ),
            positive(
                "tensile_strength",
                "Least tensile strength of the wire, for the check of the solid spring.",
                "MPa",
                "R_m",
                required=False,
            ),
        ),
        outputs=(
            Output("spring_rate", "Force per deflection.", "N/mm", "R"),
            Output("spring_force", "Highest force.", "N", "F"),
            Output("spring_deflection", "Highest deflection.", "mm", "s"),
            Output("shear_stress", "Shear stress without correction, for a resting load.", "MPa", "τ"),
            Output("corrected_stress", "Shear stress at the inner edge of the coil, for a moving load.", "MPa", "τ_k"),
            Output("spring_index", "Coil diameter over wire diameter.", "1", "w"),
            Output("correction_factor", "Stress correction for the curvature.", "1", "k"),
            Output("stroke", "Travel between the lowest and the highest force.", "mm", "s_h"),
            Output("stress_range", "Corrected stress range of the stroke.", "MPa", "τ_kh"),
            Output("spring_length", "Length under the highest force.", "mm", "L"),
            Output("solid_force", "Calculated force at the solid length.", "N", "F_c"),
            Output("solid_stress", "Shear stress at the solid length, without correction.", "MPa", "τ_c"),
            Output("utilization", "Shear stress over the allowable one.", "percent", "U"),
            Output("solid_utilization", "Solid stress over 0.56 times the tensile strength.", "percent", "U_c"),
            Output("energy", "Energy stored at the highest force.", "J", "W"),
        ),
        formulas=(
            "R = G·d⁴/(8·D³·n), F = R·s",
            "τ = 8·D·F/(π·d³)",
            "w = D/d, k = (4·w − 1)/(4·w − 4) + 0.615/w, τ_k = k·τ",
            "s_h = (F − F_1)/R, τ_kh = k·8·D·(F − F_1)/(π·d³)",
            "F_c = R·(L_0 − L_c), τ_c = 8·D·F_c/(π·d³) ≤ 0.56·R_m",
            "W = F·s/2",
        ),
        assumptions=(
            "Round wire, constant pitch, force along the axis of the spring, room temperature.",
            "Resting load: the uncorrected stress counts. Moving load: the corrected one.",
        ),
        limitations=(
            "The limit of 0.56 times the tensile strength holds for cold coiled springs; hot coiled ones have their own diagram.",
            "The allowable stress range depends on wire, peening and number of cycles; take it from the wire maker or the code.",
            "Check buckling with mechanical/M-5104 and resonance with mechanical/M-5107.",
        ),
        sources=(IS_7906_1,),
        related=("mechanical/M-5102", "mechanical/M-5103", "mechanical/M-5104", "mechanical/M-5107"),
        formula=_formula,
    )
)
