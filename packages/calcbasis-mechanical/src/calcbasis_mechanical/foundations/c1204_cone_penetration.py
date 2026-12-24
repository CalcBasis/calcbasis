"""mechanical/C-1204 — Friction angle and undrained strength from a cone penetration test (CPT)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gec5, not_negative, positive, zero

CALC_ID = "mechanical/C-1204"
SCOPE = "Correlations and rules of soil mechanics that are not tied to one code. Regional codes may set other values."


def _formula(v, ctx):
    qt = v["cone_resistance"] + (1.0 - v["area_ratio"]) * v["pore_pressure"] / 1000.0
    total, water = v["total_stress"], v["water_pressure"]
    effective = total - water
    if effective <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the water pressure is as high as the total stress.",
            hint="total_stress is the weight of soil and water above the cone.",
        )
    net = 1000.0 * qt - total
    if net <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the cone resistance is not above the weight of the soil.",
            hint="Check the zero of the cone; the soil here is hardly a solid.",
        )
    kind = 1.0 if qt > 5.0 else 2.0 if qt < 2.0 else 3.0
    result = {"corrected_resistance": qt, "net_resistance": net, "behaviour": kind}
    if v["sleeve_friction"] is not None:
        result["friction_ratio"] = v["sleeve_friction"] / (1000.0 * qt) * 100.0
    if v["pore_pressure"] != 0.0:
        result["pore_pressure_ratio"] = (v["pore_pressure"] - water) / net
    if v["soil"] == "sand":
        result["friction_angle"] = math.degrees(math.atan(0.1 + 0.38 * math.log10(1000.0 * qt / effective)))
        if kind == 2.0:
            ctx.warn(
                "not_like_sand",
                "A resistance below 2 MPa is typical of clay and silt, or of very loose sand. The friction angle holds for clean sand.",
            )
    else:
        if v["cone_factor"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: clay needs cone_factor.",
                hint="10 for triaxial compression, 15 for direct simple shear, 20 for triaxial extension. A higher factor gives less strength.",
            )
        result["undrained_strength"] = net / v["cone_factor"]
        result["preconsolidation_stress"] = 0.33 * net
        result["overconsolidation_ratio"] = 0.33 * net / effective
        if kind == 1.0:
            ctx.warn(
                "not_like_clay", "A resistance above 5 MPa is typical of sand. The undrained strength holds for clay."
            )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Friction angle and undrained strength from a cone penetration test (CPT)",
        version="1.0.0",
        summary="Corrected cone resistance, friction ratio and pore pressure ratio, with the friction angle of clean sand or the undrained strength and preconsolidation stress of clay from FHWA correlations.",
        keywords=(
            "CPT",
            "CPTu",
            "cone penetration test",
            "piezocone",
            "cone factor",
            "Nkt",
            "undrained shear strength",
            "friction angle from CPT",
            "friction ratio",
            "静力触探",
            "锥尖阻力",
            "侧壁摩阻力",
            "摩阻比",
            "孔压静力触探",
            "不排水抗剪强度",
        ),
        inputs=(
            positive("cone_resistance", "Measured cone resistance.", "MPa", "q_c"),
            not_negative("sleeve_friction", "Measured sleeve friction.", "kPa", "f_s", False),
            Param(
                "pore_pressure",
                "Pore pressure measured behind the tip.",
                unit="kPa",
                symbol="u_2",
                default=0.0,
                default_reason="without it the resistance is not corrected, which is on the safe side",
            ),
            Param(
                "area_ratio",
                "Net area ratio of the cone, from its calibration.",
                unit="1",
                symbol="a_n",
                default=1.0,
                default_reason="no correction, on the safe side",
                hard_min=0.3,
                hard_max=1.0,
            ),
            positive("total_stress", "Total vertical stress at the depth of the tip.", "kPa", "σ_v0"),
            zero("water_pressure", "Water pressure in the ground at rest at this depth.", "kPa", "u_0", "dry ground"),
            Param("soil", "Kind of soil at the tip: clean sand, or clay.", kind="choice", choices=("sand", "clay")),
            Param(
                "cone_factor",
                "Cone factor for clay. 10, 15 and 20 belong to triaxial compression, simple shear and triaxial extension; best set by laboratory tests of the same clay.",
                unit="1",
                symbol="N_kt",
                required=False,
                hard_min=5.0,
                hard_max=40.0,
            ),
        ),
        outputs=(
            Output("corrected_resistance", "Cone resistance corrected for the pore pressure.", "MPa", "q_t"),
            Output("net_resistance", "Corrected resistance less the total stress.", "kPa", "q_n"),
            Output("friction_ratio", "Friction ratio.", "percent", "F_R"),
            Output("pore_pressure_ratio", "Normalised pore pressure.", "1", "B_q"),
            Output(
                "behaviour",
                "Behaviour by the resistance alone: 1 like sand, 2 like clay or silt, 3 in between.",
                "1",
                "K_b",
            ),
            Output("friction_angle", "Peak friction angle of clean sand.", "deg", "φ"),
            Output("undrained_strength", "Undrained shear strength of clay.", "kPa", "s_u"),
            Output("preconsolidation_stress", "Preconsolidation stress of clay without fissures.", "kPa", "σ_p"),
            Output("overconsolidation_ratio", "Overconsolidation ratio of clay.", "1", "OCR"),
        ),
        formulas=(
            "q_t = q_c + (1 − a_n)·u_2, q_n = q_t − σ_v0",
            "F_R = f_s/q_t, B_q = (u_2 − u_0)/q_n",
            "sand: φ = arctan(0.1 + 0.38·log(q_t/(σ_v0 − u_0)))",
            "clay: s_u = q_n/N_kt",
            "clay: σ_p = 0.33·q_n, OCR = σ_p/(σ_v0 − u_0)",
        ),
        assumptions=(
            "The tip is well inside one layer. Near a boundary the cone feels the layer below or above.",
            "Sand drains while the cone passes and clay does not.",
        ),
        limitations=(
            SCOPE,
            "These are correlations. For design, calibrate them with laboratory tests from the site.",
            "Silt drains in part, so neither set of results holds for it.",
            "The charts that sort soils by resistance and friction ratio are not included; read them for the kind of soil.",
            "Cemented, very old or carbonate sand does not follow the friction angle formula.",
        ),
        sources=(
            gec5("Equations 6, 30, 41 and 74, 5.2.3, Table 33", "Corrections, correlations and typical resistances."),
        ),
        related=(
            "mechanical/C-1203",
            "mechanical/C-1205",
            "mechanical/C-1207",
        ),
        formula=_formula,
    )
)
