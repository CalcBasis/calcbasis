"""mechanical/C-3201 — Consolidation over time (Terzaghi)."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._gb import SCOPE_FREE as SCOPE
from ._gb import fhwa_soils, is8009, positive

CALC_ID = "mechanical/C-3201"


def degree(factor):
    """Mean degree of consolidation for a time factor, stress even over the depth or drainage at both faces."""
    if factor < 0.05:
        return 2.0 * math.sqrt(factor / math.pi)
    odd = (math.pi * (2 * k + 1) / 2.0 for k in range(20))
    return 1.0 - sum(2.0 / m**2 * math.exp(-min(m**2 * factor, 700.0)) for m in odd)


def _formula(v, ctx):
    path = v["thickness"] / (2.0 if v["drainage"] == "both_faces" else 1.0)
    factor = v["consolidation_coefficient"] * v["time"] / path**2
    share, wanted = degree(factor), v["wanted_degree"] / 100.0
    low, high = 0.0, 20.0
    for _ in range(100):
        mid = (low + high) / 2.0
        if degree(mid) < wanted:
            low = mid
        else:
            high = mid
    final = v["final_settlement"]
    return {
        "degree": 100.0 * share,
        "settlement": share * final,
        "remaining_settlement": (1.0 - share) * final,
        "time_for_degree": high * path**2 / v["consolidation_coefficient"],
        "time_factor": factor,
        "wanted_time_factor": high,
        "drainage_path": path,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Consolidation over time (Terzaghi)",
        version="1.0.0",
        summary="How much of the final settlement of a clay layer has happened after a time, and how long it takes to reach a wanted share, from the one-dimensional theory of Terzaghi.",
        keywords=(
            "degree of consolidation",
            "time factor",
            "coefficient of consolidation",
            "rate of settlement",
            "固结度",
            "时间因数",
            "固结系数",
            "沉降随时间",
            "太沙基",
        ),
        inputs=(
            positive(
                "consolidation_coefficient",
                "Coefficient of consolidation of the clay for the pressure range in question.",
                "m**2/year",
                "c_v",
            ),
            positive("thickness", "Thickness of the clay layer.", "m", "H"),
            Param(
                "drainage",
                "Faces of the clay layer at which water can leave: both, or only the top or the bottom.",
                kind="choice",
                choices=("both_faces", "one_face"),
            ),
            positive("time", "Time since the load was put on.", "year", "t"),
            positive(
                "final_settlement", "Final consolidation settlement, for example from mechanical/C-3105.", "mm", "S_f"
            ),
            positive(
                "wanted_degree",
                "Share of the final settlement for which the time is wanted.",
                "percent",
                "U_w",
                False,
                default=90.0,
                default_reason="the usual end of the wait",
                hard_max=99.9,
            ),
        ),
        outputs=(
            Output("degree", "Degree of consolidation at the time.", "percent", "U"),
            Output("settlement", "Settlement at the time.", "mm", "S_t"),
            Output("remaining_settlement", "Settlement still to come.", "mm", "S_e"),
            Output("time_for_degree", "Time until the wanted share is reached.", "year", "t_w"),
            Output("time_factor", "Time factor at the time.", "1", "T_v"),
            Output("wanted_time_factor", "Time factor for the wanted share.", "1", "T_w"),
            Output("drainage_path", "Longest way of the water.", "m", "H_d"),
        ),
        formulas=(
            "H_d = H/2 with drainage at both faces, H at one",
            "T_v = c_v·t/H_d²",
            "U = 1 − Σ 2/M²·exp(−M²·T_v), M = π·(2k + 1)/2, k = 0, 1, 2, …",
            "S_t = U·S_f, S_e = S_f − S_t",
            "t_w = T_w·H_d²/c_v with U(T_w) = U_w",
        ),
        assumptions=(
            "The load comes at once and stays.",
            "The added stress is the same over the depth. With drainage at both faces it may also change in a straight line.",
        ),
        limitations=(
            SCOPE,
            "With a slow construction count the time from about the middle of the loading period.",
            "The coefficient from small samples is often too low, because thin sand seams are missing in them. The real settlement then comes faster.",
        ),
        sources=(
            is8009("10.1, equations 14 to 16", "Settlement over time and drainage path."),
            fhwa_soils("Appendix A.6, Table A.6-4", "Time factors for 20, 50, 70 and 90 % and a worked example."),
        ),
        related=(
            "mechanical/C-3105",
            "mechanical/C-3101",
        ),
        formula=_formula,
    )
)
