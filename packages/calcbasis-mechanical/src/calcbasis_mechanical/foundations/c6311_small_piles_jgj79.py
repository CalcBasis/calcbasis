"""mechanical/C-6311 — Small piles below buildings: root piles, small precast piles, grouted steel pipes (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, not_negative, positive
from ._piles import side_sum, solid

CALC_ID = "mechanical/C-6311"
SCOPE = "Follows JGJ 79-2012, 9.2 to 9.4. A static load test decides."
GAIN = {"root_pile": 1.2, "precast": 1.0, "grouted_steel_pipe": 1.3}


def _formula(v, ctx):
    kind, size, shape = v["pile"], v["size"], v["shape"]
    if kind != "precast" and shape == "square":
        raise CalcError("invalid_value", f"{CALC_ID}: root piles and steel pipes are round.", hint="Use shape round.")
    around, area = solid(shape, size / 1000.0)
    gain = 1.0
    if v["second_grouting"] == "yes":
        if kind == "precast":
            raise CalcError(
                "invalid_value", f"{CALC_ID}: a precast pile has no second grouting.", hint="Set second_grouting to no."
            )
        gain = v["grouting_factor"] if v["grouting_factor"] is not None else GAIN[kind]
        top = 1.4 if kind == "root_pile" else 1.3
        if gain > top * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the standard allows a factor up to {top:g} here.",
                hint="Lower grouting_factor.",
            )
    length = sum(r["thickness"] for r in v["layers"])
    side = gain * around * side_sum(v["layers"])
    tip = v["tip_factor"] * v["tip_resistance"] * area
    capacity = side + tip
    result = {
        "capacity": capacity,
        "side_part": side,
        "tip_part": tip,
        "length": length,
        "body_stress": capacity / area / 1000.0,
    }
    low, high = (100.0, 300.0) if kind == "grouted_steel_pipe" else (150.0, 300.0)
    if not low * (1.0 - 1e-9) <= size <= high * (1.0 + 1e-9):
        ctx.warn("unusual_size", f"The standard has {low:g} to {high:g} mm for this pile.")
    if kind == "root_pile" and length > 30.0 * (1.0 + 1e-9):
        ctx.warn("too_long", "A root pile should not be longer than 30 m.")
    load = v["load"]
    if load is not None:
        use = 100.0 * load / capacity
        result["utilization"] = use
        result["pile_count"] = float(math.ceil(use / 100.0 - 1e-9))
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the capacity.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Small piles below buildings: root piles, small precast piles, grouted steel pipes (JGJ 79)",
        version="1.0.0",
        summary="Characteristic capacity of a root pile, a small precast pile or a grouted steel pipe pile, with the gain from grouting a second time, and the check of the sizes, to JGJ 79-2012, 9.2 to 9.4.",
        keywords=(
            "老房子加固用的小桩",
            "小桩加固",
            "thin pile below an old house",
            "micropile",
            "root pile",
            "small diameter pile",
            "underpinning",
            "grouted steel pipe pile",
            "second grouting",
            "ground treatment",
            "树根桩",
            "微型桩",
            "预制小桩",
            "注浆钢管桩",
            "二次注浆",
            "基础加固",
            "既有建筑加固",
            "单桩承载力特征值",
            "JGJ 79",
        ),
        inputs=(
            Param("pile", "Kind of pile.", kind="choice", choices=("root_pile", "precast", "grouted_steel_pipe")),
            positive("size", "Diameter, or side of a square precast pile.", "mm", "d"),
            Param(
                "shape",
                "Section of the pile.",
                kind="choice",
                choices=("round", "square"),
                default="round",
                default_reason="root piles and pipes are round",
            ),
            Param(
                "layers",
                "Soil layers along the pile.",
                kind="table",
                min_rows=1,
                max_rows=40,
                fields=(
                    Param(
                        "thickness",
                        "Length of the pile in the layer.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "side_resistance", "Characteristic side resistance.", unit="kPa", symbol="q_si", hard_min=0.0
                    ),
                ),
            ),
            not_negative("tip_resistance", "Characteristic tip resistance.", "kPa", "q_p"),
            Param(
                "tip_factor",
                "Share of the tip resistance that counts, from local experience.",
                unit="1",
                symbol="α_p",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "second_grouting",
                "yes if cement grout is pressed in a second time.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no gain without it",
            ),
            Param(
                "grouting_factor",
                "Factor on the side resistance for the second grouting: 1.2 to 1.4 for root piles, 1.3 for steel pipes. Without it 1.2 and 1.3 are used.",
                unit="1",
                symbol="k_g",
                hard_min=1.0,
                hard_max=1.4,
                required=False,
            ),
            positive("load", "Load for one pile, characteristic value.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity of one pile.", "kN", "R_a"),
            Output("side_part", "Part from the side.", "kN", "R_s"),
            Output("tip_part", "Part from the tip.", "kN", "R_p"),
            Output("length", "Length of the pile.", "m", "l"),
            Output("body_stress", "Mean stress in the section at this load.", "MPa", "σ_c"),
            Output("utilization", "Load over capacity.", "percent", "η"),
            Output("pile_count", "Piles of this kind that carry the load.", "1", "n"),
        ),
        formulas=(
            "R_a = k_g·u_p·Σ q_si·l_i + α_p·q_p·A_p",
            "root pile: k_g = 1.2 to 1.4, steel pipe: k_g = 1.3, with a second grouting",
            "σ_c = R_a/A_p",
        ),
        assumptions=(
            "All side and tip resistances are characteristic values, so no safety factor follows.",
            "The full circle of a steel pipe pile counts at the tip, because grout fills it.",
        ),
        limitations=(
            SCOPE,
            "Check the pile body with its own strength (C-6801, C-6308) and long piles in soft soil against buckling (C-6310).",
            "A root pile needs concrete C25 or better and at least 3 bars of 12 mm.",
            "Use C-9304 or C-9305 if the piles work together with the soil as a composite ground.",
        ),
        sources=(
            jgj79(
                "9.2.2, 9.3.2, 9.3.3, 9.4.2 and Formula 7.1.5-3",
                "Capacity of small piles, factors for the second grouting.",
            ),
        ),
        related=(
            "mechanical/C-6308",
            "mechanical/C-6310",
            "mechanical/C-6801",
        ),
        formula=_formula,
    )
)
