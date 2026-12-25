"""mechanical/G-2103 — single-angle compression members by the effective slenderness, AISC 360 section E5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import critical_stress

CALC_ID = "mechanical/G-2103"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_E5 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter E, section E5 "
    "(single-angle compression members)",
    publisher="AISC",
    license_status="method_cited",
    note="Effective slenderness L_c/r of single angles loaded through one leg. Planar trusses: 72 + "
    "0.75·L/r_a for L/r_a ≤ 80, otherwise 32 + 1.25·L/r_a. Box and space trusses: 60 + 0.8·L/r_a for "
    "L/r_a ≤ 75, otherwise 45 + L/r_a. Unequal-leg angles connected through the shorter leg add "
    "4·[(b_l/b_s)² − 1] or 6·[(b_l/b_s)² − 1] and are not taken below 0.95·L/r_z or 0.82·L/r_z. Method "
    "cited; text not reproduced. The 2022 edition writes the nominal stress as F_n; F_cr is kept here. "
    "Checked against the text of ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on "
    "2026-12-25.",
)


def effective_slenderness(truss: str, ratio: float, leg_ratio: float | None, ratio_z: float | None) -> float:
    """L_c/r; leg_ratio is given only when the shorter leg is connected."""
    if truss == "planar":
        value = 72.0 + 0.75 * ratio if ratio <= 80.0 else 32.0 + 1.25 * ratio
        extra, floor = 4.0, 0.95
    else:
        value = 60.0 + 0.8 * ratio if ratio <= 75.0 else 45.0 + ratio
        extra, floor = 6.0, 0.82
    if leg_ratio is not None:
        value = max(value + extra * (leg_ratio**2 - 1.0), floor * ratio_z)
    return value


def _formula(v, ctx):
    short_leg = v["connected_leg"] == "shorter"
    if short_leg and (v["leg_ratio"] is None or v["slenderness_z"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs leg_ratio and slenderness_z when the shorter leg is connected. No result is returned.",
            hint="Give b_l/b_s and L/r_z about the minor principal axis.",
        )
    slenderness = effective_slenderness(
        v["truss"], v["slenderness_a"], v["leg_ratio"] if short_leg else None, v["slenderness_z"]
    )
    if slenderness > 200.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the effective slenderness L_c/r = {slenderness:.0f} is "
            "above 200, the limit of section E5 for this method. No result is returned.",
            hint="Use a larger angle or a shorter member.",
        )
    fe, fcr, _ = critical_stress(v["yield_strength"], v["elastic_modulus"], slenderness)
    nominal = fcr * v["area"] / 1000.0
    return {
        "available_strength": 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67,
        "nominal_strength": nominal,
        "effective_slenderness": slenderness,
        "critical_stress": fcr,
        "elastic_stress": fe,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Single-angle compression members (AISC 360 E5)",
        version="1.1.0",
        summary=(
            "Compressive strength of a single angle loaded through one leg, as a web member of a truss, by the "
            "effective slenderness method of AISC 360 section E5. The eccentricity of the connection is covered "
            "by a modified slenderness L_c/r worked out from L/r_a about the axis parallel to the connected leg, "
            "with different rules for planar trusses and for box or space trusses. The column curve of section "
            "E3 then gives the strength."
        ),
        keywords=(
            "AISC 360",
            "E5",
            "single angle",
            "angle strut",
            "effective slenderness",
            "truss web member",
            "LRFD",
            "ASD",
            "美标",
            "单角钢受压",
            "角钢压杆",
            "等效长细比",
            "桁架腹杆",
        ),
        inputs=(
            Param(
                "truss",
                "planar: web member of a planar truss, with adjacent web members on the same side of the gusset or "
                "chord. space: web member of a box or space truss.",
                kind="choice",
                choices=("planar", "space"),
            ),
            Param(
                "connected_leg",
                "longer_or_equal: equal-leg angle, or unequal-leg angle connected through its longer leg. shorter: "
                "unequal-leg angle connected through its shorter leg.",
                kind="choice",
                choices=("longer_or_equal", "shorter"),
            ),
            Param(
                "slenderness_a",
                "L/r_a: member length between truss panel points over the radius of gyration about the geometric "
                "axis parallel to the connected leg.",
                symbol="L/r_a",
                **_POS,
            ),
            Param("area", "Gross area of the angle.", unit="mm**2", symbol="A_g", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 36 ksi (248 MPa) for ASTM A36. No default: it depends "
                "on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_c·P_n, to compare with factored loads. ASD: P_n/Ω_c, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "leg_ratio",
                "b_l/b_s, longer leg over shorter leg. Needed when the shorter leg is connected.",
                symbol="b_l/b_s",
                required=False,
                hard_min=1.0,
                hard_max=1.7,
            ),
            Param(
                "slenderness_z",
                "L/r_z about the minor principal axis. Needed when the shorter leg is connected.",
                symbol="L/r_z",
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
        ),
        outputs=(
            Output("available_strength", "φ_c·P_n (LRFD) or P_n/Ω_c (ASD).", "kN", "P_c"),
            Output("nominal_strength", "Nominal compressive strength.", "kN", "P_n"),
            Output("effective_slenderness", "Effective slenderness of the angle.", "1", "L_c/r"),
            Output("critical_stress", "Critical stress from the column curve.", "MPa", "F_cr", intermediate=True),
            Output("elastic_stress", "Elastic buckling stress π²·E/(L_c/r)².", "MPa", "F_e", intermediate=True),
        ),
        formulas=(
            "planar truss, L/r_a ≤ 80: L_c/r = 72 + 0.75·L/r_a;   L/r_a > 80: L_c/r = 32 + 1.25·L/r_a",
            "box or space truss, L/r_a ≤ 75: L_c/r = 60 + 0.8·L/r_a;   L/r_a > 75: L_c/r = 45 + L/r_a",
            "shorter leg connected, planar: add 4·[(b_l/b_s)² − 1];   L_c/r ≥ 0.95·L/r_z",
            "shorter leg connected, space: add 6·[(b_l/b_s)² − 1];   L_c/r ≥ 0.82·L/r_z",
            "F_e = π²·E/(L_c/r)²",
            "F_y/F_e ≤ 2.25: F_cr = 0.658^(F_y/F_e)·F_y;   otherwise F_cr = 0.877·F_e",
            "P_n = F_cr·A_g;   φ_c = 0.90 (LRFD),   Ω_c = 1.67 (ASD)",
        ),
        assumptions=(
            "The angle is loaded at both ends through the same leg, attached by welding or at least two bolts, "
            "with no transverse load between its ends.",
            "The leg length ratio is below 1.7 and L_c/r does not exceed 200.",
        ),
        limitations=(
            "Angles with slender legs need the reduction of section E7; other end conditions need the combined "
            "bending and compression check of chapter H.",
        ),
        sources=(AISC_E5,),
        related=("mechanical/G-2101", "mechanical/G-2102", "mechanical/G-1401"),
        formula=_formula,
    )
)
