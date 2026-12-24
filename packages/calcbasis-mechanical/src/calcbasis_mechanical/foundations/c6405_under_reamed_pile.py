"""mechanical/C-6405 — Under-reamed pile: capacity from soil values (IS 2911 Part 3)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import is2911_3, not_negative, positive

CALC_ID = "mechanical/C-6405"
SCOPE = "Follows IS 2911 (Part III):1980 with Amendments 1 to 3."
# N_q of Figure 2, read from the chart at 300 dpi, for 20 to 44 degrees
BEARING = (
    9.8,
    10.8,
    11.9,
    13.2,
    14.7,
    16.5,
    18.3,
    20.5,
    23.1,
    26.1,
    29.6,
    33.5,
    38.3,
    44.2,
    50.9,
    59.5,
    69.3,
    81.5,
    96.1,
    113.0,
    137.0,
    165.0,
    200.0,
    245.0,
    299.0,
)


def depth_factor(angle: float) -> float:
    """N_q between the read points, straight in the logarithm as on the chart."""
    i = min(int(angle - 20.0), len(BEARING) - 2)
    part = angle - 20.0 - i
    return BEARING[i] ** (1.0 - part) * BEARING[i + 1] ** part


def _formula(v, ctx):
    d, bulb, total, first = v["stem_diameter"], v["bulb_diameter"], v["pile_length"], v["first_bulb_depth"]
    n = int(v["bulb_count"])
    if bulb <= d:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the bulb must be wider than the stem.", hint="Both diameters are in m."
        )
    gap = v["bulb_spacing"]
    if n > 1 and gap is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: more than one bulb needs bulb_spacing.",
            hint="Usual is 1.25 to 1.5 times the bulb diameter.",
        )
    last = first + (n - 1) * (gap or 0.0)
    if last >= total:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the lowest bulb lies at {last:.4g} m, below the tip.",
            hint="Depths count from the ground to the middle of the bulbs.",
        )
    if n > 1 and gap > 1.5 * bulb * (1.0 + 1e-9):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the bulbs are more than 1.5 bulb diameters apart.",
            hint="The formulas hold for closer bulbs, which act as one cylinder.",
        )
    tip_area, ring = math.pi * d**2 / 4.0, math.pi * (bulb**2 - d**2) / 4.0
    if v["soil"] == "clay":
        lost = [k for k in ("cohesion_tip", "cohesion_bulbs", "cohesion_stem") if v[k] is None]
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: clay also needs {', '.join(lost)}.",
                hint="Give the undrained cohesion of the soil at the tip, at the bulbs and along the stem.",
            )
        if v["compaction_pile"] == "yes":
            raise CalcError(
                "invalid_value", f"{CALC_ID}: compaction piles are for sand.", hint="Set compaction_pile to no."
            )
        tip = tip_area * 9.0 * v["cohesion_tip"]
        bulbs = ring * 9.0 * v["cohesion_bulbs"]
        between = v["cohesion_bulbs"] * math.pi * bulb * (last - first)
        stem = 0.5 * v["cohesion_stem"] * math.pi * d * (total - (last - first))
        result = {"bulb_shaft": between}
    else:
        angle, gamma = v["friction_angle"], v["unit_weight"]
        if angle is None or gamma is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: sand needs friction_angle and unit_weight.",
                hint="Take the submerged weight below the water table.",
            )
        press = v["compaction_pile"] == "yes"
        used = (angle + 40.0) / 2.0 if press else angle
        if not 20.0 <= used <= 44.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a friction angle of {used:.4g}° is outside the chart of N_q.",
                hint="The chart is read from 20° to 44°.",
            )
        k = 3.0 if press else 1.75
        phi = math.radians(used)
        nq = depth_factor(used)
        full = math.exp(math.pi * math.tan(phi)) * math.tan(math.pi / 4.0 + phi / 2.0) ** 2
        weight = 2.0 * (full + 1.0) * math.tan(phi)
        depths = sum(first + i * (gap or 0.0) for i in range(n))
        tip = tip_area * gamma * (0.5 * d * weight + total * nq)
        bulbs = ring * gamma * (0.5 * bulb * n * weight + nq * depths)
        between = 0.0
        stem = 0.5 * math.pi * d * gamma * k * math.tan(phi) * (first**2 + total**2 - last**2)
        result = {"n_q": nq, "n_gamma": weight, "used_angle": used}
    push, pull = tip + bulbs + between + stem, bulbs + between + stem
    f1 = v["safety_factor"]
    if f1 is None:
        f1 = 2.25 if v["compaction_pile"] == "yes" and abs(bulb / d - 2.0) < 1e-6 else 2.5
    result |= {
        "safe_load": push / f1,
        "safe_uplift": pull / v["uplift_safety_factor"],
        "ultimate_load": push,
        "ultimate_uplift": pull,
        "tip_part": tip,
        "bulb_part": bulbs,
        "stem_part": stem,
        "used_safety_factor": f1,
        "last_bulb_depth": last,
    }
    if n > 2:
        ctx.warn("many_bulbs", "The standard advises not more than two bulbs, as a rule.")
    if not 2.0 * (1.0 - 1e-9) <= bulb / d <= 3.0 * (1.0 + 1e-9):
        ctx.warn(
            "bulb_size", f"The bulb is {bulb / d:.3g} times as wide as the stem; usual is 2 to 3 times, normally 2.5."
        )
    for name, key, load in (("overloaded", "safe_load", v["load"]), ("pulled_out", "safe_uplift", v["uplift_load"])):
        if load is not None:
            use = 100.0 * load / result[key]
            result["utilization" if key == "safe_load" else "uplift_utilization"] = use
            if use > 100.0 * (1.0 + 1e-9):
                ctx.warn(name, f"The load is {use:.4g} % of the safe load.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Under-reamed pile: capacity from soil values (IS 2911 Part 3)",
        version="1.0.0",
        summary="Ultimate and safe load in compression and uplift of a bored pile with one or more bulbs in clay or sand, also as a compaction pile, to IS 2911 (Part III):1980, 5.2.3.",
        keywords=(
            "带扩大头的桩",
            "pile with bulbs",
            "under-reamed pile",
            "underreamed pile",
            "bulb pile",
            "belled pile",
            "expansive soil",
            "black cotton soil",
            "uplift capacity",
            "compaction pile",
            "bored pile",
            "IS 2911",
            "扩孔桩",
            "多支盘桩",
            "扩大头桩",
            "膨胀土",
            "抗拔",
            "印度规范",
            "挤密扩孔桩",
        ),
        inputs=(
            Param("soil", "Soil around the pile.", kind="choice", choices=("clay", "sand")),
            positive("stem_diameter", "Diameter of the stem.", "m", "D"),
            positive("bulb_diameter", "Diameter of the bulbs.", "m", "D_u"),
            Param("bulb_count", "Number of bulbs.", unit="1", symbol="n", whole=True, hard_min=1.0),
            positive("pile_length", "Depth of the tip below the ground.", "m", "d_f"),
            positive("first_bulb_depth", "Depth of the middle of the first bulb below the ground.", "m", "d_1"),
            positive(
                "bulb_spacing", "Distance between the middles of the bulbs, for more than one bulb.", "m", "s_b", False
            ),
            not_negative("cohesion_tip", "clay: undrained cohesion around the tip.", "kPa", "C_p", False),
            not_negative("cohesion_bulbs", "clay: mean cohesion around the bulbs.", "kPa", "C_b", False),
            not_negative("cohesion_stem", "clay: mean cohesion along the stem.", "kPa", "C_a", False),
            Param(
                "friction_angle",
                "sand: angle of internal friction of the soil before the pile is made.",
                unit="deg",
                symbol="φ",
                required=False,
                hard_min=0.0,
                hard_max=50.0,
            ),
            positive(
                "unit_weight",
                "sand: mean unit weight of the soil, submerged below the water table.",
                "kN/m**3",
                "γ",
                False,
            ),
            Param(
                "compaction_pile",
                "sand: yes if the concrete is rammed so that it presses the sand (bored compaction pile).",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the ordinary bored pile has the lower capacity",
            ),
            positive(
                "safety_factor",
                "Safety factor in compression. Without it the values of the standard are used: 2.5, and 2.25 for a compaction pile with a bulb of two stem diameters.",
                "1",
                "F_c",
                False,
            ),
            positive(
                "uplift_safety_factor",
                "Safety factor in uplift.",
                "1",
                "F_u",
                default=3.0,
                default_reason="IS 2911 (Part III):1980, 5.2.3.1 f)",
            ),
            positive("load", "Working load in compression, for a check.", "kN", "P", False),
            positive("uplift_load", "Working load in uplift, for a check.", "kN", "T", False),
        ),
        outputs=(
            Output("safe_load", "Safe load in compression.", "kN", "P_s"),
            Output("safe_uplift", "Safe load in uplift, without the weight of the pile.", "kN", "T_s"),
            Output("ultimate_load", "Ultimate load in compression.", "kN", "Q_u"),
            Output("ultimate_uplift", "Ultimate load in uplift.", "kN", "T_u"),
            Output("utilization", "Load over the safe load.", "percent", "η"),
            Output("uplift_utilization", "Uplift over the safe uplift.", "percent", "η_u"),
            Output("tip_part", "Part of the tip.", "kN", "Q_p"),
            Output("bulb_part", "Bearing of the bulbs.", "kN", "Q_b"),
            Output("bulb_shaft", "clay: friction on the cylinder around the bulbs.", "kN", "Q_c"),
            Output("stem_part", "Friction of the stem.", "kN", "Q_f"),
            Output("last_bulb_depth", "Depth of the lowest bulb.", "m", "d_n"),
            Output("used_safety_factor", "Safety factor used in compression.", "1", "F"),
            Output("used_angle", "sand: friction angle in the formulas.", "deg", "φ_1"),
            Output("n_q", "sand: factor for the depth.", "1", "N_q"),
            Output("n_gamma", "sand: factor for the width.", "1", "N_γ"),
        ),
        formulas=(
            "A_p = π·D²/4, A_a = π·(D_u² − D²)/4, d_n = d_1 + (n − 1)·s_b",
            "clay: Q_p = 9·C_p·A_p, Q_b = 9·C_b·A_a, Q_c = C_b·π·D_u·(d_n − d_1), Q_f = 0.5·C_a·π·D·(d_f − d_n + d_1)",
            "sand: Q_p = A_p·γ·(0.5·D·N_γ + d_f·N_q), Q_b = A_a·γ·(0.5·D_u·n·N_γ + N_q·Σd_r)",
            "sand: Q_f = 0.5·π·D·γ·K·tan φ_1·(d_1² + d_f² − d_n²), K = 1.75",
            "compaction pile: φ_1 = (φ + 40°)/2, K = 3; otherwise φ_1 = φ",
            "Q_u = Q_p + Q_b + Q_c + Q_f, T_u = Q_b + Q_c + Q_f",
            "P_s = Q_u/F, T_s = T_u/F_u",
        ),
        assumptions=(
            "The angle of wall friction equals the angle of friction of the soil.",
            "The stem carries friction above the first and below the last bulb; the soil between the bulbs moves with them.",
            "N_γ = 2·(N_q0 + 1)·tan φ_1 with N_q0 after Prandtl and Reissner, the formula behind the table of IS 6403.",
        ),
        limitations=(
            SCOPE,
            "N_q is read from Figure 2 of the standard, within about 3 %.",
            "The standard notes that the N_q of the chart can overestimate the tip of bored piles, up to about twice. Load tests decide.",
            "In expansive soil the friction in the upper zone that dries out should be left out: give a smaller cohesion for the stem.",
            "The safe load is also limited by the concrete section.",
            "The tables of safe loads in Appendix B of the standard are not included.",
        ),
        sources=(is2911_3("5.2.3.1 and Figure 2", "Formulas for clay and sand, compaction piles and safety factors."),),
        related=(
            "mechanical/C-6404",
            "mechanical/C-6303",
            "mechanical/C-6504",
        ),
        formula=_formula,
    )
)
