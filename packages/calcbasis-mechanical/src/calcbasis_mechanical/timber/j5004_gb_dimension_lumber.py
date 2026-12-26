"""mechanical/J-5004 — design strength of Chinese dimension lumber (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, gb_size_factors, scope_error

CALC_ID = "mechanical/J-5004"


_TABLE = {  # Table 4.3.4: bending, compression, tension, shear, bearing, modulus
    ("chinese_fir", "Ic"): (9.5, 11.0, 6.5, 1.2, 4.0, 10000.0),
    ("chinese_fir", "IIc"): (8.0, 10.5, 6.0, 1.2, 4.0, 9500.0),
    ("chinese_fir", "IIIc"): (8.0, 10.0, 5.0, 1.2, 4.0, 9500.0),
    ("dahurian_larch", "Ic"): (11.0, 15.5, 5.1, 1.6, 5.3, 13000.0),
    ("dahurian_larch", "IIc"): (6.0, 13.3, 3.9, 1.6, 5.3, 12000.0),
    ("dahurian_larch", "IIIc"): (6.0, 11.4, 2.1, 1.6, 5.3, 12000.0),
    ("dahurian_larch", "IVc"): (5.0, 9.0, 2.0, 1.6, 5.3, 11000.0),
}


def _formula(v, ctx):
    row = _TABLE.get((v["species"], v["grade"]))
    if row is None:
        raise scope_error(CALC_ID, "Table 4.3.4 has no values for Chinese fir of grade IV_c.", "Choose I_c to III_c.")
    size = gb_size_factors(CALC_ID, v["width"], v["depth"])
    return {
        "bending_strength": size[0] * row[0],
        "compressive_strength": size[1] * row[1],
        "tensile_strength": size[2] * row[2],
        "shear_strength": row[3],
        "bearing_strength": row[4],
        "modulus": row[5],
        "size_factor": size[0],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of Chinese dimension lumber (GB 50005)",
        version="1.0.0",
        summary="Design strengths and modulus of visually graded dimension lumber of Chinese fir and Dahurian larch, with the size factors.",
        keywords=(
            "dimension lumber",
            "Chinese fir",
            "Dahurian larch",
            "visual grade",
            "规格材",
            "杉木",
            "兴安落叶松",
            "轻型木结构",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "species",
                "chinese_fir: 杉木. dahurian_larch: 兴安落叶松.",
                kind="choice",
                choices=("chinese_fir", "dahurian_larch"),
            ),
            Param(
                "grade",
                "Visual grade I_c to IV_c. Chinese fir has no values for IV_c.",
                kind="choice",
                choices=("Ic", "IIc", "IIIc", "IVc"),
            ),
            Param("width", "Width of the section.", unit="mm", symbol="b", hard_min=0.0, hard_min_exclusive=True),
            Param("depth", "Depth of the section.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("bending_strength", "Bending on edge.", "MPa", "f_m"),
            Output("compressive_strength", "Compression along the grain.", "MPa", "f_c"),
            Output("tensile_strength", "Tension along the grain.", "MPa", "f_t"),
            Output("shear_strength", "Shear along the grain.", "MPa", "f_v"),
            Output("bearing_strength", "Bearing across the grain.", "MPa", "f_c,90"),
            Output("modulus", "Modulus of elasticity.", "MPa", "E"),
            Output("size_factor", "Size factor in the bending strength.", "1", "k_b"),
        ),
        formulas=("f = k_size·f from Table 4.3.4, k_size from Table 4.3.9-3",),
        assumptions=(
            "The lumber stands on edge.",
            "A depth between two sizes takes the factor of the larger one.",
        ),
        limitations=(
            GB_SCOPE,
            "The other factors, for load, design life and exposure, come from mechanical/J-5002; leave its size factors out, since they are in these values.",
            "Imported dimension lumber has its own tables in Annex D.",
        ),
        sources=(gb50005("4.3.4, 4.3.9, Tables 4.3.4 and 4.3.9-3", "Design strengths and size factors."),),
        related=(
            "mechanical/J-5002",
            "mechanical/J-6101",
            "mechanical/J-6002",
        ),
        formula=_formula,
    )
)
