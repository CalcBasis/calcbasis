"""mechanical/C-6408 — Capacity of a single pile by several methods side by side."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, register

from ._gb import fhwa_soils, gec12, is2911, jgj94, not_negative, positive, zero
from ._piles import UNIT_WEIGHT, profile
from .c6101_pile_capacity import _formula as chinese
from .c6202_alpha_method import _formula as alpha
from .c6203_beta_method import _formula as beta
from .c6301_drilled_shaft_clay import _formula as shaft_clay
from .c6302_drilled_shaft_sand import _formula as shaft_sand
from .c6404_pile_is2911 import _formula as indian

CALC_ID = "mechanical/C-6408"
SCOPE = "Each value comes from the calculation of that method (C-6202, C-6203, C-6301, C-6302, C-6404, C-6101)."


class _Quiet:
    """The notes of the single methods are not repeated here."""

    def warn(self, *_):
        return None


def _formula(v, ctx):
    d, rows, quiet = v["diameter"], v["layers"], _Quiet()
    for number, r in enumerate(rows, 1):
        if r["undrained_strength"] > 0.0 and (r["friction_angle"] > 0.0 or r["beta"] > 0.0):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: layer {number} has an undrained strength and friction.",
                hint="Clay gets undrained_strength alone, sand gets friction_angle and beta.",
            )
        if (r["friction_angle"] > 0.0) != (r["beta"] > 0.0):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: layer {number} needs friction_angle and beta together.",
                hint="Set both to 0 for clay and for layers that do not count.",
            )
    last = rows[-1]
    in_clay = last["undrained_strength"] > 0.0
    if not in_clay and last["friction_angle"] <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the last layer has no strength, so the tip carries nothing.",
            hint="The last layer is the one that the tip stands in.",
        )
    none = {"resistance_factor": None, "safety_factor": None, "load": None}
    clay = [{"adhesion_factor": 0.0, **r} for r in rows]
    sand = [{"counts": 1 if r["friction_angle"] > 0.0 else 0, **r} for r in rows]
    found: dict[str, tuple[float, float]] = {}

    def add(name, parts):
        pairs = list(parts)
        found[name] = (sum(p[0] for p in pairs), sum(p[1] for p in pairs))

    some_clay, some_sand = (
        any(r["undrained_strength"] > 0.0 for r in rows),
        any(r["friction_angle"] > 0.0 for r in rows),
    )
    same = {"shape": "round", "pile_size": d, "section_height": None, "ground_pressure": 0.0, **none}
    driven = []
    if some_clay:
        one = alpha(same | {"layers": clay, "toe_strength": last["undrained_strength"], "toe_factor": 9.0}, quiet)
        driven.append((one["shaft_resistance"], one["toe_resistance"]))
    toe_missing = not in_clay and v["toe_factor"] is None
    if some_sand:
        one = beta(same | {"layers": rows, "toe_factor": 0.0 if in_clay or toe_missing else v["toe_factor"]}, quiet)
        driven.append((one["shaft_resistance"], one["toe_resistance"]))
    if toe_missing:
        ctx.warn(
            "driven_left_out",
            "The tip stands in sand and toe_factor is missing, so the method for driven piles is left out.",
        )
    else:
        add("driven", driven)
    if any(r["undrained_strength"] > 250.0 for r in rows) or (not in_clay and v["tip_blows"] is None):
        ctx.warn(
            "drilled_left_out",
            "The method for drilled shafts is left out: it needs tip_blows for a tip in sand, and clay up to 250 kPa.",
        )
    else:
        drilled = []
        if some_clay:
            one = shaft_clay(
                {
                    "shaft_diameter": d,
                    "layers": clay,
                    "top_exclusion": v["top_exclusion"],
                    "bottom_exclusion": None if in_clay else 0.0,
                    "tip_strength": last["undrained_strength"],
                    "shaft_weight": 0.0,
                    **none,
                },
                quiet,
            )
            drilled.append((one["side_resistance"], one["tip_resistance"]))
        if some_sand:
            one = shaft_sand(
                {
                    "shaft_diameter": d,
                    "layers": sand,
                    "tip_blows": 0.0 if in_clay else v["tip_blows"],
                    "ground_pressure": 0.0,
                    "shaft_weight": 0.0,
                    **none,
                },
                quiet,
            )
            drilled.append((one["side_resistance"], one["tip_resistance"]))
        add("drilled", drilled)
    if any(r["undrained_strength"] > 200.0 for r in rows) or 0.0 < last["friction_angle"] < 25.0:
        ctx.warn(
            "is2911_left_out",
            "IS 2911 is left out: its figures end at 200 kPa for clay and start at 25° for a tip in sand.",
        )
    else:
        table = [
            {
                "thickness": r["thickness"],
                "unit_weight": r["unit_weight"],
                "cohesion": r["undrained_strength"],
                "wall_angle": r["friction_angle"],
                "pressure_factor": r["beta"] / math.tan(math.radians(r["friction_angle"]))
                if r["friction_angle"] > 0.0
                else 0.0,
            }
            for r in rows
        ]
        one = indian(
            {
                "pile_size": d,
                "shape": "round",
                "method": "strength",
                "layers": table,
                "tip_angle": last["friction_angle"],
                "tip_cohesion": last["undrained_strength"],
                "bearing_factor": None,
                "safety_factor": 2.5,
                "load": None,
            },
            quiet,
        )
        found["is2911"] = (one["shaft_part"], one["tip_part"])
    if any(r["side_resistance"] > 0.0 for r in rows):
        one = chinese(
            {
                "shape": "round",
                "pile_size": d,
                "layers": rows,
                "tip_resistance": v["tip_resistance"],
                "basis": "ultimate",
                "safety_factor": 2.0,
                "load": None,
            },
            quiet,
        )
        found["jgj94"] = (one["side_part"], one["tip_part"])
    if not found:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: no method has all its values.",
            hint="Give toe_factor or tip_blows for a tip in sand, or side_resistance for JGJ 94.",
        )
    totals = {name: side + tip for name, (side, tip) in found.items()}
    low, high = min(totals.values()), max(totals.values())
    return {
        "lowest": low,
        "highest": high,
        "spread": high / low,
        "safe_load": low / v["safety_factor"],
        **{f"ultimate_{name}": value for name, value in totals.items()},
        **{f"side_{name}": pair[0] for name, pair in found.items()},
        **{f"tip_{name}": pair[1] for name, pair in found.items()},
        "length": sum(r["thickness"] for r in rows),
    }


register(
    Calculation(
        id=CALC_ID,
        name="Capacity of a single pile by several methods side by side",
        version="1.0.0",
        summary="Ultimate load of one round pile from static formulas: alpha and beta method for driven piles (FHWA GEC 12), drilled shafts (FHWA), bored piles to IS 2911, and JGJ 94 with the values of the soil report.",
        keywords=(
            "不同公式算的单桩承载力不一样",
            "why do pile formulas give different answers",
            "pile capacity",
            "single pile",
            "comparison",
            "alpha method",
            "beta method",
            "drilled shaft",
            "IS 2911",
            "JGJ 94",
            "static formula",
            "单桩承载力",
            "单桩竖向承载力",
            "方法比较",
            "多规范对比",
            "规范对比",
            "静力公式",
            "桩侧阻力",
            "桩端阻力",
        ),
        inputs=(
            positive("diameter", "Diameter of the pile.", "m", "d"),
            profile(
                UNIT_WEIGHT,
                not_negative("undrained_strength", "Undrained strength of clay. Zero for sand.", "kPa", "s_ui"),
                not_negative(
                    "friction_angle", "Angle of friction of sand. Zero for clay.", "deg", "φ_i", hard_max=45.0
                ),
                not_negative(
                    "beta",
                    "Shaft factor K·tan δ of sand for driven piles and for IS 2911. Zero for clay.",
                    "1",
                    "β_i",
                    hard_max=2.0,
                ),
                not_negative(
                    "side_resistance",
                    "Ultimate side resistance q_sik for JGJ 94. Zero leaves this method out.",
                    "kPa",
                    "q_sik",
                ),
            ),
            not_negative(
                "toe_factor",
                "Toe factor N_t of the beta method for a tip in sand (GEC 12, Table 7-9).",
                "1",
                "N_t",
                False,
            ),
            not_negative("tip_blows", "Blow count N60 below a tip in sand, for drilled shafts.", "1", "N_60", False),
            zero(
                "tip_resistance",
                "Ultimate tip resistance q_pk for JGJ 94.",
                "kPa",
                "q_pk",
                "no tip resistance in the soil report",
            ),
            positive(
                "top_exclusion",
                "Length at the top of a drilled shaft that does not count in clay.",
                "m",
                "l_0",
                default=1.524,
                default_reason="5 ft in the FHWA manual",
            ),
            positive(
                "safety_factor",
                "Safety factor on the lowest result.",
                "1",
                "F_S",
                default=2.5,
                default_reason="least value of IS 2911 for static formulas",
            ),
        ),
        outputs=(
            Output("lowest", "Lowest ultimate load.", "kN", "Q_min"),
            Output("highest", "Highest ultimate load.", "kN", "Q_max"),
            Output("spread", "Highest over lowest.", "1", "r_Q"),
            Output("safe_load", "Lowest ultimate load over the safety factor.", "kN", "Q_s"),
            Output("ultimate_driven", "Ultimate load of a driven pile, alpha and beta method.", "kN", "Q_u1"),
            Output("ultimate_drilled", "Ultimate load of a drilled shaft, FHWA.", "kN", "Q_u2"),
            Output("ultimate_is2911", "Ultimate load of a bored pile, IS 2911.", "kN", "Q_u3"),
            Output("ultimate_jgj94", "Ultimate load by JGJ 94.", "kN", "Q_u4"),
            Output("side_driven", "Part of the sides of a driven pile, alpha and beta method.", "kN", "Q_s1"),
            Output("side_drilled", "Part of the sides of a drilled shaft, FHWA.", "kN", "Q_s2"),
            Output("side_is2911", "Part of the sides of a bored pile, IS 2911.", "kN", "Q_s3"),
            Output("side_jgj94", "Part of the sides by JGJ 94.", "kN", "Q_s4"),
            Output("tip_driven", "Part of the tip of a driven pile, alpha and beta method.", "kN", "Q_p1"),
            Output("tip_drilled", "Part of the tip of a drilled shaft, FHWA.", "kN", "Q_p2"),
            Output("tip_is2911", "Part of the tip of a bored pile, IS 2911.", "kN", "Q_p3"),
            Output("tip_jgj94", "Part of the tip by JGJ 94.", "kN", "Q_p4"),
            Output("length", "Length of the pile.", "m", "L"),
        ),
        formulas=(
            "Q_u = Q_s + Q_p",
            "driven: Q_s = π·d·Σ (α_i·s_ui + β_i·σ'_vi)·l_i, Q_p = A·(9·s_u or N_t·σ'_v)",
            "drilled: α = 0.55 in common clay, β = 1.5 − 0.135·√(z/0.3048 m), at least 0.25 and at most 1.2",
            "IS 2911: Q_p = A·(9·c or 0.5·d·γ·N_γ + σ'_v·N_q), stress even below 15 to 20 diameters",
            "JGJ 94: Q_s = π·d·Σ q_sik·l_i, Q_p = A·q_pk",
            "Q_s = Q_min/F_S",
        ),
        assumptions=(
            "Below water each layer has its submerged unit weight.",
            "The layers of clay and of sand give their parts by their own formula, and the parts are added.",
            "The tip stands in the last layer.",
            "The weight of the pile is left out.",
        ),
        limitations=(
            SCOPE,
            "The methods belong to different ways to build a pile: compare a driven pile with a drilled one only as a rough guide.",
            "A load test on site decides. Without one the lowest value is the careful choice.",
            "The method for drilled shafts is that of the FHWA manual of 2006 (O'Neill and Reese).",
            "Methods that need cone or blow counts along the pile are in C-6204, C-6205 and C-6107.",
        ),
        sources=(
            gec12("7.2.1.3.2 to 7.2.1.3.4", "Alpha and beta method."),
            fhwa_soils("9.12", "Drilled shafts in clay and in sand."),
            is2911("Annex B", "Bored piles."),
            jgj94("5.3.5", "Capacity from the values of the soil report."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6202",
            "mechanical/C-6301",
            "mechanical/C-6404",
            "mechanical/C-6402",
        ),
        formula=_formula,
    )
)
