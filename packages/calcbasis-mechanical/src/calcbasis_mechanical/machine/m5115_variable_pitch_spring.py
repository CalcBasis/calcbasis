"""mechanical/M-5115 — compression spring with variable pitch."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import IS_7906_1, SHEAR_MODULUS, coil, index, rate, shear, wahl, wire
from ._strength import optional

CALC_ID = "mechanical/M-5115"
CLOSING = Source(
    title="Coils that close one after the other",
    license_status="own_derivation",
    note="All coils carry the same force, and each alone has the rate G·d⁴/(8·D³). A coil stops moving once its own deflection has used up the gap to "
    "the next one, so the coils with the smallest gap drop out first and the spring gets stiffer in steps.",
)


def _formula(v, ctx):
    d, big = v["wire_diameter"], v["coil_diameter"]
    w = index(CALC_ID, ctx, d, big)
    one = rate(v["shear_modulus"], d, big, 1.0)  # rate of a single coil
    groups = sorted((row["gap"], row["coils"]) for row in v["coil_groups"])
    count = sum(n for _, n in groups)
    travel = sum(gap * n for gap, n in groups)
    last = one * groups[-1][0]

    def deflection(force: float) -> float:
        return sum(n * min(force / one, gap) for gap, n in groups)

    if exactly_one(CALC_ID, v, "force", "deflection") == "force":
        force = v["force"]
        if force > last * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: all coils touch at {last:.5g} N.",
                hint="Use a smaller force, thicker wire or larger gaps.",
            )
        way = deflection(force)
    else:
        way = v["deflection"]
        if way > travel * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: all coils touch after {travel:.5g} mm.",
                hint="Use a smaller deflection or larger gaps.",
            )
        used, open_coils, force = 0.0, count, last
        for gap, n in groups:
            if way <= used + open_coils * gap:
                force = one * (way - used) / open_coils
                break
            used += n * gap
            open_coils -= n
    free = sum(n for gap, n in groups if gap * one > force * (1.0 + 1e-12))
    stress = wahl(w) * shear(force, d, big)
    out = {
        "force_result": force,
        "deflection_result": way,
        "rate_now": one / free if free else None,
        "active_coils_now": free,
        "rate_start": one / count,
        "rate_end": one / sum(n for gap, n in groups if gap == groups[-1][0]),
        "first_closing_force": one * groups[0][0],
        "first_closing_deflection": deflection(one * groups[0][0]),
        "block_force": last,
        "block_deflection": travel,
        "stress": stress,
        "block_stress": wahl(w) * shear(last, d, big),
    }
    # work stored up to this force: ½·F² over the rate for open coils, ½·gap²·rate for closed ones
    out["energy"] = sum(n * one * min(force / one, gap) ** 2 / 2.0 for gap, n in groups) / 1e3
    if v["mass"] is not None:
        out["block_mass_load"] = last / (v["mass"] * 9.80665)
    if v["allowable_stress"] is not None and stress > v["allowable_stress"] * (1.0 + 1e-9):
        ctx.warn("stress_too_high", "The corrected shear stress is above the allowable one.")
    if not free:
        ctx.warn("solid", "All coils touch. The spring is a solid tube at this load.")
    return {name: value for name, value in out.items() if value is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Compression spring with variable pitch",
        version="1.0.0",
        summary="Force, deflection, rate and stress of a progressive helical compression spring whose coils have different gaps and close one after the other.",
        keywords=(
            "variable pitch spring",
            "progressive spring",
            "progressive rate spring",
            "non-linear compression spring",
            "dual rate spring",
            "unequal pitch",
            "变节距弹簧",
            "不等节距弹簧",
            "渐进弹簧",
            "变刚度弹簧",
            "非线性弹簧",
        ),
        inputs=(
            wire(),
            coil(),
            Param(
                "coil_groups",
                "Active coils in groups of equal gap.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    positive(
                        "coils", "Number of active coils of this group; parts of a coil are allowed.", None, "n_i"
                    ),
                    positive("gap", "Free gap between these coils, the pitch less the wire diameter.", "mm", "g_i"),
                ),
            ),
            SHEAR_MODULUS,
            optional("force", "Force on the spring.", "N", "F"),
            optional("deflection", "Deflection of the spring.", "mm", "s"),
            optional("allowable_stress", "Allowable corrected shear stress.", "MPa", "τ_zul"),
            optional("mass", "Mass that the spring carries, for comparison with the block force.", "kg", "m"),
        ),
        outputs=(
            Output("force_result", "Force.", "N", "F_s"),
            Output("deflection_result", "Deflection.", "mm", "s_F"),
            Output("rate_now", "Rate at this force.", "N/mm", "R"),
            Output("active_coils_now", "Coils that still move.", "1", "n_f"),
            Output("stress", "Corrected shear stress at this force.", "MPa", "τ_k"),
            Output("rate_start", "Rate of the unloaded spring.", "N/mm", "R_0"),
            Output("rate_end", "Rate just before the spring is solid.", "N/mm", "R_e"),
            Output("first_closing_force", "Force at which the first coils touch.", "N", "F_1"),
            Output("first_closing_deflection", "Deflection at which the first coils touch.", "mm", "s_1"),
            Output("block_force", "Force at which all coils touch.", "N", "F_c"),
            Output("block_deflection", "Deflection at which all coils touch.", "mm", "s_c"),
            Output("block_stress", "Corrected shear stress when all coils touch.", "MPa", "τ_kc"),
            Output("energy", "Energy stored at this force.", "J", "W"),
            Output("block_mass_load", "Block force over the weight of the mass.", "1", "q"),
        ),
        formulas=(
            "R_1 = G·d⁴/(8·D³) for a single coil",
            "s_F = Σ n_i·min(F_s/R_1, g_i)",
            "R = R_1/n_f, n_f = Σ n_i of the coils with g_i > F_s/R_1",
            "F_1 = R_1·min(g_i), F_c = R_1·max(g_i), s_c = Σ n_i·g_i",
            "τ_k = k·8·D·F_s/(π·d³), k = (4·w − 1)/(4·w − 4) + 0.615/w, w = D/d",
            "W = Σ n_i·R_1·min(F_s/R_1, g_i)²/2, q = F_c/(m·g)",
        ),
        assumptions=(
            "Wire and coil diameter are the same over the whole spring.",
            "The coils of one group close at the same moment.",
        ),
        limitations=(
            "Between two groups the pitch of a real spring changes gradually, so its line is rounded where the calculated one has corners.",
            "Coils that touch wear and make noise; for alternating load check the fatigue strength.",
            "Buckling is not checked.",
        ),
        sources=(CLOSING, IS_7906_1),
        related=("mechanical/M-5101", "mechanical/M-5113", "mechanical/M-5114"),
        formula=_formula,
    )
)
