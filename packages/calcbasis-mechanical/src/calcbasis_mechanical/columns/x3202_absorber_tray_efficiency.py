"""mechanical/X-3202 — tray efficiency of absorbers and strippers by O'Connell."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._billet import HANDBOOK
from ._common import positive, scope_error

CALC_ID = "mechanical/X-3202"


def _formula(v, ctx):
    pounds = v["liquid_density"] / 16.018463
    group = v["equilibrium_constant"] * v["molar_mass"] * v["liquid_viscosity"] / pounds
    log = math.log10(group)
    share = 10.0 ** (1.597 - 0.199 * log - 0.0896 * log**2) / 100.0
    if share < 0.0065:
        raise scope_error(
            CALC_ID, "the efficiency is below the 0.65 % of the poorest test.", "Ask the maker or take a packing."
        )
    if log < -0.199 / (2.0 * 0.0896):
        ctx.warn("flat_end", "The group lies below the top of the fit; the real efficiency is probably higher.")
    out = {"group": group, "efficiency": share}
    if v["ideal_stages"] is not None:
        out["actual_trays"] = v["ideal_stages"] / share
        out["whole_trays"] = math.ceil(out["actual_trays"] - 1e-9)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray efficiency of an absorber or stripper (O'Connell)",
        version="1.0.0",
        summary=(
            "Overall efficiency of the trays of an absorber or stripper from the solubility of the gas and the "
            "viscosity, density and molar mass of the liquid, and the actual trays that follow from the ideal "
            "stages."
        ),
        keywords=(
            "O'Connell absorber efficiency",
            "absorber tray efficiency",
            "stripper stage efficiency",
            "overall efficiency of an absorber",
            "actual trays absorber",
            "吸收塔板效率",
            "奥康奈尔关联",
            "解吸塔板效率",
            "全塔效率 吸收",
            "实际塔板数 吸收塔",
        ),
        inputs=(
            positive(
                "equilibrium_constant",
                "Equilibrium constant K = y/x of the substance that decides the stages.",
                "1",
                "K",
            ),
            positive("molar_mass", "Mean molar mass of the liquid.", "g/mol", "M_L"),
            positive("liquid_viscosity", "Dynamic viscosity of the liquid.", "mPa*s", "μ_L"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_L"),
            positive("ideal_stages", "Ideal stages of the column.", "1", "N_i", required=False),
        ),
        outputs=(
            Output("group", "Group K·M_L·μ_L/ρ_L, with μ_L in mPa·s and ρ_L in lb/ft³.", "1", "Φ"),
            Output("efficiency", "Overall efficiency.", "1", "E_O"),
            Output("actual_trays", "Actual trays.", "1", "N_a"),
            Output("whole_trays", "The same, rounded up.", "1", "N_W"),
        ),
        formulas=(
            "Φ = K·M_L·μ_L/(0.062428·ρ_L)",
            "log E = 1.597 − 0.199·log Φ − 0.0896·(log Φ)², E in percent",
            "E_O = E/100",
            "N_a = N_i/E_O",
        ),
        assumptions=(
            (
                "The fit to tests with absorbers and strippers with bubble cap trays is used as printed; sieve and "
                "valve trays usually do at least as well."
            ),
        ),
        limitations=(
            "The tests had columns of 50 mm to 2.7 m, 1 to 33 bar, 16 to 59 °C and efficiencies of 0.65 to 69 %.",
            "It is a rough estimate. A test with mechanical/X-3208 or the data of the maker are better.",
            "The fit has its top of 51 % at Φ = 0.077; below that it is not reliable.",
        ),
        sources=(HANDBOOK,),
        related=(
            "mechanical/S-4010",
            "mechanical/S-4108",
            "mechanical/X-5001",
            "mechanical/X-3203",
        ),
        formula=_formula,
    )
)
