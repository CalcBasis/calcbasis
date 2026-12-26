"""mechanical/Z-6503 — largest chain tension of a bucket elevator."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import BUCKET_LOAD, BUCKET_MASS, BUCKET_SPACING, DISCHARGE, ELEVATOR_LIFT, PICK_UP, G, elevator_code

CALC_ID = "mechanical/Z-6503"


def _formula(v, ctx):
    lift, pull = v["lift"], G / 1000.0
    load = v["bucket_load"] / v["spacing"] * pull
    parts = {
        "chain_part": v["chain_line_mass"] * lift * pull,
        "bucket_part": v["bucket_mass"] / v["spacing"] * lift * pull,
        "material_part": load * lift,
        "pick_up_part": load * PICK_UP[v["discharge"]],
    }
    total = sum(parts.values())
    out = {"chain_tension": total, **parts, "needed_breaking_load": 6.0 * total}
    if v["breaking_load"] is not None:
        out["safety_factor"] = v["breaking_load"] / total
        if out["safety_factor"] < 6.0:
            ctx.warn("weak_chain", "The code asks for a safety of at least 6 against the breaking load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Largest chain tension of a bucket elevator",
        version="1.0.0",
        summary="Tension of the chain at the head of a bucket elevator from chain, buckets, material and pick-up in the boot after the Indian code, with the safety against breaking.",
        keywords=(
            "bucket elevator chain tension",
            "chain pull elevator",
            "pick-up force",
            "chain safety factor",
            "斗式提升机链条拉力",
            "提升链",
            "掘取阻力",
            "链条安全系数",
        ),
        inputs=(
            ELEVATOR_LIFT,
            DISCHARGE,
            Param(
                "chain_line_mass",
                "Mass of the chain per metre of one run, all strands.",
                unit="kg/m",
                symbol="m_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            BUCKET_MASS,
            BUCKET_LOAD,
            BUCKET_SPACING,
            Param(
                "breaking_load",
                "Breaking load of all strands together.",
                unit="kN",
                symbol="F_B",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("chain_tension", "Largest tension.", "kN", "T_m"),
            Output("chain_part", "From the chain.", "kN", "T_a"),
            Output("bucket_part", "From the buckets.", "kN", "T_b"),
            Output("material_part", "From the material in the buckets.", "kN", "T_w"),
            Output("pick_up_part", "From picking up the material.", "kN", "T_f"),
            Output("safety_factor", "Breaking load over tension; the code asks for 6 at least.", "1", "S_F"),
            Output("needed_breaking_load", "Breaking load for a safety of 6.", "kN", "F_6"),
        ),
        formulas=(
            "T_a = m_c·g·H, T_b = m_b·g·H/S",
            "T_w = W·g·H/S, T_f = W·g·H_0/S",
            "T_m = T_a + T_b + T_w + T_f, S_F = F_B/T_m, F_6 = 6·T_m",
        ),
        assumptions=(
            "The elevator is vertical and all buckets of the rising run are filled.",
            "The pick-up counts as 10 m of extra lift for centrifugal and positive discharge, and 3 m for continuous buckets.",
        ),
        limitations=(
            "Tension from a take-up weight or screw comes on top.",
            "Several strands never share the load quite evenly.",
        ),
        sources=(
            elevator_code(
                "Clause 6.2.1",
                "Read for the parts of the tension, the height for the pick-up and the safety of 6. The formulas are printed without g although the result is given in newtons; g is added here.",
            ),
        ),
        related=(
            "mechanical/Z-6501",
            "mechanical/Z-6504",
            "mechanical/Z-6505",
            "mechanical/M-6313",
        ),
        formula=_formula,
    )
)
