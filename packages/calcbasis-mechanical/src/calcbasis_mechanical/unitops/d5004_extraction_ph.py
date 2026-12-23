"""mechanical/D-5004 — extraction of a weak acid or base at a given pH."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ACID_BASE, positive

CALC_ID = "mechanical/D-5004"


def _formula(v, ctx):
    acid = v["substance"] == "acid"
    step = v["ph"] - v["pka"] if acid else v["pka"] - v["ph"]
    ionized = 1.0 / (1.0 + 10.0 ** (-step))
    neutral = 1.0 / (1.0 + 10.0**step)
    p, ion = v["partition_coefficient"], v["ion_partition"]
    d = p * neutral + ion * ionized
    out = {
        "distribution_ratio": d,
        "log_distribution_ratio": math.log10(d),
        "neutral_share": neutral,
        "ionized_share": ionized,
    }
    if v["phase_ratio"] is not None:
        factor = d * v["phase_ratio"]
        out["extraction_factor"] = factor
        out["extracted_share"] = factor / (1.0 + factor)
    wanted = v["wanted_share"]
    if wanted is not None:
        if v["phase_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a wanted share needs the phase ratio.",
                hint="Give the volume of the solvent over that of the water.",
            )
        need = wanted / (1.0 - wanted) / v["phase_ratio"]
        if ion < need < p:
            shift = math.log10((p - need) / (need - ion))
            out["ph_for_share"] = v["pka"] + shift if acid else v["pka"] - shift
        else:
            ctx.warn("no_ph", "No pH gives this share in one stage. Use more solvent or several stages.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Extraction of weak acids and bases: effect of the pH",
        version="1.0.0",
        summary=(
            "Distribution ratio of a weak acid or base between water and a solvent at a given pH, from the "
            "partition coefficient of the neutral form and the pKa, with the share extracted and the pH for a "
            "wanted share."
        ),
        keywords=(
            "pH extraction",
            "weak acid extraction",
            "weak base extraction",
            "log D",
            "pKa",
            "partition coefficient",
            "back extraction",
            "pH对萃取的影响",
            "弱酸萃取",
            "弱碱萃取",
            "反萃取",
            "分配比与pH",
            "解离",
        ),
        inputs=(
            Param(
                "substance",
                "Weak acid (extracted at low pH) or weak base (extracted at high pH).",
                kind="choice",
                choices=("acid", "base"),
                required=True,
            ),
            Param("ph", "pH of the water at equilibrium.", unit="1", symbol="pH", hard_min=-2.0, hard_max=16.0),
            Param(
                "pka",
                "pKa of the acid, or of the protonated base.",
                unit="1",
                symbol="pK_a",
                hard_min=-10.0,
                hard_max=20.0,
            ),
            positive(
                "partition_coefficient",
                "Partition coefficient of the neutral form, solvent over water by volume concentration (10 to the power of log P).",
                "1",
                "P",
            ),
            Param(
                "ion_partition",
                "Partition coefficient of the ion, usually far smaller.",
                unit="1",
                symbol="P_i",
                required=False,
                default=0.0,
                default_reason="ions stay in the water",
                hard_min=0.0,
            ),
            positive("phase_ratio", "Volume of the solvent over that of the water.", "1", "R_p", required=False),
            Param(
                "wanted_share",
                "Share wanted in one stage, for the pH. Between 0 and 0.9999, or in percent with the unit %.",
                unit="1",
                symbol="y_w",
                required=False,
                hard_min_exclusive=True,
                hard_min=0.0,
                hard_max=0.9999,
            ),
        ),
        outputs=(
            Output("distribution_ratio", "All forms in the solvent over all forms in the water.", "1", "D"),
            Output("log_distribution_ratio", "Its decimal logarithm.", "1", "l_D"),
            Output("neutral_share", "Share of the neutral form in the water.", "1", "f_n"),
            Output("ionized_share", "Share of the ion in the water.", "1", "f_i"),
            Output("extraction_factor", "Distribution ratio times phase ratio.", "1", "E"),
            Output("extracted_share", "Share extracted in one stage.", "1", "y"),
            Output("ph_for_share", "pH at equilibrium for the wanted share.", "1", "pH_w"),
        ),
        formulas=(
            "f_n = 1/(1 + 10^z), f_i = 1 − f_n",
            "z = pH − pK_a (acid), z = pK_a − pH (base)",
            "D = P·f_n + P_i·f_i, l_D = lg D",
            "E = D·R_p, y = E/(1 + E)",
            "D_w = y_w/[(1 − y_w)·R_p]",
            "pH_w = pK_a ± lg[(P − D_w)/(D_w − P_i)], + for an acid, − for a base",
        ),
        assumptions=(
            ("The substance has one group that gives or takes a proton, and it is dilute."),
            ("It neither forms pairs in the solvent nor reacts with it."),
        ),
        limitations=(
            ("The pH shifts as the acid or base leaves the water: use the value at equilibrium or enough buffer."),
            ("Carboxylic acids form pairs in solvents without oxygen, so that the ratio grows with the concentration."),
            ("The pKa in a strong salt solution differs from the value in a table."),
        ),
        sources=(ACID_BASE,),
        related=(
            "mechanical/D-5001",
            "mechanical/D-5102",
            "mechanical/D-5103",
        ),
        formula=_formula,
    )
)
