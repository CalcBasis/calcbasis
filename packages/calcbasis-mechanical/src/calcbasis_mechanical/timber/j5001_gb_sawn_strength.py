"""mechanical/J-5001 — design strength of sawn timber and logs (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_GRADES, GB_SCOPE, gb50005

CALC_ID = "mechanical/J-5001"


def _formula(v, ctx):
    row = GB_GRADES[v["grade"]]
    names = (
        "bending_strength",
        "compressive_strength",
        "tensile_strength",
        "shear_strength",
        "bearing_whole",
        "bearing_local",
        "bearing_washer",
    )
    result = {name: v["factor"] * value for name, value in zip(names, row, strict=False)}
    result["modulus"] = row[7]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of sawn timber and logs (GB 50005)",
        version="1.0.0",
        summary="Design strengths and modulus of elasticity of sawn timber, logs and plain glulam of the grades TC11 to TC17 and TB11 to TB20.",
        keywords=(
            "design strength",
            "TC17",
            "TC13",
            "TB20",
            "sawn timber",
            "log",
            "方木",
            "原木",
            "木材强度等级",
            "强度设计值",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "grade",
                "Strength grade of the species. TC: softwood, with the groups A and B. TB: hardwood. For example TC13B is Scots pine from the north-east of China and Korean pine, TC17B is larch from the north-east.",
                kind="choice",
                choices=tuple(GB_GRADES),
            ),
            Param(
                "factor",
                "Product of the adjustments for strength, for example from mechanical/J-5002. It is applied to every strength and not to the modulus.",
                symbol="k",
                required=False,
                default=1.0,
                default_reason="no adjustment",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bending_strength", "Bending.", "MPa", "f_m"),
            Output("compressive_strength", "Compression and bearing along the grain.", "MPa", "f_c"),
            Output("tensile_strength", "Tension along the grain.", "MPa", "f_t"),
            Output("shear_strength", "Shear along the grain.", "MPa", "f_v"),
            Output("bearing_whole", "Bearing across the grain on the whole face.", "MPa", "f_c,90"),
            Output(
                "bearing_local",
                "Bearing across the grain on a part of the face, and on notched joints.",
                "MPa",
                "f_c,90,l",
            ),
            Output("bearing_washer", "Bearing across the grain below the washer of a tension bolt.", "MPa", "f_c,90,w"),
            Output("modulus", "Modulus of elasticity.", "MPa", "E"),
        ),
        formulas=("f = k·f from Table 4.3.1-3",),
        assumptions=(
            "The visual grade of the timber suits its use (Table 3.1.3).",
            "For a washer at the end of a member use the value for a part of the face.",
        ),
        limitations=(
            GB_SCOPE,
            "The grade depends on the species; look it up in Tables 4.3.1-1 and 4.3.1-2.",
            "Dimension lumber, graded glulam and imported timber have their own tables.",
        ),
        sources=(gb50005("4.3.1, Table 4.3.1-3", "Design strengths and moduli."),),
        related=(
            "mechanical/J-5002",
            "mechanical/J-5003",
            "mechanical/J-6101",
            "mechanical/J-6002",
        ),
        formula=_formula,
    )
)
