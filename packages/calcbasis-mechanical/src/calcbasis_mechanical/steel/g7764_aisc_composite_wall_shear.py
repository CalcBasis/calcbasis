"""mechanical/G-7764 — shear, compression and stiffness of composite plate shear walls, AISC 360-22 chapter I."""

from __future__ import annotations

from math import pi, sqrt

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-7764"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    t, tf, b, wall, fy = (
        v["plate_thickness"],
        v["end_thickness"],
        v["web_length"],
        v["wall_thickness"],
        v["yield_strength"],
    )
    core = wall - 2.0 * t
    if core <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is not thicker than its two plates. No result is returned.",
            hint="Check the thicknesses in mm.",
        )
    web, steel, concrete = 2.0 * t * b, 2.0 * t * b + 2.0 * wall * tf, core * b
    ec = 0.043 * v["concrete_density"] ** 1.5 * sqrt(v["concrete_strength"])
    strong = 2.0 * t * b**3 / 12.0 + 2.0 * wall * (tf * ((b + tf) / 2.0) ** 2 + tf**3 / 12.0)
    weak = 2.0 * b * (t * ((wall - t) / 2.0) ** 2 + t**3 / 12.0) + 2.0 * tf * wall**3 / 12.0
    bending = 2e5 * strong + 0.35 * ec * core * b**3 / 12.0
    across = 2e5 * weak + 0.35 * ec * b * core**3 / 12.0
    plate, truss = 77200.0 * web, 0.7 * ec * concrete * 2e5 * web / (4.0 * 2e5 * web + ec * concrete)
    shear = (plate + truss) / sqrt(3.0 * plate**2 + truss**2) * web * fy
    squash = fy * steel + 0.85 * v["concrete_strength"] * concrete
    euler = pi**2 * across / (v["buckling_length"] * 1e3) ** 2
    ratio = squash / euler
    nominal = squash * 0.658**ratio if ratio <= 2.25 else 0.877 * euler
    out = {
        "design_shear": 0.9 * shear / 1e3,
        "design_compression": 0.9 * nominal / 1e3,
        "design_tension": 0.9 * steel * fy / 1e3,
        "bending_stiffness": bending / 1e12,
        "axial_stiffness": (2e5 * steel + 0.45 * ec * concrete) / 1e6,
        "shear_stiffness": (plate + 0.4 * ec * concrete) / 1e6,
        "concrete_modulus": ec,
        "nominal_shear": shear / 1e3,
        "squash_load": squash / 1e3,
        "euler_load": euler / 1e3,
    }
    if v["required_shear"] is not None:
        out["shear_use"] = v["required_shear"] / out["design_shear"]
    if v["required_compression"] is not None:
        out["compression_use"] = v["required_compression"] / out["design_compression"]
    if max(out.get("shear_use", 0.0), out.get("compression_use", 0.0)) > 1.0 + 1e-9:
        ctx.warn("strength_exceeded", "A required strength is above the design strength.")
    if not 0.01 <= steel / (steel + concrete) <= 0.10:
        ctx.warn("steel_ratio", "The steel must be 1 % to 10 % of the wall area.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Composite plate shear wall filled with concrete: shear, compression and stiffness (AISC 360-22)",
        version="1.0.0",
        summary="In-plane shear strength, compressive and tensile strength and the effective stiffness for the frame analysis of a steel plate wall filled with concrete with flange plates.",
        keywords=(
            "AISC 360 I4.4",
            "composite plate shear wall shear strength",
            "C-PSW/CF shear",
            "effective stiffness composite wall",
            "EIeff GAeff EAeff wall",
            "SpeedCore shear strength",
            "双钢板混凝土剪力墙 受剪",
            "组合剪力墙 有效刚度",
            "钢板组合墙 轴压 美标",
            "AISC 360 I2.3",
        ),
        inputs=(
            Param(
                "web_length", "Length of the two web plates, between the flange plates.", unit="mm", symbol="b", **_POS
            ),
            Param("plate_thickness", "Thickness of one web plate.", unit="mm", symbol="t", **_POS),
            Param("wall_thickness", "Total thickness of the wall.", unit="mm", symbol="t_sc", **_POS),
            Param(
                "end_thickness",
                "Thickness of the flange or closure plates. They cover the whole wall thickness.",
                unit="mm",
                symbol="t_f",
                **_POS,
            ),
            Param("yield_strength", "Specified minimum yield stress of the plates.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "concrete_strength",
                "Specified compressive strength of the concrete.",
                unit="MPa",
                symbol="f'_c",
                **_POS,
            ),
            Param(
                "concrete_density",
                "Density of the concrete.",
                unit="kg/m^3",
                symbol="w_c",
                default=2320.0,
                default_reason="Normal weight concrete, 145 lb/ft³.",
                hard_min=1500.0,
                hard_max=2500.0,
            ),
            Param(
                "buckling_length",
                "Buckling length out of the plane of the wall, usually the storey height.",
                unit="m",
                symbol="L_c",
                **_POS,
            ),
            Param(
                "required_shear",
                "Required shear of the wall in its plane.",
                unit="kN",
                symbol="V_u",
                required=False,
                **_POS,
            ),
            Param(
                "required_compression",
                "Required compression of the wall.",
                unit="kN",
                symbol="P_u",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("design_shear", "Design shear strength in the plane of the wall.", "kN", "φ·V_n"),
            Output("shear_use", "Required shear over the design strength.", "1", "U_v"),
            Output("design_compression", "Design compressive strength.", "kN", "φ·P_n"),
            Output("compression_use", "Required compression over the design strength.", "1", "U_c"),
            Output("design_tension", "Design tensile strength.", "kN", "φ·T_n"),
            Output("bending_stiffness", "Effective bending stiffness in the plane of the wall.", "MN*m^2", "EI_eff"),
            Output("axial_stiffness", "Effective axial stiffness.", "MN", "EA_eff"),
            Output("shear_stiffness", "Effective shear stiffness.", "MN", "GA_eff"),
            Output("concrete_modulus", "Elastic modulus of the concrete.", "MPa", "E_c", intermediate=True),
            Output("nominal_shear", "Nominal shear strength.", "kN", "V_n", intermediate=True),
            Output("squash_load", "Compressive strength without buckling.", "kN", "P_no", intermediate=True),
            Output("euler_load", "Elastic buckling load out of plane.", "kN", "P_e", intermediate=True),
        ),
        formulas=(
            "A_sw = 2·t·b, A_s = A_sw + 2·t_sc·t_f, A_c = b·t_c, t_c = t_sc − 2·t",
            "E_c = 0.043·w_c^1.5·√f'_c, E_s = 200000 MPa, G_s = 77200 MPa",
            "K_s = G_s·A_sw, K_sc = 0.7·E_c·A_c·E_s·A_sw/(4·E_s·A_sw + E_c·A_c)",
            "V_n = (K_s + K_sc)/√(3·K_s² + K_sc²)·A_sw·F_y, φ = 0.90",
            "EI_eff = E_s·I_s + 0.35·E_c·I_c",
            "EA_eff = E_s·A_s + 0.45·E_c·A_c, GA_eff = K_s + 0.4·E_c·A_c",
            "P_no = F_y·A_s + 0.85·f'_c·A_c, P_e = π²·EI_y/L_c²",
            "P_no/P_e ≤ 2.25: P_n = 0.658^(P_no/P_e)·P_no; else P_n = 0.877·P_e",
            "φT_n = 0.90·F_y·A_s, φP_n = 0.90·P_n",
        ),
        assumptions=(
            "EI_y is the effective bending stiffness out of the plane of the wall, with the same formula.",
            "No further stiffness reduction applies to these walls.",
        ),
        limitations=(
            "In coupled walls the shear of the analysis is multiplied by 4 first, see mechanical/G-7766.",
            "Bending with axial force is in mechanical/G-7763.",
            "The plates must meet the slenderness and tie bar limits of mechanical/G-7762.",
            "Walls with C, I or L shape and round ends are not covered.",
            "Early design aid. The complete member and its connections still need a check by the designer.",
        ),
        sources=(
            Source(
                title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections I1.5, I1.6, I2.1b, I2.3 and I4.4, equations I1-1 to I1-3, I2-2 to I2-4, I2-15, I2-16 and I4-2 to I4-4",
                note="Effective stiffness, compression, tension and in-plane shear. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
            Source(
                title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
                publisher="American Institute of Steel Construction",
                url="https://www.aisc.org/standards",
                license_status="method_cited",
                section="Sections H7.6b, H8.3a and H8.6",
                note="Use of these strengths in earthquakes. Method cited; text not reproduced. Read on 2026-12-25.",
            ),
        ),
        related=(
            "mechanical/G-7763",
            "mechanical/G-7762",
            "mechanical/G-7766",
        ),
        formula=_formula,
    )
)
