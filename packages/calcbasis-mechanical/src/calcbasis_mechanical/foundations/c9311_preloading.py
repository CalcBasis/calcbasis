"""mechanical/C-9311 — Preloading of soft ground: strength, settlement and time (JGJ 79)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj79, positive

CALC_ID = "mechanical/C-9311"
SCOPE = "Follows JGJ 79-2012. Measure settlement and pore pressure on site; they decide when the load may go."


def _formula(v, ctx):
    degree = v["consolidation"]
    rate, wanted = v["consolidation_rate"], v["wanted_consolidation"] / 100.0
    if (degree is None) == (v["time"] is None):
        raise CalcError(
            "missing_input" if degree is None else "invalid_value",
            f"{CALC_ID}: give either consolidation or time.",
            hint="time also needs consolidation_rate.",
        )
    alpha = v["shape_factor"]
    result: dict[str, float] = {}
    if v["time"] is not None:
        if rate is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: time needs consolidation_rate.",
                hint="With drains take it from C-3203, or β = π²·c_v/(4·H²) for flow up only.",
            )
        share = 1.0 - alpha * math.exp(-rate * v["time"])
        if share < 0.0:
            share = 0.0
    else:
        share = degree / 100.0
    result["consolidation_used"] = 100.0 * share
    if rate is not None:
        result["time_needed"] = max(math.log(alpha / (1.0 - wanted)) / rate, 0.0) if wanted < 1.0 else 0.0
    if share < wanted * (1.0 - 1e-9):
        ctx.warn(
            "too_early",
            f"Consolidation is {100.0 * share:.4g} %. Leave the load until it reaches {100.0 * wanted:.4g} %.",
        )
    first, friction = v["first_strength"], v["friction_angle"]
    if (first is None) != (friction is None) or (first is None) != (v["stress_increase"] is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the strength needs first_strength, stress_increase and friction_angle.",
            hint="Or leave all three out.",
        )
    if first is not None:
        gain = v["stress_increase"] * share * math.tan(math.radians(friction))
        result |= {"strength_gain": gain, "strength_after": first + gain}
    if v["layers"]:
        basic = 0.0
        for r in v["layers"]:
            if r["void_ratio_after"] > r["void_ratio"]:
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: a layer gets looser under the load.",
                    hint="void_ratio_after is the void ratio at own weight plus added stress.",
                )
            basic += (r["void_ratio"] - r["void_ratio_after"]) / (1.0 + r["void_ratio"]) * r["thickness"]
        factor = v["experience_factor"]
        if factor is None:
            factor = 1.3 if v["load"] == "vacuum" else 1.4
        total = 1000.0 * factor * basic
        result |= {
            "final_settlement": total,
            "settlement_so_far": share * total,
            "settlement_left": (1.0 - share) * total,
            "factor_used": factor,
        }
    if v["load"] != "surcharge" and v["time"] is not None and v["time"] < 90.0:
        ctx.warn("vacuum_too_short", "Vacuum preloading should last at least 90 days.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Preloading of soft ground: strength, settlement and time (JGJ 79)",
        version="1.0.1",
        summary="Gain of undrained strength below a preload, final settlement of the preloaded layers, and the time until the load may be removed, to JGJ 79-2012, 5.2.7, 5.2.11, 5.2.12 and 5.2.16.",
        keywords=(
            "preloading",
            "surcharge",
            "vacuum preloading",
            "strength gain",
            "consolidation",
            "soft ground",
            "removal of preload",
            "JGJ 79",
            "预压地基",
            "堆载预压",
            "真空预压",
            "抗剪强度增长",
            "卸载时间",
            "预压固结度",
            "最终竖向变形",
            "软土地基",
        ),
        inputs=(
            Param("load", "Kind of preload.", kind="choice", choices=("surcharge", "vacuum", "vacuum_and_surcharge")),
            Param(
                "consolidation",
                "Mean degree of consolidation, from C-3203 or from measurements.",
                unit="percent",
                symbol="U_t",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            positive("time", "Time since the full load, for a load that comes at once.", "d", "t", False),
            positive(
                "consolidation_rate", "Exponent β of the consolidation. With drains from C-3203.", "1/d", "β", False
            ),
            Param(
                "shape_factor",
                "Factor before the exponential.",
                unit="1",
                symbol="α",
                hard_min=0.5,
                hard_max=1.0,
                default=0.8105694691387022,
                default_reason="8/π², the value for flow up and down and for drains with it (5.2.7)",
            ),
            Param(
                "wanted_consolidation",
                "Consolidation at which the load may be removed.",
                unit="percent",
                symbol="U_w",
                hard_min=0.0,
                hard_max=99.9,
                default=90.0,
                default_reason="the standard asks for at least 90 % (5.2.16)",
            ),
            positive("first_strength", "Undrained strength of the natural soil at the point.", "kPa", "τ_f0", False),
            positive("stress_increase", "Added vertical stress at the point from the preload.", "kPa", "Δσ_z", False),
            positive(
                "friction_angle",
                "Friction angle from consolidated undrained triaxial tests.",
                "deg",
                "φ_cu",
                False,
                hard_max=89.0,
            ),
            Param(
                "layers",
                "Layers that settle, down to where the added stress is one tenth of the weight of the soil.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="h_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "void_ratio",
                        "Void ratio at the weight of the soil alone.",
                        unit="1",
                        symbol="e_0i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "void_ratio_after",
                        "Void ratio at the weight of the soil plus the added stress.",
                        unit="1",
                        symbol="e_1i",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive(
                "experience_factor",
                "Factor on the settlement: 1.1 to 1.4 with surcharge, 1.0 to 1.3 with vacuum. Leave out for the upper value.",
                "1",
                "ξ",
                False,
            ),
        ),
        outputs=(
            Output("consolidation_used", "Degree of consolidation.", "percent", "U_u"),
            Output("time_needed", "Time until the wanted consolidation.", "d", "t_w"),
            Output("strength_gain", "Gain of undrained strength.", "kPa", "Δτ"),
            Output("strength_after", "Undrained strength at this time.", "kPa", "τ_ft"),
            Output("final_settlement", "Final settlement under the preload.", "mm", "s_f"),
            Output("settlement_so_far", "Settlement at this time.", "mm", "s_t"),
            Output("settlement_left", "Settlement that is still to come.", "mm", "s_r"),
            Output("factor_used", "Factor on the settlement.", "1", "ξ_u"),
        ),
        formulas=(
            "U_u = 1 − α·exp(−β·t)",
            "t_w = ln(α/(1 − U_w))/β",
            "Δτ = Δσ_z·U_u·tan(φ_cu)",
            "τ_ft = τ_f0 + Δτ",
            "s_f = ξ_u·Σ((e_0i − e_1i)/(1 + e_0i)·h_i)",
            "s_t = U_u·s_f, s_r = s_f − s_t",
        ),
        assumptions=(
            "The load comes at once. For a load in steps take the consolidation from C-3204 or from measurements.",
            "The settlement follows the degree of consolidation, so the part without delay is not kept apart.",
        ),
        limitations=(
            SCOPE,
            "The strength formula is for normally consolidated clay.",
            "The load may also go only when the settlement so far meets the needs of the building.",
            "With vacuum keep at least 86.7 kPa below the sheet.",
            "The factor for vacuum with surcharge is taken like that for surcharge.",
        ),
        sources=(
            jgj79(
                "5.2.7, 5.2.11, 5.2.12, 5.2.16, 5.2.22, 5.2.28",
                "Consolidation, gain of strength, settlement and removal of the load.",
            ),
        ),
        related=(
            "mechanical/C-3203",
            "mechanical/C-3204",
            "mechanical/C-3001",
        ),
        formula=_formula,
    )
)
