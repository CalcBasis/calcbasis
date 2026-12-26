"""mechanical/J-5005 — design strength of glued laminated timber (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005

_GRADES = {  # Tables 4.3.6-1 to 4.3.6-3: bending, bending the other way, compression, tension, modulus
    "TCYD40": (27.9, 27.9, 21.8, 16.7, 14000.0),
    "TCYD36": (25.1, 25.1, 19.7, 14.8, 12500.0),
    "TCYD32": (22.3, 22.3, 17.6, 13.0, 11000.0),
    "TCYD28": (19.5, 19.5, 15.5, 11.1, 9500.0),
    "TCYD24": (16.7, 16.7, 13.4, 9.9, 8000.0),
    "TCYF38": (26.5, 19.5, 21.1, 15.5, 13000.0),
    "TCYF34": (23.7, 17.4, 18.3, 13.6, 11500.0),
    "TCYF31": (21.6, 16.0, 16.9, 12.4, 10500.0),
    "TCYF27": (18.8, 13.9, 14.8, 11.1, 9000.0),
    "TCYF23": (16.0, 11.8, 12.0, 9.3, 6500.0),
    "TCT40": (27.9, 27.9, 23.2, 17.9, 12500.0),
    "TCT36": (25.1, 25.1, 21.1, 16.1, 11000.0),
    "TCT32": (22.3, 22.3, 19.0, 14.2, 9500.0),
    "TCT28": (19.5, 19.5, 16.9, 12.4, 8000.0),
    "TCT24": (16.7, 16.7, 14.8, 10.5, 6500.0),
}
_GROUPS = {  # Tables 4.3.6-4 and 4.3.6-5: shear, bearing in the middle, at the end, on the whole face
    "SZ1": (2.2, 7.5, 6.0, 3.0),
    "SZ2": (2.0, 6.2, 5.0, 2.5),
    "SZ3": (2.0, 6.2, 5.0, 2.5),
    "SZ4": (1.8, 5.0, 4.0, 2.0),
}


CALC_ID = "mechanical/J-5005"


def _formula(v, ctx):
    bending, negative, compression, tension, modulus = _GRADES[v["grade"]]
    if v["load_direction"] == "narrow" and not v["grade"].startswith("TCT"):
        bending = negative = 0.7 * min(bending, negative)
        modulus *= 0.9
    shear, middle, end, whole = _GROUPS[v["species_group"]]
    return {
        "bending_strength": bending,
        "bending_negative": negative,
        "compressive_strength": compression,
        "tensile_strength": tension,
        "shear_strength": shear,
        "bearing_middle": middle,
        "bearing_end": end,
        "bearing_whole": whole,
        "modulus": modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strength of glued laminated timber (GB 50005)",
        version="1.0.0",
        summary="Design strengths and modulus of glulam with symmetric, asymmetric or equal layers, and its shear and bearing strength by species group.",
        keywords=(
            "glulam",
            "glued laminated timber",
            "TCT",
            "TCYD",
            "TCYF",
            "胶合木",
            "层板",
            "同等组合",
            "异等组合",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "grade",
                "Strength grade. TCYD: symmetric layup of different layers. TCYF: asymmetric layup. TCT: equal layers. The number is the characteristic bending strength.",
                kind="choice",
                choices=tuple(_GRADES),
            ),
            Param(
                "species_group",
                "Species group of the layers, SZ1 to SZ4, from Table 4.3.5. For example Douglas fir and larch are SZ1.",
                kind="choice",
                choices=("SZ1", "SZ2", "SZ3", "SZ4"),
            ),
            Param(
                "load_direction",
                "wide: the load acts on the wide face of the layers, as in most beams. narrow: on their narrow edges.",
                kind="choice",
                choices=("wide", "narrow"),
                required=False,
                default="wide",
                default_reason="an ordinary beam",
            ),
        ),
        outputs=(
            Output("bending_strength", "Bending; for TCYF with the strong side in tension.", "MPa", "f_m"),
            Output("bending_negative", "Bending the other way round.", "MPa", "f_m,neg"),
            Output("compressive_strength", "Compression along the grain.", "MPa", "f_c"),
            Output("tensile_strength", "Tension along the grain.", "MPa", "f_t"),
            Output("shear_strength", "Shear along the grain.", "MPa", "f_v"),
            Output("bearing_middle", "Bearing across the grain away from the ends.", "MPa", "f_c,90,l"),
            Output("bearing_end", "Bearing across the grain at the end of the member.", "MPa", "f_c,90,b"),
            Output("bearing_whole", "Bearing across the grain on the whole face.", "MPa", "f_c,90"),
            Output("modulus", "Modulus of elasticity.", "MPa", "E"),
        ),
        formulas=(
            "strengths from Tables 4.3.6-1 to 4.3.6-5",
            "load on the narrow edges of TCYD and TCYF: 0.7·f_m, 0.9·E",
        ),
        assumptions=(
            "The glulam has at least four layers.",
            "For an asymmetric layup with the load on the narrow edges the lower bending strength counts.",
        ),
        limitations=(
            GB_SCOPE,
            "Not every species group can reach every grade; see Table 4.3.5.",
            "A bearing counts as at the end up to 100 mm from it, or up to the depth of a member below 100 mm.",
            "The factors for load, life and exposure come from mechanical/J-5002; the volume and curvature factors from GB/T 50708.",
            "The grade names of GB/T 50708-2012 use design values, so TCT30 there is TCT40 here.",
        ),
        sources=(gb50005("4.3.6, Tables 4.3.6-1 to 4.3.6-5", "Design strengths and moduli."),),
        related=(
            "mechanical/J-5002",
            "mechanical/J-6101",
            "mechanical/J-6002",
            "mechanical/J-6007",
        ),
        formula=_formula,
    )
)
