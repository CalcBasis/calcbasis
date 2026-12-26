"""mechanical/N-1211 — risk of infection through the air of a room."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NIST_INFECTION, scope_error

CALC_ID = "mechanical/N-1211"


def _formula(v, ctx):
    clean = v["ventilation"] + v["cleaner"]
    if clean <= 0.0:
        raise scope_error(CALC_ID, "without clean air there is no steady state.", "Give ventilation or cleaner.")
    inhaled = v["infectors"] * v["quanta"] * v["breathing_rate"] * v["duration"]
    inhaled *= (1.0 - v["source_mask"]) * (1.0 - v["receiver_mask"])
    dose = inhaled / clean
    risk = -math.expm1(-dose)
    out = {"risk": risk, "dose": dose, "clean_flow": clean}
    if v["susceptible"] is not None:
        out["cases"] = risk * v["susceptible"]
    if v["allowed_risk"] is not None:
        out["needed_flow"] = inhaled / -math.log1p(-v["allowed_risk"])
        out["missing_flow"] = max(out["needed_flow"] - clean, 0.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Risk of airborne infection in a room and clean air to limit it (Wells-Riley)",
        version="1.0.0",
        summary=(
            "Probability that a person in a room is infected through the air after the Wells-Riley equation, from "
            "the infected persons, their release of quanta, the breathing rate, the time and the clean air, with "
            "masks, and the clean air that keeps the risk below a limit."
        ),
        keywords=(
            "Wells-Riley equation",
            "airborne infection risk",
            "quanta generation rate",
            "ventilation infection control",
            "equivalent clean air",
            "aerosol transmission",
            "空气传播感染概率",
            "量子生成率",
            "通风防疫",
            "感染风险",
            "等效洁净空气量",
        ),
        inputs=(
            Param(
                "infectors",
                "Infected persons in the room. It may be below 1: persons times the share of infected people in the population.",
                symbol="I_p",
                hard_min=0.0,
            ),
            Param(
                "quanta",
                "Quanta that one infected person releases per hour, for the disease and the activity.",
                unit="1/h",
                symbol="q_g",
                hard_min=0.0,
            ),
            Param(
                "breathing_rate",
                "Air that a person breathes.",
                unit="m**3/h",
                symbol="p_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=10.0,
            ),
            Param("duration", "Time in the room.", unit="h", symbol="t_d", hard_min=0.0, hard_min_exclusive=True),
            Param("ventilation", "Outdoor air of the room.", unit="m**3/h", symbol="Q_v", hard_min=0.0),
            Param(
                "cleaner",
                "Clean air of filters, air cleaners and ultraviolet light, as an equal flow.",
                unit="m**3/h",
                symbol="Q_c",
                hard_min=0.0,
                default=0.0,
                default_reason="no other removal",
            ),
            Param(
                "source_mask",
                "Share that the masks of the infected persons hold back.",
                symbol="η_1",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="no masks",
            ),
            Param(
                "receiver_mask",
                "Share that the masks of the others hold back.",
                symbol="η_2",
                hard_min=0.0,
                hard_max=1.0,
                default=0.0,
                default_reason="no masks",
            ),
            Param(
                "susceptible",
                "Persons who can be infected, for the expected number of cases.",
                symbol="n_s",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "allowed_risk",
                "Highest risk that is accepted.",
                symbol="P_a",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99,
                required=False,
            ),
        ),
        outputs=(
            Output("risk", "Probability of infection of one person.", "1", "P_i"),
            Output("dose", "Quanta that a person breathes in.", "1", "μ_q"),
            Output("cases", "Expected new cases.", "1", "T_n"),
            Output("clean_flow", "Clean air of the room.", "m**3/h", "Q_t"),
            Output("needed_flow", "Clean air for the accepted risk.", "m**3/h", "Q_n"),
            Output("missing_flow", "Clean air that is still missing.", "m**3/h", "Q_x"),
        ),
        formulas=(
            "Q_t = Q_v + Q_c",
            "μ_q = I_p·q_g·p_b·t_d·(1 − η_1)·(1 − η_2)/Q_t",
            "P_i = 1 − exp(−μ_q)",
            "T_n = n_s·P_i",
            "Q_n = μ_q·Q_t/[−ln(1 − P_a)]",
            "Q_x = max(Q_n − Q_t, 0)",
        ),
        assumptions=(
            "The air is well mixed and the concentration is steady during the whole stay.",
            "The infected persons are in the room all the time and release quanta evenly.",
            "A person who breathes in one quantum is infected with a probability of 63 %.",
        ),
        limitations=(
            (
                "Quanta per hour are derived from outbreaks and differ by a factor of 10 and more for one disease. "
                "Use the result to compare measures, not as a forecast."
            ),
            "Infection at close range, by droplets and by touch is not in the result.",
            "Settling and decay of the germs count only if you add them to the clean air.",
            "This is no medical advice. Follow the rules of the health authority.",
        ),
        sources=(NIST_INFECTION,),
        related=(
            "mechanical/N-1204",
            "mechanical/N-1203",
            "mechanical/N-3302",
        ),
        formula=_formula,
    )
)
