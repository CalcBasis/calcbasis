"""mechanical/K-2002 — allowable stresses of crane structures (IS 807)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import INDIAN, is807, positive

CALC_ID = "mechanical/K-2002"
FACTORS = {"I": (1.5, 1.8), "II": (1.3, 1.5), "III": (1.15, 1.4)}


def _formula(v, ctx):
    if v["tensile_strength"] < v["yield_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tensile strength is below the yield strength.",
            hint="Swap the two values.",
        )
    on_yield, on_tensile = FACTORS[v["load_case"]]
    first, second = v["yield_strength"] / on_yield, v["tensile_strength"] / on_tensile
    basic = min(first, second)
    return {
        "basic_stress": basic,
        "governing": 1.0 if first <= second else 2.0,
        "compression": basic / 1.15,
        "shear": basic / math.sqrt(3.0),
        "weld_shear": basic / math.sqrt(2.0),
        "bearing": 1.4 * basic,
        "sliding_bearing": 0.7 * basic,
        "friction_bolt_shear": 0.21 * basic,
        "anchor_tension": 0.6 * basic,
        "anchor_shear": 0.35 * basic,
        "yield_factor": on_yield,
        "tensile_factor": on_tensile,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Allowable stresses of a crane structure",
        version="1.0.0",
        summary="Allowable stresses for members, welds, bolts, pins and anchor bolts of a crane from the yield and tensile strength, for the three load cases of IS 807.",
        keywords=(
            "crane allowable stress",
            "safety factor 1.5 1.3 1.15",
            "IS 807 table 15 16 17",
            "allowable stress weld bolt pin crane",
            "load case I II III",
            "起重机许用应力",
            "安全系数 载荷情况",
            "焊缝 螺栓 销轴 许用应力",
        ),
        inputs=(
            positive("yield_strength", "Yield strength of the steel, of the bolt or of the pin.", "MPa", "f_y"),
            positive("tensile_strength", "Tensile strength of the same part.", "MPa", "f_u"),
            Param(
                "load_case",
                "Load case of IS 807: I work without wind, II work with wind, III exceptional loads.",
                kind="choice",
                choices=("I", "II", "III"),
                default="I",
                default_reason="work without wind",
            ),
        ),
        outputs=(
            Output(
                "basic_stress",
                "Basic allowable stress. It holds for tension, for butt welds and for bending of pins.",
                "MPa",
                "σ_a",
            ),
            Output("governing", "What counts: 1 yield strength, 2 tensile strength.", "1", "i"),
            Output("compression", "Compression in members, without buckling.", "MPa", "σ_ca"),
            Output("shear", "Shear in members, reamed bolts, rivets and pins.", "MPa", "τ_a"),
            Output("weld_shear", "Shear in butt welds and in the throat of fillet welds.", "MPa", "τ_wa"),
            Output("bearing", "Bearing pressure on reamed bolts, rivets and pins.", "MPa", "σ_ba"),
            Output("sliding_bearing", "Bearing pressure on pins that slide a little.", "MPa", "σ_sa"),
            Output("friction_bolt_shear", "Apparent shear in high strength friction bolts.", "MPa", "τ_fa"),
            Output("anchor_tension", "Tension in anchor bolts.", "MPa", "σ_na"),
            Output("anchor_shear", "Shear in anchor bolts.", "MPa", "τ_na"),
            Output("yield_factor", "Safety factor on the yield strength.", "1", "k_y"),
            Output("tensile_factor", "Safety factor on the tensile strength.", "1", "k_u"),
        ),
        formulas=(
            "σ_a = min(f_y/k_y, f_u/k_u); k_y = 1.5, 1.3, 1.15 and k_u = 1.8, 1.5, 1.4 for load cases I, II, III",
            "σ_ca = σ_a/1.15, τ_a = σ_a/√3, τ_wa = σ_a/√2",
            "σ_ba = 1.4·σ_a, σ_sa = 0.5·σ_ba",
            "τ_fa = 0.21·σ_a, σ_na = 0.6·σ_a, τ_na = 0.35·σ_a",
        ),
        assumptions=("Tested material with known strength.",),
        limitations=(
            INDIAN,
            "Buckling and fatigue give lower stresses. Check them separately.",
            "The weld values need welds without larger defects. IS 807 halves them for poor welds.",
            "Rivets driven on site get 80 % of the values for the shop.",
            "Use the strength of the part that you check: the bolt for shear, the weaker one of bolt and plate for bearing.",
        ),
        sources=(
            is807(
                "9.1 to 9.3, tables 15, 16 and 17",
                "Safety factors, and allowable stresses for members, welds, rivets, bolts and pins.",
            ),
        ),
        related=(
            "mechanical/K-2101",
            "mechanical/K-2201",
            "mechanical/K-3007",
        ),
        formula=_formula,
    )
)
