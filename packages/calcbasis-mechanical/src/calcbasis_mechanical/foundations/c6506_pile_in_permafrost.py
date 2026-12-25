"""mechanical/C-6506 — Pile in permafrost: vertical capacity (JGJ 118)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj118, not_negative, positive

CALC_ID = "mechanical/C-6506"
SCOPE = "Follows JGJ 118-2011, 7.3.5. A static load test on the site decides."


def _formula(v, ctx):
    around, area = v["perimeter"], v["tip_area"]
    frozen = around * sum(r["thickness"] * r["adfreeze_strength"] for r in v["frozen_layers"])
    rows = v["thawed_layers"] or ()
    thawed = around * sum(r["thickness"] * r["side_resistance"] for r in rows)
    tip = area * v["tip_resistance"]
    capacity = frozen + thawed + tip
    if capacity <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the thawing soil pulls the pile down with more than it can carry.",
            hint="Make the pile longer in the frozen soil.",
        )
    result = {
        "capacity": capacity,
        "frozen_part": frozen,
        "thawed_part": thawed,
        "tip_part": tip,
        "frozen_length": sum(r["thickness"] for r in v["frozen_layers"]),
    }
    if thawed < 0.0:
        ctx.warn("pulled_down", f"The thawing soil pulls the pile down with {-thawed:.4g} kN.")
    load = v["load"]
    if load is not None:
        use = 100.0 * load / capacity
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("overloaded", f"The load is {use:.4g} % of the capacity.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pile in permafrost: vertical capacity (JGJ 118)",
        version="1.0.0",
        summary="Characteristic capacity of a pile in permanently frozen ground from the adfreeze strength, the tip resistance and the soil that thaws in summer, which can also pull the pile down, to JGJ 118-2011, 7.3.5.",
        keywords=(
            "冻土里的桩",
            "冻土桩承载力",
            "pile in frozen ground",
            "permafrost pile",
            "adfreeze strength",
            "frozen ground",
            "active layer",
            "negative friction",
            "pile capacity",
            "cold region",
            "thaw",
            "多年冻土",
            "冻土桩",
            "冻结强度",
            "季节融化层",
            "单桩竖向承载力",
            "负摩阻力",
            "钻孔插入桩",
            "冻土地基",
            "JGJ 118",
        ),
        inputs=(
            positive(
                "perimeter",
                "Perimeter of the pile. For a pile set in a drilled hole the standard takes the pile body.",
                "m",
                "U_p",
            ),
            positive("tip_area", "Area of the tip.", "m**2", "A_p"),
            Param(
                "frozen_layers",
                "Permanently frozen layers along the pile, at the temperature of the calculation.",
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
                        "adfreeze_strength",
                        "Characteristic adfreeze strength (Annex A of the standard, by soil and temperature).",
                        unit="kPa",
                        symbol="f_cia",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "thawed_layers",
                "Layers that thaw in summer.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Length of the pile in the layer.",
                        unit="m",
                        symbol="l_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "side_resistance",
                        "Characteristic side resistance. Negative if the soil heaves strongly and pulls the pile down when it thaws; −10 kPa without other data.",
                        unit="kPa",
                        symbol="q_sja",
                    ),
                ),
            ),
            not_negative(
                "tip_resistance", "Characteristic tip resistance of the frozen soil (Annex A).", "kPa", "q_fpa"
            ),
            positive("load", "Load on the pile, characteristic value.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity of the pile.", "kN", "R_a"),
            Output("frozen_part", "Part from the frozen layers.", "kN", "R_f"),
            Output("thawed_part", "Part from the layers that thaw. Negative when they pull down.", "kN", "R_t"),
            Output("tip_part", "Part from the tip.", "kN", "R_p"),
            Output("frozen_length", "Length in frozen soil.", "m", "l_f"),
            Output("utilization", "Load over capacity.", "percent", "η"),
        ),
        formulas=("R_a = q_fpa·A_p + U_p·(Σ f_cia·l_i + Σ q_sja·l_j)",),
        assumptions=(
            "The ground below the summer layer stays frozen during the life of the building.",
            "Adfreeze strength and tip resistance belong to the warmest temperature along the pile (Annex D of the standard).",
        ),
        limitations=(
            SCOPE,
            "Frost heave in winter pulls the pile up. Check that with C-6504 and the rules for frozen ground.",
            "A warmer ground lowers the strength a lot, so check the temperature with climate change in mind.",
            "The strengths are not filled in here. They depend on soil, ice content and temperature.",
        ),
        sources=(jgj118("7.3.5", "Capacity of a pile in permafrost."),),
        related=(
            "mechanical/C-6504",
            "mechanical/C-9206",
            "mechanical/C-6101",
        ),
        formula=_formula,
    )
)
