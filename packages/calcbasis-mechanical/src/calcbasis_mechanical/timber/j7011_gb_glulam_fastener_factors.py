"""mechanical/J-7011 — adjusted capacity of fasteners in glulam (GB/T 50708)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GLU_SCOPE, GROUP_SIDE, HOT, MOIST, gb50708, gb_group_factor, group_outside, missing, wrong

CALC_ID = "mechanical/J-7011"


_CASE = {"ordinary": 1.0, "permanent": 0.65, "construction": 1.2}  # Table 4.2.1-3
_LIFE = {"25": 1.05, "50": 1.0, "100": 0.9}  # Table 4.2.1-4


def _formula(v, ctx):
    kind, pulled = v["fastener"], v["action"] == "withdrawal"
    n, rows, plate = int(v["in_row"]), int(v["rows"]), v["fastener"] == "shear_plate"
    if pulled and kind != "lag_screw":
        raise wrong(CALC_ID, "only lag screws have a value for withdrawal.", "Use action lateral.")
    end = 1.0
    if v["end_grain"] == "yes":
        if plate:
            raise wrong(CALC_ID, "shear plates in end grain have a rule of their own.", "Use mechanical/J-7012.")
        end = 0.75 if pulled else 0.67
    free = not plate and (n * rows == 1 or rows == 1 or v["separate_plates"] == "yes")
    service = _CASE[v["load_case"]]
    service *= 0.8 if v["moist"] == "yes" and not free else 1.0
    service *= 0.8 if v["hot"] == "yes" else 1.0
    service *= 0.9 if v["outdoor_structure"] == "yes" else 1.0
    group = 1.0
    if n > 1 and not pulled:
        main, side, steel = v["main_area"], v["side_area"], v["side_material"] == "steel"
        if main is None or side is None:
            raise missing(CALC_ID, "a row needs main_area and side_area.", "Give the gross areas of the members.")
        group = gb_group_factor(n, main, side, steel, plate)
        if group_outside(n, main, side, steel):
            ctx.warn("outside_table", "The row lies outside the tables of Annex F; the equation behind them goes on.")
    value = service * _LIFE[v["design_life"]] * end * group * v["reference"]
    total = value * n * rows
    if v["force"] > total * (1.0 + 1e-9):
        ctx.warn("overloaded", "The joint is not strong enough.")
    return {
        "adjusted": value,
        "capacity": total,
        "utilization": v["force"] / total,
        "service_factor": service,
        "life_factor": _LIFE[v["design_life"]],
        "end_factor": end,
        "group_factor": group,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Adjusted capacity of fasteners in glulam (GB/T 50708)",
        version="1.0.0",
        summary="Applies the factors for moisture, heat, load, life, end grain and rows to the value of a bolt, dowel, lag screw or shear plate and adds up the group.",
        keywords=(
            "adjustment factors",
            "bolts",
            "lag screws",
            "shear plates",
            "end grain",
            "强度调整系数",
            "端面调整系数",
            "组合作用系数",
            "六角头木螺钉",
            "剪板",
            "GB/T 50708",
            "glulam",
            "glued laminated timber",
            "胶合木",
            "木结构",
        ),
        inputs=(
            Param(
                "reference",
                "Design value of one fastener in the direction of the load, for shear with all its planes.",
                unit="kN",
                symbol="Z",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fastener", "Kind of fastener.", kind="choice", choices=("bolt", "dowel", "lag_screw", "shear_plate")
            ),
            Param(
                "action",
                "lateral: across the fastener. withdrawal: a lag screw that is pulled out.",
                kind="choice",
                choices=("lateral", "withdrawal"),
                required=False,
                default="lateral",
                default_reason="shear joint",
            ),
            MOIST,
            HOT,
            Param(
                "load_case",
                "ordinary. permanent: dead load alone, needed when it makes more than 80 % of the load. construction: short states while building or repairing.",
                kind="choice",
                choices=("ordinary", "permanent", "construction"),
                required=False,
                default="ordinary",
                default_reason="dead and live load",
            ),
            Param(
                "outdoor_structure",
                "yes: a timber structure that is not a building, such as a tower or a trestle.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="a building",
            ),
            Param(
                "design_life",
                "Design working life in years.",
                kind="choice",
                choices=("25", "50", "100"),
                required=False,
                default="50",
                default_reason="an ordinary building",
            ),
            Param(
                "end_grain",
                "yes: the fastener sits in the end of the main member.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="in the side of the member",
            ),
            Param(
                "in_row",
                "Fasteners in one row along the force.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="one fastener",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "rows",
                "Number of rows.",
                symbol="n_r",
                required=False,
                default=1.0,
                default_reason="one row",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "separate_plates",
                "yes: every row has a side plate of its own.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="shared side members",
            ),
            Param(
                "main_area",
                "Gross area of the main member. Needed for rows.",
                unit="mm**2",
                symbol="A_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "side_area",
                "Gross area of all side members together. Needed for rows.",
                unit="mm**2",
                symbol="A_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            GROUP_SIDE,
            Param(
                "force",
                "Design force on the joint. Brings the utilization.",
                unit="kN",
                symbol="F",
                required=False,
                default=0.0,
                default_reason="only the capacity is wanted",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("adjusted", "Adjusted value of one fastener.", "kN", "Z'"),
            Output("capacity", "Design capacity of the group.", "kN", "F_u"),
            Output("utilization", "Utilization.", "1", "U"),
            Output("service_factor", "Factor for moisture, heat and load together.", "1", "k_u"),
            Output("life_factor", "Factor for the design life.", "1", "k_n"),
            Output("end_factor", "Factor for end grain.", "1", "k_e"),
            Output("group_factor", "Factor for the row.", "1", "k_g"),
        ),
        formulas=(
            "Z' = k_u·k_n·k_e·k_g·Z, F_u = n·n_r·Z'",
            "k_u: product of 0.8 (moist), 0.8 (hot), 0.65 (permanent) or 1.2 (construction), 0.9 (outdoor structure)",
            "k_n = 1.05 (25 years), 1 (50 years), 0.9 (100 years)",
            "k_e = 0.75 (lag screw pulled out), 0.67 (bolt, dowel or lag screw in shear)",
            "k_g by the equation of mechanical/J-7006",
        ),
        assumptions=(
            "The moisture factor drops out for a single fastener, for one row along the grain and for rows with separate plates, but not for shear plates (6.1.6).",
            "The factor for rows comes from the equation behind the tables of Annex F: bolts of 25 mm every 100 mm, or shear plates of 102 mm every 230 mm. Table F.2.3-2 prints its areas in square inches (40 stands for 25 800 mm²), which the equation shows.",
            "The standard prints the factor for end grain for withdrawal alone. For bolts and dowels, which are never pulled out, that cannot be meant; the 0.67 is applied to shear, as in the American rule.",
        ),
        limitations=(
            GLU_SCOPE,
            "The distances must keep to the least values of the standard.",
            "Staggered rows are counted with mechanical/J-7006.",
        ),
        sources=(gb50708("4.2.1, 6.1.5, 6.1.6, Annex F", "Tables 4.2.1-3, 4.2.1-4 and F.2.2-1 to F.2.3-2."),),
        related=(
            "mechanical/J-7006",
            "mechanical/J-7004",
            "mechanical/J-7008",
            "mechanical/J-7012",
        ),
        formula=_formula,
    )
)
