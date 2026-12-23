"""mechanical/G-8503 — expected strengths of a brace in a special concentrically braced frame, AISC 341."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

from .g2101_aisc_flexural_buckling import AISC_E3, critical_stress

CALC_ID = "mechanical/G-8503"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

NIST = Source(
    title="NIST GCR 13-917-24, Seismic Design of Steel Special Concentrically Braced Frame Systems (NEHRP Seismic "
    "Design Technical Brief No. 8)",
    publisher="National Institute of Standards and Technology",
    year=2013,
    url="https://www.nehrp.gov/pdf/nistgcr13-917-24.pdf",
    license_status="method_cited",
    section="3.3, 4.4 and 5.1; notation in section 9",
    note="Read as extracted text on 2026-12-22. It explains the rules of AISC 341-10. AISC 341 itself was not read, so "
    "the ratio R_y is an input. Method cited; text not reproduced.",
)
STATICS = Source(
    title="Forces of a brace pair on a beam and on a storey, statics",
    license_status="own_derivation",
    note="Two equal braces at the angle θ to the horizontal, one in tension and one in compression.",
)


def _formula(v, ctx):
    expected_yield = v["ry"] * v["yield_strength"]
    if v["slenderness"] > 200.0:
        ctx.warn("slenderness_above_200", "KL/r is above 200, the limit that AISC 360 recommends for compression.")
    elif not 40.0 <= v["slenderness"] <= 100.0:
        ctx.warn("unusual_slenderness", "KL/r is outside 40 to 100, the range that the NIST brief calls common.")
    area = v["area"]
    fe, fcre, _ = critical_stress(expected_yield, v["elastic_modulus"], v["slenderness"])
    tension = expected_yield * area / 1e3
    compression = min(tension, 1.14 * fcre * area / 1e3)
    post = 0.3 * compression
    out = {
        "expected_yield_stress": expected_yield,
        "elastic_buckling_stress": fe,
        "expected_critical_stress": fcre,
        "expected_tension": tension,
        "expected_compression": compression,
        "post_buckling_strength": post,
    }
    if v["brace_angle"] is not None:
        a = math.radians(v["brace_angle"])
        out |= {
            "unbalanced_vertical_force": (tension - post) * math.sin(a),
            "storey_shear_before": (tension + compression) * math.cos(a),
            "storey_shear_after": (tension + post) * math.cos(a),
        }
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Expected brace strength in tension, compression and after buckling (AISC 341, SCBF)",
        version="1.0.0",
        summary=(
            "Expected tension, compression and post-buckling strength of a brace in a special concentrically braced "
            "frame, with the unbalanced force on a V-braced beam and the storey shear of a brace pair, for the capacity "
            "design of beams, columns and connections."
        ),
        keywords=(
            "expected brace strength",
            "special concentrically braced frame",
            "SCBF capacity design",
            "RyFyAg 1.14FcreAg",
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
            Param("slenderness", "Larger slenderness ratio KL/r of the brace.", symbol="KL/r", hard_max=300.0, **_POS),
            Param(
                "elastic_modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                default=199947.96,
                default_reason="29,000 ksi, the value of AISC 360.",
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
            Output("storey_shear_before", "Horizontal force of the pair with both at full strength.", "kN", "V_1"),
            Output("storey_shear_after", "Horizontal force of the pair after buckling.", "kN", "V_2"),
            Output("expected_yield_stress", "Expected yield stress.", "MPa", "F_ye", intermediate=True),
            Output("elastic_buckling_stress", "Elastic buckling stress.", "MPa", "F_e", intermediate=True),
            Output(
                "expected_critical_stress",
                "Critical stress with the expected yield stress.",
                "MPa",
                "F_cre",
                intermediate=True,
            ),
        ),
        formulas=(
            "F_ye = R_y·F_y",
            "F_e = π²·E/(KL/r)²",
            "F_ye/F_e ≤ 2.25: F_cre = 0.658^(F_ye/F_e)·F_ye; otherwise F_cre = 0.877·F_e",
            "P_ut = F_ye·A_g",
            "P_uc = min(F_ye·A_g, 1.14·F_cre·A_g)",
            "P_pb = 0.3·P_uc",
            "Q_v = (P_ut − P_pb)·sin θ",
            "V_1 = (P_ut + P_uc)·cos θ, V_2 = (P_ut + P_pb)·cos θ",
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
            "Based on the 2010 edition as explained by NIST. AISC 341 was not read.",
        ),
        sources=(NIST, AISC_E3, STATICS),
        related=("mechanical/G-2101", "mechanical/G-8505", "mechanical/G-6201", "mechanical/G-8512"),
        formula=_formula,
    )
)
