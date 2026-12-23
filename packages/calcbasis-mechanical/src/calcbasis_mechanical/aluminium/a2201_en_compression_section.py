"""mechanical/A-2201 — compression resistance of aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    check_strengths,
    en1999,
    load,
    passes,
    positive,
)

CALC_ID = "mechanical/A-2201"


def _formula(v, ctx):
    check_strengths(v)
    squash = v["effective_area"] * v["proof_strength"] / v["gamma_m1"] / 1.0e3
    out, lowest = {"squash_resistance": squash}, squash
    if v["net_area"] is not None:
        out["net_resistance"] = v["net_area"] * v["ultimate_strength"] / v["gamma_m2"] / 1.0e3
        lowest = min(squash, out["net_resistance"])
    use = v["force"] / lowest
    passes(ctx, use, "The section")
    return {"utilization": use, "resistance": lowest, **out}


register(
    Calculation(
        id=CALC_ID,
        name="Compression resistance of aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Resistance of an aluminium section to even compression by Eurocode 9, with local buckling, soft zones "
            "beside welds and open holes, without buckling of the member."
        ),
        keywords=(
            "aluminium section compression resistance Eurocode 9",
            "aluminum squash load class 4 effective area",
            "unfilled holes compression aluminium",
            "欧标铝合金 截面受压承载力",
            "EN 1999 轴心受压 截面强度",
        ),
        inputs=(
            load("force", "Design compression force.", "kN", "N_Ed"),
            positive(
                "effective_area",
                "Area with the smaller thicknesses for local buckling and soft zones, holes ignored. The gross area "
                "for classes 1 to 3 without welds.",
                "mm**2",
                "A_eff",
            ),
            positive(
                "net_area",
                "Net area at open or oversized holes; soft metal counts with ρ_u.",
                "mm**2",
                "A_net",
                required=False,
            ),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Compression resistance of the section.", "kN", "N_c,Rd"),
            Output("squash_resistance", "Resistance of the effective section.", "kN", "N_eff"),
            Output("net_resistance", "Resistance at open holes.", "kN", "N_u,Rd"),
        ),
        formulas=(
            "N_eff = A_eff·f_o/γ_M1",
            "N_u,Rd = A_net·f_u/γ_M2 at open holes",
            "N_c,Rd = min(N_eff, N_u,Rd), U = N_Ed/N_c,Rd",
        ),
        assumptions=("Holes filled by bolts or rivets pass the force on and are not deducted.",),
        limitations=(EN_NOTE, "Only the section is checked. Check the member against buckling with A-2203."),
        sources=(en1999("6.2.4", "Resistance of the section in compression."),),
        related=("mechanical/A-1605", "mechanical/A-2203", "mechanical/A-4101"),
        formula=_formula,
    )
)
