"""mechanical/C-8401 — Crusher foundation: ground pressure and sizes of the walls and slabs (GB 50040)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb import gb50040, positive

CALC_ID = "mechanical/C-8401"
SCOPE = "Follows GB 50040-2020, 8.1.5 and 8.1.6."


def _formula(v, ctx):
    strong = v["crusher"] == "hammer_or_impact"
    factor = v["load_factor"]
    vibration = factor * v["exciting_force"]
    mean = (v["weight"] + vibration) / v["base_area"]
    result = {"base_pressure": mean, "vibration_load": vibration, "static_pressure": v["weight"] / v["base_area"]}
    if strong and factor < 4.0 * (1.0 - 1e-9):
        ctx.warn("small_factor", "For hammer and impact crushers the standard asks for the upper end of the range, 4.")
    limit = v["allowed_pressure"]
    if limit is not None:
        use = 100.0 * mean / limit
        result["utilization"] = use
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn("pressure_too_high", f"The ground pressure is {use:.4g} % of the allowed one.")
    wall = None
    if v["wall_height"] is not None:
        along = v["walls"] == "along_force"
        wall = max(0.4, v["wall_height"] / 6.0) if along else max(0.5, v["wall_height"] / 4.0)
        result["wall_thickness"] = wall
        if v["wall_height"] > 3.0 * (1.0 + 1e-9):
            ctx.warn(
                "tall_walls",
                "Walls in one direction only and higher than 3 m should have pilasters or hidden columns below the supports and at their ends.",
            )
    if v["slab_span"] is not None:
        result["top_slab_thickness"] = max(0.5, v["slab_span"] / 6.0)
    raft = max(0.8 if v["several_crushers"] == "yes" else 0.6, wall or 0.0)
    return result | {"raft_thickness": raft, "raft_cantilever": 2.5 * raft}


register(
    Calculation(
        id=CALC_ID,
        name="Crusher foundation: ground pressure and sizes of the walls and slabs (GB 50040)",
        version="1.0.0",
        summary="Mean ground pressure below a crusher with the vibration load, and the least thickness of the walls, the top slab and the raft of a wall foundation, to GB 50040-2020, 8.1.",
        keywords=(
            "碎石机 墙厚",
            "破碎机下面的墙",
            "walls below a stone crusher",
            "crusher foundation",
            "jaw crusher",
            "hammer crusher",
            "impact crusher",
            "wall foundation",
            "ground pressure",
            "vibration load",
            "raft thickness",
            "破碎机基础",
            "锤式破碎机",
            "颚式破碎机",
            "反击式破碎机",
            "墙式基础",
            "振动荷载",
            "高厚比",
            "筏板厚度",
            "基底压力",
            "GB 50040",
        ),
        inputs=(
            Param("crusher", "Kind of crusher.", kind="choice", choices=("hammer_or_impact", "jaw_cone_or_other")),
            positive("weight", "Weight of crusher, foundation and soil on it, characteristic value.", "kN", "G_k"),
            positive("exciting_force", "Exciting force of the crusher, from the maker.", "kN", "F_v"),
            positive("base_area", "Area of the base.", "m**2", "A"),
            Param(
                "load_factor",
                "Vibration load on the ground over the exciting force, 3 to 4.",
                unit="1",
                symbol="k_v",
                hard_min=3.0,
                hard_max=4.0,
                default=4.0,
                default_reason="upper end of the range in the standard, on the safe side",
            ),
            positive(
                "allowed_pressure",
                "Bearing capacity of the ground, reduced for the dynamic load.",
                "kPa",
                "α_f·f_a",
                False,
            ),
            positive("wall_height", "Height of the walls, wall foundation.", "m", "h_w", False),
            Param(
                "walls",
                "Direction of the walls. along_force: all walls that take the main horizontal force run along it. across_force: walls also take a large force at right angles to them.",
                kind="choice",
                choices=("along_force", "across_force"),
                default="across_force",
                default_reason="needs the thicker wall",
            ),
            positive("slab_span", "Span of the top slab between the walls.", "m", "l_s", False),
            Param(
                "several_crushers",
                "yes for several crushers on one raft.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="most crushers stand alone",
            ),
        ),
        outputs=(
            Output("base_pressure", "Mean ground pressure with the vibration load.", "kPa", "p_k"),
            Output("static_pressure", "Mean ground pressure from the weight.", "kPa", "p_G"),
            Output("vibration_load", "Vibration load on the ground.", "kN", "P_v"),
            Output("utilization", "Pressure over bearing capacity.", "percent", "η"),
            Output("wall_thickness", "Least thickness of the walls.", "m", "t_w"),
            Output("top_slab_thickness", "Least thickness of the top slab.", "m", "t_s"),
            Output("raft_thickness", "Least thickness of the raft.", "m", "t_r"),
            Output("raft_cantilever", "Longest cantilever of a raft with this thickness.", "m", "l_c"),
        ),
        formulas=(
            "p_k = (G_k + k_v·F_v)/A",
            "t_w = max(0.4 m, h_w/6) along the force, max(0.5 m, h_w/4) across it",
            "t_s = max(0.5 m, l_s/6)",
            "t_r = max(0.6 m, t_w), and 0.8 m or more for several crushers",
            "l_c = 2.5·t_r",
        ),
        assumptions=(
            "T",
            "h",
            "e",
            " ",
            "v",
            "i",
            "b",
            "r",
            "a",
            "t",
            "i",
            "o",
            "n",
            " ",
            "l",
            "o",
            "a",
            "d",
            " ",
            "a",
            "c",
            "t",
            "s",
            " ",
            "d",
            "o",
            "w",
            "n",
            "w",
            "a",
            "r",
            "d",
            " ",
            "o",
            "n",
            " ",
            "t",
            "h",
            "e",
            " ",
            "w",
            "h",
            "o",
            "l",
            "e",
            " ",
            "b",
            "a",
            "s",
            "e",
            ".",
        ),
        limitations=(
            SCOPE,
            "Moments on the base and the vibration itself are not checked. For the vibration see C-8101 and C-8103; a wall foundation counts as a block (8.1.3).",
            "The thickness must also leave room for the anchor bolts.",
            "A cantilever of the top slab is at most 1.5 m long and at least 0.2 m thick, 0.5 m if it carries a machine.",
            "Not for a crusher on rock anchors or on springs.",
        ),
        sources=(gb50040("8.1.5 and 8.1.6", "Vibration load on the ground, sizes of walls, top slab and raft."),),
        related=(
            "mechanical/C-8110",
            "mechanical/C-8101",
            "mechanical/C-8103",
        ),
        formula=_formula,
    )
)
