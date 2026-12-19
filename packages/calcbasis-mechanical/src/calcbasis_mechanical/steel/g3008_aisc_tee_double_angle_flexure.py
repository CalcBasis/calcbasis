"""mechanical/G-3008 — tees and double angles loaded in the plane of symmetry, AISC 360 section F9."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3009_aisc_single_angle_flexure import local_buckling_stress_factor, ltb_strength

CALC_ID = "mechanical/G-3008"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_F9 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter F, section F9, with section "
    "F10.2 and F10.3 and table B4.1b",
    publisher="AISC",
    license_status="method_cited",
    section="F9, equations F9-1 to F9-19; F10-2, F10-3, F10-6 to F10-8; table B4.1b cases 10 and 14",
    note="Yielding M_n = M_p: F_y·Z_x ≤ 1.6M_y with the stem or web legs in tension, M_y for tee stems in "
    "compression, 1.5M_y for double-angle web legs in compression; M_y = F_y·S_x. Lateral-torsional buckling "
    "with the stem in tension: none for L_b ≤ L_p, M_p − (M_p − M_y)(L_b − L_p)/(L_r − L_p) up to L_r, then "
    "M_cr; L_p = 1.76·r_y·√(E/F_y), L_r = 1.95·(E/F_y)·√(I_y·J)/S_x·√(2.36·(F_y/E)·d·S_x/J + 1). M_cr = "
    "1.95·E/L_b·√(I_y·J)·(B + √(1 + B²)), B = ±2.3·(d/L_b)·√(I_y/J), minus with the stem in compression; "
    "then M_n = M_cr ≤ M_y for tees and F10-2/F10-3 for double angles. Tee flange local buckling: limits "
    "0.38 and 1.0·√(E/F_y) on b_f/2t_f, M_n = M_p − (M_p − 0.7F_y·S_xc)(λ − λ_pf)/(λ_rf − λ_pf) ≤ 1.6M_y, "
    "slender 0.7E·S_xc/(b_f/2t_f)². Tee stem local buckling: M_n = F_cr·S_x, F_cr = F_y to d/t_w = 0.84·√(E/F_y), "
    "(1.43 − 0.515·(d/t_w)·√(F_y/E))·F_y to 1.52·√(E/F_y), then 1.52E/(d/t_w)². Double-angle legs in "
    "compression by F10.3 (limits 0.54 and 0.91·√(E/F_y)). φ_b = 0.90, Ω_b = 1.67. Method cited; text not "
    "reproduced. Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-19; the "
    "2022 edition was not read.",
)

SHAPES = ("tee", "double_angle")
LIMIT_STATES = {1.0: "yielding", 2.0: "lateral-torsional buckling", 3.0: "flange local buckling", 4.0: "stem"}


def tension_lengths(e: float, fy: float, ry: float, iy: float, j: float, sx: float, d: float) -> tuple[float, float]:
    """L_p and L_r (mm) of F9-8 and F9-9, for stems and web legs in tension."""
    lp = 1.76 * ry * math.sqrt(e / fy)
    lr = 1.95 * (e / fy) * math.sqrt(iy * j) / sx * math.sqrt(2.36 * (fy / e) * d * sx / j + 1.0)
    return lp, lr


def critical_moment(e: float, lb: float, iy: float, j: float, d: float, stem_in_tension: bool) -> float:
    """M_cr of F9-10 (N·mm) with B from F9-11 (stem in tension) or F9-12 (stem in compression)."""
    b = 2.3 * (d / lb) * math.sqrt(iy / j)
    if not stem_in_tension:
        b = -b
    return 1.95 * e / lb * math.sqrt(iy * j) * (b + math.sqrt(1.0 + b * b))


def stem_critical_stress(ratio: float, e: float, fy: float) -> float:
    """F_cr of a tee stem in flexural compression, F9-17 to F9-19 (MPa)."""
    root = math.sqrt(e / fy)
    if ratio <= 0.84 * root:
        return fy
    if ratio <= 1.52 * root:
        return (1.43 - 0.515 * ratio / root) * fy
    return 1.52 * e / ratio**2


def _formula(v, ctx):
    shape, fy, e = v["shape"], v["yield_strength"], v["elastic_modulus"]
    tension = v["stem_stress"] == "tension"
    sx, d, tw = v["section_modulus"], v["stem_depth"], v["stem_thickness"]
    lb, iy, j = v["unbraced_length"], v["minor_inertia"], v["torsion_constant"]
    if d <= tw:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the stem depth (or web leg width) d = {d:g} mm is not larger than its thickness. No result "
            "is returned.",
            hint="Give d as the full depth of the tee or the full width of the web leg.",
        )
    my = fy * sx
    out = {"yield_moment": my / 1.0e6, "stem_slenderness": d / tw}
    if tension:
        for name in ("plastic_modulus", "radius_of_gyration", "flange_modulus"):
            if v[name] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID} needs {name} when the stem or web legs are in tension. No result is returned.",
                    hint=f"Give {name} with its unit.",
                )
        mp = min(fy * v["plastic_modulus"], 1.6 * my)
    else:
        mp = my if shape == "tee" else 1.5 * my
    out["plastic_moment"] = mp / 1.0e6
    nominal, governing = mp, 1.0

    mcr = critical_moment(e, lb, iy, j, d, tension)
    out["critical_moment"] = mcr / 1.0e6
    if tension:
        lp, lr = tension_lengths(e, fy, v["radius_of_gyration"], iy, j, sx, d)
        out["lp"], out["lr"] = lp, lr
        if lb <= lp:
            ltb = None
        elif lb <= lr:
            ltb = mp - (mp - my) * (lb - lp) / (lr - lp)
        else:
            ltb = mcr
    elif shape == "tee":
        ltb = min(mcr, my)
    else:
        ltb = ltb_strength(my, mcr)
    if ltb is not None:
        out["ltb_strength"] = ltb / 1.0e6
        if ltb < nominal:
            nominal, governing = ltb, 2.0

    if tension:
        bf, tf, sxc = v["flange_width"], v["flange_thickness"], v["flange_modulus"]
        if bf is None or tf is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs flange_width and flange_thickness when the flange is in compression. No result is "
                "returned.",
                hint="Give the flange width and thickness (for double angles, the width and thickness of one "
                "flange leg).",
            )
        root = math.sqrt(e / fy)
        flb = None
        if shape == "tee":
            lam = bf / (2.0 * tf)
            lpf, lrf = 0.38 * root, 1.0 * root
            if lam > lrf:
                flb = 0.7 * e * sxc / lam**2
            elif lam > lpf:
                flb = min(mp - (mp - 0.7 * fy * sxc) * (lam - lpf) / (lrf - lpf), 1.6 * my)
        else:
            lam = bf / tf
            factor, leg_class = local_buckling_stress_factor(lam, e, fy)
            if leg_class != "compact":
                flb = factor * fy * sxc
        out["flange_slenderness"] = lam
        if flb is not None:
            out["flb_strength"] = flb / 1.0e6
            ctx.warn("flange_not_compact", f"The flange slenderness {lam:.2f} is beyond the compact limit.")
            if flb < nominal:
                nominal, governing = flb, 3.0
    else:
        ratio = d / tw
        if shape == "tee":
            stem = stem_critical_stress(ratio, e, fy) * sx
            compact = ratio <= 0.84 * math.sqrt(e / fy)
        else:
            factor, leg_class = local_buckling_stress_factor(ratio, e, fy)
            compact = leg_class == "compact"
            stem = None if compact else factor * fy * sx
        if stem is not None:
            out["stem_strength"] = stem / 1.0e6
            if not compact:
                ctx.warn("stem_not_compact", f"d/t_w = {ratio:.2f} is beyond the compact limit.")
            if stem < nominal:
                nominal, governing = stem, 4.0

    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out.update(
        {
            "available_strength": available / 1.0e6,
            "nominal_strength": nominal / 1.0e6,
            "governing_limit_state": governing,
        }
    )
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / out["available_strength"]
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required moment is {out['utilization']:.2f} times the available flexural strength.",
            )
    return out


def _p(name, description, unit, symbol, **k):
    return Param(name, description, unit=unit, symbol=symbol, **_POS, **k)


register(
    Calculation(
        id=CALC_ID,
        name="Tees and double angles bent in the plane of symmetry (AISC 360 F9)",
        version="1.0.0",
        summary=(
            "Flexural strength of a tee or a double angle bent in its plane of symmetry, by AISC 360 section F9. "
            "With the stem (or web legs) in tension it checks yielding, lateral-torsional buckling and local "
            "buckling of the flange; with the stem in compression it checks yielding, lateral-torsional buckling "
            "and local buckling of the stem or web legs. Reports the lowest. φ_b = 0.90, Ω_b = 1.67."
        ),
        keywords=(
            "AISC 360",
            "F9",
            "tee flexure",
            "WT bending",
            "double angle flexure",
            "stem in compression",
            "stem local buckling",
            "flange local buckling",
            "lateral-torsional buckling tee",
            "LRFD",
            "ASD",
            "美标",
            "T 形截面受弯",
            "双角钢受弯",
            "腹板受压",
            "受弯承载力",
        ),
        inputs=(
            Param(
                "shape",
                "tee: a tee (WT, MT, ST or built-up). double_angle: two angles back to back, with the outstanding "
                "legs as the flange and the legs in the plane of bending as the web.",
                kind="choice",
                choices=SHAPES,
            ),
            Param(
                "stem_stress",
                "Whether the tip of the stem (or of the web legs) is in tension or in compression under the moment. "
                "Use compression if it is in compression anywhere along the unbraced length.",
                kind="choice",
                choices=("tension", "compression"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            _p(
                "section_modulus",
                "Elastic section modulus about the axis of bending, to the tip of the stem "
                "(the smaller modulus of a tee). Used for M_y = F_y·S_x.",
                "mm**3",
                "S_x",
            ),
            _p("stem_depth", "Depth of the tee, or width of the web leg of the double angle.", "mm", "d"),
            _p("stem_thickness", "Stem thickness, or web leg thickness.", "mm", "t_w"),
            _p("unbraced_length", "Laterally unbraced length.", "mm", "L_b"),
            _p(
                "minor_inertia",
                "Moment of inertia about the axis of symmetry (y axis) of the whole section.",
                "mm**4",
                "I_y",
            ),
            _p("torsion_constant", "St. Venant torsion constant of the whole section.", "mm**4", "J"),
            Param(
                "design_basis",
                "LRFD: φ_b·M_n, to compare with factored loads. ASD: M_n/Ω_b, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            _p(
                "plastic_modulus",
                "Plastic section modulus about the axis of bending. Needed with the stem in tension.",
                "mm**3",
                "Z_x",
                required=False,
            ),
            _p(
                "radius_of_gyration",
                "Radius of gyration about the y axis of the whole section. Needed with the stem in tension.",
                "mm",
                "r_y",
                required=False,
            ),
            _p(
                "flange_modulus",
                "Elastic section modulus referred to the compression flange. Needed with the stem in tension.",
                "mm**3",
                "S_xc",
                required=False,
            ),
            _p(
                "flange_width",
                "Flange width b_f of a tee, or width of one flange leg of a double angle. Needed "
                "with the stem in tension.",
                "mm",
                "b_f",
                required=False,
            ),
            _p(
                "flange_thickness",
                "Flange thickness, or flange leg thickness. Needed with the stem in tension.",
                "mm",
                "t_f",
                required=False,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity of steel.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
            Param(
                "required_strength",
                "Required flexural strength on the same basis (M_u for LRFD, M_a for ASD). Optional.",
                unit="kN*m",
                symbol="M_r",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_b·M_n (LRFD) or M_n/Ω_b (ASD).", "kN*m", "M_c"),
            Output("nominal_strength", "Nominal flexural strength.", "kN*m", "M_n"),
            Output("utilization", "M_r/M_c, when the required strength is given.", "1"),
            Output(
                "governing_limit_state",
                "1 = yielding, 2 = lateral-torsional buckling, 3 = flange local buckling, 4 = local buckling of "
                "the stem or web legs.",
                "1",
            ),
            Output("plastic_moment", "M_p for the yielding limit state.", "kN*m", "M_p", intermediate=True),
            Output("yield_moment", "M_y = F_y·S_x.", "kN*m", "M_y", intermediate=True),
            Output("critical_moment", "Elastic lateral-torsional buckling moment.", "kN*m", "M_cr", intermediate=True),
            Output("lp", "Limiting length L_p (stem in tension).", "mm", "L_p", intermediate=True),
            Output("lr", "Limiting length L_r (stem in tension).", "mm", "L_r", intermediate=True),
            Output("ltb_strength", "Nominal strength for lateral-torsional buckling.", "kN*m", intermediate=True),
            Output("flb_strength", "Nominal strength for flange local buckling.", "kN*m", intermediate=True),
            Output(
                "stem_strength",
                "Nominal strength for local buckling of the stem or web legs.",
                "kN*m",
                intermediate=True,
            ),
            Output(
                "flange_slenderness", "b_f/2t_f (tee) or b/t (double-angle flange leg).", "1", "λ_f", intermediate=True
            ),
            Output("stem_slenderness", "d/t_w.", "1", "d/t_w", intermediate=True),
        ),
        formulas=(
            "stem in tension: M_p = F_y·Z_x ≤ 1.6·M_y, M_y = F_y·S_x",
            "stem in compression: M_p = M_y (tee), 1.5·M_y (double angle)",
            "L_p < L_b ≤ L_r: M_n = M_p − (M_p − M_y)·(L_b − L_p)/(L_r − L_p)",
            "L_b > L_r: M_n = M_cr",
            "L_p = 1.76·r_y·√(E/F_y)",
            "L_r = 1.95·(E/F_y)·√(I_y·J)/S_x·√(2.36·(F_y/E)·d·S_x/J + 1)",
            "M_cr = 1.95·E/L_b·√(I_y·J)·(B + √(1 + B²))",
            "B = ±2.3·(d/L_b)·√(I_y/J), minus with the stem in compression",
            "tee stem in compression: M_n = M_cr ≤ M_y",
            "double angles, web legs in compression: F10-2, F10-3 with M_cr",
            "tee flange, noncompact: M_n = M_p − (M_p − 0.7·F_y·S_xc)·r ≤ 1.6·M_y",
            "r = (λ − λ_pf)/(λ_rf − λ_pf)",
            "tee flange, slender: M_n = 0.7·E·S_xc/(b_f/2t_f)²",
            "tee stem: M_n = F_cr·S_x",
            "F_cr = F_y, (1.43 − 0.515·(d/t_w)·√(F_y/E))·F_y or 1.52·E/(d/t_w)²",
            "double-angle legs in compression: F10-6 to F10-8 with S_c",
        ),
        assumptions=(
            "The moment acts in the plane of symmetry. For double angles the two angles act together and the "
            "section properties are those of the pair.",
            "The flange of a tee is a rolled-shape flange (table B4.1b case 10).",
        ),
        limitations=(
            "Section properties are inputs; for double angles with a gap the properties must include the gap.",
            "Bending about the axis of symmetry, and tees or double angles loaded out of the plane of symmetry, "
            "are not covered.",
            "AISC 360-22 was not read; check the edition your project uses.",
        ),
        sources=(AISC_F9,),
        related=("mechanical/G-3009", "mechanical/G-3403", "mechanical/G-3013", "mechanical/G-4003"),
        formula=_formula,
    )
)
