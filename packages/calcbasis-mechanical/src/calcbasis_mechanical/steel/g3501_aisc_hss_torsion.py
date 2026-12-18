"""mechanical/G-3501 — torsional strength of round and rectangular HSS, AISC 360 section H3.1."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3501"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_H31 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter H, section H3.1 (round and "
    "rectangular HSS subjected to torsion)",
    publisher="AISC",
    license_status="method_cited",
    note="T_n = F_cr·C. Round: F_cr = larger of 1.23·E/(√(L/D)·(D/t)^(5/4)) and 0.60·E/(D/t)^(3/2), not above "
    "0.6·F_y; C = π·(D − t)²·t/2. Rectangular: F_cr = 0.6·F_y for h/t ≤ 2.45·√(E/F_y); "
    "0.6·F_y·2.45·√(E/F_y)/(h/t) up to 3.07·√(E/F_y); 0.458·π²·E/(h/t)² up to 260; C = 2·(B − t)·(H − t)·t − "
    "4.5·(4 − π)·t³. φ_T = 0.90, Ω_T = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def _need(v, name, shape):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{name} is needed for a {shape} HSS.",
            hint="Round: diameter and length. Rectangular: width, height and wall_slenderness.",
        )
    return v[name]


def round_critical_stress(fy: float, e: float, diameter: float, thickness: float, length: float) -> float:
    """F_cr of a round HSS in torsion."""
    ratio = diameter / thickness
    buckling = max(1.23 * e / (math.sqrt(length / diameter) * ratio**1.25), 0.60 * e / ratio**1.5)
    return min(buckling, 0.6 * fy)


def rectangular_critical_stress(fy: float, e: float, ratio: float) -> float:
    """F_cr of a rectangular HSS in torsion for the wall slenderness h/t of the longer side."""
    root = math.sqrt(e / fy)
    if ratio <= 2.45 * root:
        return 0.6 * fy
    if ratio <= 3.07 * root:
        return 0.6 * fy * 2.45 * root / ratio
    return 0.458 * math.pi**2 * e / ratio**2


def _formula(v, ctx):
    fy, e, t = v["yield_strength"], v["elastic_modulus"], v["thickness"]
    if v["shape"] == "round":
        d = _need(v, "diameter", "round")
        length = _need(v, "length", "round")
        if t >= d / 2.0:
            raise CalcError(
                "out_of_scope",
                "The wall thickness must be less than half the diameter.",
                hint="Check the diameter and thickness; a solid bar is not an HSS.",
            )
        fcr = round_critical_stress(fy, e, d, t, length)
        constant = math.pi * (d - t) ** 2 * t / 2.0
    else:
        width, height = _need(v, "width", "rectangular"), _need(v, "height", "rectangular")
        ratio = _need(v, "wall_slenderness", "rectangular")
        if t >= min(width, height) / 2.0:
            raise CalcError(
                "out_of_scope",
                "The wall thickness must be less than half the smaller side.",
                hint="Check the width, height and thickness.",
            )
        if ratio > 260.0:
            raise CalcError(
                "out_of_scope",
                f"h/t = {ratio:.0f} is above 260, the limit of section H3.1.",
                hint="Use a thicker wall; AISC 360 gives no torsional strength beyond h/t = 260.",
            )
        fcr = rectangular_critical_stress(fy, e, ratio)
        constant = 2.0 * (width - t) * (height - t) * t - 4.5 * (4.0 - math.pi) * t**3
    nominal = fcr * constant / 1.0e6
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out = {
        "available_strength": available,
        "nominal_strength": nominal,
        "critical_stress": fcr,
        "torsional_constant": constant,
    }
    if fcr < 0.6 * fy * (1.0 - 1e-12):
        ctx.warn("wall_buckling", f"The wall buckles before it yields in shear: F_cr = {fcr:.0f} MPa.")
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required torque is {out['utilization']:.2f} times the available torsional strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional strength of round and rectangular HSS (AISC 360 H3.1)",
        version="1.0.0",
        summary=(
            "Torsional strength of a round or rectangular hollow structural section by AISC 360 section H3.1: "
            "the critical shear stress times the torsional constant C. For most HSS the wall yields in shear "
            "at 0.6·F_y before it buckles. Use the design wall thickness."
        ),
        keywords=(
            "AISC 360",
            "H3.1",
            "HSS torsion",
            "torsional strength",
            "round HSS",
            "rectangular HSS",
            "torsional constant C",
            "LRFD",
            "ASD",
            "美标",
            "受扭承载力",
            "圆管受扭",
            "矩形管受扭",
            "扭矩",
        ),
        inputs=(
            Param("shape", "round or rectangular HSS.", kind="choice", choices=("round", "rectangular")),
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
            Param(
                "thickness",
                "Design wall thickness (0.93 times the nominal for ERW HSS to ASTM A500).",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_T·T_n, to compare with factored loads. ASD: T_n/Ω_T, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param("diameter", "Outside diameter of a round HSS.", unit="mm", symbol="D", required=False, **_POS),
            Param(
                "length",
                "Length of a round HSS member, which enters its buckling stress.",
                unit="mm",
                symbol="L",
                required=False,
                **_POS,
            ),
            Param("width", "Outside width B of a rectangular HSS.", unit="mm", symbol="B", required=False, **_POS),
            Param("height", "Outside height H of a rectangular HSS.", unit="mm", symbol="H", required=False, **_POS),
            Param(
                "wall_slenderness",
                "h/t of the longer wall of a rectangular HSS: flat width over design thickness, as tabulated in "
                "the Manual.",
                symbol="h/t",
                required=False,
                **_POS,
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
                "Required torsional strength on the same basis (T_u for LRFD, T_a for ASD). Optional.",
                unit="kN*m",
                symbol="T_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_T·T_n (LRFD) or T_n/Ω_T (ASD).", "kN*m", "T_c"),
            Output("nominal_strength", "Nominal torsional strength.", "kN*m", "T_n"),
            Output("utilization", "required_strength / available strength (when the torque is given).", "1"),
            Output("critical_stress", "Critical shear stress.", "MPa", "F_cr", intermediate=True),
            Output("torsional_constant", "HSS torsional constant.", "mm**3", "C", intermediate=True),
        ),
        formulas=(
            "T_n = F_cr·C",
            "round: C = π·(D − t)²·t/2",
            "round: F_cr = max[1.23·E/(√(L/D)·(D/t)^(5/4)), 0.60·E/(D/t)^(3/2)] ≤ 0.6·F_y",
            "rectangular: C = 2·(B − t)·(H − t)·t − 4.5·(4 − π)·t³",
            "h/t ≤ 2.45·√(E/F_y): F_cr = 0.6·F_y",
            "2.45·√(E/F_y) < h/t ≤ 3.07·√(E/F_y): F_cr = 0.6·F_y·2.45·√(E/F_y)/(h/t)",
            "3.07·√(E/F_y) < h/t ≤ 260: F_cr = 0.458·π²·E/(h/t)²",
            "φ_T = 0.90 (LRFD),   Ω_T = 1.67 (ASD)",
        ),
        assumptions=("Pure torsion. The ends are free to warp, which hardly matters for closed sections.",),
        limitations=(
            "Torsion combined with shear, bending or axial force is checked by section H3.2, not here.",
            "Rectangular HSS with h/t above 260 are refused.",
            "Open sections in torsion are not covered.",
        ),
        sources=(AISC_H31,),
        related=("mechanical/G-3404", "mechanical/G-3509", "mechanical/G-1202", "mechanical/G-1203"),
        formula=_formula,
    )
)
