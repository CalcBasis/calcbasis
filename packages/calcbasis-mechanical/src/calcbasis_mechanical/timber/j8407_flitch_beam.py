"""mechanical/J-8407 — flitch beam: timber with steel plates."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import TIMBER_STATICS, wrong

CALC_ID = "mechanical/J-8407"


def _formula(v, ctx):
    if v["plate_depth"] > v["timber_depth"] * (1.0 + 1e-9):
        raise wrong(CALC_ID, "the plates are deeper than the timber.", "Keep them inside the depth of the timber.")
    wood = v["timber_modulus"] * v["timber_width"] * v["timber_depth"] ** 3 / 12.0
    steel = v["steel_modulus"] * v["plate_thickness"] * v["plate_depth"] ** 3 / 12.0
    total, load, length = wood + steel, v["load"], 1000.0 * v["span"]
    share, moment = steel / total, load * v["span"] ** 2 / 8.0
    timber = v["timber_modulus"] * 1e6 * moment * v["timber_depth"] / (2.0 * total)
    plate = v["steel_modulus"] * 1e6 * moment * v["plate_depth"] / (2.0 * total)
    use = max(
        0.0 if v["timber_strength"] is None else timber / v["timber_strength"],
        0.0 if v["steel_strength"] is None else plate / v["steel_strength"],
    )
    if use > 1.0 + 1e-9:
        ctx.warn("overloaded", "The bending stress in the timber or the steel is too high.")
    return {
        "modular_ratio": v["steel_modulus"] / v["timber_modulus"],
        "stiffness": total / 1e9,
        "moment": moment,
        "steel_share": share,
        "timber_stress": timber,
        "steel_stress": plate,
        "deflection": 5.0 * load * length**4 / (384.0 * total),
        "bolt_force": 0.0 if v["bolt_spacing"] is None else share * load * v["bolt_spacing"] / 1000.0,
        "end_force": share * load * v["span"] / 2.0,
        "utilization": use,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Flitch beam: timber with steel plates",
        version="1.0.0",
        summary="Stresses in timber and steel, the share of the load on each, deflection and bolt force of a timber beam with upright steel plates bolted between or beside its planks.",
        keywords=(
            "flitch beam",
            "steel plate",
            "transformed section",
            "composite beam",
            "bolts",
            "钢木组合梁",
            "夹钢板梁",
            "换算截面",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "timber_width",
                "Width of all timber together.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("timber_depth", "Depth of the timber.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "plate_thickness",
                "Thickness of all plates together.",
                unit="mm",
                symbol="t_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "plate_depth",
                "Depth of the plates, in the middle of the depth of the timber.",
                unit="mm",
                symbol="h_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "timber_modulus",
                "Modulus of elasticity of the timber.",
                unit="MPa",
                symbol="E_t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_modulus",
                "Modulus of elasticity of the steel.",
                unit="MPa",
                symbol="E_s",
                required=False,
                default=210000.0,
                default_reason="structural steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("span", "Span of the simple beam.", unit="m", symbol="l", hard_min=0.0, hard_min_exclusive=True),
            Param("load", "Load along the span.", unit="kN/m", symbol="q", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "timber_strength",
                "Bending strength of the timber, of the same design method as the load.",
                unit="MPa",
                symbol="f_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "steel_strength",
                "Bending strength of the steel, of the same method.",
                unit="MPa",
                symbol="f_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bolt_spacing",
                "Spacing of the bolts along the beam. Brings the force on one bolt.",
                unit="mm",
                symbol="s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("modular_ratio", "Modulus of the steel over that of the timber.", "1", "n"),
            Output("stiffness", "Bending stiffness of both together.", "kN*m**2", "EI"),
            Output("moment", "Largest moment.", "kN*m", "M"),
            Output("steel_share", "Share of the load on the steel.", "1", "k_s"),
            Output("timber_stress", "Bending stress at the edge of the timber.", "MPa", "σ_t"),
            Output("steel_stress", "Bending stress at the edge of the steel.", "MPa", "σ_s"),
            Output("deflection", "Deflection at midspan from bending.", "mm", "w"),
            Output("bolt_force", "Force on one bolt along the span, 0 without a spacing.", "kN", "F_b"),
            Output(
                "end_force",
                "Force that the bolts at each end pass to the steel, if the beam rests on the timber.",
                "kN",
                "F_e",
            ),
            Output("utilization", "Larger utilization, 0 without strengths.", "1", "U"),
        ),
        formulas=(
            "EI = E_t·b·h³/12 + E_s·t_s·h_s³/12",
            "k_s = E_s·t_s·h_s³/(12·EI), n = E_s/E_t",
            "σ_t = E_t·M·h/(2·EI), σ_s = E_s·M·h_s/(2·EI), M = q·l²/8",
            "w = 5·q·l⁴/(384·EI)",
            "F_b = k_s·q·s, F_e = k_s·q·l/2",
        ),
        assumptions=(
            "Timber and steel bend to the same curve, each about its own middle, so no slip along the beam arises.",
            "Simple beam with an even load that acts on the timber.",
        ),
        limitations=(
            "This is elastic statics without partial factors: use load and strengths of the same design code.",
            "The timber creeps and hands load over to the steel: check the steel also with the modulus of the timber divided by 1 + k_def or its like.",
            "Tipping sideways, buckling of a thin plate, shear and the bearing at the supports need their own checks.",
            "Bolts lie in the middle part of the depth and in holes that fit, or the parts slip before they work together.",
        ),
        sources=(TIMBER_STATICS,),
        related=(
            "mechanical/J-6403",
            "mechanical/J-6503",
            "mechanical/J-8401",
            "mechanical/J-7202",
        ),
        formula=_formula,
    )
)
