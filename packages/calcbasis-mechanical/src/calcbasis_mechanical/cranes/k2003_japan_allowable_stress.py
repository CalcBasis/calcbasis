"""mechanical/K-2003 — permissible stresses of the Japanese crane standard."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import JAPAN, japan, positive

CALC_ID = "mechanical/K-2003"
RISE = {"work": 1.0, "wind": 1.15, "rare": 1.30}
WELDS = {"A": (0.84, 0.945, 0.84, 0.84), "B": (0.80, 0.90, 0.80, 0.80)}


def _formula(v, ctx):
    rise = RISE[v["combination"]]
    basic = min(v["yield_strength"] / 1.5, v["tensile_strength"] / 1.8)
    pull = rise * basic
    push, shear = pull / 1.15, pull / math.sqrt(3.0)
    tension, compression, sheared, fillet = WELDS[v["steel_class"]]
    out = {
        "basic_stress": basic,
        "tension": pull,
        "compression": push,
        "shear": shear,
        "bearing": 1.42 * pull,
        "butt_tension": tension * pull,
        "butt_compression": compression * push,
        "butt_shear": sheared * shear,
        "fillet_shear": fillet * shear,
    }
    slim = v["slenderness"]
    if slim is not None:
        if slim < 20.0:
            out["buckling"] = push
        elif v["buckling_factor"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: buckling_factor is needed for a slenderness of 20 or more.",
                hint="Read ω from annexed table 1 of the standard for your steel and slenderness.",
            )
        else:
            out["buckling"] = push / v["buckling_factor"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Permissible stresses of crane steel (Japan)",
        version="1.0.0",
        summary="Permissible tension, compression, shear, bearing and buckling stress of crane steel and its welds for the load combinations of the Japanese structural standard for cranes.",
        keywords=(
            "Japanese crane standard allowable stress",
            "crane steel permissible stress Japan",
            "weld allowable stress crane Japan",
            "日本 起重机 许用应力",
            "クレーン構造規格 許容応力",
            "日本规范 起重机 焊缝 许用应力",
        ),
        inputs=(
            positive("yield_strength", "Yield strength of the steel.", "MPa", "f_y", hard_max=1500.0),
            positive("tensile_strength", "Tensile strength of the steel.", "MPa", "f_u", hard_max=2000.0),
            Param(
                "combination",
                "work: combination 1. wind: combination 2. rare: combinations 3 to 5.",
                kind="choice",
                choices=("work", "wind", "rare"),
                symbol="case",
                default="work",
                default_reason="no increase",
            ),
            Param(
                "steel_class",
                "Class for welds. A: weldable grades listed in the standard, such as SN400B and SN490B. B: others.",
                kind="choice",
                choices=("A", "B"),
                symbol="class",
                default="B",
                default_reason="lower factors",
            ),
            Param(
                "slenderness",
                "Buckling length over radius of gyration.",
                symbol="λ",
                required=False,
                hard_min=0.0,
                hard_max=200.0,
            ),
            Param(
                "buckling_factor",
                "Buckling factor from annexed table 1 of the standard.",
                symbol="ω",
                required=False,
                hard_min=1.0,
            ),
        ),
        outputs=(
            Output("basic_stress", "Basic stress without increase.", "MPa", "σ_a"),
            Output("tension", "Permissible tension and bending tension.", "MPa", "σ_t"),
            Output("compression", "Permissible compression and bending compression.", "MPa", "σ_c"),
            Output("shear", "Permissible shear stress.", "MPa", "τ"),
            Output("bearing", "Permissible bearing pressure.", "MPa", "σ_d"),
            Output("buckling", "Permissible compression of the slender member.", "MPa", "σ_k"),
            Output("butt_tension", "Butt weld in tension.", "MPa", "σ_wt"),
            Output("butt_compression", "Butt weld in compression.", "MPa", "σ_wc"),
            Output("butt_shear", "Butt weld in shear.", "MPa", "τ_w"),
            Output("fillet_shear", "Fillet weld in shear.", "MPa", "τ_f"),
        ),
        formulas=(
            "σ_a = min(f_y/1.5, f_u/1.8)",
            "σ_t = k·σ_a, k = 1 (work), 1.15 (wind), 1.3 (rare)",
            "σ_c = σ_t/1.15, τ = σ_t/√3, σ_d = 1.42·σ_t",
            "σ_k = σ_c (λ < 20), σ_k = σ_c/ω (20 ≤ λ ≤ 200)",
            "σ_wt = 0.84·σ_t, σ_wc = 0.945·σ_c, τ_w = 0.84·τ, τ_f = 0.84·τ (class A)",
            "σ_wt = 0.80·σ_t, σ_wc = 0.90·σ_c, τ_w = 0.80·τ, τ_f = 0.80·τ (class B)",
        ),
        assumptions=(
            "The increase for wind and rare loads counts for steel, welds and buckling alike.",
            "Yield and tensile strength are the guaranteed values for the plate thickness.",
        ),
        limitations=(
            JAPAN,
            "The buckling factor comes from a table of the standard for each steel. You enter it here.",
            "Better weld factors after a full radiographic test are not included.",
            "Fatigue has its own check. This page is for static strength.",
        ),
        sources=(
            japan("articles 3, 4 and 7", "Basic stress, factors for welds, and the increase of 15 and 30 percent."),
        ),
        related=("mechanical/K-1108", "mechanical/K-2101", "mechanical/K-2002", "mechanical/K-7009"),
        formula=_formula,
    )
)
