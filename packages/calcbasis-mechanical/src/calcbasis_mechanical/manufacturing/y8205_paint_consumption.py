"""mechanical/Y-8205 — paint coverage and consumption."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import COAT_BALANCE, need

CALC_ID = "mechanical/Y-8205"


def _formula(v, ctx):
    solids, thinner = v["volume_solids"] / 100.0, v["thinner"] / 100.0
    # m²/L = 1000/µm
    coverage = 1000.0 * solids / v["dry_thickness"]
    practical = coverage * (1.0 - v["loss"] / 100.0)
    out = {
        "theoretical_coverage": coverage,
        "practical_coverage": practical,
        "wet_thickness": v["dry_thickness"] * (1.0 + thinner) / solids,
    }
    if v["area"] is not None:
        volume = v["coats"] * v["area"] / practical
        out["paint_volume"] = volume
        out["thinner_volume"] = thinner * volume
        if v["paint_density"] is not None:
            out["paint_mass"] = volume * v["paint_density"]
    elif v["paint_density"] is not None:
        need(CALC_ID, v, ("area",), "a mass of paint")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Paint coverage and consumption",
        version="1.0.0",
        summary="Theoretical and practical coverage, wet film thickness, paint and thinner for an area from the dry film thickness, the volume solids and the losses.",
        keywords=(
            "paint coverage",
            "volume solids",
            "dry film thickness",
            "wet film thickness",
            "paint consumption",
            "涂料用量",
            "涂布率",
            "干膜厚度",
            "湿膜厚度",
            "体积固含量",
        ),
        inputs=(
            Param(
                "dry_thickness",
                "Dry film thickness of one coat.",
                unit="um",
                symbol="s_d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "volume_solids",
                "Solids by volume of the paint as supplied.",
                unit="percent",
                symbol="φ",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "thinner",
                "Thinner added per volume of paint.",
                unit="percent",
                symbol="a_t",
                required=False,
                default=0.0,
                default_reason="not thinned",
                hard_min=0.0,
            ),
            Param(
                "loss",
                "Paint lost: overspray, rough surface, rest in the pot.",
                unit="percent",
                symbol="l",
                required=False,
                default=0.0,
                default_reason="theoretical coverage",
                hard_min=0.0,
                hard_max=95.0,
            ),
            Param(
                "area", "Area to paint.", unit="m**2", symbol="A", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "coats",
                "Number of equal coats.",
                symbol="n",
                required=False,
                default=1,
                default_reason="one coat",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "paint_density",
                "Density of the paint, to get its mass.",
                unit="kg/L",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("theoretical_coverage", "Area per volume of paint without losses.", "m**2/L", "c_t"),
            Output("practical_coverage", "Area per volume of paint with losses.", "m**2/L", "c_p"),
            Output("wet_thickness", "Wet film to apply per coat.", "um", "s_w"),
            Output("paint_volume", "Paint for all coats.", "L", "V_p"),
            Output("thinner_volume", "Thinner for all coats.", "L", "V_t"),
            Output("paint_mass", "Mass of the paint.", "kg", "m_p"),
        ),
        formulas=(
            "c_t = φ/s_d, c_p = c_t·(1 − l)",
            "s_w = s_d·(1 + a_t)/φ",
            "V_p = n·A/c_p, V_t = a_t·V_p",
        ),
        assumptions=("The film dries without pores and all thinner leaves.",),
        limitations=(
            "A blasted surface holds extra paint in its valleys; add it to the loss.",
            "Losses depend on the method and the shape of the parts; take them from own records.",
            "For powder coating use the solids of 100 % and the density of the powder.",
        ),
        sources=(COAT_BALANCE,),
        related=(
            "mechanical/Y-8206",
            "mechanical/G-8605",
        ),
        formula=_formula,
    )
)
