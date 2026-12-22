"""mechanical/L-4208 — along-wind, cross-wind and torsional load cases, GB 50009-2012 8.5.6."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_wind_sources import gb50009

CALC_ID = "mechanical/L-4208"


def _formula(v, ctx):
    b = v["width"]
    along = (v["windward_load"] - v["leeward_load"]) * b
    if v["leeward_load"] > 0.0:
        ctx.warn(
            "leeward_sign",
            "The leeward load is positive (towards the surface). Suction on the leeward face is negative and adds to F_Dk.",
        )
    return {
        "along_wind_force": along,
        "case_2_along": 0.6 * along,
        "case_2_across": v["cross_wind_load"] * b,
        "case_3_torque": v["torsional_load"] * b**2,
    }


def _load(name: str, text: str, symbol: str, **more) -> Param:
    return Param(name, text, unit="kPa", symbol=symbol, **more)


ZERO = {"hard_min": 0.0, "default": 0.0, "default_reason": "No such vibration load is considered."}

register(
    Calculation(
        id=CALC_ID,
        name="Combination of along-wind, cross-wind and torsional wind loads (GB 50009)",
        version="1.0.0",
        summary=(
            "Wind force per unit height along and across the wind and wind torque of a tall building, and the three load "
            "cases of GB 50009-2012 Table 8.5.6: F_Dk alone, 0.6 F_Dk with F_Lk, and T_Tk alone."
        ),
        keywords=(
            "GB 50009",
            "wind load combination",
            "cross-wind load",
            "torsional wind load",
            "tall building",
            "风荷载组合工况",
            "横风向 扭转 组合",
            "扭转风振等效风荷载",
            "单位高度风力",
        ),  # fmt: skip
        inputs=(
            _load("windward_load", "Characteristic wind load on the windward face.", "w_k1", hard_min=0.0),
            _load("leeward_load", "Characteristic wind load on the leeward face, negative for suction.", "w_k2"),
            _load("cross_wind_load", "Equivalent cross-wind load w_Lk (appendix H.1 or H.2).", "w_Lk", **ZERO),
            _load("torsional_load", "Equivalent torsional wind load w_Tk (appendix H.3).", "w_Tk", **ZERO),
            Param("width", "Windward width.", unit="m", symbol="B", hard_min=0.0, hard_min_exclusive=True),
        ),
        outputs=(
            Output("along_wind_force", "Case 1: along-wind force per unit height, alone.", "kN/m", "F_Dk"),
            Output("case_2_along", "Case 2: along-wind force per unit height.", "kN/m", "0.6 F_Dk"),
            Output("case_2_across", "Case 2: cross-wind force per unit height.", "kN/m", "F_Lk"),
            Output("case_3_torque", "Case 3: torque per unit height, alone.", "kN*m/m", "T_Tk"),
        ),
        formulas=(
            "F_Dk = (w_k1 − w_k2) B",
            "F_Lk = w_Lk B",
            "T_Tk = w_Tk B²",
            "cases: (1) F_Dk; (2) 0.6 F_Dk + F_Lk; (3) T_Tk",
        ),
        assumptions=("Each case is applied on its own, with the signs of F_Lk and T_Tk taken both ways.",),
        limitations=("The equivalent loads w_Lk and w_Tk are inputs.",),
        sources=(
            gb50009(
                "8.5.6, expressions (8.5.6-1) to (8.5.6-3), Table 8.5.6 and its commentary",
                "Factor 0.6 on the along-wind load when the cross-wind load governs; torsion is not combined.",
            ),
        ),
        related=("mechanical/L-4205", "mechanical/L-4005", "mechanical/L-4201"),
        formula=_formula,
    )
)
