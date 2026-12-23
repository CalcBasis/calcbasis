"""mechanical/D-5001 — distribution ratio, separation factor and extraction factor."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._common import EXTRACTION_TERMS, positive

CALC_ID = "mechanical/D-5001"


def _formula(v, ctx):
    first = v["extract_concentration"] / v["raffinate_concentration"]
    out = {"distribution_ratio": first}
    if (v["other_extract_concentration"] is None) != (v["other_raffinate_concentration"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the second substance needs its concentration in both phases.",
            hint="Give both or leave both out.",
        )
    second = None
    if v["other_extract_concentration"] is not None:
        second = v["other_extract_concentration"] / v["other_raffinate_concentration"]
        out["other_distribution_ratio"] = second
        out["separation_factor"] = first / second
    if v["phase_ratio"] is not None:
        factor = first * v["phase_ratio"]
        out["extraction_factor"] = factor
        out["extracted_share"] = factor / (1.0 + factor)
        out["phase_ratio_for_half"] = 1.0 / first
        if second is not None:
            other = second * v["phase_ratio"]
            out["other_extracted_share"] = other / (1.0 + other)
            out["enrichment"] = out["extracted_share"] / out["other_extracted_share"]
    if second is not None:
        out["best_phase_ratio"] = 1.0 / math.sqrt(first * second)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Distribution ratio and separation factor of an extraction",
        version="1.0.0",
        summary=(
            "Distribution ratio of a substance between two liquids from a shake test, the separation factor "
            "against a second substance, the extraction factor and the share extracted at a given phase ratio."
        ),
        keywords=(
            "distribution coefficient",
            "partition coefficient",
            "separation factor",
            "selectivity",
            "extraction factor",
            "shake flask test",
            "分配系数",
            "分配比",
            "分离因数",
            "萃取因数",
            "萃取率",
            "相比",
        ),
        inputs=(
            positive(
                "extract_concentration",
                "Concentration of the substance in the solvent phase at equilibrium.",
                "1",
                "c_E",
            ),
            positive("raffinate_concentration", "Its concentration in the other phase, in the same unit.", "1", "c_R"),
            positive(
                "other_extract_concentration",
                "Concentration of a second substance in the solvent phase.",
                "1",
                "c_E2",
                required=False,
            ),
            positive(
                "other_raffinate_concentration", "Its concentration in the other phase.", "1", "c_R2", required=False
            ),
            positive(
                "phase_ratio",
                "Solvent phase over the other phase, in volume for concentrations per volume and in mass for mass fractions.",
                "1",
                "R_p",
                required=False,
            ),
        ),
        outputs=(
            Output("distribution_ratio", "Distribution ratio of the substance.", "1", "D_1"),
            Output("other_distribution_ratio", "Distribution ratio of the second substance.", "1", "D_2"),
            Output("separation_factor", "Ratio of the two.", "1", "β"),
            Output("extraction_factor", "Distribution ratio times phase ratio.", "1", "E"),
            Output("extracted_share", "Share extracted in one stage.", "1", "y_1"),
            Output("other_extracted_share", "Share of the second substance extracted.", "1", "y_2"),
            Output("enrichment", "Rise of the ratio of the two over that of the feed.", "1", "k_e"),
            Output("phase_ratio_for_half", "Phase ratio that extracts half.", "1", "R_h"),
            Output("best_phase_ratio", "Phase ratio with the greatest difference between the two shares.", "1", "R_b"),
        ),
        formulas=(
            "D_1 = c_E/c_R, D_2 = c_E2/c_R2",
            "β = D_1/D_2",
            "E = D_1·R_p, y_1 = E/(1 + E), y_2 = D_2·R_p/(1 + D_2·R_p)",
            "k_e = y_1/y_2",
            "R_h = 1/D_1",
            "R_b = 1/√(D_1·D_2)",
        ),
        assumptions=(
            ("Both phases are at equilibrium, and the distribution ratio does not change with the phase ratio."),
        ),
        limitations=(
            (
                "The ratio often depends on the concentration, the temperature and the pH: measure it near the "
                "working point."
            ),
            ("Values as mass and as volume concentration differ by the ratio of the densities."),
        ),
        sources=(EXTRACTION_TERMS,),
        related=(
            "mechanical/D-5102",
            "mechanical/D-5103",
            "mechanical/D-5004",
        ),
        formula=_formula,
    )
)
