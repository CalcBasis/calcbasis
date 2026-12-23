"""mechanical/A-2002 — tension resistance of aluminium sections (EN 1999-1-1)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import (
    EN_NOTE,
    EPS,
    GAMMA_1,
    GAMMA_2,
    PROOF,
    ULTIMATE,
    bad,
    check_strengths,
    en1999,
    load,
    passes,
    positive,
)

CALC_ID = "mechanical/A-2002"


def _formula(v, ctx):
    check_strengths(v)
    gross, net, soft = v["gross_area"], v["net_area"], v["haz_effective_area"]
    for name, part in (("net_area", net), ("haz_effective_area", soft)):
        if part is not None and part > gross * (1.0 + EPS):
            raise bad(f"{name} is above the gross area.", "The deductions make the area smaller.")
    yielding = v["yield_area"] or gross
    if yielding > gross * (1.0 + EPS):
        raise bad("yield_area is above the gross area.", "Take off the softened share of lengthwise welds.")
    over = v["ultimate_strength"] / v["gamma_m2"] / 1.0e3
    out = {"yield_resistance": yielding * v["proof_strength"] / v["gamma_m1"] / 1.0e3}
    if net is not None:
        out["hole_resistance"] = 0.9 * net * over
    if soft is not None:
        out["haz_resistance"] = soft * over
    if net is None and soft is None:
        ctx.warn("no_local_check", "No holes and no welds across the member are taken into account.")
    lowest = min(out.values())
    use = v["force"] / lowest
    passes(ctx, use, "The section")
    return {
        "utilization": use,
        "resistance": lowest,
        **out,
        "governing": 1.0
        + [out.get("yield_resistance"), out.get("hole_resistance"), out.get("haz_resistance")].index(lowest),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Tension resistance of aluminium sections (EN 1999-1-1)",
        version="1.0.0",
        summary=(
            "Tension resistance of an aluminium member by Eurocode 9: yielding along the member, fracture at holes and "
            "fracture in the soft zone of a weld across the member."
        ),
        keywords=(
            "aluminium tension member Eurocode 9",
            "aluminum net section fracture 0.9 Anet fu",
            "tension resistance HAZ aluminium",
            "欧标铝合金 抗拉承载力",
            "EN 1999 轴心受拉 净截面 热影响区",
        ),
        inputs=(
            load("force", "Design tension force.", "kN", "N_Ed"),
            positive("gross_area", "Gross area.", "mm**2", "A"),
            positive(
                "yield_area",
                "Area for yielding if there are lengthwise welds: soft zones count with ρ_o.",
                "mm**2",
                "A_g",
                required=False,
            ),
            positive(
                "net_area",
                "Net area at the holes; soft metal counts with ρ_u.",
                "mm**2",
                "A_net",
                required=False,
            ),
            positive(
                "haz_effective_area",
                "Area at a weld across the member; soft metal counts with ρ_u.",
                "mm**2",
                "A_eff",
                required=False,
            ),
            PROOF,
            ULTIMATE,
            GAMMA_1,
            GAMMA_2,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Tension resistance.", "kN", "N_t,Rd"),
            Output("yield_resistance", "Resistance to yielding along the member.", "kN", "N_o,Rd"),
            Output("hole_resistance", "Resistance to fracture at the holes.", "kN", "N_u,h"),
            Output("haz_resistance", "Resistance to fracture in the soft zone.", "kN", "N_u,w"),
            Output("governing", "1 for yielding, 2 for holes, 3 for the soft zone.", "1", "i_g", intermediate=True),
        ),
        formulas=(
            "N_o,Rd = A_g·f_o/γ_M1, A_g = A without lengthwise welds",
            "N_u,h = 0.9·A_net·f_u/γ_M2 at holes",
            "N_u,w = A_eff·f_u/γ_M2 at a weld across the member",
            "N_t,Rd = min(N_o,Rd, N_u,h, N_u,w), U = N_Ed/N_t,Rd",
        ),
        assumptions=("The force passes through the centroid; the shift of the centroid by welds may be ignored.",),
        limitations=(
            EN_NOTE,
            "Angles bolted through one leg, channels and tees held by one part need a further reduction (8.5.2.3).",
            "Staggered holes: the net area is the smallest over all lines through the holes.",
        ),
        sources=(en1999("6.2.3 and 6.2.2.2", "Resistance to yielding and fracture in tension."),),
        related=("mechanical/A-1203", "mechanical/A-1204", "mechanical/A-6106"),
        formula=_formula,
    )
)
