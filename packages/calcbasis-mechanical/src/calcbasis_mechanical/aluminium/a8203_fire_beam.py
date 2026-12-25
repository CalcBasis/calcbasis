"""mechanical/A-8203 — aluminium beams in fire (EN 1999-1-2)."""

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

CALC_ID = "mechanical/A-8203"


def _formula(v, ctx):
    alloy, fire = v["alloy"], v["gamma_m_fi"]
    out, uses = {}, []
    hot = v["temperature"]
    if v["zones"]:
        hottest = max(row["zone_temperature"] for row in v["zones"])
        hot = max(hot, hottest) if hot is not None else hottest
    factor = proof_ratio(alloy, need({"temperature": hot}, "temperature", "The check"))
    moments = []
    if v["zones"]:
        strength = need(v, "proof_strength", "A section with several temperatures")
        lever = sum(r["zone_area"] * r["zone_lever"] * proof_ratio(alloy, r["zone_temperature"]) for r in v["zones"])
        moments.append(lever * strength / fire / 1.0e6)
    else:
        cold = [
            v[name] * v[gamma]
            for name, gamma in (("bending_resistance", "gamma_m1"), ("fracture_resistance", "gamma_m2"))
            if v[name] is not None
        ]
        if cold:
            moments.append(factor * min(cold) / fire)
    if moments:
        out["bending_fire"] = moments[0]
    if v["buckling_resistance"] is not None:
        out["buckling_fire"] = factor * v["buckling_resistance"] * v["gamma_m1"] / fire
        moments.append(out["buckling_fire"])
    if v["shear_resistance"] is not None:
        web = v["web_temperature"]
        share = factor if web is None else proof_ratio(alloy, web)
        out["shear_fire"] = share * v["shear_resistance"] * v["gamma_m1"] / fire
    if not out:
        raise CalcError(
            "missing_input",
            "No resistance at room temperature is given.",
            hint="Enter bending_resistance (A-3101), buckling_resistance (A-3102), shear_resistance (A-3402) or zones.",
        )
    if min(out.values()) <= 0.0:
        ctx.warn("no_strength", "The metal has no strength left at this temperature.")
    if v["moment"] is not None and moments and min(moments) > 0.0:
        uses.append(v["moment"] / min(moments))
        out["moment_utilization"] = uses[-1]
    if v["shear_force"] is not None and out.get("shear_fire", 0.0) > 0.0:
        uses.append(v["shear_force"] / out["shear_fire"])
        out["shear_utilization"] = uses[-1]
    if uses:
        out["utilization"] = max(uses)
        passes(ctx, max(uses), "The beam")
    return {**out, "strength_factor": factor}


register(
    Calculation(
        id=CALC_ID,
        name="Aluminium beams in fire (EN 1999-1-2)",
        version="1.0.0",
        summary=(
            "Bending, shear and sideways buckling resistance of a hot aluminium beam by Eurocode 9 part 1-2, for one "
            "temperature or for parts of the section with different temperatures."
        ),
        keywords=(
            "aluminium beam fire resistance",
            "aluminum beam in fire bending Eurocode 9",
            "Mfi,Rd aluminium",
            "铝合金梁 火灾 承载力",
            "EN 1999-1-2 受弯 耐火",
        ),
        inputs=(
            ALLOY,
            temperature("temperature", "Highest temperature of the section (A-8101, A-8102).", required=False),
            load("moment", "Design moment in the fire.", "kN*m", "M_fi,Ed", required=False),
            load("shear_force", "Design shear force in the fire.", "kN", "V_fi,Ed", required=False),
            positive("bending_resistance", "Cold bending resistance (A-3101).", "kN*m", "M_c,Rd", required=False),
            positive(
                "fracture_resistance",
                "Cold bending resistance at holes or welds across the beam (A-3101).",
                "kN*m",
                "M_u,Rd",
                required=False,
            ),
            positive(
                "buckling_resistance",
                "Cold resistance to sideways buckling (A-3102).",
                "kN*m",
                "M_b,Rd",
                required=False,
            ),
            positive("shear_resistance", "Cold shear resistance (A-3402).", "kN", "V_Rd", required=False),
            temperature(
                "web_temperature",
                "Highest temperature of the part that carries the shear force, if lower.",
                "θ_w",
                required=False,
            ),
            zones(positive("zone_lever", "Distance of its centroid from the plastic neutral axis.", "mm", "z_i")),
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
            Output("utilization", "Largest utilization.", "1", "U"),
            Output("bending_fire", "Bending resistance in fire.", "kN*m", "M_fi,Rd"),
            Output("buckling_fire", "Resistance to sideways buckling in fire.", "kN*m", "M_b,fi,Rd"),
            Output("shear_fire", "Shear resistance in fire.", "kN", "V_fi,Rd"),
            Output("strength_factor", "Share of the cold strength at the highest temperature.", "1", "k_o"),
            Output("moment_utilization", "Utilization in bending.", "1", "U_M", intermediate=True),
            Output("shear_utilization", "Utilization in shear.", "1", "U_V", intermediate=True),
        ),
        formulas=(
            "M_fi,Rd = k_o·min(M_c,Rd·γ_M1, M_u,Rd·γ_M2)/γ_M,fi",
            "M_fi,Rd = Σ(A_i·z_i·k_i)·f_o/γ_M,fi for class 1 and 2 with several temperatures",
            "M_b,fi,Rd = k_o·M_b,Rd·γ_M1/γ_M,fi",
            "V_fi,Rd = k_w·V_Rd·γ_M1/γ_M,fi, k_w at θ_w or θ_al",
            "k_o, k_i, k_w = strength factors of A-8001 at θ_al, θ_i, θ_w",
        ),
        assumptions=(
            COOL_ENOUGH,
            TWO_HOURS,
            "Strength and stiffness are taken to fall by the same share. That is on the safe side for buckling.",
            "The section class is the one at room temperature (A-1503).",
        ),
        limitations=(
            EN_FIRE_NOTE,
            "Parts with different temperatures: for class 1 and 2 only. For class 3 and 4 enter the highest temperature "
            "and the cold bending resistance.",
            "Bending and shear are checked one by one.",
        ),
        sources=(en1999_fire("4.2.2.1 and 4.2.2.3, equations (4.4) to (4.8)", "Beams in fire."),),
        related=("mechanical/A-3101", "mechanical/A-3102", "mechanical/A-3402", "mechanical/A-8001"),
        formula=_formula,
    )
)
