"""mechanical/D-5103 — ideal stages of countercurrent extraction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import KREMSER, positive, scope_error

CALC_ID = "mechanical/D-5103"


def _formula(v, ctx):
    feed, slope, fresh = v["feed_ratio"], v["distribution"], v["solvent_ratio"]
    stages, target = v["stages"], v["raffinate_ratio"]
    if (stages is None) == (target is None):
        raise CalcError(
            "missing_input" if stages is None else "invalid_value",
            f"{CALC_ID}: give exactly one of stages and raffinate_ratio.",
            hint="With the stages you get the raffinate, with the raffinate the stages.",
        )
    factor = slope * v["solvent_flow"] / v["carrier_flow"]
    floor = fresh / slope
    if feed <= floor:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the solvent already holds more solute than the feed can give.",
            hint="Use cleaner solvent.",
        )
    even = abs(factor - 1.0) < 1e-9
    if target is not None:
        if not floor < target < feed:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the raffinate must lie between {floor:.4g}, the limit set by the solvent, and the feed.",
                hint="Use cleaner solvent for a lower content.",
            )
        ratio = (feed - floor) / (target - floor)
        inner = ratio * (1.0 - 1.0 / factor) + 1.0 / factor
        if inner <= 0.0:
            raise scope_error(
                CALC_ID,
                "this raffinate cannot be reached with any number of stages.",
                "Use more solvent: the extraction factor is below 1.",
            )
        stages = ratio - 1.0 if even else math.log(inner) / math.log(factor)
        raffinate = target
    else:
        power = (stages + 1.0) * math.log(factor)
        if even:
            left = 1.0 / (1.0 + stages)
        elif power > 700.0:
            left = 0.0
        else:
            left = (factor - 1.0) / math.expm1(power)
        raffinate = floor + (feed - floor) * left
    moved = v["carrier_flow"] * (feed - raffinate)
    least = v["carrier_flow"] / slope * (feed - raffinate) / (feed - floor)
    if factor < 1.0:
        ctx.warn("factor_below_one", "With an extraction factor below 1 more stages soon stop helping.")
    return {
        "ideal_stages": stages,
        "raffinate": raffinate,
        "extracted_share": (feed - raffinate) / feed,
        "extraction_factor": factor,
        "extract": fresh + moved / v["solvent_flow"],
        "solute_moved": moved,
        "minimum_solvent": least,
        "solvent_excess": v["solvent_flow"] / least,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Ideal stages of countercurrent extraction",
        version="1.0.0",
        summary=(
            "Number of ideal stages a countercurrent extraction needs for a raffinate, or the raffinate for a "
            "number of stages, with the extraction factor, the content of the extract and the least solvent."
        ),
        keywords=(
            "countercurrent extraction",
            "extraction stages",
            "Kremser equation extraction",
            "extraction factor",
            "minimum solvent",
            "solvent to feed ratio",
            "extraction column stages",
            "逆流萃取",
            "萃取级数",
            "萃取因数",
            "最小溶剂比",
            "理论级数",
            "克伦舍尔方程萃取",
        ),
        inputs=(
            positive("carrier_flow", "Flow of the feed without the solute: the carrier liquid.", "kg/h", "F_c"),
            positive("solvent_flow", "Flow of the solvent without solute.", "kg/h", "S_c"),
            Param(
                "feed_ratio",
                "Solute in the feed, kg per kg of carrier.",
                unit="1",
                symbol="X_F",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive(
                "distribution",
                "Distribution ratio: solute per solvent over solute per carrier in equilibrium.",
                "1",
                "K",
            ),
            Param(
                "solvent_ratio",
                "Solute in the entering solvent, kg per kg of solvent.",
                unit="1",
                symbol="Y_S",
                required=False,
                default=0.0,
                default_reason="clean solvent",
                hard_min=0.0,
            ),
            Param(
                "raffinate_ratio",
                "Solute wanted in the raffinate, kg per kg of carrier. Give this or the stages.",
                unit="1",
                symbol="X_Rg",
                required=False,
                hard_min=0.0,
            ),
            positive("stages", "Ideal stages of an extractor you have.", "1", "N_g", required=False, hard_max=1000.0),
        ),
        outputs=(
            Output("ideal_stages", "Ideal stages.", "1", "N"),
            Output("raffinate", "Solute in the raffinate, kg per kg of carrier.", "1", "X_R"),
            Output("extracted_share", "Share of the solute extracted.", "1", "y_e"),
            Output("extraction_factor", "Extraction factor.", "1", "E_f"),
            Output("extract", "Solute in the extract, kg per kg of solvent.", "1", "Y_E"),
            Output("solute_moved", "Solute that goes into the solvent.", "kg/h", "m_e"),
            Output("minimum_solvent", "Least solvent for this raffinate, with endless stages.", "kg/h", "S_min"),
            Output("solvent_excess", "Solvent over the least solvent.", "1", "r_S"),
        ),
        formulas=(
            "E_f = K·S_c/F_c, X_0 = Y_S/K",
            "N = ln[(X_F − X_0)/(X_R − X_0)·(1 − 1/E_f) + 1/E_f]/ln E_f; for E_f = 1: N = (X_F − X_R)/(X_R − X_0)",
            "X_R = X_0 + (X_F − X_0)·(E_f − 1)/(E_f^(N+1) − 1), if N_g is given",
            "m_e = F_c·(X_F − X_R), Y_E = Y_S + m_e/S_c, y_e = (X_F − X_R)/X_F",
            "S_min = F_c/K·(X_F − X_R)/(X_F − X_0), r_S = S_c/S_min",
        ),
        assumptions=(
            (
                "Carrier and solvent do not dissolve in each other, the distribution ratio is constant, and every "
                "stage reaches equilibrium."
            ),
        ),
        limitations=(
            (
                "If the distribution ratio changes with the content, use the value at the dilute end for a safe "
                "result or step off the stages on a diagram."
            ),
            (
                "Real stages and column heights follow from an efficiency or the height of a stage, which come "
                "from tests."
            ),
        ),
        sources=(KREMSER,),
        related=(
            "mechanical/D-5102",
            "mechanical/D-5002",
            "mechanical/S-4108",
        ),
        formula=_formula,
    )
)
