"""mechanical/C-8201 — Frame foundation of a turbine or compressor: when no vibration analysis is needed (GB 50040)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50040, positive
from ._machine import SCOPE

CALC_ID = "mechanical/C-8201"


def _formula(v, ctx):
    result, checks = {}, []
    if v["machine"] == "turbine_generator":
        middle, edge = v["middle_points"], v["edge_points"]
        power, speed = v["power"], v["speed"]
        if not middle or not edge or power is None or speed is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a turbine generator needs speed, power, middle_points and edge_points.",
                hint="Give the weights at the points of the middle frames and longitudinal beams, and of the edge frames.",
            )
        worst = 0.0
        for rows, factor, name in ((middle, 6.0, "middle"), (edge, 10.0, "edge")):
            least = min(r["total_weight"] / r["rotor_weight"] for r in rows)
            result[f"{name}_ratio"] = least
            worst = max(worst, 100.0 * factor / least)
        result["weight_utilization"] = worst
        checks = [worst <= 100.0 * (1.0 + 1e-9), abs(speed - 3000.0) < 1.0, power <= 125.0 * (1.0 + 1e-9)]
        if speed >= 3000.0 * (1.0 - 1e-9) and power <= 125.0 * (1.0 + 1e-9):
            rotors = sum(r["rotor_weight"] for r in (*middle, *edge))
            big = max(r["rotor_weight"] for r in (*middle, *edge))
            up, along = (10.0, 2.0) if power <= 25.0 * (1.0 + 1e-9) else (6.0, 1.0)
            result |= {"vertical_factor": up, "largest_vertical_load": up * big, "horizontal_load": along * rotors}
    else:
        force = v["total_force"]
        if force is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a compressor needs total_force.",
                hint="Sum of the vibration forces of the machine set.",
            )
        result["force_utilization"] = 100.0 * force / 20.0
        checks = [force < 20.0 * (1.0 - 1e-9), v["special_limits"] == "no"]
        sizes = (
            "slab_length",
            "slab_thickness",
            "column_width",
            "column_depth",
            "column_clear_height",
            "deck_thickness",
            "deck_clear_span",
        )
        lacking = [s for s in sizes if v[s] is None]
        if lacking:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a compressor also needs {', '.join(lacking)}.",
                hint="The analysis may be left out only when the sizes follow 4.2.12.",
            )
        need = {
            "slab": max(v["slab_length"] / 12.0, v["column_depth"], v["deck_thickness"]),
            "column": max(v["column_clear_height"] / 10.0, 0.45),
            "deck": max(v["deck_clear_span"] / 5.0, 0.8),
        }
        has = {
            "slab": v["slab_thickness"],
            "column": min(v["column_width"], v["column_depth"]),
            "deck": v["deck_thickness"],
        }
        for k, x in need.items():
            result[f"least_{k}"] = x
            result[f"{k}_utilization"] = 100.0 * x / has[k]
            fine = has[k] >= x * (1.0 - 1e-9)
            checks.append(fine)
            if not fine:
                ctx.warn(f"small_{k}", f"The {k} measures {has[k]:.3g} m, but 4.2.12 asks for {x:.3g} m.")
    free = all(checks)
    if not free:
        ctx.warn("analysis_needed", "The conditions are not met: calculate the vibration, for example with C-8203.")
    return {"analysis_needed": 0.0 if free else 1.0} | result


register(
    Calculation(
        id=CALC_ID,
        name="Frame foundation of a turbine or compressor: when no vibration analysis is needed (GB 50040)",
        version="1.0.0",
        summary="Checks whether the frame foundation of a turbine generator or a rotary compressor may go without a vibration analysis, with the equivalent loads for that case and the rules for its sizes, to GB 50040-2020, 4.1.3, 4.1.18, 4.2.6 and 4.2.12.",
        keywords=(
            "汽轮机基础要不要做振动计算",
            "不做振动计算的条件",
            "frame foundation",
            "turbine foundation",
            "compressor foundation",
            "no dynamic analysis",
            "table-top foundation",
            "equivalent static load",
            "rotor weight",
            "GB 50040",
            "框架式基础",
            "汽轮发电机组基础",
            "可不进行动力计算",
            "当量荷载",
            "旋转式压缩机基础",
            "基础尺寸要求",
            "转子重力",
        ),
        inputs=(
            Param("machine", "Machine on the frame.", kind="choice", choices=("turbine_generator", "compressor")),
            positive("speed", "Turbine: speed of the machine.", "rpm", "n", False),
            positive("power", "Turbine: power of the set.", "MW", "P", False),
            Param(
                "middle_points",
                "Turbine: points of the middle frames and longitudinal beams. Rows for each point with rotor weight.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "total_weight",
                        "Total weight that comes together at the point: beam, column head and machine.",
                        unit="kN",
                        symbol="G_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "rotor_weight",
                        "Weight of the rotor at the point.",
                        unit="kN",
                        symbol="G_gi",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "edge_points",
                "Turbine: points of the edge frames. Rows for each point with rotor weight.",
                kind="table",
                min_rows=1,
                max_rows=60,
                required=False,
                fields=(
                    Param(
                        "total_weight",
                        "Total weight that comes together at the point: beam, column head and machine.",
                        unit="kN",
                        symbol="G_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "rotor_weight",
                        "Weight of the rotor at the point.",
                        unit="kN",
                        symbol="G_gi",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "total_force",
                "Compressor: sum of the vibration forces of the set.",
                unit="kN",
                symbol="F_v",
                hard_min=0.0,
                required=False,
            ),
            Param(
                "special_limits",
                "Compressor: do the machine or the plant ask for special limits of vibration?",
                kind="choice",
                choices=("no", "yes"),
                default="yes",
                default_reason="an analysis is then needed",
            ),
            positive("slab_length", "Length of the base slab.", "m", "L_s", False),
            positive("slab_thickness", "Thickness of the base slab.", "m", "h_s", False),
            positive("column_width", "Width of the columns.", "m", "b_c", False),
            positive("column_depth", "Depth of the columns.", "m", "h_c", False),
            positive("column_clear_height", "Clear height of the columns.", "m", "H_c", False),
            positive("deck_thickness", "Thickness of the top slab.", "m", "h_t", False),
            positive("deck_clear_span", "Clear span of the top slab.", "m", "l_t", False),
        ),
        outputs=(
            Output("analysis_needed", "0: no vibration analysis is needed. 1: it is needed.", "1", "c"),
            Output("middle_ratio", "Smallest ratio of weights at the middle points.", "1", "r_mid"),
            Output("edge_ratio", "Smallest ratio of weights at the edge points.", "1", "r_edge"),
            Output("weight_utilization", "Needed ratio over the ratio, worst point.", "percent", "η_G"),
            Output("vertical_factor", "Factor on the rotor weight for the vertical equivalent load.", "1", "k_z"),
            Output("largest_vertical_load", "Largest vertical equivalent load at a point.", "kN", "F_zi"),
            Output("horizontal_load", "Total horizontal equivalent load, in each direction on its own.", "kN", "F_x"),
            Output("force_utilization", "Vibration force over 20 kN.", "percent", "η_F"),
            Output("least_slab", "Least thickness of the base slab.", "m", "h_s1"),
            Output("least_column", "Least width of the columns.", "m", "b_c1"),
            Output("least_deck", "Least thickness of the top slab.", "m", "h_t1"),
            Output("slab_utilization", "Least over chosen thickness of the slab.", "percent", "η_s"),
            Output("column_utilization", "Least over chosen width of the columns.", "percent", "η_c"),
            Output("deck_utilization", "Least over chosen thickness of the top slab.", "percent", "η_t"),
        ),
        formulas=(
            "turbine: n = 3000 r/min, P ≤ 125 MW, G_i ≥ 6·G_gi middle points, G_i ≥ 10·G_gi edge points",
            "P ≤ 25 MW: F_zi = 10·G_gi, F_x = 2·ΣG_gi",
            "25 MW < P ≤ 125 MW: F_zi = 6·G_gi, F_x = ΣG_gi",
            "compressor: F_v < 20 kN and the sizes below",
            "h_s1 = max(L_s/12, h_c, h_t)",
            "b_c1 = max(H_c/10, 0.45 m)",
            "h_t1 = max(l_t/5, 0.8 m)",
        ),
        assumptions=(
            "The foundation is a frame in space made of cross frames and longitudinal beams.",
            "Of the ranges 1/12 to 1/10 for the slab and 1/5 to 1/4 for the top slab the lower ends are checked.",
        ),
        limitations=(
            SCOPE,
            "The equivalent loads are only for the strength of the frame. Combine them with C-8206.",
            "4.1.18 allows the equivalent loads from 3000 r/min on, 4.1.3 waives the analysis only at 3000 r/min.",
            "The standard also limits the column slenderness, the overhang (1.5 m) and the reinforcement.",
        ),
        sources=(
            gb50040(
                "4.1.3, 4.1.18, 4.2.6 and 4.2.12",
                "Conditions, equivalent loads and sizes for frames without vibration analysis.",
            ),
        ),
        related=(
            "mechanical/C-8107",
            "mechanical/C-8203",
            "mechanical/C-8204",
            "mechanical/C-8206",
        ),
        formula=_formula,
    )
)
