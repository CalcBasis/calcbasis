"""mechanical/C-6112 — Composite piles: core in cement soil, pipe pile in cement soil, pile with a rammed base (JGJ/T 327, 330, 135)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import jgj135, jgj327, jgj330, not_negative, positive

CALC_ID = "mechanical/C-6112"
SCOPE = "For the first design only. The three standards ask for static load tests of the piles."


def _need(v, names, what):
    lacking = [n for n in names if v[n] is None]
    if lacking:
        raise CalcError(
            "missing_input", f"{CALC_ID}: {what} needs {', '.join(lacking)}.", hint="See the choice for method."
        )


def _formula(v, ctx):
    method = v["method"]
    if method == "rammed_base":
        _need(v, ("ground_capacity", "equivalent_area"), "a pile with a rammed base")
        capacity = v["ground_capacity"] * v["equivalent_area"]
        result = {"capacity": capacity}
    else:
        _need(
            v,
            ("column_diameter", "core_perimeter", "core_length", "layers", "cement_soil_strength"),
            "a composite pile",
        )
        big, core = v["column_diameter"], v["core_perimeter"]
        area = math.pi * big**2 / 4.0
        if core >= math.pi * big:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the core does not fit into the column.",
                hint="core_perimeter must be smaller than the perimeter of the column.",
            )
        column = sum(r["thickness"] for r in v["layers"])
        inside = min(v["core_length"], column)
        below = v["core_length"] - column
        outer = math.pi * big * sum(r["thickness"] * r["side_resistance"] * r["factor"] for r in v["layers"])
        share = v["interface_factor"]
        if share is None:
            share = 0.04 if method == "stiff_core" else 0.33 * 0.16
        bond = 1000.0 * share * v["cement_soil_strength"]
        inner = core * bond * inside
        if method == "stiff_core":
            tail = 0.0
            if below > 1e-6:
                rows = v["layers_below"]
                if not rows or abs(sum(r["thickness"] for r in rows) - below) > 1e-3 * v["core_length"]:
                    raise CalcError(
                        "invalid_value",
                        f"{CALC_ID}: the core goes {below:.4g} m below the cement soil. layers_below must cover this length.",
                        hint="One row for each layer from the end of the column to the tip of the core.",
                    )
                tail = core * sum(r["thickness"] * r["side_resistance"] for r in rows)
            _need(v, ("core_area", "core_tip_resistance"), "a stiff core")
            tip = v["core_tip_resistance"] * v["core_area"]
            by_core = inner + tail + tip
            if below > 1e-6:
                by_soil = outer + tail + tip
            else:
                _need(v, ("column_tip_resistance",), "a core that ends inside the column")
                by_soil = outer + v["tip_factor"] * v["column_tip_resistance"] * area
        else:
            _need(v, ("column_tip_resistance",), "a pipe pile in cement soil")
            if below > 1e-6:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: the pipe pile ends below the cement soil.",
                    hint="Use stiff_core with characteristic values for this pile.",
                )
            by_soil = (outer + v["column_tip_resistance"] * area) / 2.0
            by_core = inner / 2.0
        capacity = min(by_core, by_soil)
        result = {"capacity": capacity, "core_capacity": by_core, "soil_capacity": by_soil, "interface_strength": bond}
        if by_core < by_soil:
            ctx.warn(
                "core_slips",
                "The core slips in the cement soil before the soil around the column fails. A stronger cement soil or a longer core helps.",
            )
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
        name="Composite piles: core in cement soil, pipe pile in cement soil, pile with a rammed base (JGJ/T 327, 330, 135)",
        version="1.0.0",
        summary="Characteristic capacity of a concrete or steel core in a cement-soil column, of a pipe pile in a cement-soil column, and of a pile with a rammed bearing base, to JGJ/T 327-2014, JGJ/T 330-2014 and JGJ/T 135-2018.",
        keywords=(
            "水泥土桩里插混凝土芯",
            "水泥土插芯",
            "concrete pile inside a cement soil column",
            "composite pile",
            "stiffened deep cement mixing",
            "SDCM pile",
            "cement soil column",
            "concrete core pile",
            "pipe pile in cement soil",
            "rammed base pile",
            "interface strength",
            "劲性复合桩",
            "水泥土复合管桩",
            "载体桩",
            "柔刚复合桩",
            "内芯",
            "外芯",
            "水泥土桩",
            "复合桩承载力",
            "三击贯入度",
            "等效计算面积",
            "JGJ/T 327",
            "JGJ/T 330",
            "JGJ/T 135",
        ),
        inputs=(
            Param(
                "method",
                "Kind of pile. stiff_core: concrete or steel core in a cement-soil column (JGJ/T 327), resistances are characteristic values. pipe_in_cement_soil: pipe pile in a cement-soil column (JGJ/T 330), resistances are ultimate values. rammed_base: pile with a rammed bearing base (JGJ/T 135).",
                kind="choice",
                choices=("stiff_core", "pipe_in_cement_soil", "rammed_base"),
            ),
            positive("column_diameter", "Diameter of the cement-soil column.", "m", "D", False),
            positive("core_perimeter", "Perimeter of the core or pipe pile.", "m", "u_c", False),
            positive("core_area", "Tip area of the core.", "m**2", "A_c", False),
            positive("core_length", "Length of the core from the top of the column.", "m", "l_c", False),
            Param(
                "layers",
                "Soil layers along the cement-soil column. factor raises the side resistance where the core is inside (Table 4.3.2-2); it is 1 below the core.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Length in the layer.",
                        unit="m",
                        symbol="l_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "side_resistance",
                        "Side resistance: characteristic for stiff_core, ultimate for pipe_in_cement_soil.",
                        unit="kPa",
                        symbol="q_si",
                        hard_min=0.0,
                    ),
                    Param(
                        "factor",
                        "Factor on the side resistance.",
                        unit="1",
                        symbol="ξ_si",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "layers_below",
                "Soil layers from the end of the column to the tip of a longer core.",
                kind="table",
                min_rows=1,
                max_rows=40,
                required=False,
                fields=(
                    Param(
                        "thickness",
                        "Length in the layer.",
                        unit="m",
                        symbol="l_j",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "side_resistance",
                        "Characteristic side resistance of the core.",
                        unit="kPa",
                        symbol="q_sj",
                        hard_min=0.0,
                    ),
                ),
            ),
            positive(
                "cement_soil_strength", "Cube strength of the cement soil, 90 days for JGJ/T 327.", "MPa", "f_cu", False
            ),
            Param(
                "interface_factor",
                "Side resistance between core and cement soil over the cube strength. JGJ/T 327 has 0.04 to 0.08. Without it 0.04 is used for stiff_core and 0.33·0.16 for pipe_in_cement_soil.",
                unit="1",
                symbol="k_c",
                hard_min=0.03,
                hard_max=0.08,
                required=False,
            ),
            not_negative(
                "core_tip_resistance",
                "Characteristic resistance below the tip of the core. For a core that ends in the cement soil JGJ/T 327 has 2000 to 3000 kPa.",
                "kPa",
                "q_cp",
                False,
            ),
            not_negative(
                "column_tip_resistance",
                "Resistance of the soil below the column: characteristic for stiff_core, ultimate for pipe_in_cement_soil.",
                "kPa",
                "q_pa",
                False,
            ),
            Param(
                "tip_factor",
                "α·ξ_p, factor on the soil below the column, for stiff_core.",
                unit="1",
                symbol="α_p",
                hard_min=0.5,
                hard_max=3.0,
                default=1.0,
                default_reason="below the product of the two tables, on the safe side",
            ),
            positive(
                "ground_capacity",
                "Bearing capacity of the ground below the rammed base, with the depth but not the width correction.",
                "kPa",
                "f_a",
                False,
            ),
            positive(
                "equivalent_area",
                "Equivalent area of the rammed base (JGJ/T 135, Table 4.2.3, by soil and penetration of the last three blows).",
                "m**2",
                "A_e",
                False,
            ),
            positive("load", "Load on the pile, characteristic value.", "kN", "N_k", False),
        ),
        outputs=(
            Output("capacity", "Characteristic capacity of the pile.", "kN", "R_a"),
            Output("core_capacity", "Capacity when the core slips in the cement soil.", "kN", "R_c"),
            Output("soil_capacity", "Capacity when the soil around the column fails.", "kN", "R_s"),
            Output("interface_strength", "Side resistance between core and cement soil.", "kPa", "q_c"),
            Output("utilization", "Load over capacity.", "percent", "η"),
        ),
        formulas=(
            "q_c = k_c·f_cu",
            "stiff core: R_c = u_c·q_c·l_c + u_c·Σ q_sj·l_j + q_cp·A_c",
            "core inside the column: R_s = π·D·Σ ξ_si·q_si·l_i + α_p·q_pa·π·D²/4",
            "longer core: R_s = π·D·Σ ξ_si·q_si·l_i + u_c·Σ q_sj·l_j + q_cp·A_c",
            "pipe pile: R_c = u_c·q_c·l_c/2, R_s = (π·D·Σ ξ_si·q_si·l_i + q_pa·π·D²/4)/2",
            "R_a = min(R_c, R_s)",
            "rammed base: R_a = f_a·A_e",
        ),
        assumptions=(
            "The column is round and the core stands in its middle.",
            "For a pipe pile the ultimate side resistance is 1.5 to 1.6 times that of a bored pile with slurry (JGJ 94); give it as side_resistance or as factor.",
            "The rammed base holds for piles shorter than 30 m without liquefiable soil.",
        ),
        limitations=(
            SCOPE,
            "The strength of the pile body, the group and the settlement are separate checks.",
            "For uplift use the rules of the standards with their own factors.",
            "A sand column around the core has only the core formula and needs its own values.",
        ),
        sources=(
            jgj327("4.3.2", "Core in a cement-soil column."),
            jgj330("4.3.5", "Pipe pile in a cement-soil column."),
            jgj135("4.2.3", "Pile with a rammed base."),
        ),
        related=(
            "mechanical/C-6101",
            "mechanical/C-6801",
            "mechanical/C-6111",
        ),
        formula=_formula,
    )
)
