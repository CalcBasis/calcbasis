"""mechanical/G-3404 — shear strength of rectangular and round HSS, AISC 360 sections G4 and G5."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3404"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC_G4 = Source(
    title="ANSI/AISC 360, Specification for Structural Steel Buildings, chapter G, sections G4 (rectangular HSS, "
    "box sections) and G5 (round HSS)",
    publisher="AISC",
    license_status="method_cited",
    note="Rectangular: V_n = 0.6·F_y·A_w·C_v2 with A_w = 2·h·t, k_v = 5 and h = H − 3·t when the corner radius "
    "is unknown. Round: V_n = F_cr·A_g/2 with F_cr the larger of 1.60·E/(√(L_v/D)·(D/t)^1.25) and "
    "0.78·E/(D/t)^1.5, not above 0.6·F_y. φ_v = 0.90, Ω_v = 1.67. Method cited; text not reproduced. "
    "Checked against the text of ANSI/AISC 360-16 (printing of July 7, 2016) on 2026-12-18; the 2022 "
    "edition was not read.",
)


def web_coefficient(ratio: float, e: float, fy: float, kv: float = 5.0) -> float:
    """C_v2 of section G2.2 for the slenderness h/t."""
    root = math.sqrt(kv * e / fy)
    if ratio <= 1.10 * root:
        return 1.0
    if ratio <= 1.37 * root:
        return 1.10 * root / ratio
    return 1.51 * kv * e / (ratio**2 * fy)


def _need(v, name, shape):
    if v[name] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID} needs {name} for a {shape} section. No result is returned.",
            hint=f"Give {name} with its unit.",
        )
    return v[name]


def _formula(v, ctx):
    fy, e, t = v["yield_strength"], v["elastic_modulus"], v["wall_thickness"]
    out = {}
    if v["shape"] == "rectangular":
        depth = _need(v, "depth", "rectangular")
        h = depth - 3.0 * t
        if h <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the depth ({depth:g} mm) is not above three wall "
                f"thicknesses ({3.0 * t:g} mm). No result is returned.",
                hint="Check the depth and the wall thickness.",
            )
        cv2 = web_coefficient(h / t, e, fy)
        nominal = 0.6 * fy * 2.0 * h * t * cv2 / 1000.0
        out.update({"shear_area": 2.0 * h * t, "cv2": cv2})
        if cv2 < 1.0:
            ctx.warn("web_shear_buckling", f"C_v2 = {cv2:.3f}: the webs buckle in shear before they yield.")
    else:
        d = _need(v, "outside_diameter", "round")
        if 2.0 * t >= d:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the wall thickness ({t:g} mm) is not below half the "
                f"outside diameter ({d:g} mm). No result is returned.",
                hint="Check the diameter and the wall thickness.",
            )
        ratio = d / t
        fcr = 0.78 * e / ratio**1.5
        if v["shear_length"] is not None:
            fcr = max(fcr, 1.60 * e / (math.sqrt(v["shear_length"] / d) * ratio**1.25))
        fcr = min(fcr, 0.6 * fy)
        area = math.pi * (d**2 - (d - 2.0 * t) ** 2) / 4.0
        nominal = fcr * area / 2.0 / 1000.0
        out.update({"shear_area": area / 2.0, "critical_stress": fcr})
        if fcr < 0.6 * fy:
            ctx.warn(
                "wall_shear_buckling", f"F_cr = {fcr:.0f} MPa is below 0.6·F_y: shear buckling of the wall governs."
            )
    available = 0.90 * nominal if v["design_basis"] == "LRFD" else nominal / 1.67
    out.update({"available_strength": available, "nominal_strength": nominal})
    if v["required_strength"] is not None:
        out["utilization"] = v["required_strength"] / available
        if out["utilization"] > 1.0:
            ctx.warn(
                "strength_exceeded",
                f"The required shear is {out['utilization']:.2f} times the available shear strength.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear strength of rectangular and round HSS (AISC 360 G4, G5)",
        version="1.0.0",
        summary=(
            "Shear strength of hollow structural sections by AISC 360. Rectangular HSS and box sections "
            "(section G4): V_n = 0.6·F_y·A_w·C_v2 with A_w = 2·h·t, h = H − 3·t and k_v = 5. Round HSS (section "
            "G5): V_n = F_cr·A_g/2, where F_cr is the larger of two shear buckling stresses and not above "
            "0.6·F_y. φ_v = 0.90 and Ω_v = 1.67 for both."
        ),
        keywords=(
            "AISC 360",
            "G4",
            "G5",
            "HSS shear",
            "rectangular HSS",
            "round HSS",
            "box section shear",
            "Cv2",
            "LRFD",
            "ASD",
            "美标",
            "矩形管受剪",
            "圆管受剪",
            "箱形截面受剪",
            "受剪承载力",
        ),
        inputs=(
            Param(
                "shape",
                "rectangular: square or rectangular HSS, sheared parallel to its depth. round: round HSS or pipe.",
                kind="choice",
                choices=("rectangular", "round"),
            ),
            Param(
                "yield_strength",
                "Specified minimum yield stress, for example 50 ksi (345 MPa) for ASTM A500 grade C rectangular "
                "HSS. No default: it depends on the steel.",
                unit="MPa",
                symbol="F_y",
                soft_min=200.0,
                soft_max=700.0,
                range_reason="Structural steels covered by AISC 360 lie in this range.",
                **_POS,
            ),
            Param(
                "wall_thickness",
                "Design wall thickness: 0.93 times the nominal thickness for ASTM A500 HSS.",
                unit="mm",
                symbol="t",
                **_POS,
            ),
            Param(
                "design_basis",
                "LRFD: φ_v·V_n, to compare with factored loads. ASD: V_n/Ω_v, to compare with service loads. No "
                "default: it must match the loads.",
                kind="choice",
                choices=("LRFD", "ASD"),
            ),
            Param(
                "depth",
                "Overall depth H of the rectangular section in the direction of the shear. Needed for rectangular.",
                unit="mm",
                symbol="H",
                required=False,
                **_POS,
            ),
            Param(
                "outside_diameter",
                "Outside diameter. Needed for round.",
                unit="mm",
                symbol="D",
                required=False,
                **_POS,
            ),
            Param(
                "shear_length",
                "L_v, the distance from the point of maximum shear to the point of zero shear, for round sections. "
                "Optional: left out, only the length-independent buckling stress is used, which is safe.",
                unit="mm",
                symbol="L_v",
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
                "Required shear strength on the same basis (V_u for LRFD, V_a for ASD). Optional.",
                unit="kN",
                symbol="V_r",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("available_strength", "φ_v·V_n (LRFD) or V_n/Ω_v (ASD).", "kN", "V_c"),
            Output("nominal_strength", "Nominal shear strength.", "kN", "V_n"),
            Output("utilization", "required_strength / available strength (when the shear is given).", "1"),
            Output("shear_area", "2·h·t (rectangular) or A_g/2 (round).", "mm**2", "A_w", intermediate=True),
            Output("cv2", "Web shear buckling coefficient (rectangular).", "1", "C_v2", intermediate=True),
            Output(
                "critical_stress", "Shear buckling stress, at most 0.6·F_y (round).", "MPa", "F_cr", intermediate=True
            ),
        ),
        formulas=(
            "rectangular: V_n = 0.6·F_y·A_w·C_v2,   A_w = 2·h·t,   h = H − 3·t,   k_v = 5",
            "h/t ≤ 1.10·√(k_v·E/F_y): C_v2 = 1.0",
            "1.10·√(k_v·E/F_y) < h/t ≤ 1.37·√(k_v·E/F_y): C_v2 = 1.10·√(k_v·E/F_y)/(h/t)",
            "h/t > 1.37·√(k_v·E/F_y): C_v2 = 1.51·k_v·E/((h/t)²·F_y)",
            "round: V_n = F_cr·A_g/2",
            "F_cr = max[1.60·E/(√(L_v/D)·(D/t)^1.25), 0.78·E/(D/t)^1.5] ≤ 0.6·F_y",
            "φ_v = 0.90 (LRFD),   Ω_v = 1.67 (ASD)",
        ),
        assumptions=(
            "The clear web depth of a rectangular HSS is taken as the overall depth less three wall thicknesses.",
        ),
        limitations=(
            "Torsion and combined torsion, shear, flexure and axial force (section H3) are not covered.",
            "Webs of I shapes are in section G2 (G-3401).",
        ),
        sources=(AISC_G4,),
        related=("mechanical/G-3401", "mechanical/G-3007", "mechanical/G-1202", "mechanical/G-1203"),
        formula=_formula,
    )
)
