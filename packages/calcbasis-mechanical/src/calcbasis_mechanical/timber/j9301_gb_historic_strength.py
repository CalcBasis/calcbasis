"""mechanical/J-9301 — design strengths of old timber in historic buildings (GB/T 50165)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import gb50165, missing, on_line

CALC_ID = "mechanical/J-9301"


_YEARS = (100.0, 300.0, 500.0)  # Table F.0.2
_AGED = ((0.95, 0.85, 0.75), (0.90, 0.80, 0.70), (0.90, 0.85, 0.75))


def _formula(v, ctx):
    factors = [1.0, 1.0, 1.0]
    if v["piece"] == "new":
        factors = [0.85, 0.85, 0.85]
    elif v["piece"] == "old":
        if v["age"] is None:
            raise missing(CALC_ID, "an old member needs its age.", "Give the years since the building was put up.")
        if v["age"] < 100.0:
            ctx.warn("young_building", "The table starts at 100 years. Its first row is used, on the safe side.")
        years = min(max(v["age"], 100.0), 500.0)
        factors = [on_line(years, _YEARS, row) for row in _AGED]
    if v["dead_load_only"] == "yes":
        factors = [0.8 * k for k in factors]
    return {
        "compression_reduced": factors[0] * v["compression"],
        "bending_reduced": factors[1] * v["bending"],
        "shear_reduced": factors[1] * v["shear"],
        "bearing_reduced": factors[2] * v["bearing"],
        "modulus_reduced": factors[2] * v["modulus"],
        "compression_factor": factors[0],
        "bending_factor": factors[1],
        "bearing_factor": factors[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Design strengths of old timber in historic buildings (GB/T 50165)",
        version="1.0.0",
        summary="Reduces the design strengths and the modulus of timber in a historic building for its age and for dead load alone, or those of new pieces that are put in.",
        keywords=(
            "historic timber",
            "old wood strength",
            "ageing of wood",
            "heritage building",
            "古建筑",
            "木构件",
            "老化",
            "长期荷载",
            "调整系数",
            "修缮",
            "GB/T 50165",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "piece",
                "old: original member that is deformed or aged. sound: original member without such signs. new: piece put in during repair.",
                kind="choice",
                choices=("old", "sound", "new"),
                required=False,
                default="old",
                default_reason="a member that needs a check",
            ),
            Param(
                "age",
                "Years since the building was put up, for an old member.",
                unit="yr",
                symbol="t_a",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "dead_load_only",
                "Check for dead load alone.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="dead and live loads together",
            ),
            Param(
                "compression",
                "Design compressive strength along the grain of GB 50005, from mechanical/J-5001.",
                unit="MPa",
                symbol="f_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bending", "Design bending strength.", unit="MPa", symbol="f_m", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("shear", "Design shear strength.", unit="MPa", symbol="f_v", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "bearing",
                "Design bearing strength across the grain.",
                unit="MPa",
                symbol="f_c,90",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("modulus", "Modulus of elasticity.", unit="MPa", symbol="E", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("compression_reduced", "Reduced compressive strength.", "MPa", "f_ca"),
            Output("bending_reduced", "Reduced bending strength.", "MPa", "f_ma"),
            Output("shear_reduced", "Reduced shear strength.", "MPa", "f_va"),
            Output("bearing_reduced", "Reduced bearing strength across the grain.", "MPa", "f_90a"),
            Output("modulus_reduced", "Reduced modulus of elasticity.", "MPa", "E_a"),
            Output("compression_factor", "Factor for compression.", "1", "k_1"),
            Output("bending_factor", "Factor for bending and shear.", "1", "k_2"),
            Output("bearing_factor", "Factor for bearing and the modulus.", "1", "k_3"),
        ),
        formulas=(
            "f_ca = k_1·f_c, f_ma = k_2·f_m, f_va = k_2·f_v",
            "f_90a = k_3·f_c,90, E_a = k_3·E",
            "k = k_age·k_g; k_g = 0.8 for dead load alone",
            "k_age: 0.95, 0.90, 0.90 at 100 years; 0.85, 0.80, 0.85 at 300; 0.75, 0.70, 0.75 from 500; new pieces 0.85",
        ),
        assumptions=(
            "The strengths before the reduction are those of the grade found for the species, or from tests on samples.",
            "Between the printed ages the factors follow a straight line.",
        ),
        limitations=(
            "Follows GB/T 50165-2020, Appendix F.",
            "The table gives no factor for tension along the grain.",
            "The clause gives 0.85 for new pieces. Whether it also applies to old members on top of the table is not clear from the text; here it does not.",
            "Use the section that is left after rot, insects and cracks.",
            "If the grade comes from a test without damage, the correlation must reach 0.85.",
        ),
        sources=(gb50165("F.0.2 and F.0.5", "Table F.0.2 for age, 0.8 for dead load alone and 0.85 for new pieces."),),
        related=(
            "mechanical/J-5001",
            "mechanical/J-5002",
            "mechanical/J-9302",
            "mechanical/J-9304",
        ),
        formula=_formula,
    )
)
