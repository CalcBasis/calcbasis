"""mechanical/M-5114 — two compression springs one inside the other."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._spring import IS_7906_1, SHEAR_MODULUS, index, rate, shear, wahl

CALC_ID = "mechanical/M-5114"

NESTED = Source(
    title="Two springs side by side, one of them shorter",
    license_status="own_derivation",
    note="Up to the length difference only the longer spring works, F = R_a·s. From there both do, F = R_a·s + R_i·(s − g).",
)


def _formula(v, ctx):
    given = exactly_one(CALC_ID, v, "force", "deflection")
    g = v["shear_modulus"]
    outer = (v["outer_wire"], v["outer_coil"], v["outer_coils"])
    inner = (v["inner_wire"], v["inner_coil"], v["inner_coils"])
    index(CALC_ID, ctx, outer[0], outer[1])
    w_in = index(CALC_ID, ctx, inner[0], inner[1])
    play = (outer[1] - outer[0] - inner[1] - inner[0]) / 2.0
    if play <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the inner spring does not fit; its coils reach {-play:.4g} mm into the outer ones.",
            hint="Use a smaller inner coil or a thinner wire.",
        )
    r_out, r_in = rate(g, *outer), rate(g, *inner)
    lag = v["inner_shorter_by"]
    if given == "deflection":
        travel = v["deflection"]
    else:
        travel = v["force"] / r_out
        if travel > lag:
            travel = (v["force"] + r_in * lag) / (r_out + r_in)
    f_out, f_in = r_out * travel, r_in * max(travel - lag, 0.0)
    if f_in == 0.0:
        ctx.warn("inner_idle", "The inner spring is not touched yet; the outer one carries the whole force.")
    t_out, t_in = shear(f_out, outer[0], outer[1]), shear(f_in, inner[0], inner[1])
    result = {
        "total_force": f_out + f_in,
        "total_deflection": travel,
        "outer_rate": r_out,
        "inner_rate": r_in,
        "combined_rate": r_out + r_in,
        "outer_force": f_out,
        "inner_force": f_in,
        "outer_stress": t_out,
        "inner_stress": t_in,
        "outer_corrected_stress": wahl(outer[1] / outer[0]) * t_out,
        "inner_corrected_stress": wahl(w_in) * t_in,
        "radial_play": play,
        "inner_share": 100.0 * f_in / (f_out + f_in),
    }
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Nested compression springs",
        version="1.0.0",
        summary=(
            "Force share, stresses and radial play of two compression springs one inside the other, also when the inner one is "
            "shorter and starts later."
        ),
        keywords=(
            "nested springs",
            "concentric springs",
            "spring inside a spring",
            "dual spring",
            "progressive spring rate",
            "组合弹簧",
            "套装弹簧",
            "内外弹簧",
            "双弹簧",
        ),
        inputs=(
            positive("outer_wire", "Wire diameter of the outer spring.", "mm", "d_a"),
            positive("outer_coil", "Mean coil diameter of the outer spring.", "mm", "D_a"),
            positive("outer_coils", "Active coils of the outer spring.", None, "n_a"),
            positive("inner_wire", "Wire diameter of the inner spring.", "mm", "d_i"),
            positive("inner_coil", "Mean coil diameter of the inner spring.", "mm", "D_i"),
            positive("inner_coils", "Active coils of the inner spring.", None, "n_i"),
            positive("force", "Force on both springs together. Give this or deflection.", "N", "F", required=False),
            positive("deflection", "Deflection of the outer spring.", "mm", "s", required=False),
            Param(
                "inner_shorter_by",
                "How much shorter the inner spring is; it starts to work after this deflection.",
                unit="mm",
                symbol="g",
                default=0.0,
                default_reason="equal free lengths",
                hard_min=0.0,
            ),
            SHEAR_MODULUS,
        ),
        outputs=(
            Output("total_force", "Force of both springs.", "N", "F"),
            Output("total_deflection", "Deflection of the outer spring.", "mm", "s"),
            Output("combined_rate", "Rate with both springs at work.", "N/mm", "R"),
            Output("outer_rate", "Rate of the outer spring.", "N/mm", "R_a"),
            Output("inner_rate", "Rate of the inner spring.", "N/mm", "R_i"),
            Output("outer_force", "Force of the outer spring.", "N", "F_a"),
            Output("inner_force", "Force of the inner spring.", "N", "F_i"),
            Output("inner_share", "Part of the force that the inner spring carries.", "percent", "p_i"),
            Output("outer_stress", "Shear stress of the outer spring, without correction.", "MPa", "τ_a"),
            Output("inner_stress", "Shear stress of the inner spring, without correction.", "MPa", "τ_i"),
            Output("outer_corrected_stress", "The same with the factor k, for a moving load.", "MPa", "τ_ka"),
            Output("inner_corrected_stress", "The same with the factor k, for a moving load.", "MPa", "τ_ki"),
            Output("radial_play", "Gap between the coils of the two springs.", "mm", "c"),
        ),
        formulas=(
            "R_a = G·d_a⁴/(8·D_a³·n_a), R_i = G·d_i⁴/(8·D_i³·n_i), R = R_a + R_i",
            "s ≤ g: F = R_a·s; s > g: F = R_a·s + R_i·(s − g)",
            "τ_a = 8·D_a·F_a/(π·d_a³), τ_i = 8·D_i·F_i/(π·d_i³)",
            "τ_ka = k_a·τ_a, τ_ki = k_i·τ_i",
            "c = (D_a − d_a − D_i − d_i)/2",
        ),
        assumptions=("Both springs stand on the same seats and are made of the same material.",),
        limitations=(
            "Wind the two springs in opposite directions, so that the coils cannot catch each other.",
            "Neither spring may become solid; check both with mechanical/M-5103.",
        ),
        sources=(IS_7906_1, NESTED),
        related=("mechanical/M-5009", "mechanical/M-5101", "mechanical/M-5103"),
        formula=_formula,
    )
)
