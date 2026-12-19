"""mechanical/G-2206 — class 4 welded I and box sections in compression, EN 1993-1-1 6.2.2.5, 6.2.4, 6.3.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2202_en_flexural_buckling import IMPERFECTION, reduction_factor
from .g5004_en_internal_element_effective_width import internal_reduction, plate_slenderness
from .g5005_en_outstand_element_effective_width import outstand_reduction

CALC_ID = "mechanical/G-2206"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}
SHAPES = ("welded_i", "box")

EN_1993_1_1 = Source(
    title="EN 1993-1-1:2005, Eurocode 3: Design of steel structures, part 1-1",
    publisher="CEN",
    license_status="method_cited",
    section="6.2.2.5, 6.2.4(2), (4), 6.2.9.3(2), 6.3.1.1, 6.3.1.2",
    note="Class 4 properties from the effective widths of EN 1993-1-5. Under axial compression the centroid of A_eff "
    "may shift by e_N, giving ΔM_Ed = N_Ed·e_N (6.4), used in the interaction (6.44). N_c,Rd = A_eff·f_y/γ_M0 (6.11); "
    "N_b,Rd = χ·A_eff·f_y/γ_M1 (6.48) with λ̄ = √(A_eff·f_y/N_cr), N_cr from gross properties, χ from (6.49) and table "
    "6.1. Method cited; text not reproduced. Checked against the text of EN 1993-1-1:2005 (BS EN copy with the "
    "corrigenda) on 2026-12-19; clause numbers differ in the 2022 edition.",
)
EN_1993_1_5 = Source(
    title="EN 1993-1-5:2006, Eurocode 3: Design of steel structures, part 1-5: Plated structural elements",
    publisher="CEN",
    license_status="method_cited",
    section="4.4(2), tables 4.1 and 4.2",
    note="Uniform compression (ψ = 1): internal parts k_σ = 4, b_eff = ρ·b̄ split equally at both edges; outstands "
    "k_σ = 0.43; λ̄_p = (b̄/t)/(28.4ε√k_σ); ρ from (4.2) and (4.3), as in G-5004 and G-5005. Checked against the text "
    "on 2026-12-18.",
)


def _formula(v, ctx):
    shape = v["shape"]
    if shape not in SHAPES:
        raise CalcError("invalid_value", "shape is not recognised.", hint="Use welded_i or box.")
    fy, hw, tw = v["yield_strength"], v["web_depth"], v["web_thickness"]
    b1, t1 = v["top_flange_width"], v["top_flange_thickness"]
    b2 = v["bottom_flange_width"] if v["bottom_flange_width"] is not None else b1
    t2 = v["bottom_flange_thickness"] if v["bottom_flange_thickness"] is not None else t1
    webs = 1 if shape == "welded_i" else 2
    flanges = []
    for b, t, y in ((b1, t1, t2 + hw + t1 / 2.0), (b2, t2, t2 / 2.0)):
        if shape == "welded_i":
            c = (b - tw) / 2.0
            if c <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: a flange is not wider than the web. No result is returned.",
                    hint="Check b and t_w.",
                )
            rho = outstand_reduction(plate_slenderness(c, t, fy, 0.43))
            eff = (tw + 2.0 * rho * c) * t
        else:
            c = b - 2.0 * tw
            if c <= 0.0:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the flange is not wider than the two webs. No result is returned.",
                    hint="Check b and t_w.",
                )
            rho = internal_reduction(plate_slenderness(c, t, fy, 4.0), 1.0)
            eff = (2.0 * tw + rho * c) * t
        flanges.append((b * t, eff, y, rho, c / t))
    rho_w = internal_reduction(plate_slenderness(hw, tw, fy, 4.0), 1.0)
    y_web = t2 + hw / 2.0
    web_gross, web_eff = webs * hw * tw, webs * rho_w * hw * tw
    gross = sum(f[0] for f in flanges) + web_gross
    eff = sum(f[1] for f in flanges) + web_eff
    y_g = (sum(f[0] * f[2] for f in flanges) + web_gross * y_web) / gross
    y_e = (sum(f[1] * f[2] for f in flanges) + web_eff * y_web) / eff
    shift = y_e - y_g
    if abs(shift) < 1e-9:
        shift = 0.0
    out = {
        "gross_area": gross,
        "effective_area": eff,
        "centroid_shift": shift,
        "top_flange_reduction": flanges[0][3],
        "bottom_flange_reduction": flanges[1][3],
        "web_reduction": rho_w,
        "web_ratio": hw / tw,
        "resistance": eff * fy / v["gamma_m0"] / 1000.0,
    }
    if eff >= gross * (1.0 - 1e-12):
        ctx.warn("not_class_4", "No plate is reduced: A_eff = A, the section is not class 4 in compression.")
    n_ed = v["design_force"]
    if n_ed is not None:
        out["additional_moment"] = n_ed * shift / 1000.0
        out["utilization"] = n_ed / out["resistance"]
    if v["length"] is not None:
        if v["inertia"] is None or v["curve"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: inertia and curve are needed with the buckling length. No result is returned.",
                hint="Give the gross second moment of area about the buckling axis and the curve from table 6.2.",
            )
        if v["curve"] not in IMPERFECTION:
            raise CalcError("invalid_value", "curve is not recognised.", hint="Use a0, a, b, c or d.")
        ncr = math.pi**2 * v["elastic_modulus"] * v["inertia"] / (v["length"] * 1000.0) ** 2 / 1000.0
        lam = math.sqrt(eff * fy / 1000.0 / ncr)
        _, chi = reduction_factor(lam, IMPERFECTION[v["curve"]])
        out["critical_force"] = ncr
        out["slenderness"] = lam
        out["reduction_factor"] = chi
        out["buckling_resistance"] = chi * eff * fy / v["gamma_m1"] / 1000.0
        if n_ed is not None:
            out["buckling_utilization"] = n_ed / out["buckling_resistance"]
    if shift != 0.0:
        ctx.warn(
            "shift_moment",
            "The effective centroid moves: add ΔM_Ed = N_Ed·e_N and check the interaction (6.44) or 6.3.3.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Class 4 welded I and box sections in compression: A_eff and e_N (EN 1993-1-1 6.2.2.5)",
        version="1.0.0",
        summary=(
            "Effective area of a welded I-section (equal or unequal flanges) or a box section in uniform compression, "
            "from the EN 1993-1-5 effective widths of its flanges and webs, with the shift e_N of the effective "
            "centroid and the moment ΔM_Ed = N_Ed·e_N it causes (EN 1993-1-1 6.2.2.5). Returns N_c,Rd = A_eff·f_y/γ_M0 "
            "and, with a buckling length, N_b,Rd = χ·A_eff·f_y/γ_M1."
        ),
        keywords=(
            "EN 1993-1-1 6.2.2.5",
            "class 4 compression",
            "effective area Aeff",
            "centroid shift eN",
            "slender welded column",
            "Nb,Rd class 4",
            "欧标",
            "4 类截面",
            "有效截面面积",
            "形心偏移",
            "薄壁焊接截面",
        ),
        inputs=(
            Param("shape", "welded_i (one web) or box (two webs at the flange edges).", kind="choice", choices=SHAPES),
            Param("top_flange_width", "Width b of the top flange.", unit="mm", symbol="b_1", **_POS),
            Param("top_flange_thickness", "Thickness of the top flange.", unit="mm", symbol="t_1", **_POS),
            Param(
                "bottom_flange_width",
                "Width of the bottom flange.",
                unit="mm",
                symbol="b_2",
                required=False,
                **_POS,
            ),
            Param(
                "bottom_flange_thickness",
                "Thickness of the bottom flange.",
                unit="mm",
                symbol="t_2",
                required=False,
                **_POS,
            ),
            Param("web_depth", "Clear depth of the web between the flanges.", unit="mm", symbol="h_w", **_POS),
            Param("web_thickness", "Thickness of each web.", unit="mm", symbol="t_w", **_POS),
            Param("yield_strength", "Yield strength f_y.", unit="MPa", symbol="f_y", **_POS),
            Param(
                "design_force", "Design compression N_Ed. Optional.", unit="kN", symbol="N_Ed", required=False, **_POS
            ),
            Param("length", "Buckling length, for N_b,Rd. Optional.", unit="m", symbol="L_cr", required=False, **_POS),
            Param(
                "inertia",
                "Gross second moment of area about the buckling axis.",
                unit="mm**4",
                symbol="I",
                required=False,
                **_POS,
            ),
            Param(
                "curve",
                "Buckling curve a0, a, b, c or d (table 6.2).",
                kind="choice",
                choices=tuple(IMPERFECTION),
                required=False,
            ),
            Param(
                "gamma_m0",
                "Partial factor γ_M0.",
                symbol="γ_M0",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "gamma_m1",
                "Partial factor γ_M1.",
                symbol="γ_M1",
                default=1.0,
                default_reason="the value recommended by EN 1993-1-1; the National Annex may set another",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus E.",
                unit="MPa",
                symbol="E",
                default=210000.0,
                default_reason="E = 210000 MPa in EN 1993-1-1 3.2.6",
                **_POS,
            ),
        ),
        outputs=(
            Output("effective_area", "Effective area A_eff in uniform compression.", "mm**2", "A_eff"),
            Output("gross_area", "Gross area A.", "mm**2", "A"),
            Output(
                "centroid_shift", "Shift e_N of the effective centroid, positive towards the top flange.", "mm", "e_N"
            ),
            Output("additional_moment", "ΔM_Ed = N_Ed·e_N.", "kN*m", "ΔM_Ed"),
            Output("resistance", "N_c,Rd = A_eff·f_y/γ_M0.", "kN", "N_c,Rd"),
            Output("utilization", "N_Ed/N_c,Rd.", "1"),
            Output("buckling_resistance", "N_b,Rd = χ·A_eff·f_y/γ_M1.", "kN", "N_b,Rd"),
            Output("buckling_utilization", "N_Ed/N_b,Rd.", "1"),
            Output("top_flange_reduction", "ρ of the top flange.", "1", intermediate=True),
            Output("bottom_flange_reduction", "ρ of the bottom flange.", "1", intermediate=True),
            Output("web_reduction", "ρ of the web.", "1", intermediate=True),
            Output("web_ratio", "h_w/t_w.", "1", intermediate=True),
            Output("critical_force", "N_cr from gross properties.", "kN", "N_cr", intermediate=True),
            Output("slenderness", "λ̄ = √(A_eff·f_y/N_cr).", "1", "λ̄", intermediate=True),
            Output("reduction_factor", "χ.", "1", "χ", intermediate=True),
        ),
        formulas=(
            "outstand (I flange): c = (b − t_w)/2, k_σ = 0.43;   internal (web, box flange): k_σ = 4",
            "λ̄_p = (c/t)/(28.4ε√k_σ);   ρ from EN 1993-1-5 (4.2), (4.3);   A_eff = ΣA_i,eff",
            "e_N = y_eff − y_gross,   ΔM_Ed = N_Ed·e_N;   N_c,Rd = A_eff·f_y/γ_M0",
            "λ̄ = √(A_eff·f_y/N_cr),   N_b,Rd = χ·A_eff·f_y/γ_M1",
        ),
        assumptions=(
            "Uniform compression on the gross section (ψ = 1 in every plate); the web's ineffective zone is centred, "
            "so e_N comes from unequal flange reductions only.",
            "Welds are ignored: c is taken to the web face ((b − t_w)/2) for I flanges and b − 2t_w between the webs of "
            "a box, which is conservative.",
            "The flanges of the box span between webs at their edges; there are no flange outstands.",
        ),
        limitations=(
            "No bending in the section here: for N + M use the interaction (6.44) with W_eff.",
            "No longitudinal stiffeners, no cold-formed sections (EN 1993-1-3), no circular hollow sections (EN 1993-1-6).",
            "Effective widths are found at f_y; no iteration for a lower compression stress.",
        ),
        sources=(EN_1993_1_1, EN_1993_1_5),
        related=("mechanical/G-5004", "mechanical/G-5005", "mechanical/G-2202", "mechanical/G-1404"),
        formula=_formula,
    )
)
