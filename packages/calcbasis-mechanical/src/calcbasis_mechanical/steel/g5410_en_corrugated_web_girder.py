"""mechanical/G-5410 — EN 1993-1-5 Annex D: girders with trapezoidally corrugated webs."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-5410"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

EN_1993_1_5 = Source(
    title="EN 1993-1-5, Eurocode 3: Design of steel structures — Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="Annex D (informative), D.2.1 and D.2.2 (2006 edition with corrigendum AC:2009)",
    note="Shear resistance (D.4) with the reduction factors for local buckling (D.5) to (D.7) and global "
    "buckling (D.8) to (D.10); moment resistance (D.1) from the flanges alone. Method cited; text not "
    "reproduced. Checked against the text of EN 1993-1-5:2006 (BS EN copy with the corrigendum) on 2026-12-19. "
    "The second moment of area of one corrugation is worked out here from the fold geometry as a thin-walled "
    "line; that expression is a derivation, not taken from the standard.",
)


def corrugation(flat: float, projection: float, depth: float, thickness: float) -> dict[str, float]:
    """Geometry of one half wave of a trapezoidal corrugation (Figure D.1)."""
    inclined = math.hypot(projection, depth)
    return {
        "inclined": inclined,
        "wave": flat + projection,
        "unfolded": flat + inclined,
        "angle": math.degrees(math.atan2(depth, projection)),
        "inertia": thickness * depth**2 * (3.0 * flat + inclined) / 12.0,
    }


def _formula(v, ctx):
    hw, tw, fyw = v["web_depth"], v["web_thickness"], v["web_yield_strength"]
    a1, a4, a3 = v["flat_length"], v["inclined_projection"], v["corrugation_depth"]
    modulus, nu, gamma_m0, gamma_m1 = v["elastic_modulus"], v["poisson_ratio"], v["gamma_m0"], v["gamma_m1"]
    g = corrugation(a1, a4, a3, tw)
    if g["angle"] <= 30.0:
        ctx.warn(
            "corrugation_angle",
            f"The folds are inclined at {g['angle']:.1f}°; Figure D.1 of the annex is for angles above 30°.",
        )
    tau_local = 4.83 * modulus * (tw / max(a1, g["inclined"])) ** 2
    lam_local = math.sqrt(fyw / (tau_local * math.sqrt(3.0)))
    chi_local = min(1.0, 1.15 / (0.9 + lam_local))
    d_x = modulus * tw**3 / (12.0 * (1.0 - nu**2)) * g["wave"] / g["unfolded"]
    d_z = modulus * g["inertia"] / g["wave"]
    tau_global = 32.4 / (tw * hw**2) * (d_x * d_z**3) ** 0.25
    lam_global = math.sqrt(fyw / (tau_global * math.sqrt(3.0)))
    chi_global = min(1.0, 1.5 / (0.5 + lam_global**2))
    chi = min(chi_local, chi_global)
    out = {
        "shear_resistance": chi * fyw / (gamma_m1 * math.sqrt(3.0)) * hw * tw * 1e-3,
        "reduction_factor": chi,
        "local_factor": chi_local,
        "global_factor": chi_global,
        "local_slenderness": lam_local,
        "global_slenderness": lam_global,
        "local_critical_stress": tau_local,
        "global_critical_stress": tau_global,
        "corrugation_inertia": g["inertia"],
        "corrugation_angle": g["angle"],
    }
    if v["design_shear"] is not None:
        out["shear_utilization"] = v["design_shear"] / out["shear_resistance"]
        if out["shear_utilization"] > 1.0:
            ctx.warn("shear_exceeded", f"V_Ed/V_bw,Rd = {out['shear_utilization']:.2f} exceeds 1.0.")
    flange = [v[k] for k in ("compression_flange_width", "compression_flange_thickness")]
    tension = [v[k] for k in ("tension_flange_width", "tension_flange_thickness")]
    given = [x is not None for x in flange + tension + [v["flange_yield_strength"]]]
    if any(given):
        if not all(given):
            raise CalcError(
                "invalid_value",
                "The moment resistance needs the width and thickness of both flanges and the flange yield strength.",
                hint="Enter compression_flange_width, compression_flange_thickness, tension_flange_width, "
                "tension_flange_thickness and flange_yield_strength, or leave all five out for the shear "
                "resistance alone.",
            )
        fyf = v["flange_yield_strength"]
        if v["transverse_stress"] > fyf / gamma_m0:
            raise CalcError(
                "out_of_scope",
                "The transverse bending stress in the flange exceeds its design yield strength.",
                hint="Check transverse_stress; it has to stay below f_yf/γ_M0.",
            )
        b1, t1 = flange
        b2, t2 = tension
        f_t = 1.0 - 0.4 * math.sqrt(v["transverse_stress"] / (fyf / gamma_m0))
        lever = hw + (t1 + t2) / 2.0
        out["transverse_factor"] = f_t
        out["moment_resistance"] = (
            min(
                b2 * t2 * fyf * f_t / gamma_m0,
                b1 * t1 * fyf * f_t / gamma_m0,
                b1 * t1 * v["buckling_factor"] * fyf / gamma_m1,
            )
            * lever
            * 1e-6
        )
        if v["design_moment"] is not None:
            out["moment_utilization"] = v["design_moment"] / out["moment_resistance"]
            if out["moment_utilization"] > 1.0:
                ctx.warn("moment_exceeded", f"M_Ed/M_y,Rd = {out['moment_utilization']:.2f} exceeds 1.0.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="EN 1993-1-5 girder with a trapezoidally corrugated web",
        version="1.0.0",
        summary=(
            "Shear resistance of a trapezoidally corrugated web to EN 1993-1-5 Annex D: V_bw,Rd = "
            "χ_c·f_yw·h_w·t_w/(γ_M1·√3), with χ_c the smaller of the factors for local buckling of a single "
            "fold and global buckling of the whole web. When the flanges are given, also the moment "
            "resistance, which comes from the flanges alone because a corrugated web carries no "
            "longitudinal stress."
        ),
        keywords=(
            "corrugated web girder",
            "trapezoidal corrugated web shear",
            "EN 1993-1-5 annex D",
            "corrugated web local buckling",
            "corrugated web global buckling",
            "波纹腹板梁",
            "波形腹板受剪承载力",
            "梯形波纹腹板",
            "波纹腹板屈曲",
        ),
        inputs=(
            Param("web_depth", "Depth of the web between flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Web thickness.", unit="mm", symbol="t_w", **_POS),
            Param("web_yield_strength", "Yield strength of the web.", unit="MPa", symbol="f_yw", **_POS),
            Param(
                "flat_length",
                "Length of a flat fold parallel to the girder axis.",
                unit="mm",
                symbol="a_1",
                **_POS,
            ),
            Param(
                "inclined_projection",
                "Length of an inclined fold measured along the girder axis.",
                unit="mm",
                symbol="a_4",
                **_POS,
            ),
            Param(
                "corrugation_depth",
                "Depth of the corrugation, between the centre lines of the two rows of flat folds.",
                unit="mm",
                symbol="a_3",
                **_POS,
            ),
            Param("design_shear", "Design shear force.", unit="kN", symbol="V_Ed", required=False, hard_min=0.0),
            Param(
                "compression_flange_width",
                "Width of the compression flange; use the effective width when it is reduced for plate "
                "buckling (clause D.2.1(2)).",
                unit="mm",
                symbol="b_1",
                required=False,
                **_POS,
            ),
            Param(
                "compression_flange_thickness",
                "Thickness of the compression flange.",
                unit="mm",
                symbol="t_1",
                required=False,
                **_POS,
            ),
            Param(
                "tension_flange_width", "Width of the tension flange.", unit="mm", symbol="b_2", required=False, **_POS
            ),
            Param(
                "tension_flange_thickness",
                "Thickness of the tension flange.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
            Param(
                "flange_yield_strength",
                "Yield strength of the flanges.",
                unit="MPa",
                symbol="f_yf",
                required=False,
                **_POS,
            ),
            Param(
                "transverse_stress",
                "Stress in the flange from the transverse bending moment that the shear flow of the "
                "corrugated web causes.",
                unit="MPa",
                symbol="σ_x(M_z)",
                default=0.0,
                default_reason="no reduction for transverse bending of the flange; enter the stress to allow for it",
                hard_min=0.0,
            ),
            Param(
                "buckling_factor",
                "Reduction factor χ for out-of-plane buckling of the compression flange, EN 1993-1-1 clause 6.3.",
                symbol="χ",
                default=1.0,
                default_reason="a compression flange held against lateral buckling",
                hard_max=1.0,
                **_POS,
            ),
            Param("design_moment", "Design bending moment.", unit="kN*m", symbol="M_Ed", required=False, hard_min=0.0),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="the value of EN 1993-1-1 clause 3.2.6 for structural steel",
                **_POS,
            ),
            Param(
                "poisson_ratio",
                "Poisson's ratio.",
                symbol="ν",
                default=0.3,
                default_reason="the value of EN 1993-1-1 clause 3.2.6 for structural steel",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1 for buildings; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1 for buildings; the National Annex and "
                "the application part (for bridges, EN 1993-2) may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("shear_resistance", "Design shear resistance of the corrugated web.", "kN", "V_bw,Rd"),
            Output("reduction_factor", "Governing reduction factor, the smaller of the two.", "1", "χ_c"),
            Output("local_factor", "Reduction factor for local buckling of a fold.", "1", "χ_c,l"),
            Output("global_factor", "Reduction factor for global buckling of the web.", "1", "χ_c,g"),
            Output("shear_utilization", "Design shear divided by the resistance, when given.", "1", "V_Ed/V_bw,Rd"),
            Output("moment_resistance", "Design moment resistance, when the flanges are given.", "kN*m", "M_y,Rd"),
            Output("moment_utilization", "Design moment divided by the resistance, when given.", "1", "M_Ed/M_y,Rd"),
            Output("local_slenderness", "Slenderness for local buckling.", "1", "λ_c,l", intermediate=True),
            Output("global_slenderness", "Slenderness for global buckling.", "1", "λ_c,g", intermediate=True),
            Output(
                "local_critical_stress",
                "Critical shear stress for local buckling.",
                "MPa",
                "τ_cr,l",
                intermediate=True,
            ),
            Output(
                "global_critical_stress",
                "Critical shear stress for global buckling.",
                "MPa",
                "τ_cr,g",
                intermediate=True,
            ),
            Output(
                "corrugation_inertia",
                "Second moment of area of one corrugation of length w about the web centre line.",
                "mm**4",
                "I_z",
                intermediate=True,
            ),
            Output("corrugation_angle", "Inclination of the inclined folds.", "deg", "α", intermediate=True),
            Output(
                "transverse_factor",
                "Reduction of the flange yield strength for transverse bending.",
                "1",
                "f_T",
                intermediate=True,
            ),
        ),
        formulas=(
            "V_bw,Rd = χ_c·f_yw·h_w·t_w/(γ_M1·√3) with χ_c = min(χ_c,l; χ_c,g)",
            "χ_c,l = 1.15/(0.9 + λ_c,l) ≤ 1.0 with λ_c,l = √(f_yw/(τ_cr,l·√3))",
            "τ_cr,l = 4.83·E·(t_w/a_max)², a_max = max(a_1; a_2)",
            "χ_c,g = 1.5/(0.5 + λ_c,g²) ≤ 1.0 with λ_c,g = √(f_yw/(τ_cr,g·√3))",
            "τ_cr,g = 32.4/(t_w·h_w²)·(D_x·D_z³)^(1/4)",
            "D_x = E·t_w³/(12·(1 − ν²))·w/s, D_z = E·I_z/w",
            "a_2 = √(a_3² + a_4²), w = a_1 + a_4, s = a_1 + a_2, I_z = t_w·a_3²·(3·a_1 + a_2)/12",
            "M_y,Rd = min(b_2·t_2·f_yf·f_T/γ_M0; b_1·t_1·f_yf·f_T/γ_M0; b_1·t_1·χ·f_yf/γ_M1)·(h_w + (t_1 + t_2)/2)",
            "f_T = 1 − 0.4·√(σ_x(M_z)/(f_yf/γ_M0))",
        ),
        assumptions=(
            "The corrugation is trapezoidal and symmetric about the web centre line, with equal flat folds "
            "on both sides. One half wave of length w = a_1 + a_4 holds one flat fold and one inclined fold.",
            "I_z is taken for the folded web as a thin line: a flat fold at a_3/2 from the centre line and "
            "an inclined fold crossing it.",
            "Expression (D.10) for global buckling assumes the web is hinged along the flanges.",
            "The web takes no part in bending; the moment is carried by the flanges with a lever arm between "
            "their centroids.",
        ),
        limitations=(
            "Sinusoidal corrugations are not covered.",
            "The transverse flange stress σ_x(M_z) and the buckling factor χ of the compression flange are "
            "inputs; they are not worked out here.",
            "The effective width of a slender compression flange (clause D.2.1(2), with k_σ from (D.2) and "
            "(D.3)) has to be found beforehand and entered as the flange width.",
            "Annex D is informative; its use may be restricted by the National Annex.",
            "End stiffeners are designed to section 9 and are not included.",
        ),
        sources=(EN_1993_1_5,),
        related=("mechanical/G-5101", "mechanical/G-5005"),
        formula=_formula,
    )
)
