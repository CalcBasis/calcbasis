"""mechanical/X-1507 — ammonia in water, free share and volatility."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._ammonia import EPA_AMMONIA, NITROGEN, SANDER, dissociation, free_share, solubility, state, volatility
from ._common import positive

CALC_ID = "mechanical/X-1507"


def _formula(v, ctx):
    t, total = v["temperature"], v["ammonia_nitrogen"]
    share, ratio = free_share(t, v["ph"]), volatility(t)
    out = {
        "dissociation_constant": dissociation(t),
        "free_share": share,
        "free_ammonia": share * total * 17.031 / NITROGEN,
        "ammonium": (1.0 - share) * total * 18.039 / NITROGEN,
        "partial_pressure": share * total / (NITROGEN * solubility(t)),
        "volatility": ratio,
        "apparent_volatility": share * ratio,
    }
    if v["wanted_share"] is not None:
        out["needed_ph"] = dissociation(t) - math.log10(1.0 / v["wanted_share"] - 1.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Ammonia in water: free share by pH and temperature, and equilibrium with air",
        version="1.0.0",
        summary=(
            "Share of the ammonia in water that is free NH₃ and not ammonium at a pH and temperature, and the "
            "ammonia in air that is in equilibrium with it."
        ),
        keywords=(
            "free ammonia fraction",
            "un-ionized ammonia",
            "ammonia ammonium pH",
            "ammonia Henry constant",
            "NH3 NH4+ equilibrium",
            "pKa ammonium",
            "游离氨",
            "非离子氨",
            "氨铵平衡",
            "氨氮 pH",
            "氨的亨利常数",
        ),
        inputs=(
            *state(),
            positive(
                "ammonia_nitrogen",
                "Ammonia and ammonium together, as nitrogen.",
                "mg/L",
                "c_N",
                required=False,
                default=1.0,
                default_reason="results per mg/L",
                hard_max=5000.0,
            ),
            Param(
                "wanted_share",
                "Free share to be reached, for the pH it needs.",
                symbol="f_w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
                required=False,
            ),
        ),
        outputs=(
            Output("dissociation_constant", "Negative logarithm of the dissociation constant of ammonium.", "1", "K_a"),
            Output("free_share", "Free ammonia over all ammonia.", "1", "f"),
            Output("free_ammonia", "Free ammonia as NH₃.", "mg/L", "c_F"),
            Output("ammonium", "Ammonium as NH₄⁺.", "mg/L", "c_A"),
            Output("partial_pressure", "Partial pressure of ammonia in equilibrium.", "Pa", "p_A"),
            Output("volatility", "Free ammonia in air over free ammonia in water, as concentrations.", "1", "H"),
            Output("apparent_volatility", "Ammonia in air over all ammonia in water.", "1", "H_a"),
            Output("needed_ph", "pH for the wanted free share.", "1", "pH_w"),
        ),
        formulas=(
            "K_a = 0.09018 + 2729.92/(273.2 + t)",
            "f = 1/(1 + 10^(K_a − pH))",
            "c_F = f·c_N·17.031/14.007, c_A = (1 − f)·c_N·18.039/14.007",
            "k_H = 0.59·exp[4200·(1/T − 1/298.15)] mol/(m³·Pa), T = t + 273.15",
            "H = 1/(k_H·R·T), H_a = f·H",
            "p_A = f·c_N/(14.007·k_H)",
            "pH_w = K_a − log₁₀(1/f_w − 1)",
        ),
        assumptions=(
            "Dilute fresh water: activities equal concentrations.",
            "K_a stands for the negative logarithm, often written pKa.",
        ),
        limitations=(
            "In salt water the free share is somewhat lower.",
            "The constant for the volatility holds for free ammonia at low contents.",
            "The pH must be measured at this temperature, not at 25 °C.",
        ),
        sources=(
            EPA_AMMONIA,
            SANDER,
        ),
        related=(
            "mechanical/X-1501",
            "mechanical/X-1502",
            "mechanical/X-6303",
            "mechanical/X-6304",
        ),
        formula=_formula,
    )
)
