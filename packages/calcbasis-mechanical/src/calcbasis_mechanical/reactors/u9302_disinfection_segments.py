"""mechanical/U-9302 — disinfection by several steps in a row."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import missing, nonnegative, positive
from ._treatment import DISINFECTION_MANUAL

CALC_ID = "mechanical/U-9302"


def _formula(v, ctx):
    rows = v["segments"]
    cts = [r["residual"] * r["contact_time"] for r in rows]
    giardia = [ct / r["ct_giardia"] if r["ct_giardia"] > 0.0 else 0.0 for ct, r in zip(cts, rows, strict=True)]
    virus = [ct / r["ct_virus"] if r["ct_virus"] > 0.0 else 0.0 for ct, r in zip(cts, rows, strict=True)]
    with_giardia, with_virus = (any(r[n] > 0.0 for r in rows) for n in ("ct_giardia", "ct_virus"))
    if not with_giardia and not with_virus:
        raise missing(CALC_ID, "no step has a required CT value.", "Give ct_giardia or ct_virus.")
    out = {"ct_total": sum(cts)}
    if with_giardia:
        out |= {"giardia_ratio": sum(giardia), "giardia_logs": 3.0 * sum(giardia)}
        out["best_step"] = giardia.index(max(giardia)) + 1
        if out["giardia_logs"] < v["giardia_needed"]:
            ctx.warn("giardia_short", "The logs of Giardia needed are not reached.")
    if with_virus:
        out |= {"virus_ratio": sum(virus), "virus_logs": 4.0 * sum(virus)}
        if out["virus_logs"] < v["virus_needed"]:
            ctx.warn("virus_short", "The logs of viruses needed are not reached.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Disinfection by several steps in a row: logs of Giardia and viruses",
        version="1.0.0",
        summary=(
            "Logs of inactivation of Giardia and viruses reached by pipes, basins and different disinfectants in "
            "a row, by adding up the CT values over those required for each step."
        ),
        keywords=(
            "disinfection profile",
            "total inactivation ratio",
            "CT ratio sum",
            "log inactivation segments",
            "viruses Giardia inactivation",
            "消毒分段",
            "灭活对数",
            "CT值累加",
            "病毒灭活",
            "贾第虫灭活",
            "消毒剖面",
        ),
        inputs=(
            Param(
                "segments",
                "Steps between two points of dosing or measurement.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    nonnegative("residual", "Residual disinfectant at the end of the step.", "mg/L", "C_i"),
                    nonnegative(
                        "contact_time", "Contact time T10: volume over flow times the baffling factor.", "min", "θ_i"
                    ),
                    nonnegative(
                        "ct_giardia",
                        "CT value for 3 logs of Giardia at the conditions of the step, from the tables of the authority; 0 for no credit.",
                        "min*mg/L",
                        "K_G",
                        required=False,
                        default=0.0,
                        default_reason="no credit",
                    ),
                    nonnegative(
                        "ct_virus",
                        "CT value for 4 logs of viruses; 0 for no credit.",
                        "min*mg/L",
                        "K_V",
                        required=False,
                        default=0.0,
                        default_reason="no credit",
                    ),
                ),
            ),
            positive(
                "giardia_needed",
                "Logs of Giardia needed by disinfection.",
                "1",
                "l_G",
                required=False,
                default=0.5,
                default_reason="3 logs in total less 2.5 for conventional filtration",
            ),
            positive(
                "virus_needed",
                "Logs of viruses needed by disinfection.",
                "1",
                "l_V",
                required=False,
                default=2.0,
                default_reason="4 logs in total less 2 for conventional filtration",
            ),
        ),
        outputs=(
            Output("giardia_logs", "Logs of Giardia.", "1", "L_G"),
            Output("virus_logs", "Logs of viruses.", "1", "L_V"),
            Output("giardia_ratio", "Sum of the ratios for 3 logs of Giardia.", "1", "f_G"),
            Output("virus_ratio", "Sum of the ratios for 4 logs of viruses.", "1", "f_V"),
            Output("ct_total", "Sum of the CT values.", "min*mg/L", "CT"),
            Output("best_step", "Number of the step that does most for Giardia.", "1", "i_b"),
        ),
        formulas=(
            "CT_i = C_i·θ_i, CT = Σ CT_i",
            "f_G = Σ CT_i/K_G,i, L_G = 3·f_G",
            "f_V = Σ CT_i/K_V,i, L_V = 4·f_V",
        ),
        assumptions=(
            (
                "The logs of steps in a row add up. The residual falls along a step, so the value at its end is on "
                "the safe side."
            ),
        ),
        limitations=(
            (
                "The needed CT values depend on temperature, pH, disinfectant and residual: take them for each step "
                "from the tables in force. This calculation holds none of them."
            ),
            "Values for a peak hour of a cold day decide, not means.",
            "The defaults of the needed logs follow the rules of the United States.",
        ),
        sources=(DISINFECTION_MANUAL,),
        related=(
            "mechanical/U-9301",
            "mechanical/U-9304",
        ),
        formula=_formula,
    )
)
