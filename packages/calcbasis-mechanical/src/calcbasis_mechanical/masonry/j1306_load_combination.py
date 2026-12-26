"""mechanical/J-1306 — load combination and stability as a rigid body for masonry (GB 50003 with GB 55001)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import SCOPE, gb50003, gb55001, missing

CALC_ID = "mechanical/J-1306"


def _formula(v, ctx):
    rows, scale = v["live"] or [], v["importance"]
    stable = v["check"] == "stability"
    if stable and v["dead_helpful"] <= 0.0:
        raise missing(CALC_ID, "stability needs dead_helpful.", "Give the effect of the dead load that holds the body.")
    if any(row["load_factor"] < 1.4 * (1.0 - 1e-9) for row in rows):
        ctx.warn("low_factor", "GB 55001 allows no load factor below 1.4 for a live load that acts against safety.")
    full = [row["load_factor"] * row["effect"] for row in rows]
    reduced = [row["combination_factor"] * part for row, part in zip(rows, full, strict=True)]
    leading = max(range(len(rows)), key=lambda i: full[i] - reduced[i]) if rows else None
    live = 0.0 if leading is None else v["life_factor"] * (sum(reduced) + full[leading] - reduced[leading])
    dead = 1.3 * v["dead_adverse"]
    helpful = (0.8 if stable else 1.0) * v["dead_helpful"]
    effect = scale * (dead + live) if stable else scale * (dead + live - helpful)
    out = {
        "design_effect": effect,
        "helpful_effect": helpful,
        "leading_load": 0 if leading is None else leading + 1,
        "dead_part": scale * dead,
        "live_part": scale * live,
    }
    limit = helpful if stable else v["resistance"]
    if limit is not None:
        out["utilization"] = max(effect, 0.0) / limit
        if out["utilization"] > 1.0 + 1e-9:
            ctx.warn("overloaded", "The design effect is larger than the resistance.")
    if not stable and effect < 0.0:
        ctx.warn("reversed", "The helpful dead load is larger than all other effects: the effect changes its sign.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load combination and stability as a rigid body for masonry (GB 50003 with GB 55001)",
        version="1.0.0",
        summary="Design effect of dead and live loads on a masonry member with the factors in force since 2022, and the check that a wall or building does not overturn, slide or float as a rigid body.",
        keywords=(
            "load combination",
            "partial factors",
            "overturning",
            "sliding",
            "rigid body stability",
            "整体稳定",
            "抗倾覆",
            "抗滑移",
            "荷载组合",
            "分项系数",
            "刚体",
            "masonry",
            "GB 50003",
            "砌体结构",
        ),
        inputs=(
            Param(
                "check",
                "strength: design effect on a member. stability: overturning, sliding or floating of the whole as a rigid body.",
                kind="choice",
                choices=("strength", "stability"),
            ),
            Param(
                "dead_adverse",
                "Effect of the dead loads that act against safety, S_G2k. All effects are plain numbers in one unit, for example all in kN or all in kN·m.",
                symbol="S_G2",
                hard_min=0.0,
            ),
            Param(
                "dead_helpful",
                "Effect of the dead loads that help, S_G1k, as a positive number.",
                symbol="S_G1",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "live",
                "Live loads and wind that act against safety, one row each. Leave out loads that help.",
                kind="table",
                fields=(
                    Param("effect", "Effect of the characteristic load.", symbol="S_Q", hard_min=0.0),
                    Param(
                        "combination_factor",
                        "Factor ψ_c when another load leads: 0.7 in general, 0.9 for libraries, archives, stores and plant rooms, 0.6 for wind.",
                        symbol="ψ_c",
                        required=False,
                        default=0.7,
                        default_reason="general value of 4.1.5",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                    Param(
                        "load_factor",
                        "Load factor: 1.5, or 1.4 for industrial floors above 4 kN/m².",
                        symbol="γ_Q",
                        required=False,
                        default=1.5,
                        default_reason="GB 55001, 3.1.13",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=0,
                max_rows=10,
                required=False,
            ),
            Param(
                "importance",
                "Importance factor: 1.1, 1.0 or 0.9 for safety classes 1, 2 and 3.",
                symbol="γ_0",
                required=False,
                default=1.0,
                default_reason="safety class 2",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "life_factor",
                "Factor of the design working life: 1.0 for 50 years, 1.1 for 100 years.",
                symbol="γ_L",
                required=False,
                default=1.0,
                default_reason="50 years",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "resistance",
                "Design resistance, to get a utilization in the strength check.",
                symbol="R_d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "design_effect",
                "Design effect of the loads against safety. For strength the helpful dead load is taken off once.",
                "1",
                "S_d",
            ),
            Output(
                "helpful_effect",
                "Effect that counts on the safe side: 0.8 times the helpful dead load for stability, 1.0 times for strength.",
                "1",
                "S_h",
            ),
            Output(
                "utilization",
                "Design effect over the helpful effect (stability) or over the resistance (strength).",
                "1",
                "u",
            ),
            Output("leading_load", "Row of the live load that leads; 0 without live load.", "1", "j"),
            Output("dead_part", "Part of the dead load against safety.", "1", "S_Gd"),
            Output("live_part", "Part of the live loads.", "1", "S_Qd"),
        ),
        formulas=(
            "S = 1.3·S_G2 + γ_L·(γ_Q1·S_Q1 + Σ γ_Qi·ψ_ci·S_Qi)",
            "strength: S_d = γ_0·(S - 1.0·S_G1) ≤ R_d",
            "stability: S_d = γ_0·S ≤ S_h = 0.8·S_G1",
            "the leading load Q1 is the one that gives the largest S",
        ),
        assumptions=(
            "Effects follow from the loads in a linear way, so that they can be added.",
            "A dead load is either on the safe or on the unsafe side, and never on both.",
        ),
        limitations=(
            SCOPE,
            "GB 50003 still prints 1.2, 1.35 and 1.4. GB 55001-2021 requires 1.3 for dead load and 1.5 for live load, 1.4 for industrial floors above 4 kN/m², and goes first; the combination with 1.35 is no longer used.",
            "Equation 4.1.6-1 prints the further live loads without ψ_c and γ_Q. Here they carry both, as in the general combination of GB 55001, 2.4.6.",
            "Earthquakes have combinations of their own.",
        ),
        sources=(
            gb50003(
                "4.1.5, 4.1.6",
                "The combinations, the factor 0.8 for dead load that holds a rigid body, γ_0, γ_L and ψ_c.",
            ),
            gb55001("2.4.6, 3.1.13", "The load factors 1.3, 1.5 and 1.4, and at most 1.0 for a dead load that helps."),
        ),
        related=(
            "mechanical/J-1302",
            "mechanical/J-2001",
            "mechanical/J-3009",
        ),
        formula=_formula,
    )
)
