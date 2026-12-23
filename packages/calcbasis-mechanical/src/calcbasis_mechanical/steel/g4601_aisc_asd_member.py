"""mechanical/G-4601 — allowable stress design of an I-shaped member, AISC specification of 1978."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4601"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

KSI = 6.894757293168361
E_KSI = 29000.0


def axial(slender, fy):
    """Allowable axial stress, ksi."""
    border = sqrt(2.0 * pi**2 * E_KSI / fy)
    if slender > border:
        return 12.0 * pi**2 * E_KSI / (23.0 * slender**2)
    ratio = slender / border
    return (1.0 - ratio**2 / 2.0) * fy / (5.0 / 3.0 + 3.0 * ratio / 8.0 - ratio**3 / 8.0)


def _formula(v, ctx):
    fy = v["yield_strength"] / KSI
    out = {}
    slender = max(v["slenderness_x"], v["slenderness_y"])
    allow_a = axial(slender, fy)
    out["allowable_axial_stress"] = allow_a * KSI
    length, cb = v["unbraced_length"] / 25.4, v["bending_coefficient"]
    ratio = v["beam_depth"] * 25.4 / (v["flange_width"] * v["flange_thickness"])  # d/A_f in 1/in
    first = min(76.0 * v["flange_width"] / 25.4 / sqrt(fy), 20000.0 / (ratio * fy))
    radius = v["compression_radius"] / 25.4
    second = max(radius * sqrt(102000.0 * cb / fy), 20000.0 * cb / (ratio * fy))
    if v["compact"] == "yes" and length <= first:
        allow_x = 0.66 * fy
    elif length <= second:
        allow_x = 0.60 * fy
    else:
        square = (length / radius) ** 2
        if square <= 510000.0 * cb / fy:
            warp = (2.0 / 3.0 - fy * square / (1530000.0 * cb)) * fy
        else:
            warp = 170000.0 * cb / square
        allow_x = min(max(warp, 12000.0 * cb / (length * ratio)), 0.60 * fy)
    allow_y = (0.75 if v["compact"] == "yes" else 0.60) * fy
    out |= {
        "allowable_bending_stress": allow_x * KSI,
        "allowable_weak_bending_stress": allow_y * KSI,
        "compact_length": first * 25.4,
        "bracing_length": second * 25.4,
    }
    actual_a = v["axial_load"] * 1e3 / v["area"] / KSI
    actual_x = v["moment_x"] * 1e3 / v["section_modulus_x"] / KSI
    actual_y = v["moment_y"] * 1e3 / v["section_modulus_y"] / KSI
    out |= {"axial_stress": actual_a * KSI, "bending_stress_x": actual_x * KSI, "bending_stress_y": actual_y * KSI}
    share = actual_a / allow_a
    if share <= 0.15:
        out["stability_ratio"] = share + actual_x / allow_x + actual_y / allow_y
        out["combined_ratio"] = out["stability_ratio"]
    else:
        total = share
        for actual, allow, factor, k in (
            (actual_x, allow_x, v["moment_factor_x"], v["slenderness_x"]),
            (actual_y, allow_y, v["moment_factor_y"], v["slenderness_y"]),
        ):
            euler = 12.0 * pi**2 * E_KSI / (23.0 * k**2)
            if actual_a >= euler:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the axial stress reaches the Euler stress with its safety factor. No result is returned.",
                    hint="Use a heavier member or a shorter length.",
                )
            total += factor * actual / ((1.0 - actual_a / euler) * allow)
        out["stability_ratio"] = total
        out["strength_ratio"] = actual_a / (0.60 * fy) + actual_x / allow_x + actual_y / allow_y
        out["combined_ratio"] = max(total, out["strength_ratio"])
    if v["web_thickness"] is not None:
        height, web = v["beam_depth"] - 2.0 * v["flange_thickness"], v["web_thickness"]
        if height <= 0.0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: no web is left between the flanges. No result is returned.",
                hint="Check the depth and the flange thickness.",
            )
        k = 5.34
        if v["stiffener_spacing"] is not None:
            aspect = v["stiffener_spacing"] / height
            if aspect < 1.0:
                k = 4.0 + 5.34 / aspect**2
            elif aspect <= 3.0:
                k = 5.34 + 4.0 / aspect**2
        slim = height / web
        coefficient = 45000.0 * k / (fy * slim**2)
        if coefficient > 0.8:
            coefficient = 190.0 / slim * sqrt(k / fy)
        allow_v = min(fy * coefficient / 2.89, 0.40 * fy)
        out["allowable_shear_stress"] = allow_v * KSI
        out["shear_stress"] = v["shear"] * 1e3 / (v["beam_depth"] * web)
        out["shear_ratio"] = out["shear_stress"] / out["allowable_shear_stress"]
        if out["shear_ratio"] > 1.0:
            ctx.warn("shear_exceeded", "The shear stress is above the allowable stress.")
    if out["combined_ratio"] > 1.0:
        ctx.warn("stress_exceeded", "The combined stress ratio is above 1.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Steel member by the old AISC allowable stress design (ASD)",
        version="1.0.0",
        summary="Allowable axial, bending and shear stress of an I-shaped steel member and the combined stress check, by the AISC allowable stress specification of 1978 (eighth edition of the Manual).",
        keywords=(
            "allowable stress design",
            "AISC ASD 1989",
            "ASD 9th edition",
            "AISC 1978 specification",
            "Fa allowable axial stress",
            "Fb allowable bending stress",
            "0.66Fy compact beam",
            "1.6-1a interaction",
            "old steel building check",
            "容许应力法 美标",
            "美国旧规范 钢结构",
            "旧版 ASD 压弯",
        ),
        inputs=(
            Param("yield_strength", "Specified minimum yield stress.", unit="MPa", symbol="F_y", **_POS),
            Param("area", "Gross area.", unit="mm**2", symbol="A", **_POS),
            Param("slenderness_x", "Effective slenderness about the strong axis.", unit="1", symbol="Kl/r_x", **_POS),
            Param("slenderness_y", "Effective slenderness about the weak axis.", unit="1", symbol="Kl/r_y", **_POS),
            Param("beam_depth", "Depth of the section.", unit="mm", symbol="d", **_POS),
            Param("flange_width", "Width of the flange.", unit="mm", symbol="b_f", **_POS),
            Param("flange_thickness", "Thickness of the flange.", unit="mm", symbol="t_f", **_POS),
            Param(
                "web_thickness",
                "Thickness of the web, to check the shear.",
                unit="mm",
                symbol="t_w",
                required=False,
                **_POS,
            ),
            Param(
                "compression_radius",
                "Radius of gyration of the compression flange plus one third of the compression web, about the axis in the plane of the web.",
                unit="mm",
                symbol="r_T",
                **_POS,
            ),
            Param("section_modulus_x", "Elastic section modulus, strong axis.", unit="cm**3", symbol="S_x", **_POS),
            Param("section_modulus_y", "Elastic section modulus, weak axis.", unit="cm**3", symbol="S_y", **_POS),
            Param(
                "unbraced_length",
                "Distance between the braces of the compression flange.",
                unit="mm",
                symbol="l",
                **_POS,
            ),
            Param(
                "compact", "yes: flange and web are compact by the specification.", kind="choice", choices=("yes", "no")
            ),
            Param(
                "axial_load",
                "Axial compression, service loads.",
                unit="kN",
                symbol="P",
                hard_min=0.0,
                default=0.0,
                default_reason="No axial force.",
            ),
            Param(
                "moment_x",
                "Moment about the strong axis, service loads.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
                default=0.0,
                default_reason="No moment.",
            ),
            Param(
                "moment_y",
                "Moment about the weak axis, service loads.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
                default=0.0,
                default_reason="No moment.",
            ),
            Param(
                "shear",
                "Shear force, service loads.",
                unit="kN",
                symbol="V",
                hard_min=0.0,
                default=0.0,
                default_reason="No shear force.",
            ),
            Param(
                "stiffener_spacing",
                "Clear distance between the web stiffeners.",
                unit="mm",
                symbol="a",
                required=False,
                **_POS,
            ),
            Param(
                "bending_coefficient",
                "Factor of the specification for the shape of the moment diagram between the braces.",
                unit="1",
                symbol="C_b",
                default=1.0,
                default_reason="Uniform moment, on the safe side.",
                hard_min=1.0,
            ),
            Param(
                "moment_factor_x",
                "Factor for the moments in the interaction formula, strong axis.",
                unit="1",
                symbol="C_mx",
                default=1.0,
                default_reason="On the safe side.",
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "moment_factor_y",
                "The same for the weak axis.",
                unit="1",
                symbol="C_my",
                default=1.0,
                default_reason="On the safe side.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output("combined_ratio", "Combined stress ratio that governs.", "1", "U"),
            Output("allowable_axial_stress", "Allowable axial stress.", "MPa", "F_a"),
            Output("allowable_bending_stress", "Allowable bending stress, strong axis.", "MPa", "F_bx"),
            Output("allowable_weak_bending_stress", "Allowable bending stress, weak axis.", "MPa", "F_by"),
            Output("allowable_shear_stress", "Allowable shear stress.", "MPa", "F_v"),
            Output("stability_ratio", "Stability formula (1.6-1a), or (1.6-2) for a small axial force.", "1", "U_a"),
            Output("strength_ratio", "Formula (1.6-1b) at the ends of the member.", "1", "U_b"),
            Output("shear_ratio", "Shear stress over allowable stress.", "1", "f_v/F_v"),
            Output("axial_stress", "Axial stress.", "MPa", "f_a", intermediate=True),
            Output("bending_stress_x", "Bending stress, strong axis.", "MPa", "f_bx", intermediate=True),
            Output("bending_stress_y", "Bending stress, weak axis.", "MPa", "f_by", intermediate=True),
            Output("shear_stress", "Shear stress.", "MPa", "f_v", intermediate=True),
            Output("compact_length", "Largest unbraced length for 0.66·F_y.", "mm", "L_c", intermediate=True),
            Output("bracing_length", "Largest unbraced length for 0.60·F_y.", "mm", "L_u", intermediate=True),
        ),
        formulas=(
            "stresses in ksi, lengths in inches, E = 29000 ksi",
            "C_c = √(2·π²·E/F_y)",
            "Kl/r ≤ C_c: F_a = (1 − r²/2)·F_y/(5/3 + 3·r/8 − r³/8), r = (Kl/r)/C_c",
            "Kl/r > C_c: F_a = 12·π²·E/(23·(Kl/r)²)",
            "l ≤ L_c = min(76·b_f/√(F_y); 20000/((d/A_f)·F_y)), compact: F_b = 0.66·F_y",
            "l ≤ L_u = max(r_T·√(102000·C_b/F_y); 20000·C_b/((d/A_f)·F_y)): F_b = 0.60·F_y",
            "(l/r_T)² ≤ 510000·C_b/F_y: F_b1 = (2/3 − F_y·(l/r_T)²/(1530000·C_b))·F_y",
            "(l/r_T)² > 510000·C_b/F_y: F_b1 = 170000·C_b/(l/r_T)²",
            "l > L_u: F_b = max(F_b1; 12000·C_b/(l·d/A_f)) ≤ 0.60·F_y",
            "F_by = 0.75·F_y (compact)",
            "f_a/F_a + Σ(C_m·f_b/((1 − f_a/F_e)·F_b)) ≤ 1, F_e = 12·π²·E/(23·(Kl/r)²)",
            "f_a/(0.60·F_y) + Σ(f_b/F_b) ≤ 1",
            "f_a/F_a ≤ 0.15: f_a/F_a + Σ(f_b/F_b) ≤ 1",
            "F_v = F_y·C_v/2.89 ≤ 0.40·F_y",
            "C_v = 45000·k/(F_y·(h/t)²), or 190·√(k/F_y)/(h/t) when above 0.8",
        ),
        assumptions=(
            "Loads are service loads. The safety factor is inside the allowable stresses.",
            "The slenderness about each axis is that of the plane of bending. The strong axis moment bends about x.",
            "A section that is not compact gets 0.60·F_y about both axes.",
        ),
        limitations=(
            "The specification has been withdrawn. Use it to check an old structure or an old calculation, and take ANSI/AISC 360 for new work.",
            "The formulas come from articles of 1972 to 1988 that quote the specification in the seventh and eighth edition of the Manual. The ninth edition may differ in some limits.",
            "The factor C_b and the compactness are inputs. Members with slender flanges, tension members and tension field action are not covered.",
            "The increase of one third for wind and earthquake is not applied.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="M. K. S. Phang and E. Celenza, Direct design of columns subjected to combined loading",
                publisher="American Institute of Steel Construction, Engineering Journal, October 1972",
                url="https://ej.aisc.org/index.php/engj/article/download/195/194",
                license_status="method_cited",
                section="formulas (1.5-1), (1.6-1a), (1.6-1b) and (1.6-2)",
                note="Allowable axial stress and the three interaction formulas. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
            Source(
                title="N. Maitra, Allowable stress for bending members",
                publisher="American Institute of Steel Construction, Engineering Journal, 4th quarter 1982",
                url="https://ej.aisc.org/index.php/engj/article/download/387/386/386",
                license_status="method_cited",
                section="cases 1 to 3, formulas (1.5-6a), (1.5-6b) and (1.5-7)",
                note="Allowable bending stress by unbraced length. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
            Source(
                title="W. H. Fleischer, Design and optimization of plate girders and weld-fabricated beams for building construction",
                publisher="American Institute of Steel Construction, Engineering Journal, 1st quarter 1985",
                url="https://ej.aisc.org/index.php/engj/article/download/437/436",
                license_status="method_cited",
                section="equations 6 and 7",
                note="Allowable shear stress of the web. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
            Source(
                title="M. K. S. Phang and R. C. Babyak, Simplified solution to interaction equation",
                publisher="American Institute of Steel Construction, Engineering Journal, 1st quarter 1975",
                url="https://ej.aisc.org/index.php/engj/article/view/235",
                license_status="method_cited",
                section="examples 1 to 3",
                note="Three worked columns and the weak-axis stress 0.75·F_y. Method cited; text not reproduced. Read from the page images on 2026-12-23.",
            ),
        ),
        related=(
            "mechanical/G-1006",
            "mechanical/G-4602",
        ),
        formula=_formula,
    )
)
