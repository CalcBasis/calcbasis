"""mechanical/J-1110 — specified strength and moduli of confined masonry (IS 17848)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import is1905, is17848, is_basic_stress, missing

CALC_ID = "mechanical/J-1110"


def _formula(v, ctx):
    strength = v["prism_strength"]
    if strength is None:
        if v["mortar"] is None or v["unit_strength"] is None:
            raise missing(
                CALC_ID, "without prism tests it needs mortar and unit_strength.", "Give both, or give prism_strength."
            )
        strength = 4.0 * is_basic_stress(CALC_ID, v | {"random_rubble": "no"})
    modulus = (550.0 if v["units"] == "clay" else 850.0) * strength
    return {
        "strength": strength,
        "basic_stress": strength / 4.0,
        "elastic_modulus": modulus,
        "shear_modulus": 0.2 * modulus,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Specified strength and moduli of confined masonry (IS 17848)",
        version="1.0.0",
        summary="Compressive strength of the masonry in confined walls from prism tests or from the basic stress of IS 1905, with its elastic modulus and shear modulus.",
        keywords=(
            "confined masonry",
            "prism strength",
            "elastic modulus",
            "shear modulus",
            "约束砌体",
            "弹性模量",
            "剪切模量",
            "IS 17848",
            "Indian Standard",
            "masonry",
            "砌体结构",
        ),
        inputs=(
            Param("units", "Kind of the units.", kind="choice", choices=("clay", "concrete")),
            Param(
                "prism_strength",
                "Compressive strength from prism tests. Leave it out to use the tables.",
                unit="MPa",
                symbol="f_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mortar",
                "Grade of the mortar in Table 1 of IS 1905, without prism tests.",
                kind="choice",
                choices=("H1", "H2", "M1", "M2", "M3", "L1", "L2"),
                required=False,
            ),
            Param(
                "unit_strength",
                "Crushing strength of the units, without prism tests.",
                unit="MPa",
                symbol="f_u",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("strength", "Specified compressive strength of the masonry.", "MPa", "f_m"),
            Output("basic_stress", "Basic compressive stress, a quarter of the strength.", "MPa", "f_b"),
            Output("elastic_modulus", "Elastic modulus.", "MPa", "E_m"),
            Output("shear_modulus", "Shear modulus.", "MPa", "G_m"),
        ),
        formulas=(
            "f_m = 4·f_b",
            "E_m = 550·f_m for clay units, 850·f_m for concrete units",
            "G_m = 0.2·E_m",
        ),
        assumptions=(
            "Units laid flat, so no shape factor counts.",
            "Prism tests as in Appendix B of IS 1905, with its correction for the shape of the prism.",
        ),
        limitations=(
            "Follows IS 17848:2022. The code was read in a scanned public copy with machine-read text; compare with the print before you build.",
            "The shear modulus of 0.2·E_m is lower than the 0.4·E_m of many other codes.",
        ),
        sources=(
            is17848("5.5.1 to 5.5.3", "Strength and moduli."),
            is1905("5.4.1, B-2.1", "Table 8 and the ratio of 0.25."),
        ),
        related=(
            "mechanical/J-1108",
            "mechanical/J-3501",
            "mechanical/J-3507",
        ),
        formula=_formula,
    )
)
