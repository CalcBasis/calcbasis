"""mechanical/A-1606 — buckling constants B, D and C (Specifications for Aluminum Structures, 1967)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._aa1967 import AA_NOTE, MODULUS, TEMPER, aa1967, buckling_constants, crippling, tube_limit
from ._en1999 import choice, positive

CALC_ID = "mechanical/A-1606"


def _formula(v, ctx):
    kind = v["member"]
    if kind == "tube_bending" and v["tube_strength"] is not None:
        b, d, _ = buckling_constants(kind, v["temper"], min(v["yield_strength"], v["tube_strength"]), v["modulus"])
    else:
        b, d, _ = buckling_constants(kind, v["temper"], v["yield_strength"], v["modulus"])
    out = {"intercept": b, "slope": d}
    limit = buckling_constants(kind, v["temper"], v["yield_strength"], v["modulus"])[2]
    if kind == "tube":
        limit = tube_limit(b, d, v["modulus"])
    elif kind == "tube_bending":
        strength = v["yield_strength"] if v["tube_strength"] is None else v["tube_strength"]
        b0, d0, _ = buckling_constants("tube", v["temper"], strength, v["modulus"])
        limit = ((b - b0) / (d - d0)) ** 2
    out["intersection"] = limit
    if kind in ("plate", "bar"):
        out["crippling_limit"], out["crippling_factor"] = crippling(kind, v["temper"])
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Buckling constants B, D and C of aluminium alloys (US 1967 edition)",
        version="1.0.0",
        summary=(
            "Intercept, slope and limit of the straight-line buckling formulas for aluminium columns, "
            "plates, tubes, bars and shear webs, by the 1967 US specification."
        ),
        keywords=(
            "aluminum buckling constants Bc Dc Cc",
            "buckling formula constants aluminum alloy",
            "Bp Dp Cp aluminum plate",
            "铝合金 美标 屈曲常数 Bc Dc Cc",
            "铝合金 屈曲公式常数",
        ),
        inputs=(
            choice(
                "member",
                (
                    "Kind of member and stress: column (also beam flanges), plate in compression, tube under axial "
                    "load, tube_bending, bar (solid rectangle or web in bending), shear (flat plates)."
                ),
                "column",
                "plate",
                "tube",
                "tube_bending",
                "bar",
                "shear",
            ),
            positive(
                "yield_strength",
                (
                    "Yield strength: compressive, for shear the shear yield strength, for tube_bending the smaller "
                    "of tensile and compressive."
                ),
                "MPa",
                "F_y",
            ),
            positive(
                "tube_strength",
                "Compressive yield strength for tube_bending, if the tensile one is smaller.",
                "MPa",
                "F_cy",
                required=False,
            ),
            TEMPER,
            MODULUS,
        ),
        outputs=(
            Output("intercept", "Intercept B: stress of the straight line at zero slenderness.", "MPa", "B"),
            Output("slope", "Slope D of the straight line.", "MPa", "D"),
            Output("intersection", "Slenderness C where elastic buckling starts; for tubes the ratio R/t.", "1", "C"),
            Output("crippling_limit", "Coefficient k_1 for plates that keep strength after buckling.", "1", "k_1"),
            Output("crippling_factor", "Coefficient k_2 for such plates.", "1", "k_2"),
        ),
        formulas=(
            "B = a·F_y·(1 + F_y^p/c), with F_y in ksi",
            "D = (B/e)·(j·B/E)^q",
            "C = 0.41·B/D (aged) or 2·B/(3·D); bars: 2·B/(3·D)",
            "tube: B − D·√C = π²·E/(16·C·(1 + √C/35)²)",
            "tube in bending: C = ((B_tb − B_t)/(D_tb − D_t))²",
            "k_1 = 0.35, k_2 = 2.27 (aged plates in compression), else 0.50 and 2.04",
        ),
        assumptions=(("The constants a, c, p, e, j and q come from the two tables for aged and for other tempers."),),
        limitations=(
            AA_NOTE,
            ("For tubes welded near the section use the strength across the weld and the temper other."),
            "The strengths are minimum values of the alloy and temper; enter them yourself.",
        ),
        sources=(aa1967("Tables 3.3.4a and 3.3.4b", "Formulas for buckling constants."),),
        related=(
            "mechanical/A-1507",
            "mechanical/A-2301",
            "mechanical/A-1607",
        ),
        formula=_formula,
    )
)
