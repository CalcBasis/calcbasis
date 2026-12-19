"""mechanical/G-2304 — GB 50017 equivalent slenderness for torsional and flexural-torsional buckling."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2304"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="7.2.2, expressions (7.2.2-3) to (7.2.2-22)",
    note="Slenderness of solid-web compression members by buckling mode: torsional slenderness λ_z from I_0, "
    "I_t and I_ω (7.2.2-3); flexural-torsional slenderness λ_yz of a singly symmetric section (7.2.2-4); the "
    "simplified expressions for double angles forming a T (7.2.2-5 to 7.2.2-13) and for a single unequal "
    "angle (7.2.2-20 to 7.2.2-22); and λ_xyz = π·√(E·A/N_xyz) for a section without an axis of symmetry, "
    "with N_xyz the lowest root of the cubic (7.2.2-15). I_0 is formed here as A·i_0², which is its "
    "definition. Method cited; text not reproduced. Checked against a public online copy of the text of "
    "GB 50017-2017 on 2026-12-19.",
)

GENERAL = ("doubly_symmetric", "singly_symmetric", "unsymmetric")
# section type -> (coefficient in the bracket, coefficient of the width-to-thickness ratio for λ_z)
SIMPLIFIED = {
    "double_equal_angle": (0.16, 3.9),
    "double_angle_long_legs_together": (0.25, 5.1),
    "double_angle_short_legs_together": (0.06, 3.7),
    "single_unequal_angle": (0.25, 4.21),
}
TYPES = GENERAL + tuple(SIMPLIFIED)


def simplified_slenderness(flexural: float, torsional: float, coefficient: float) -> float:
    """Larger of the two slendernesses times [1 + k·(smaller/larger)²]."""
    large, small = max(flexural, torsional), min(flexural, torsional)
    return large * (1.0 + coefficient * (small / large) ** 2)


def flexural_torsional_slenderness(lam_y: float, lam_z: float, offset: float, polar_radius: float) -> float:
    """Expression (7.2.2-4)."""
    total = lam_y**2 + lam_z**2
    root = math.sqrt(total**2 - 4.0 * (1.0 - (offset / polar_radius) ** 2) * lam_y**2 * lam_z**2)
    return math.sqrt((total + root) / 2.0)


def lowest_buckling_load(n_x: float, n_y: float, n_z: float, x_ratio: float, y_ratio: float) -> float:
    """Lowest root of (7.2.2-15); x_ratio = x_s/i_0, y_ratio = y_s/i_0."""

    def cubic(n):
        return (n_x - n) * (n_y - n) * (n_z - n) - n**2 * (n_x - n) * y_ratio**2 - n**2 * (n_y - n) * x_ratio**2

    low, high = 0.0, min(n_x, n_y, n_z)
    if cubic(high) >= 0.0:
        return high
    for _ in range(200):
        mid = 0.5 * (low + high)
        if cubic(mid) > 0.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def _need(v, names, kind):
    missing = [n for n in names if v[n] is None]
    if missing:
        raise CalcError(
            "invalid_value",
            f"A {kind.replace('_', ' ')} section needs: {', '.join(missing)}.",
            hint=f"Enter {' and '.join(missing)}.",
        )


def _formula(v, ctx):
    kind = v["section_type"]
    if kind in SIMPLIFIED:
        _need(v, ["slenderness_y", "leg_width", "thickness"], kind)
        coefficient, width_factor = SIMPLIFIED[kind]
        lam_z = width_factor * v["leg_width"] / v["thickness"]
        lam = simplified_slenderness(v["slenderness_y"], lam_z, coefficient)
        return {
            "torsional_slenderness": lam_z,
            "equivalent_slenderness": lam,
            "slenderness_increase": lam / v["slenderness_y"],
        }

    _need(v, ["gross_area", "radius_x", "radius_y", "torsion_constant", "warping_constant"], kind)
    area, i_x, i_y = v["gross_area"], v["radius_x"], v["radius_y"]
    i_t, i_w, l_w = v["torsion_constant"], v["warping_constant"], v["torsional_length"]
    x_s = v["shear_centre_x"] if kind == "unsymmetric" else 0.0
    y_s = v["shear_centre_y"] if kind != "doubly_symmetric" else 0.0
    if i_w > 0.0 and l_w is None:
        raise CalcError(
            "invalid_value",
            "With a warping constant above zero the effective length for torsional buckling is needed.",
            hint="Enter torsional_length, or set warping_constant to 0 for a cruciform section.",
        )
    polar_sq = i_x**2 + i_y**2 + x_s**2 + y_s**2
    polar = math.sqrt(polar_sq)
    warping = i_w / l_w**2 if i_w > 0.0 else 0.0
    lam_z = math.sqrt(area * polar_sq / (i_t / 25.7 + warping))
    out = {"torsional_slenderness": lam_z, "polar_radius": polar}
    if kind == "doubly_symmetric":
        out["equivalent_slenderness"] = lam_z
        return out
    if kind == "singly_symmetric":
        _need(v, ["slenderness_y"], kind)
        if y_s == 0.0:
            ctx.warn(
                "no_offset",
                "With the shear centre at the centroid the result is simply the larger of λ_y and λ_z.",
            )
        lam = flexural_torsional_slenderness(v["slenderness_y"], lam_z, y_s, polar)
        out["equivalent_slenderness"] = lam
        out["slenderness_increase"] = lam / v["slenderness_y"]
        return out

    _need(v, ["slenderness_x", "slenderness_y"], kind)
    e_mod, g_mod = v["elastic_modulus"], v["shear_modulus"]
    n_x = math.pi**2 * e_mod * area / v["slenderness_x"] ** 2
    n_y = math.pi**2 * e_mod * area / v["slenderness_y"] ** 2
    n_z = (math.pi**2 * e_mod * warping + g_mod * i_t) / polar_sq
    n_xyz = lowest_buckling_load(n_x, n_y, n_z, x_s / polar, y_s / polar)
    lam = math.pi * math.sqrt(e_mod * area / n_xyz)
    out["equivalent_slenderness"] = lam
    out["slenderness_increase"] = lam / max(v["slenderness_x"], v["slenderness_y"])
    out["critical_load"] = n_xyz
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equivalent slenderness for torsional and flexural-torsional buckling (GB 50017)",
        version="1.0.0",
        summary=(
            "Slenderness to use in the stability check of clause 7.2.1 when a solid-web compression member "
            "buckles by twisting or by bending with twisting, GB 50017 clause 7.2.2: the torsional slenderness "
            "λ_z, the flexural-torsional slenderness λ_yz of a singly symmetric section, the simplified "
            "expressions for double angles and a single unequal angle, and λ_xyz for a section without an "
            "axis of symmetry."
        ),
        keywords=(
            "GB 50017 flexural-torsional buckling",
            "torsional buckling slenderness",
            "double angle equivalent slenderness",
            "tee section compression member",
            "换算长细比",
            "弯扭屈曲",
            "扭转屈曲",
            "双角钢换算长细比",
            "单轴对称截面",
        ),
        inputs=(
            Param(
                "section_type",
                "doubly_symmetric (torsional buckling), singly_symmetric (general expression), unsymmetric, or "
                "one of the simplified cases: double_equal_angle, double_angle_long_legs_together, "
                "double_angle_short_legs_together, single_unequal_angle.",
                kind="choice",
                choices=TYPES,
            ),
            Param(
                "slenderness_y",
                "Flexural slenderness about the axis of symmetry y; for a single unequal angle, about its "
                "weak principal axis v; for an unsymmetric section, about the principal axis y.",
                symbol="λ_y",
                required=False,
                **_POS,
            ),
            Param(
                "slenderness_x",
                "Flexural slenderness about the principal axis x, for an unsymmetric section.",
                symbol="λ_x",
                required=False,
                **_POS,
            ),
            Param(
                "leg_width",
                "Simplified cases: leg width b of an equal angle; the short leg b_2 for long legs together; the "
                "long leg b_1 for short legs together and for a single unequal angle.",
                unit="mm",
                symbol="b",
                required=False,
                **_POS,
            ),
            Param(
                "thickness",
                "Angle leg thickness, for the simplified cases.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param("gross_area", "Gross area of the section.", unit="mm**2", symbol="A", required=False, **_POS),
            Param(
                "radius_x",
                "Radius of gyration about the principal axis x.",
                unit="mm",
                symbol="i_x",
                required=False,
                **_POS,
            ),
            Param(
                "radius_y",
                "Radius of gyration about the principal axis y.",
                unit="mm",
                symbol="i_y",
                required=False,
                **_POS,
            ),
            Param(
                "shear_centre_y",
                "Distance from the centroid to the shear centre along the axis of symmetry y (its y coordinate "
                "for an unsymmetric section).",
                unit="mm",
                symbol="y_s",
                default=0.0,
                default_reason="0 puts the shear centre at the centroid.",
            ),
            Param(
                "shear_centre_x",
                "x coordinate of the shear centre from the centroid, for an unsymmetric section.",
                unit="mm",
                symbol="x_s",
                default=0.0,
                default_reason="0 puts the shear centre on the y axis.",
            ),
            Param(
                "torsion_constant", "St Venant torsion constant.", unit="mm**4", symbol="I_t", required=False, **_POS
            ),
            Param(
                "warping_constant",
                "Warping constant about the shear centre; 0 for cruciform, angle and tee sections.",
                unit="mm**6",
                symbol="I_ω",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "torsional_length",
                "Effective length for torsional buckling: the member length with pinned ends free to warp, "
                "half of it with both ends fixed and fully restrained against warping.",
                unit="mm",
                symbol="l_ω",
                required=False,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Elastic modulus, for an unsymmetric section.",
                unit="MPa",
                symbol="E",
                default=206000.0,
                default_reason="GB 50017 Table 4.4.8.",
                **_POS,
            ),
            Param(
                "shear_modulus",
                "Shear modulus, for an unsymmetric section.",
                unit="MPa",
                symbol="G",
                default=79000.0,
                default_reason="GB 50017 Table 4.4.8.",
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "equivalent_slenderness",
                "Slenderness for the buckling mode: λ_z, λ_yz or λ_xyz.",
                "1",
                "λ_eq",
            ),
            Output("torsional_slenderness", "Torsional slenderness.", "1", "λ_z"),
            Output(
                "slenderness_increase",
                "Equivalent slenderness divided by the flexural slenderness (the larger one for an unsymmetric section).",
                "1",
                "λ_eq/λ_y",
                intermediate=True,
            ),
            Output("polar_radius", "Polar radius of gyration about the shear centre.", "mm", "i_0", intermediate=True),
            Output(
                "critical_load",
                "Elastic flexural-torsional buckling load of an unsymmetric section.",
                "N",
                "N_xyz",
                intermediate=True,
            ),
        ),
        formulas=(
            "i_0² = i_x² + i_y² + x_s² + y_s², I_0 = A·i_0²",
            "λ_z = √(I_0/(I_t/25.7 + I_ω/l_ω²))",
            "singly symmetric: λ_yz = √{[(λ_y² + λ_z²) + √((λ_y² + λ_z²)² − 4·(1 − y_s²/i_0²)·λ_y²·λ_z²)]/2}",
            "simplified: λ_yz = λ_large·[1 + k·(λ_small/λ_large)²], λ_z = c·b/t",
            "equal double angles k = 0.16, c = 3.9; long legs together 0.25, 5.1 (b_2); short legs together "
            "0.06, 3.7 (b_1); single unequal angle 0.25, 4.21 (b_1)",
            "unsymmetric: λ_xyz = π·√(E·A/N_xyz), N_xyz the lowest root of the cubic below",
            "(N_x − N)(N_y − N)(N_z − N) − N²(N_x − N)(y_s/i_0)² − N²(N_y − N)(x_s/i_0)² = 0",
            "N_x = π²EA/λ_x², N_y = π²EA/λ_y², N_z = (π²E·I_ω/l_ω² + G·I_t)/i_0²",
        ),
        assumptions=(
            "Elastic buckling theory; the standard notes the expressions are on the safe side in the inelastic range.",
            "Bending about the axis that is not an axis of symmetry is plain flexural buckling with λ = l_0/i.",
        ),
        limitations=(
            "A doubly symmetric cruciform section whose plate width-to-thickness ratio does not exceed 15·ε_k "
            "need not be checked for torsional buckling; a single equal angle with equal effective lengths "
            "about both principal axes need not be checked for flexural-torsional buckling.",
            "Single angles in towers follow clause 7.6, which is not covered here.",
            "The general expressions use 25.7 for π²E/G; the unsymmetric case uses the E and G entered.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2302", "mechanical/G-2404", "mechanical/G-1210", "mechanical/G-1211"),
        formula=_formula,
    )
)
