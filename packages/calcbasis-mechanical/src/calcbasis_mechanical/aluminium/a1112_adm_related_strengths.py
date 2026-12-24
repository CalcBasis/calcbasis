"""mechanical/A-1112 — compressive, shear and bearing strengths from the tensile ones (Aluminum Design Manual 2020)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._adm2020 import ADM_NOTE, FACTORS, TENSILE_ULTIMATE, TENSILE_YIELD, errata_may, lecture_basis
from ._en1999 import EPS, bad, choice

CALC_ID = "mechanical/A-1112"
STRAIN_HARDENED, SHEAR = 0.9, 0.6
ROUND_HOLE, SLOT = 2.0, 1.33


def _formula(v, ctx):
    proof, tensile = v["tensile_yield"], v["tensile_ultimate"]
    if tensile < proof * (1.0 - EPS):
        raise bad("The tensile strength is below the yield strength.", "Check the two strengths.")
    share = STRAIN_HARDENED if v["temper_group"] == "strain_hardened" else 1.0
    rupture = FACTORS["rupture"][0]
    return {
        "compressive_yield": share * proof,
        "shear_yield": SHEAR * proof,
        "shear_ultimate": SHEAR * tensile,
        "bearing_round": ROUND_HOLE * tensile,
        "bearing_slot": SLOT * tensile,
        "allowable_bearing_round": ROUND_HOLE * tensile / rupture,
        "allowable_bearing_slot": SLOT * tensile / rupture,
        "allowable_shear_rupture": SHEAR * tensile / rupture,
        "yield_ratio": proof / tensile,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Compressive, shear and bearing strengths of aluminium from the tensile strengths (US manual 2020)",
        version="1.0.0",
        summary=(
            "Compressive yield, shear yield, shear rupture and bearing strength from the tensile yield and tensile "
            "strength, by the relations of the Aluminum Design Manual 2020."
        ),
        keywords=(
            "Fcy Fsy Fsu from Fty Ftu aluminum",
            "aluminum shear yield strength 0.6 Fty",
            "aluminum bearing strength 2 Ftu",
            "铝合金 抗剪强度 由抗拉强度推算",
            "铝合金 受压屈服强度 0.9 Fty",
        ),
        inputs=(
            TENSILE_YIELD,
            TENSILE_ULTIMATE,
            choice(
                "temper_group",
                "Temper: strain_hardened for the H tempers, such as 5052-H32; other for all others, such as 6061-T6.",
                "strain_hardened",
                "other",
            ),
        ),
        outputs=(
            Output("compressive_yield", "Compressive yield strength.", "MPa", "F_cy"),
            Output("shear_yield", "Shear yield strength.", "MPa", "F_sy"),
            Output("shear_ultimate", "Shear strength at rupture.", "MPa", "F_su"),
            Output("bearing_round", "Bearing strength of bolts and rivets in round holes.", "MPa", "F_b"),
            Output("bearing_slot", "Bearing strength in slots, on pins and on flat surfaces.", "MPa", "F_bs"),
            Output("allowable_bearing_round", "Allowable bearing stress in round holes.", "MPa", "F_b,a"),
            Output("allowable_bearing_slot", "Allowable bearing stress in slots and on pins.", "MPa", "F_bs,a"),
            Output("allowable_shear_rupture", "Allowable shear stress for rupture.", "MPa", "F_su,a"),
            Output("yield_ratio", "Yield over tensile strength.", "1", "r", intermediate=True),
        ),
        formulas=(
            "F_cy = 0.9·F_ty (H tempers), F_ty (other tempers)",
            "F_sy = 0.6·F_ty, F_su = 0.6·F_tu",
            "F_b = 2·F_tu, F_bs = 1.33·F_tu",
            "F_b,a = F_b/1.95, F_bs,a = F_bs/1.95, F_su,a = F_su/1.95",
            "r = F_ty/F_tu",
        ),
        assumptions=(
            ADM_NOTE,
            "The factors 2 and 1.33 for bearing follow from the allowable stresses printed for two alloys.",
        ),
        limitations=(
            "Allowable stresses are for building structures and service loads.",
            "Bearing is less when the hole is close to an edge. Check the edge distance.",
            "In metal within 25 mm of a weld use the welded strengths of the alloy.",
        ),
        sources=(
            lecture_basis("Slide 51", "Relations between the strengths."),
            errata_may("Tables 2-23 and 2-24", "Allowable stresses for 6351-T6 and 7005-T53."),
        ),
        related=("mechanical/A-1005", "mechanical/A-1101", "mechanical/A-6409"),
        formula=_formula,
    )
)
