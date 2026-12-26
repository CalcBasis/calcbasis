"""mechanical/J-5010 — design values of incised and pressure-treated dimension lumber (GB 50005)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_SCOPE, gb50005, missing

CALC_ID = "mechanical/J-5010"


_STRENGTH, _MODULUS = 0.8, 0.9  # 4.3.20, upper limits
_NAMES = ("bending", "compression", "tension", "shear", "bearing", "modulus")


def _formula(v, ctx):
    given = [name for name in _NAMES if v[name] is not None]
    if not given:
        raise missing(CALC_ID, "no design value was given.", "Give at least one strength or the modulus.")
    out = {f"{name}_incised": (_MODULUS if name == "modulus" else _STRENGTH) * v[name] for name in given}
    return {**out, "strength_factor": _STRENGTH, "modulus_factor": _MODULUS}


register(
    Calculation(
        id=CALC_ID,
        name="Design values of incised and pressure-treated dimension lumber (GB 50005)",
        version="1.0.0",
        summary="Reduces the design strengths and the modulus of dimension lumber that is incised for pressure treatment with preservatives.",
        keywords=(
            "incised timber",
            "pressure treatment",
            "preservative treated lumber",
            "dimension lumber",
            "刻痕",
            "加压防腐",
            "防腐木",
            "规格材",
            "调整系数",
            "GB 50005",
            "timber",
            "wood",
            "木结构",
        ),
        inputs=(
            Param(
                "bending",
                "Design bending strength before incising, from mechanical/J-5002.",
                unit="MPa",
                symbol="f_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "compression",
                "Design compressive strength along the grain.",
                unit="MPa",
                symbol="f_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "tension",
                "Design tensile strength along the grain.",
                unit="MPa",
                symbol="f_t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "shear",
                "Design shear strength.",
                unit="MPa",
                symbol="f_v",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bearing",
                "Design bearing strength across the grain.",
                unit="MPa",
                symbol="f_c,90",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "modulus",
                "Modulus of elasticity.",
                unit="MPa",
                symbol="E",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("bending_incised", "Design bending strength of incised timber.", "MPa", "f_mi"),
            Output("compression_incised", "Design compressive strength of incised timber.", "MPa", "f_ci"),
            Output("tension_incised", "Design tensile strength of incised timber.", "MPa", "f_ti"),
            Output("shear_incised", "Design shear strength of incised timber.", "MPa", "f_vi"),
            Output("bearing_incised", "Design bearing strength of incised timber.", "MPa", "f_90i"),
            Output("modulus_incised", "Modulus of elasticity of incised timber.", "MPa", "E_i"),
            Output("strength_factor", "Largest factor for strengths.", "1", "k_f"),
            Output("modulus_factor", "Largest factor for the modulus.", "1", "k_m"),
        ),
        formulas=(
            "f_i = k_f·f, k_f = 0.8",
            "E_i = k_m·E, k_m = 0.9",
        ),
        assumptions=("The values already hold all other factors, such as size, service life and conditions of use.",),
        limitations=(
            GB_SCOPE,
            "The code gives 0.9 and 0.8 as upper limits. Tests of the treated product may ask for less.",
            "Only for incised dimension lumber. Treatment without incising follows the supplier.",
        ),
        sources=(
            gb50005("4.3.20", "Factor of at most 0.9 for the modulus and at most 0.8 for the other design values."),
        ),
        related=(
            "mechanical/J-5002",
            "mechanical/J-5203",
        ),
        formula=_formula,
    )
)
