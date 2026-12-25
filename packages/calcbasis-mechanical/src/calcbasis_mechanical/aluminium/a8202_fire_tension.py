"""mechanical/A-8202 — aluminium tension members in fire (EN 1999-1-2)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, register

from ._en1999 import GAMMA_1, GAMMA_2
from ._en1999_fire import (
    ALLOY,
    COOL_ENOUGH,
    EN_FIRE_NOTE,
    GAMMA_FIRE,
    TWO_HOURS,
    en1999_fire,
    load,
    need,
    passes,
    positive,
    proof_ratio,
    temperature,
    zones,
)

CALC_ID = "mechanical/A-8202"


def _formula(v, ctx):
    alloy, fire = v["alloy"], v["gamma_m_fi"]
    if v["zones"]:
        strength = need(v, "proof_strength", "A section with several temperatures")
        shares = [(row["zone_area"], proof_ratio(alloy, row["zone_temperature"])) for row in v["zones"]]
        resistance = sum(a * k for a, k in shares) * strength / fire / 1.0e3
        factor = sum(a * k for a, k in shares) / sum(a for a, _ in shares)
    else:
        factor = proof_ratio(alloy, need(v, "temperature", "A section with one temperature"))
        cold = [
            v[name] * v[gamma]
            for name, gamma in (("yield_resistance", "gamma_m1"), ("fracture_resistance", "gamma_m2"))
            if v[name] is not None
        ]
        if not cold:
            raise CalcError(
                "missing_input",
                "The resistance at room temperature is missing.",
                hint="Enter yield_resistance and, with holes or welds, fracture_resistance from A-2002.",
            )
        resistance = factor * min(cold) / fire
    out = {"strength_factor": factor, "resistance": resistance}
    if resistance <= 0.0:
        ctx.warn("no_strength", "The metal has no strength left at this temperature.")
    elif v["force"] is not None:
        out["utilization"] = v["force"] / resistance
        passes(ctx, out["utilization"], "The member")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium tension members in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Tension resistance of a hot aluminium member by Eurocode 9 part 1-2, for one temperature or for parts of "
            "the section with different temperatures."
        ),
        keywords=(
            "aluminium tension member fire resistance",
            "aluminum tie rod in fire Eurocode 9",
            "Nfi,Rd aluminium",
            "铝合金 拉杆 火灾 承载力",
            "EN 1999-1-2 受拉 耐火",
        ),
        inputs=(
            ALLOY,
            load("force", "Design tension force in the fire.", "kN", "N_fi,Ed", required=False),
            temperature("temperature", "Temperature of the whole section.", required=False),
            positive("yield_resistance", "Cold resistance to yielding (A-2002).", "kN", "N_o,Rd", required=False),
            positive(
                "fracture_resistance",
                "Cold resistance to fracture at holes or welds (A-2002).",
                "kN",
                "N_u,Rd",
                required=False,
            ),
            zones(),
            positive(
                "proof_strength",
                "0.2 % proof strength at room temperature, for several temperatures.",
                "MPa",
                "f_o",
                required=False,
            ),
            GAMMA_1,
            GAMMA_2,
            GAMMA_FIRE,
        ),
        outputs=(
            Output("utilization", "Utilization.", "1", "U"),
            Output("resistance", "Tension resistance in fire.", "kN", "N_fi,Rd"),
            Output("strength_factor", "Mean share of the cold strength.", "1", "k_o"),
        ),
        formulas=(
            "N_fi,Rd = k_o·min(N_o,Rd·γ_M1, N_u,Rd·γ_M2)/γ_M,fi with one temperature",
            "N_fi,Rd = Σ(A_i·k_i)·f_o/γ_M,fi with several temperatures",
            "k_o, k_i = strength factors of A-8001 at θ_al, θ_i",
            "U = N_fi,Ed/N_fi,Rd",
        ),
        assumptions=(COOL_ENOUGH, TWO_HOURS, "The parts of the section are those of the net section."),
        limitations=(
            EN_FIRE_NOTE,
            "Connections need no check if their fire protection is at least as good as that of the members. "
            "Otherwise check them on their own.",
        ),
        sources=(en1999_fire("4.2.2.2, equations (4.2) and (4.3); 4.2.1", "Tension members."),),
        related=("mechanical/A-2002", "mechanical/A-8001", "mechanical/A-8101"),
        formula=_formula,
    )
)
