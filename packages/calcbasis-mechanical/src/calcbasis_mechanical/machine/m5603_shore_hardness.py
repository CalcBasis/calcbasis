"""mechanical/M-5603 — modulus of rubber from its Shore A hardness and back."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import exactly_one, positive
from ._strength import bisect

CALC_ID = "mechanical/M-5603"
RELATIONS = Source(
    title="Shore durometer",
    publisher="Wikipedia",
    license_status="method_cited",
    section="Relation between Shore hardness and elastic modulus",
    url="https://en.wikipedia.org/wiki/Shore_durometer",
    note="Quotes the relation of A. N. Gent (Rubber Chemistry and Technology 31, 1958, 896-906) and that of British Standard 903 (1950, "
    "1957). The two originals were not read.",
)


def _british(modulus: float) -> float:
    return 100.0 * math.erf(3.186e-4 * math.sqrt(modulus * 1e6))


def _formula(v, ctx):
    if exactly_one(CALC_ID, v, "hardness", "modulus") == "hardness":
        s = v["hardness"]
        if not 20.0 <= s <= 95.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a Shore A hardness of {s:g} is outside 20 to 95.",
                hint="Very soft rubber is measured on the 00 scale, hard plastics on the D scale; these relations are for Shore A.",
            )
        british = bisect(lambda e: _british(e) - s, 0.0, 100.0)
        gent = 0.0981 * (56.0 + 7.62336 * s) / (0.137505 * (254.0 - 2.54 * s))
        out = {"modulus_bs": british, "modulus_gent": gent}
        shore = s
    else:
        e = v["modulus"]
        shore = _british(e)
        # Gent's relation solved for S
        gent = (0.137505 * 254.0 * e - 0.0981 * 56.0) / (0.0981 * 7.62336 + 0.137505 * 2.54 * e)
        if not 20.0 <= shore <= 95.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a modulus of {e:g} MPa belongs to a Shore A hardness of {shore:.3g}, outside 20 to 95.",
                hint="Give the modulus of the rubber at small strain in MPa; common grades have about 0.5 to 15 MPa.",
            )
        british = e
        out = {"hardness_bs": shore, "hardness_gent": gent}
    out["shear_modulus"] = british / 3.0
    if shore < 40.0:
        ctx.warn("gent_too_soft", "Below Shore A 40 Gent's relation departs from measurements; use the other value.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shore A hardness and modulus of rubber",
        version="1.0.0",
        summary="Modulus of elasticity and shear modulus of rubber at small strain from its Shore A hardness, by two published relations, or the "
        "hardness that belongs to a modulus.",
        keywords=(
            "Shore hardness modulus",
            "Shore A to Young's modulus",
            "durometer",
            "rubber hardness",
            "rubber modulus",
            "Gent relation",
            "邵氏硬度",
            "橡胶硬度",
            "橡胶弹性模量",
            "硬度与模量",
            "邵尔硬度",
        ),
        inputs=(
            Param("hardness", "Shore A hardness, 20 to 95. Give this or modulus.", symbol="S", required=False),
            positive(
                "modulus", "Modulus of elasticity at small strain. Give this or hardness.", "MPa", "E", required=False
            ),
        ),
        outputs=(
            Output("modulus_bs", "Modulus of elasticity by the relation of BS 903.", "MPa", "E_BS"),
            Output("modulus_gent", "Modulus of elasticity by the relation of Gent.", "MPa", "E_G"),
            Output("shear_modulus", "Shear modulus, a third of the first.", "MPa", "G"),
            Output("hardness_bs", "Shore A hardness by the relation of BS 903.", "1", "S_BS"),
            Output("hardness_gent", "Shore A hardness by the relation of Gent.", "1", "S_G"),
        ),
        formulas=(
            "S = 100·erf(3.186·10⁻⁴·√E_BS), E_BS in Pa",
            "E_G = 0.0981·(56 + 7.62336·S)/(0.137505·(254 − 2.54·S)), in MPa",
            "G = E_BS/3",
        ),
        assumptions=(
            "Rubber that does not change its volume, so that the shear modulus is a third of the modulus of elasticity.",
            "Slow loading at room temperature and small strain.",
        ),
        limitations=(
            "The hardness is read coarsely and rubbers of the same hardness differ, so the modulus is an estimate. Compare the two relations, and measure "
            "the modulus for springs that must be exact.",
            "Vibration makes rubber stiffer than this: filled rubber has a clearly higher dynamic modulus.",
            "A thick pad between metal plates is stiffer than E·A/t; see mechanical/M-5601.",
        ),
        sources=(RELATIONS,),
        related=("mechanical/M-5601", "mechanical/M-5602", "mechanical/M-5604"),
        formula=_formula,
    )
)
