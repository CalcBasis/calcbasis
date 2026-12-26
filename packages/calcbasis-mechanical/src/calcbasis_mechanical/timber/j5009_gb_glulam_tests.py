"""mechanical/J-5009 — strength of glulam from full-size tests or from its boards (GB/T 50708)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, gb50005, gb50708, missing, scope_error, tolerance_factor

CALC_ID = "mechanical/J-5009"


_SHEAR = {"SZ1": 4.5, "SZ2": 4.1, "SZ3": 4.1, "SZ4": 3.6}  # Table D.0.2


def _low_value(rows, name: str) -> float:
    values = [row[name] for row in rows]
    mean = sum(values) / len(values)
    deviation = math.sqrt(sum((x - mean) ** 2 for x in values) / (len(values) - 1))
    return max(mean - tolerance_factor(len(values)) * deviation, 0.0)


def _formula(v, ctx):
    out = {"least_shear": _SHEAR[v["species_group"]]}
    if v["method"] == "beams":
        if not v["bending"] or v["depth"] is None:
            raise missing(
                CALC_ID, "tests of beams need their bending strengths and their depth.", "Give bending and depth."
            )
        if len(v["bending"]) < 30 or v["depth"] < 300.0:
            raise scope_error(
                CALC_ID, "D.0.3 asks for two groups of 15 beams, 300 mm deep or more.", "Test more or deeper beams."
            )
        out["depth_factor"] = (300.0 / v["depth"]) ** (1.0 / 9.0)
        out["bending_strength"] = out["depth_factor"] * _low_value(v["bending"], "strength")
        if v["moduli"]:
            out["mean_modulus"] = sum(row["modulus"] for row in v["moduli"]) / len(v["moduli"])
    else:
        if v["board_tension"] is None or v["board_modulus"] is None:
            raise missing(
                CALC_ID,
                "the way from the boards needs their strength and stiffness.",
                "Give board_tension and board_modulus.",
            )
        out["bending_strength"] = 7.5 + 1.25 * v["board_tension"]
        out["mean_modulus"] = 1.05 * v["board_modulus"]
        out["finger_needed"] = 1.2 * out["bending_strength"]
        if v["finger_strength"] is not None and v["finger_strength"] < out["finger_needed"] * (1.0 - 1e-9):
            ctx.warn("finger_joints_weak", "The finger joints are weaker than 1.2 times the bending strength (D.0.9).")
    if v["shear"]:
        if len(v["shear"]) < 10:
            raise scope_error(CALC_ID, "D.0.4 asks for at least 10 shear tests.", "Test more pieces.")
        out["shear_strength"] = _low_value(v["shear"], "strength")
        if out["shear_strength"] <= out["least_shear"]:
            ctx.warn("shear_too_low", "The shear strength is not above that of the species group (D.0.2).")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Strength of glulam from full-size tests or from its boards (GB/T 50708)",
        version="1.0.0",
        summary="Characteristic bending and shear strength and mean stiffness of glued laminated timber from full-size tests, or from the tensile strength of its boards, for comparison with a grade.",
        keywords=(
            "glulam",
            "full-size test",
            "finger joint",
            "lamination",
            "characteristic bending strength",
            "胶合木",
            "足尺试验",
            "层板抗拉强度",
            "指接",
            "强度等级",
            "timber",
            "木结构",
            "GB/T 50708",
        ),
        inputs=(
            Param(
                "method",
                "beams: from tests of whole beams. boards: from tests of the boards.",
                kind="choice",
                choices=("beams", "boards"),
            ),
            Param(
                "bending",
                "Bending strength of the beams, at least 30: two groups of 15.",
                kind="table",
                fields=(
                    Param(
                        "strength",
                        "Bending strength of a beam.",
                        unit="MPa",
                        symbol="f_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=200,
                required=False,
            ),
            Param(
                "depth",
                "Depth of the beams tested, 300 mm or more.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "moduli",
                "Modulus of elasticity of the beams.",
                kind="table",
                fields=(
                    Param(
                        "modulus", "Modulus of a beam.", unit="MPa", symbol="E_i", hard_min=0.0, hard_min_exclusive=True
                    ),
                ),
                min_rows=1,
                max_rows=200,
                required=False,
            ),
            Param(
                "shear",
                "Shear strength of pieces from the middle of the depth, at least 10.",
                kind="table",
                fields=(
                    Param(
                        "strength",
                        "Shear strength of a piece.",
                        unit="MPa",
                        symbol="f_vi",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=1,
                max_rows=200,
                required=False,
            ),
            Param(
                "species_group",
                "Species group, for the least shear strength.",
                kind="choice",
                choices=("SZ1", "SZ2", "SZ3", "SZ4"),
                required=False,
                default="SZ3",
                default_reason="a middle group",
            ),
            Param(
                "board_tension",
                "Characteristic tensile strength of the boards.",
                unit="MPa",
                symbol="f_tlk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "board_modulus",
                "Mean modulus of elasticity of the boards.",
                unit="MPa",
                symbol="E_l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "finger_strength",
                "Characteristic bending strength of the finger joints, if tested.",
                unit="MPa",
                symbol="f_mjk",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "bending_strength", "Characteristic bending strength, to be compared with the grades.", "MPa", "f_mk"
            ),
            Output("mean_modulus", "Mean modulus of elasticity.", "MPa", "E_m"),
            Output("shear_strength", "Characteristic shear strength.", "MPa", "f_vk"),
            Output("least_shear", "Least characteristic shear strength of the species group.", "MPa", "f_vk,min"),
            Output("depth_factor", "Factor for the depth.", "1", "k_h"),
            Output("finger_needed", "Characteristic bending strength that the finger joints need.", "MPa", "f_mjk,min"),
        ),
        formulas=(
            "beams: f_mk = k_h·(m - k·S), k_h = (300/h)^(1/9)",
            "boards: f_mk = 7.5 + 1.25·f_tlk, E_m = 1.05·E_l",
            "boards: f_mjk ≥ 1.2·f_mk",
        ),
        assumptions=(
            "The 5 % value at 75 % confidence is worked out as in GB 50005, Annex F, because GB/T 50708 names the target but no formula.",
            "The bending strength that the finger joints have to pass is that of the glulam from equation D.0.8-1.",
        ),
        limitations=(
            GLU_SCOPE,
            "The factor for the depth is taken as printed: it lowers the strength of beams deeper than 300 mm. European rules turn it the other way round, so the printed one is on the safe side.",
            "A grade needs both the bending strength and the modulus, and the shear strength of its species group.",
        ),
        sources=(
            gb50708(
                "Annex D", "Equations D.0.2, D.0.8-1, D.0.8-2 and D.0.9, Table D.0.2 and the least numbers of tests."
            ),
            gb50005("F.0.7, F.0.8", "Characteristic value from tests."),
        ),
        related=(
            "mechanical/J-5005",
            "mechanical/J-5008",
            "mechanical/J-6101",
        ),
        formula=_formula,
    )
)
