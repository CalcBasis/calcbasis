"""mechanical/D-5005 — extraction of metal ions with an acidic extractant at a given pH."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import METAL_EXCHANGE, one_of, positive, scope_error

CALC_ID = "mechanical/D-5005"


def _formula(v, ctx):
    n, ph, ratio = v["valence"], v["ph"], v["phase_ratio"]
    if one_of(CALC_ID, v, ("half_extraction_ph", "log_constant")) == "half_extraction_ph":
        half = v["half_extraction_ph"]
    else:
        if v["extractant_concentration"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: log_constant needs extractant_concentration.",
                hint="Give the free extractant in the organic phase, or give half_extraction_ph.",
            )
        half = -v["log_constant"] / n - math.log10(v["extractant_concentration"])
    log_d = n * (ph - half)
    if abs(log_d) > 100.0:
        raise scope_error(CALC_ID, "the pH is too far from the range of extraction.", "Check the pH and the constant.")
    d = 10.0**log_d
    factor = d * ratio
    got = factor / (1.0 + factor)
    out = {
        "distribution_ratio": d,
        "log_distribution": log_d,
        "extracted_share": got,
        "half_ph": half,
    }
    if v["metal_concentration"] is not None:
        out["acid_released"] = n * v["metal_concentration"] * got
    if v["wanted_share"] is not None:
        y = v["wanted_share"]
        if not 0.0 < y < 1.0:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: wanted_share must lie between 0 and 1.", hint="For example 0.99."
            )
        out["wanted_ph"] = half + math.log10(y / (1.0 - y) / ratio) / n
    if v["second_half_ph"] is not None:
        log_2 = v["second_valence"] * (ph - v["second_half_ph"])
        if abs(log_2) > 100.0:
            raise scope_error(CALC_ID, "the pH is too far from the range of the second metal.", "Check second_half_ph.")
        d2 = 10.0**log_2
        out["second_extracted_share"] = d2 * ratio / (1.0 + d2 * ratio)
        out["separation_factor"] = 10.0 ** (log_d - log_2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Metal extraction and pH",
        version="1.0.0",
        summary=(
            "Distribution ratio and extracted share of a metal ion with an acidic extractant that gives off "
            "hydrogen ions, at a given pH, with the pH for a wanted share, the acid released and the separation "
            "from a second metal."
        ),
        keywords=(
            "metal extraction pH",
            "solvent extraction hydrometallurgy",
            "pH50",
            "cation exchange extractant",
            "D2EHPA",
            "金属萃取",
            "萃取与pH",
            "半萃取pH",
            "湿法冶金",
            "酸性萃取剂",
        ),
        inputs=(
            Param(
                "valence",
                "Charge of the metal ion, equal to the hydrogen ions given off.",
                unit="1",
                symbol="n",
                whole=True,
                hard_min=1,
                hard_max=6,
            ),
            Param("ph", "pH of the water phase at equilibrium.", unit="1", symbol="pH", hard_min=-2.0, hard_max=16.0),
            positive("phase_ratio", "Volume of the organic phase over that of the water phase.", "1", "R_p"),
            Param(
                "half_extraction_ph",
                "pH at which the distribution ratio is 1. Give this or the constant.",
                unit="1",
                symbol="pH_h",
                required=False,
                hard_min=-10.0,
                hard_max=20.0,
            ),
            Param(
                "log_constant",
                "Decimal logarithm of the extraction constant K, with concentrations in mol/L.",
                unit="1",
                symbol="K_l",
                required=False,
                hard_min=-100.0,
                hard_max=100.0,
            ),
            positive(
                "extractant_concentration",
                "Free extractant in the organic phase, counted in the form that takes part in the reaction.",
                "mol/L",
                "c_H",
                required=False,
            ),
            Param(
                "metal_concentration",
                "Metal in the water phase before extraction.",
                unit="mol/L",
                symbol="c_M",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "wanted_share",
                "Share to be extracted in one stage, for the pH it needs. Between 0 and 1, or in percent with the unit %.",
                unit="1",
                symbol="y_w",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "second_half_ph",
                "pH of half extraction of a second metal.",
                unit="1",
                symbol="pH_2",
                required=False,
                hard_min=-10.0,
                hard_max=20.0,
            ),
            Param(
                "second_valence",
                "Charge of the second metal ion.",
                unit="1",
                symbol="n_2",
                required=False,
                default=2,
                default_reason="divalent ion",
                whole=True,
                hard_min=1,
                hard_max=6,
            ),
        ),
        outputs=(
            Output("extracted_share", "Share extracted in one stage.", "1", "y"),
            Output("distribution_ratio", "Distribution ratio, organic over water.", "1", "D"),
            Output("log_distribution", "Its decimal logarithm.", "1", "l_D"),
            Output("half_ph", "pH at which the distribution ratio is 1.", "1", "pH_u"),
            Output("wanted_ph", "pH for the wanted share.", "1", "pH_w"),
            Output("acid_released", "Hydrogen ions given off, per litre of water phase.", "mol/L", "c_a"),
            Output("second_extracted_share", "Share of the second metal extracted.", "1", "y_2"),
            Output("separation_factor", "Separation factor of the two metals.", "1", "β"),
        ),
        formulas=(
            "pH_u = pH_h, or pH_u = −K_l/n − lg c_H",
            "l_D = n·(pH − pH_u), D = 10^l_D",
            "y = D·R_p/(1 + D·R_p)",
            "pH_w = pH_u + lg[y_w/((1 − y_w)·R_p)]/n",
            "c_a = n·c_M·y",
            "l_2 = n_2·(pH − pH_2), y_2 = 10^l_2·R_p/(1 + 10^l_2·R_p)",
            "β = D/10^l_2",
        ),
        assumptions=(
            ("Each ion of charge n takes up n molecules of extractant and gives off n hydrogen ions."),
            ("The free extractant is in great excess, and activity coefficients are constant."),
        ),
        limitations=(
            ("Metal that loads the organic phase uses up extractant and moves the curve to a higher pH."),
            ("At a high pH hydroxides may precipitate, and complexes in the water phase lower the extraction."),
        ),
        sources=(METAL_EXCHANGE,),
        related=(
            "mechanical/D-5004",
            "mechanical/D-5001",
            "mechanical/D-5103",
        ),
        formula=_formula,
    )
)
