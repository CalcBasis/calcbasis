"""mechanical/G-2102 — torsional and flexural-torsional buckling of compression members, AISC 360 section E4."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2102"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_E4 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings, chapter E, section E4 (torsional "
    "and flexural-torsional buckling of single angles and members without slender elements)",
    publisher="AISC",
    license_status="method_cited",
    note="Doubly symmetric members twisting about the shear centre: F_e = [π²·E·C_w/L_cz² + G·J]/(I_x + "
    "I_y). Singly symmetric members with y the axis of symmetry: F_e = (F_ey + F_ez)/(2·H)·[1 − √(1 − "
    "4·F_ey·F_ez·H/(F_ey + F_ez)²)] with F_ez = [π²·E·C_w/L_cz² + G·J]/(A_g·r̄_o²). The critical stress "
    "follows section E3 with this F_e. φ_c = 0.90, Ω_c = 1.67. Method cited; text not reproduced. The "
    "2022 edition writes the nominal stress as F_n; F_cr is kept here. Checked against the text of "
    "ANSI/AISC 360-22 (August 1, 2022, as revised in January 2025) on 2026-12-25.",
)


def torsional_stress(e, g, cw, j, lcz, polar):
    """[π²·E·C_w/L_cz² + G·J]/polar, where polar is I_x + I_y or A_g·r̄_o²."""
    return (math.pi**2 * e * cw / lcz**2 + g * j) / polar


def flexural_torsional_stress(fey: float, fez: float, h: float) -> float:
    total = fey + fez
    return total / (2.0 * h) * (1.0 - math.sqrt(max(1.0 - 4.0 * fey * fez * h / total**2, 0.0)))


def _formula(v, ctx):
    fy, e, g, area = v["yield_strength"], v["elastic_modulus"], v["shear_modulus"], v["area"]
    out = {}
    if v["symmetry"] == "doubly_symmetric":
        missing = [k for k in ("inertia_x", "inertia_y") if v[k] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs {', '.join(missing)} for a doubly symmetric section. No result is returned.",
                hint="Give the second moments of area about both principal axes.",
            )
        fe = torsional_stress(
            e, g, v["warping_constant"], v["torsion_constant"], v["length_z"], v["inertia_x"] + v["inertia_y"]
        )
    else:
        missing = [k for k in ("polar_radius", "flexural_constant", "slenderness_y") if v[k] is None]
        if missing:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs {', '.join(missing)} for a singly symmetric section. No result is returned.",
                hint="Give r̄_o, H and L_cy/r_y about the axis of symmetry.",
            )
        fez = torsional_stress(
            e, g, v["warping_constant"], v["torsion_constant"], v["length_z"], area * v["polar_radius"] ** 2
        )
        fey = math.pi**2 * e / v["slenderness_y"] ** 2
        fe = flexural_torsional_stress(fey, fez, v["flexural_constant"])
        out.update({"torsional_stress": fez, "flexural_stress_y": fey})
    fcr = 0.658 ** (fy / fe) * fy if fy / fe <= 2.25 else 0.877 * fe
    nominal = fcr * area / 1000.0
    out.update(
        {
            "available_strength": 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67,
            "nominal_strength": nominal,
            "critical_stress": fcr,
            "elastic_stress": fe,
        }
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Torsional and flexural-torsional buckling of columns (AISC 360 E4)",
        version="1.1.0",
        summary=(
            "Compressive strength of a member without slender elements for torsional buckling (doubly symmetric "
            "sections such as cruciform and built-up columns, or I shapes whose torsional unbraced length exceeds "
            "the lateral one) and flexural-torsional buckling (singly symmetric sections such as tees and double "
            "angles) by AISC 360 section E4. It finds the elastic buckling stress F_e and applies the column "
            "curve of section E3."
        ),
        keywords=(
            "AISC 360",
            "E4",
            "torsional buckling",
            "flexural-torsional buckling",
            "column strength",
            "tee",
            "double angle",
            "cruciform",
            "LRFD",
            "ASD",
            "美标",
            "扭转屈曲",
            "弯扭屈曲",
            "受压构件",
            "轴心受压",
        ),
        inputs=(
            Param(
                "symmetry",
                "doubly_symmetric: torsional buckling about the shear centre. singly_symmetric: flexural-torsional "
                "buckling, with y the axis of symmetry.",
                kind="choice",
                choices=("doubly_symmetric", "singly_symmetric"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A992. No default: it "
                "depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param("area", "Gross cross-sectional area.", unit="mm**2", symbol="A_g", **_POS),
            Param("torsion_constant", "Torsional constant.", unit="mm**4", symbol="J", **_POS),
            Param(
                "warping_constant",
                "Warping constant; zero for tees, double angles and cruciform sections of thin plates.",
                unit="mm**6",
                symbol="C_w",
                hard_min=0.0,
            ),
            Param(
                "length_z", "Effective length for torsional buckling, L_cz = K_z·L.", unit="mm", symbol="L_cz", **_POS
            ),
            Param(
                "design_basis",
                "LRFD: φ_c·P_n, to compare with factored loads. ASD: P_n/Ω_c, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "inertia_x",
                "Second moment of area about the x axis. Needed for doubly_symmetric.",
                unit="mm**4",
                symbol="I_x",
                required=False,
                **_POS,
            ),
            Param(
                "inertia_y",
                "Second moment of area about the y axis. Needed for doubly_symmetric.",
                unit="mm**4",
                symbol="I_y",
                required=False,
                **_POS,
            ),
            Param(
                "polar_radius",
                "Polar radius of gyration about the shear centre, r̄_o. Needed for singly_symmetric.",
                unit="mm",
                symbol="r̄_o",
                required=False,
                **_POS,
            ),
            Param(
                "flexural_constant",
                "H = 1 − y_o²/r̄_o², with y_o the distance from the centroid to the shear centre. Needed for "
                "singly_symmetric.",
                symbol="H",
                required=False,
                hard_max=1.0,
                **_POS,
            ),
            Param(
                "slenderness_y",
                "L_cy/r_y about the axis of symmetry. Needed for singly_symmetric.",
                symbol="L_cy/r_y",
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
                "shear_modulus",
                "Shear modulus of elasticity of steel.",
                unit="MPa",
                symbol="G",
                default=77221.28,
                default_reason="11,200 ksi, the value AISC 360 states for steel",
                **_POS,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_c·P_n (LRFD) or P_n/Ω_c (ASD).", "kN", "P_c"),
            Output("nominal_strength", "Nominal compressive strength for this limit state.", "kN", "P_n"),
            Output("critical_stress", "Critical stress from the column curve.", "MPa", "F_cr"),
            Output("elastic_stress", "Elastic torsional or flexural-torsional buckling stress.", "MPa", "F_e"),
            Output(
                "torsional_stress",
                "Elastic torsional buckling stress (singly symmetric).",
                "MPa",
                "F_ez",
                intermediate=True,
            ),
            Output(
                "flexural_stress_y",
                "Elastic flexural buckling stress about the axis of symmetry (singly symmetric).",
                "MPa",
                "F_ey",
                intermediate=True,
            ),
        ),
        formulas=(
            "doubly symmetric: F_e = [π²·E·C_w/L_cz² + G·J]/(I_x + I_y)",
            "singly symmetric: F_e = (F_ey + F_ez)/(2·H)·[1 − √(1 − 4·F_ey·F_ez·H/(F_ey + F_ez)²)]",
            "F_ey = π²·E/(L_cy/r_y)²,   F_ez = [π²·E·C_w/L_cz² + G·J]/(A_g·r̄_o²)",
            "F_y/F_e ≤ 2.25: F_cr = 0.658^(F_y/F_e)·F_y;   otherwise F_cr = 0.877·F_e",
            "P_n = F_cr·A_g;   φ_c = 0.90 (LRFD),   Ω_c = 1.67 (ASD)",
        ),
        assumptions=("Member without slender elements, loaded through its centroid.",),
        limitations=(
            "Flexural buckling (section E3, G-2101) must be checked as well; the smaller strength governs.",
            "Unsymmetric sections, members with lateral bracing offset from the shear centre (equations "
            "E4-10 to E4-12) and slender-element sections (E7) are not covered.",
        ),
        sources=(AISC_E4,),
        related=("mechanical/G-2101", "mechanical/G-2103", "mechanical/G-1401"),
        formula=_formula,
    )
)
