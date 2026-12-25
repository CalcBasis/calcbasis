"""mechanical/G-8503 — expected strengths of a brace in a special concentrically braced frame, AISC 341."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import critical_stress

CALC_ID = "mechanical/G-8503"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

AISC341 = Source(
    title="ANSI/AISC 341-22, Seismic Provisions for Structural Steel Buildings, September 26, 2022",
    publisher="American Institute of Steel Construction",
    url="https://www.aisc.org/standards",
    license_status="method_cited",
    section="Sections F2.3, F2.5b and F2.6c",
    note="Expected strengths, the exception for beams of V-braced frames and the required strength of connections. Method cited; text not reproduced. Read on 2026-12-25.",
)
AISC360 = Source(
    title="ANSI/AISC 360-22, Specification for Structural Steel Buildings (August 1, 2022, as revised in January 2025)",
    publisher="American Institute of Steel Construction",
    url="https://www.aisc.org/standards",
    license_status="method_cited",
    section="Section E3, equations E3-2 to E3-4",
    note="Nominal stress of a brace without slender elements, used here with the expected yield stress. Method cited; text not reproduced. Read on 2026-12-25.",
)
STATICS = Source(
    title="Forces of a brace pair on a beam and on a storey, statics",
    license_status="own_derivation",
    note="Two equal braces at the angle θ to the horizontal, one in tension and one in compression.",
)


def _formula(v, ctx):
    expected_yield = v["ry"] * v["yield_strength"]
    if v["slenderness"] > 200.0:
        ctx.warn(
            "slenderness_above_200", "L_c/r is above 200, the limit for braces of special concentrically braced frames."
        )
    area = v["area"]
    fe, fcre, _ = critical_stress(expected_yield, v["elastic_modulus"], v["slenderness"])
    tension = expected_yield * area / 1e3
    compression = min(tension, fcre / 0.877 * area / 1e3)
    post = 0.3 * compression
    level = 1.5 if v["design_method"] == "ASD" else 1.0
    out = {
        "expected_yield_stress": expected_yield,
        "elastic_buckling_stress": fe,
        "expected_critical_stress": fcre,
        "expected_tension": tension,
        "expected_compression": compression,
        "post_buckling_strength": post,
        "connection_tension": tension / level,
        "connection_compression": compression / level,
    }
    if v["plastic_modulus"] is not None:
        out["connection_moment"] = 1.1 * expected_yield * v["plastic_modulus"] / level / 1e6
    if v["brace_angle"] is not None:
        a = math.radians(v["brace_angle"])
        out |= {
            "unbalanced_vertical_force": (tension - post) * math.sin(a),
            "unbalanced_force_beam": (compression - post) * math.sin(a),
            "storey_shear_before": (tension + compression) * math.cos(a),
            "storey_shear_after": (tension + post) * math.cos(a),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Expected brace strength in tension, compression and after buckling (AISC 341-22, SCBF)",
        version="2.0.0",
        summary=(
            "Expected tension, compression and post-buckling strength of a brace in a special concentrically braced "
            "frame, with the unbalanced force on a V-braced beam and the storey shear of a brace pair, for the capacity "
            "design of beams, columns and connections."
        ),
        keywords=(
            "expected brace strength",
            "special concentrically braced frame",
            "SCBF capacity design",
            "RyFyAg Fne/0.877",
            "post-buckling brace strength 0.3",
            "chevron beam unbalanced force AISC 341",
            "美标 中心支撑 预期强度",
            "支撑 屈曲后 承载力 AISC 341",
            "人字撑 不平衡力 美标",
        ),
        inputs=(
            Param("area", "Gross area of the brace.", unit="mm^2", symbol="A_g", **_POS),
            Param(
                "yield_strength",
                "Specified minimum yield stress of the brace.",
                unit="MPa",
                symbol="F_y",
                hard_min=150.0,
                hard_max=500.0,
            ),
            Param(
                "ry",
                "Expected over specified minimum yield stress, from the table of AISC 341 for the material.",
                symbol="R_y",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "slenderness",
                "Larger slenderness ratio of the brace, with the length from brace end to brace end.",
                symbol="L_c/r",
                hard_max=300.0,
                **_POS,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value of AISC.",
                hard_min=150000.0,
                hard_max=250000.0,
            ),
            Param(
                "brace_angle",
                "Angle of the braces to the horizontal, for the beam and storey forces of a pair.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=10.0,
                hard_max=80.0,
            ),
            Param(
                "plastic_modulus",
                "Plastic modulus of the brace about its critical buckling axis, for connections that resist the moment.",
                unit="mm^3",
                symbol="Z",
                required=False,
                **_POS,
            ),
            Param(
                "design_method",
                "LRFD or ASD. It sets the force level factor α_s of the connection strengths, 1.0 or 1.5.",
                kind="choice",
                choices=("LRFD", "ASD"),
                default="LRFD",
                default_reason="Strength design.",
            ),
        ),
        outputs=(
            Output("expected_tension", "Expected strength in tension.", "kN", "P_ut"),
            Output("expected_compression", "Expected strength in compression.", "kN", "P_uc"),
            Output("post_buckling_strength", "Compression strength left after buckling.", "kN", "P_pb"),
            Output(
                "unbalanced_vertical_force",
                "Vertical force of the pair at the middle of a V-braced beam after buckling.",
                "kN",
                "Q_v",
            ),
            Output(
                "unbalanced_force_beam",
                "The same force for the beam alone, with the tension limited to the expected compression strength.",
                "kN",
                "Q_b",
            ),
            Output("connection_tension", "Required strength of the brace connection in tension.", "kN", "P_ct"),
            Output("connection_compression", "Required strength of the connection in compression.", "kN", "P_cc"),
            Output("connection_moment", "Required moment of a connection that does not fold.", "kN*m", "M_c"),
            Output("storey_shear_before", "Horizontal force of the pair with both at full strength.", "kN", "V_1"),
            Output("storey_shear_after", "Horizontal force of the pair after buckling.", "kN", "V_2"),
            Output("expected_yield_stress", "Expected yield stress.", "MPa", "F_ye", intermediate=True),
            Output("elastic_buckling_stress", "Elastic buckling stress.", "MPa", "F_e", intermediate=True),
            Output(
                "expected_critical_stress",
                "Nominal stress with the expected yield stress.",
                "MPa",
                "F_ne",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_ye = R_y·F_y",
            "F_e = π²·E/(L_c/r)²",
            "F_ye/F_e ≤ 2.25: F_ne = 0.658^(F_ye/F_e)·F_ye; otherwise F_ne = 0.877·F_e",
            "P_ut = F_ye·A_g",
            "P_uc = min(F_ye·A_g, F_ne·A_g/0.877)",
            "P_pb = 0.3·P_uc",
            "Q_v = (P_ut − P_pb)·sin θ, Q_b = (P_uc − P_pb)·sin θ",
            "V_1 = (P_ut + P_uc)·cos θ, V_2 = (P_ut + P_pb)·cos θ",
            "P_ct = P_ut/α_s, P_cc = P_uc/α_s, M_c = 1.1·R_y·F_y·Z/α_s",
        ),
        assumptions=(
            "Beams, columns and connections are designed for the worse of two analyses: all braces at their expected "
            "strength, and compression braces at the post-buckling strength.",
            "The brace has no slender elements and buckles in flexure.",
            "Q_v pulls the beam down for an inverted V and up for a V. Gravity loads are added separately.",
        ),
        limitations=(
            "Width-to-thickness limits, net section and gusset detailing are not checked.",
            "For the strength of the brace under the design earthquake use mechanical/G-2101.",
            "Q_b may be used only for the beam. Columns and connections need the full tension strength. A beam sized for Q_b "
            "has a protected zone next to the gusset.",
        ),
        sources=(AISC341, AISC360, STATICS),
        related=("mechanical/G-2101", "mechanical/G-8505", "mechanical/G-6201", "mechanical/G-8512"),
        formula=_formula,
    )
)
