"""mechanical/C-6504 — Short pile in frozen or swelling soil: uplift (JGJ 94)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj94, not_negative, positive

CALC_ID = "mechanical/C-6504"
SCOPE = "Follows JGJ 94-2008, with GB 55003-2021 where it replaces it. Regional codes may set other values."
# Table 5.4.7-2, kPa, for the frost heave classes weak, heaving, strong, very strong
FROST = {
    "clay_silt": {
        "weak": (30.0, 60.0),
        "heaving": (60.0, 80.0),
        "strong": (80.0, 120.0),
        "very_strong": (120.0, 150.0),
    },
    "sand_gravel": {"weak": (0.0, 10.0), "heaving": (20.0, 30.0), "strong": (40.0, 80.0), "very_strong": (90.0, 200.0)},
}


def _formula(v, ctx):
    u, load, own = math.pi * v["diameter"], v["permanent_load"], v["pile_weight"]
    single, group, block = v["uplift_single"], v["uplift_group"], v["block_weight"]
    if (group is None) != (block is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the check of the group needs uplift_group and block_weight.",
            hint="Give both or none.",
        )
    result = {}
    if v["cause"] == "frost":
        depth, stress = v["frost_depth"], v["frost_stress"]
        if depth is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: frost needs frost_depth.",
                hint="Take the seasonal frost depth from the climate data or the soil report.",
            )
        if stress is None:
            if v["soil"] is None or v["heave_class"] is None:
                raise CalcError(
                    "missing_input",
                    f"{CALC_ID}: frost needs frost_stress, or soil and heave_class.",
                    hint="With soil and heave_class the upper value of the table is used.",
                )
            stress = FROST[v["soil"]][v["heave_class"]][1]
        stress *= v["surface_factor"]
        eta = 1.0 if depth <= 2.0 * (1.0 + 1e-9) else 0.9 if depth <= 3.0 * (1.0 + 1e-9) else 0.8
        lift = eta * stress * u * depth
        result = {"frost_factor": eta, "used_stress": stress}
    else:
        rows = v["swelling_layers"]
        if not rows:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: swelling needs swelling_layers.",
                hint="Give thickness and swelling friction of each layer in the zone that gets wet and dry.",
            )
        lift = u * sum(r["thickness"] * r["swelling_stress"] for r in rows)
    hold = single / 2.0 + load + own
    use = 100.0 * lift / hold
    result |= {
        "uplift_force": lift,
        "single_resistance": hold,
        "single_utilization": use,
        "least_uplift_single": max(2.0 * (lift - load - own), 0.0),
    }
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "pile_lifts",
            f"The single pile lifts: {lift:.4g} kN against {hold:.4g} kN. Use a longer pile, or keep the soil off the shaft in the upper zone.",
        )
    if group is not None:
        both = group / 2.0 + load + block
        result |= {"group_resistance": both, "group_utilization": 100.0 * lift / both}
        if lift > both * (1.0 + 1e-9):
            ctx.warn("group_lifts", f"The group lifts: {lift:.4g} kN against {both:.4g} kN for each pile.")
    result["utilization"] = max(use, result.get("group_utilization", 0.0))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Short pile in frozen or swelling soil: uplift (JGJ 94)",
        version="1.0.0",
        summary="Checks a light loaded pile against frost heave of the soil in winter, or against swelling soil that gets wet, for a single pile and for the group, to JGJ 94-2008, 5.4.7 and 5.4.8.",
        keywords=(
            "把桩拔起来",
            "冻胀拔桩",
            "frost pulls a pile out of the ground",
            "frost heave",
            "frost jacking",
            "swelling soil",
            "expansive soil",
            "short pile",
            "uplift",
            "adfreeze",
            "seasonal frost",
            "light building",
            "冻胀",
            "切向冻胀力",
            "抗冻拔",
            "季节性冻土",
            "膨胀土",
            "胀切力",
            "短桩",
            "抗拔稳定",
            "JGJ 94",
        ),
        inputs=(
            Param(
                "cause",
                "frost: the frozen soil grips the pile and heaves. swelling: clay swells when it gets wet.",
                kind="choice",
                choices=("frost", "swelling"),
            ),
            positive("diameter", "Diameter of the pile in the upper zone.", "m", "d"),
            not_negative(
                "permanent_load", "Permanent load on the pile from the building, characteristic value.", "kN", "N_G"
            ),
            not_negative("pile_weight", "Weight of the pile, buoyant below the water table.", "kN", "G_p"),
            not_negative(
                "uplift_single",
                "Characteristic uplift resistance of the single pile below the frozen or swelling zone (C-6503).",
                "kN",
                "T_uk",
            ),
            not_negative(
                "uplift_group",
                "The same for a pile in the group, when the soil block between the piles comes out.",
                "kN",
                "T_gk",
                False,
            ),
            not_negative(
                "block_weight", "Weight of the block of soil and piles over the number of piles.", "kN", "G_gp", False
            ),
            positive("frost_depth", "frost: seasonal frost depth.", "m", "z_0", False),
            positive(
                "frost_stress", "frost: frost friction on the pile from tests or the report.", "kPa", "q_f", False
            ),
            Param(
                "soil",
                "frost, without frost_stress: kind of soil. sand_gravel: with more than 15 % of particles below 0.075 mm.",
                kind="choice",
                choices=("clay_silt", "sand_gravel"),
                required=False,
            ),
            Param(
                "heave_class",
                "frost, without frost_stress: class of frost heave of the soil.",
                kind="choice",
                choices=("weak", "heaving", "strong", "very_strong"),
                required=False,
            ),
            Param(
                "surface_factor",
                "frost: factor for the surface. 1 for precast piles, 1.1 to 1.3 for bored piles with a rough surface.",
                unit="1",
                symbol="k_s",
                hard_min=1.0,
                hard_max=1.3,
                default=1.3,
                default_reason="the largest value of the standard is on the safe side",
            ),
            Param(
                "swelling_layers",
                "swelling: layers in the zone where the water content changes.",
                kind="table",
                min_rows=0,
                max_rows=20,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Length of the pile in the layer.",
                        unit="m",
                        symbol="l_ei",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "swelling_stress",
                        "Characteristic swelling friction from a soaked load test.",
                        unit="kPa",
                        symbol="q_ei",
                        hard_min=0.0,
                    ),
                ),
            ),
        ),
        outputs=(
            Output("utilization", "Larger of the two checks.", "percent", "η"),
            Output("uplift_force", "Force that lifts the pile.", "kN", "F_u"),
            Output("single_resistance", "Resistance of the single pile.", "kN", "R_u"),
            Output("single_utilization", "Force over the resistance of the single pile.", "percent", "η_u"),
            Output("group_resistance", "Resistance of a pile in the group.", "kN", "R_g"),
            Output("group_utilization", "Force over the resistance in the group.", "percent", "η_g"),
            Output(
                "least_uplift_single", "Characteristic uplift resistance that the single pile needs.", "kN", "T_min"
            ),
            Output("frost_factor", "Factor for the frost depth.", "1", "η_f"),
            Output("used_stress", "Frost friction in the formula.", "kPa", "q_fs"),
        ),
        formulas=(
            "frost: F_u = η_f·q_fs·π·d·z_0, q_fs = k_s·q_f",
            "swelling: F_u = π·d·Σ(q_ei·l_ei)",
            "η_f = 1.0 for z_0 ≤ 2 m, 0.9 for z_0 ≤ 3 m, 0.8 above",
            "R_u = T_uk/2 + N_G + G_p, R_g = T_gk/2 + N_G + G_gp",
            "T_min = 2·(F_u − N_G − G_p) ≥ 0",
        ),
        assumptions=(
            "The frozen or swelling soil slips along the whole pile in the upper zone.",
            "The uplift resistance comes only from the soil below that zone.",
        ),
        limitations=(
            SCOPE,
            "Without frost_stress the upper end of the range in Table 5.4.7-2 is used.",
            "Table values do not hold for soil with more than 0.5 % of salt.",
            "GB 55003-2021, 5.2.7, asks for uplift load tests of piles that work in uplift.",
            "The pile also needs steel for the tension, see C-6805.",
            "Frost below a cap or beam that lies on the ground is not included; the standard asks for a gap there.",
        ),
        sources=(jgj94("5.4.7 and 5.4.8, Tables 5.4.7-1 and 5.4.7-2", "Check against frost heave and swelling."),),
        related=(
            "mechanical/C-6503",
            "mechanical/C-6805",
            "mechanical/C-9205",
        ),
        formula=_formula,
    )
)
