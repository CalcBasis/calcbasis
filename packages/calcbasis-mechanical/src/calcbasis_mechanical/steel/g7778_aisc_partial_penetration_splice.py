"""mechanical/G-7778 — column splice with partial-penetration welds in an existing building, AISC 342-22 section C5.3b."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7778"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    thick, gap = v["flange_thickness"], v["unwelded_depth"]
    if gap >= thick:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: nothing of the thickness is welded. No result is returned.",
            hint="The unwelded depth is below the thickness of the thinner flange.",
        )
    share = gap / thick
    shape = (2.3 - 1.6 * share) * 4.6 * share
    fracture = v["fracture_toughness"] / (shape * sqrt(pi * gap / 1e3))
    net = v["tensile_strength"] * (1.0 - share)
    strength = min(fracture, net, v["yield_strength"])
    out = {
        "splice_strength": strength,
        "fracture_stress": fracture,
        "net_section_stress": net,
        "geometry_factor": shape,
    }
    if fracture < min(net, v["yield_strength"]):
        ctx.warn(
            "fracture_governs",
            "The splice breaks from the unwelded part before the steel yields. Such a break gives no warning.",
        )
    if v["area"] is None:
        if v["moment_x"] or v["moment_y"] or v["tension"]:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the area of the smaller column is missing. No result is returned.",
                hint="Enter area, and the section moduli when there are moments.",
            )
        return out
    stress = v["tension"] * 1e3 / (v["area"] * 1e2)
    for moment, modulus in (("moment_x", "section_modulus_x"), ("moment_y", "section_modulus_y")):
        if v[moment]:
            if v[modulus] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: {modulus} is missing. No result is returned.",
                    hint="Enter the elastic section modulus of the smaller column.",
                )
            stress += v[moment] * 1e6 / (v[modulus] * 1e3)
    out["demand_stress"] = max(stress, 0.0)
    out["use"] = out["demand_stress"] / (v["knowledge_factor"] * strength)
    if out["use"] > 1.0:
        ctx.warn("strength_exceeded", "The tensile stress at the splice is above its strength.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Column splice with partial-penetration groove welds: fracture strength (AISC 342-22)",
        version="1.0.0",
        summary="Tensile strength of a column splice whose flanges are only partly welded, from the fracture toughness of the steel and the depth of the unwelded part, and its use under axial force and bending.",
        keywords=(
            "AISC 342",
            "existing building seismic evaluation",
            "既有结构 抗震评估 AISC 342",
            "PJP column splice fracture",
            "partial joint penetration splice existing column",
            "fracture toughness column splice",
            "unwelded root crack splice strength",
            "pre-Northridge column splice",
            "部分熔透 柱拼接 断裂",
            "柱拼接 断裂韧性",
            "既有钢柱 拼接焊缝",
            "未焊透 应力强度",
        ),
        inputs=(
            Param(
                "flange_thickness",
                "Thickness of the thinner flange, or web, at the splice.",
                unit="mm",
                symbol="t_fu",
                **_POS,
            ),
            Param(
                "unwelded_depth",
                "Part of this thickness that is not welded, with any loss of section.",
                unit="mm",
                symbol="a_0",
                **_POS,
            ),
            Param(
                "fracture_toughness",
                "Fracture toughness at the lowest service temperature. Table C5.3 of AISC 342 gives 3500 MPa·√mm, which is 111 MPa·√m, for a Charpy energy of 14 J, and permits the value for 9.5 J when the energy is not known.",
                unit="MPa*m^0.5",
                symbol="K_IC",
                **_POS,
            ),
            Param("yield_strength", "Expected yield stress of the smaller column.", unit="MPa", symbol="F_ye", **_POS),
            Param(
                "tensile_strength",
                "Expected tensile strength of the smaller column.",
                unit="MPa",
                symbol="F_ue",
                **_POS,
            ),
            Param(
                "tension",
                "Axial tension at the splice as a force-controlled action. Compression is negative.",
                unit="kN",
                symbol="P_UF",
                default=0.0,
                default_reason="Bending only.",
            ),
            Param(
                "moment_x",
                "Moment about the strong axis at the splice.",
                unit="kN*m",
                symbol="M_x",
                hard_min=0.0,
                default=0.0,
                default_reason="No moment.",
            ),
            Param(
                "moment_y",
                "Moment about the weak axis at the splice.",
                unit="kN*m",
                symbol="M_y",
                hard_min=0.0,
                default=0.0,
                default_reason="No moment.",
            ),
            Param("area", "Gross area of the smaller column.", unit="cm^2", symbol="A_g", required=False, **_POS),
            Param(
                "section_modulus_x",
                "Elastic section modulus of the smaller column, strong axis.",
                unit="cm^3",
                symbol="S_x",
                required=False,
                **_POS,
            ),
            Param(
                "section_modulus_y",
                "Elastic section modulus of the smaller column, weak axis.",
                unit="cm^3",
                symbol="S_y",
                required=False,
                **_POS,
            ),
            Param(
                "knowledge_factor",
                "Knowledge factor from section 6.2.4 of ASCE/SEI 41. It is 0.75 for cast and wrought iron.",
                unit="1",
                symbol="κ",
                default=1.0,
                default_reason="Comprehensive data on the building.",
                hard_max=1.0,
                **_POS,
            ),
        ),
        outputs=(
            Output(
                "splice_strength",
                "Lower-bound tensile stress that the splice carries, on the gross flange.",
                "MPa",
                "σ_cr",
            ),
            Output("demand_stress", "Largest tensile stress in the smaller column at the splice.", "MPa", "σ_UF"),
            Output("use", "Demand over strength.", "1", "U"),
            Output("fracture_stress", "Stress at brittle fracture.", "MPa", "σ_f"),
            Output("net_section_stress", "Stress at rupture of the welded part.", "MPa", "σ_n"),
            Output("geometry_factor", "Geometry factor of the crack.", "1", "F", intermediate=True),
        ),
        formulas=(
            "x = a_0/t_fu, F = (2.3 − 1.6·x)·4.6·x",
            "σ_f = K_IC/(F·√(π·a_0))",
            "σ_n = F_ue·(1 − x)",
            "σ_cr = min(σ_f, σ_n, F_ye)",
            "σ_UF = P_UF/A_g + M_x/S_x + M_y/S_y",
            "U = σ_UF/(κ·σ_cr)",
        ),
        assumptions=(
            "The unwelded part acts like a crack along the whole width of the flange.",
            "The weld stress is taken at the corner where all stresses add up.",
        ),
        limitations=(
            "AISC 342 works together with ASCE/SEI 41, which sets the seismic hazard, the analysis and the demands. These are inputs.",
            "The splice is force-controlled. It has no factor m.",
            "The shear in the splice and bolted parts need their own check.",
            "The geometry factor becomes small for a very thin unwelded part. Rupture or yielding then governs.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 342-22, Seismic Provisions for Evaluation and Retrofit of Existing Structural Steel Buildings, August 1, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Section C5.3b.3b, equations C5-12 to C5-14, and Table C5.3",
                note="Strength of partial-penetration splices from fracture toughness and the stress at the splice. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7755",
            "mechanical/G-7767",
            "mechanical/G-7776",
        ),
        formula=_formula,
    )
)
