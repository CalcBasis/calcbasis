"""mechanical/D-5102 — single stage and crosscurrent extraction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, positive

CALC_ID = "mechanical/D-5102"


def _formula(v, ctx):
    feed, slope, fresh = v["feed_ratio"], v["distribution"], v["solvent_ratio"]
    stages, target = v["stages"], v["raffinate_ratio"]
    if (stages is None) == (target is None):
        raise CalcError(
            "missing_input" if stages is None else "invalid_value",
            f"{CALC_ID}: give exactly one of stages and raffinate_ratio.",
            hint="With the stages you get the raffinate, with the raffinate the stages.",
        )
    factor = slope * v["solvent_per_stage"] / v["carrier_mass"]
    floor = fresh / slope
    if feed <= floor:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the solvent already holds more solute than the feed can give.",
            hint="Use cleaner solvent.",
        )
    if target is not None:
        if not floor < target < feed:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the raffinate must lie between {floor:.4g}, the limit set by the solvent, and the feed.",
                hint="Use cleaner solvent for a lower content.",
            )
        exact = math.log((feed - floor) / (target - floor)) / math.log1p(factor)
        stages = max(1, math.ceil(exact - 1e-9))
        if stages > 10000:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: more than 10,000 stages would be needed. No result is returned.",
                hint="Use much more solvent, or one with a larger distribution ratio.",
            )
    left = (1.0 + factor) ** -stages
    raffinate = floor + (feed - floor) * left
    solvent = stages * v["solvent_per_stage"]
    out = {
        "stages_result": stages,
        "raffinate": raffinate,
        "extracted_share": (feed - raffinate) / feed,
        "extraction_factor": factor,
        "total_solvent": solvent,
        "first_extract": slope * (floor + (feed - floor) / (1.0 + factor)),
        "mixed_extract": fresh + v["carrier_mass"] * (feed - raffinate) / solvent,
        "single_stage_raffinate": floor + (feed - floor) / (1.0 + factor * stages),
        "endless_raffinate": floor + (feed - floor) * math.exp(-factor * stages),
    }
    if target is not None:
        out["exact_stages"] = exact
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Single stage and crosscurrent extraction",
        version="1.0.0",
        summary=(
            "Solute left in a liquid after one or several extractions with fresh solvent, or the number of "
            "extractions needed. Compares with the same solvent used at once. For separating funnels, stirred "
            "batches and mixer-settlers in crosscurrent."
        ),
        keywords=(
            "single stage extraction",
            "crosscurrent extraction",
            "batch extraction",
            "repeated extraction",
            "separating funnel",
            "distribution coefficient",
            "partition coefficient",
            "fraction extracted",
            "单级萃取",
            "错流萃取",
            "多次萃取",
            "分配系数",
            "萃取率",
            "分液",
        ),
        inputs=(
            positive(
                "carrier_mass",
                "Feed without the solute: the carrier liquid. Masses can also be read as kg/h.",
                "kg",
                "F_c",
            ),
            positive("solvent_per_stage", "Fresh solvent for each extraction, without solute.", "kg", "S_1"),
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
                "Solute in the fresh solvent, kg per kg of solvent.",
                unit="1",
                symbol="Y_S",
                required=False,
                default=0.0,
                default_reason="clean solvent",
                hard_min=0.0,
            ),
            positive(
                "stages",
                "Number of extractions. Give this or the raffinate wanted.",
                "1",
                "N_g",
                required=False,
                whole=True,
                hard_max=1000.0,
            ),
            Param(
                "raffinate_ratio",
                "Solute wanted in the raffinate, kg per kg of carrier.",
                unit="1",
                symbol="X_Rg",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("stages_result", "Number of extractions, a whole number.", "1", "N"),
            Output("raffinate", "Solute left, kg per kg of carrier.", "1", "X_R"),
            Output("extracted_share", "Share of the solute extracted.", "1", "y_e"),
            Output("extraction_factor", "Extraction factor of one stage.", "1", "E_f"),
            Output("total_solvent", "Solvent used.", "kg", "S_t"),
            Output("first_extract", "Solute in the first extract, kg per kg of solvent.", "1", "Y_1"),
            Output("mixed_extract", "Solute in all extracts together, kg per kg of solvent.", "1", "Y_m"),
            Output("single_stage_raffinate", "Solute left if all the solvent were used at once.", "1", "X_s"),
            Output("endless_raffinate", "Solute left with the same solvent in endless small portions.", "1", "X_i"),
            Output("exact_stages", "Extractions before rounding up.", "1", "N_x"),
        ),
        formulas=(
            "E_f = K·S_1/F_c, X_0 = Y_S/K",
            "X_R = X_0 + (X_F − X_0)/(1 + E_f)^N",
            "N = ln[(X_F − X_0)/(X_Rg − X_0)]/ln(1 + E_f), rounded up",
            "S_t = N·S_1, y_e = (X_F − X_R)/X_F",
            "Y_1 = K·[X_0 + (X_F − X_0)/(1 + E_f)], Y_m = Y_S + F_c·(X_F − X_R)/S_t",
            "X_s = X_0 + (X_F − X_0)/(1 + N·E_f), X_i = X_0 + (X_F − X_0)·e^(−N·E_f)",
        ),
        assumptions=(
            (
                "Carrier and solvent do not dissolve in each other, the distribution ratio is constant, and each "
                "extraction reaches equilibrium."
            ),
        ),
        limitations=(
            ("For liquids that dissolve in each other work with the ternary diagram, starting with mechanical/D-5002."),
            ("Countercurrent stages need less solvent for the same result, see mechanical/D-5103."),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/D-5103",
            "mechanical/D-5002",
            "mechanical/S-3001",
        ),
        formula=_formula,
    )
)
