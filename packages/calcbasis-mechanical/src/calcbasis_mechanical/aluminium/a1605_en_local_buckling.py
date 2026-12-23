"""mechanical/A-1605 — local buckling factor of aluminium plate parts (EN 1999-1-1)."""

from __future__ import annotations

from math import sqrt

from calcbasis import Calculation, Output, register

from ._en1999 import CLASS, EN_NOTE, LIMITS, PART, PROOF, WELDS, choice, en1999, local_factor, positive

CALC_ID = "mechanical/A-1605"


def _formula(v, ctx):
    eps = sqrt(250.0 / v["proof_strength"])
    key = (v["part"], v["buckling_class"], v["welds"])
    relative = v["slenderness_parameter"] / eps
    lopsided = v["part"] == "outstand" and v["section_symmetry"] == "unsymmetrical"
    share = local_factor(*key, relative, lopsided)
    if share < 1.0:
        ctx.warn("local_buckling", f"The part buckles locally: {100.0 * share:.0f} % of its thickness counts.")
    out = {
        "effective_share": share,
        "effective_thickness": share * v["thickness"],
        "relative_slenderness": relative,
        "limit": LIMITS[key][2],
        "strength_parameter": eps,
    }
    if v["haz_proof_factor"] is not None:
        out["effective_thickness_haz"] = min(share, v["haz_proof_factor"]) * v["thickness"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Local buckling factor of aluminium plate parts (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Share of the thickness of a class 4 part of an aluminium section that counts after local buckling by "
            "Eurocode 9, with the smaller thickness of a soft zone beside a weld."
        ),
        keywords=(
            "rho c local buckling aluminium Eurocode 9",
            "effective thickness class 4 aluminum",
            "C1 C2 constants aluminium plate buckling",
            "欧标铝合金 局部屈曲 折减系数",
            "EN 1999 第4类截面 有效厚度",
        ),
        inputs=(
            PART,
            choice(
                "section_symmetry",
                "unsymmetrical for the outstands of channels, angles and other lopsided sections.",
                "symmetrical",
                "unsymmetrical",
                default="unsymmetrical",
                default_reason="On the safe side; it changes nothing for internal parts.",
            ),
            CLASS,
            WELDS,
            positive("slenderness_parameter", "Slenderness parameter of the part (A-1504).", "1", "β"),
            positive("thickness", "Thickness of the part.", "mm", "t"),
            PROOF,
            positive(
                "haz_proof_factor",
                "Factor on the proof strength in the soft zone (A-1203), if the part is welded.",
                "1",
                "ρ_o",
                hard_max=1.0,
                required=False,
            ),
        ),
        outputs=(
            Output("effective_share", "Local buckling factor.", "1", "ρ_c"),
            Output("effective_thickness", "Thickness that counts outside the soft zone.", "mm", "t_eff"),
            Output("effective_thickness_haz", "Thickness that counts in the soft zone.", "mm", "t_eff,haz"),
            Output("relative_slenderness", "Slenderness over strength parameter.", "1", "β/ε", intermediate=True),
            Output("limit", "Largest value without local buckling.", "1", "β_3/ε", intermediate=True),
            Output("strength_parameter", "Strength parameter.", "1", "ε", intermediate=True),
        ),
        formulas=(
            "ε = √(250 MPa/f_o)",
            "ρ_c = 1 for β ≤ β_3, otherwise C_1/(β/ε) − C_2/(β/ε)²",
            "internal: C_1, C_2 = 32, 220 (A); 29, 198 (A welded, B); 25, 150 (B welded)",
            "outstand: C_1, C_2 = 10, 24 (A); 9, 20 (A welded, B); 8, 16 (B welded)",
            "unsymmetrical outstand: also ρ_c ≤ 120/(β/ε)²",
            "t_eff = ρ_c·t, t_eff,haz = min(ρ_c, ρ_o)·t",
        ),
        assumptions=("The part has the same thickness over its width.",),
        limitations=(
            EN_NOTE,
            "In bending only the compressed part of a web is made thinner. The neutral axis then moves, so repeat the "
            "section properties.",
            "Take ribbed parts through all buckling modes and use the lowest factor, also for the area of the ribs.",
        ),
        sources=(en1999("6.1.5, table 6.3 and 6.2.5.2(2)", "Local buckling factor and effective thickness."),),
        related=("mechanical/A-1503", "mechanical/A-1504", "mechanical/A-1203"),
        formula=_formula,
    )
)
