"""mechanical/J-4411 — seismic capacity gain of a storey from strengthened walls (JGJ 116)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import jgj116, missing, scope_error, wrong

CALC_ID = "mechanical/J-4411"


_GRADES = ("M0.4", "M1", "M2.5", "M5")
_GAIN = {  # Tables 5.3.2-1 and 5.3.5-1: one face, then both faces, for the grades above
    "mortar_20": ((1.46, 1.04, None, None), (2.08, 1.46, 1.13, None)),
    "mesh_30": ((2.06, 1.35, None, None), (2.97, 2.05, 1.52, None)),
    "mesh_40": ((2.16, 1.51, 1.16, None), (3.12, 2.15, 1.65, None)),
    "strand_80": ((2.42, 1.92, 1.65, 1.48), (3.10, 2.17, 1.89, 1.65)),
    "strand_120": ((2.25, 1.69, 1.51, 1.35), (2.90, 1.95, 1.72, 1.52)),
}
_STRAND_STIFF = ((1.55, 1.21, 1.15, 1.10), (3.14, 2.23, 1.88, 1.45))
_STIFF = {  # Tables 5.3.2-2 and 5.3.5-2
    "mortar_20": ((1.39, 1.12, None, None), (2.71, 1.98, 1.70, None)),
    "mesh_30": ((1.71, 1.30, None, None), (3.57, 2.47, 2.06, None)),
    "mesh_40": ((2.03, 1.49, 1.29, None), (4.43, 2.96, 2.41, None)),
    "strand_80": _STRAND_STIFF,
    "strand_120": _STRAND_STIFF,
}
_CONCRETE = {"M2.5": 2.5, "M5": 2.5, "M7.5": 2.0, "M10": 1.8}  # 5.3.8


def _formula(v, ctx):
    layer, both, grade, thick = v["layer"], v["faces"] == "both", v["old_mortar"], v["wall_thickness"]
    share = v["strengthened_area"] / v["total_area"]
    if share > 1.0 + 1e-9:
        raise wrong(CALC_ID, "the strengthened walls have more area than all walls.", "Check the two areas.")
    cavity = v["cavity_wall"] == "yes"
    out = {"area_share": share}
    if layer == "concrete":
        if grade not in _CONCRETE or cavity:
            raise scope_error(
                CALC_ID, "the code has concrete layers on solid walls with mortar M2.5 to M10.", "Choose another layer."
            )
        base = wall = _CONCRETE[grade]
    else:
        if cavity and not (both and layer.startswith("m")):
            raise scope_error(CALC_ID, "a cavity wall needs mortar layers on both faces.", "Choose both faces.")
        column = _GRADES.index(grade) if grade in _GRADES else None
        base = None if column is None else _GAIN[layer][both][column]
        if base is None:
            raise scope_error(
                CALC_ID, f"the code has no factor for this layer on mortar {grade}.", "Choose a stronger layer."
            )
        stiff, scale = _STIFF[layer][both][column], 240.0 / thick
        base *= 1.3 if cavity else 1.0
        wall = scale * base
        if abs(thick - 240.0) > 1e-6:
            if v["seismic_strength"] is None:
                raise missing(
                    CALC_ID, "a wall that is not 240 mm thick needs its shear strength.", "Enter seismic_strength."
                )
            wall += scale * 0.075 * (thick / 240.0 - 1.0) / v["seismic_strength"]
        if wall < 1.0:
            wall = 1.0
            ctx.warn("no_gain", "The equation gives less than 1: the layer does not help this wall.")
        if cavity:
            out["stiffness_gain"] = 1.67 * (stiff - 0.4)
        else:
            out["stiffness_gain"] = scale * stiff - (1.0 if both else 0.75) * (scale - 1.0)
    return out | {"storey_gain": 1.0 + (wall - 1.0) * share, "wall_gain": wall, "base_gain": base}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic capacity gain of a storey from strengthened walls (JGJ 116)",
        version="1.0.0",
        summary="Factors by which mortar layers, steel strand nets or concrete layers raise the seismic capacity and the stiffness of brick walls, and the gain of the whole storey.",
        keywords=(
            "seismic retrofit",
            "capacity factor",
            "stiffness factor",
            "storey",
            "steel strand net",
            "抗震加固",
            "增强系数",
            "刚度提高系数",
            "楼层抗震能力",
            "板墙加固",
            "JGJ 116",
            "masonry strengthening",
            "retrofit",
            "GB 50702",
            "砌体加固",
            "加固",
        ),
        inputs=(
            Param(
                "layer",
                "mortar_20: 20 mm of mortar M10 without bars. mesh_30 and mesh_40: mortar M10 of that thickness with 6 mm bars at 300 mm. strand_80 and strand_120: 25 mm of polymer mortar with strands of 3.05 mm at that spacing. concrete: layer of concrete C20, 60 to 100 mm.",
                kind="choice",
                choices=("mortar_20", "mesh_30", "mesh_40", "strand_80", "strand_120", "concrete"),
            ),
            Param("faces", "one or both: faces of the wall with the layer.", kind="choice", choices=("one", "both")),
            Param(
                "old_mortar",
                "Grade that the mortar of the old wall reaches.",
                kind="choice",
                choices=("M0.4", "M1", "M2.5", "M5", "M7.5", "M10"),
            ),
            Param(
                "wall_thickness",
                "Thickness of the old wall.",
                unit="mm",
                symbol="t_w0",
                required=False,
                default=240.0,
                default_reason="wall of one brick",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "seismic_strength",
                "Seismic shear strength f_vE of the old wall (mechanical/J-4004). It counts when the wall is not 240 mm thick.",
                unit="MPa",
                symbol="f_vE",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "cavity_wall",
                "yes: rowlock cavity wall (空斗墙). It needs mortar layers on both faces.",
                kind="choice",
                choices=("no", "yes"),
                required=False,
                default="no",
                default_reason="solid wall",
            ),
            Param(
                "strengthened_area",
                "Net area at mid-height of the strengthened walls of the storey in this direction.",
                unit="m**2",
                symbol="A_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "total_area",
                "Net area at mid-height of all old walls of the storey in this direction.",
                unit="m**2",
                symbol="A_0",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("storey_gain", "Factor for the seismic capacity of the storey.", "1", "η_P"),
            Output("wall_gain", "Factor for a strengthened wall.", "1", "η_j"),
            Output("base_gain", "Factor from the table, for a wall of 240 mm.", "1", "η_0"),
            Output(
                "stiffness_gain",
                "Factor for the stiffness of a strengthened wall. The code gives none for concrete layers.",
                "1",
                "η_k",
            ),
            Output("area_share", "Strengthened walls over all walls.", "1", "r_A"),
        ),
        formulas=(
            "η_P = 1 + (η_j - 1)·A_s/A_0",
            "η_j = 240/t_w0·(η_0 + 0.075·(t_w0/240 - 1)/f_vE)",
            "one face: η_k = 240/t_w0·η_k0 - 0.75·(240/t_w0 - 1)",
            "both faces: η_k = 240/t_w0·η_k0 - (240/t_w0 - 1)",
            "cavity wall: η_0 of the table times 1.3, η_k = 1.67·(η_k0 - 0.4)",
            "concrete layer: η_j = 2.5 for M2.5 and M5, 2.0 for M7.5, 1.8 for M10",
        ),
        assumptions=(
            "All strengthened walls of the storey have the same layer, thickness and mortar.",
            "The factors for strand nets follow the same equations for the thickness of the wall as those for mortar layers.",
        ),
        limitations=(
            "Follows JGJ 116-2009, whose mandatory clauses GB 55021-2021 has replaced since 2022.",
            "For existing buildings that are judged by their storey capacity index. New buildings are not designed this way.",
            "Two concrete layers that are 140 mm thick or more together count as a new concrete wall instead.",
        ),
        sources=(
            jgj116(
                "5.3.2, 5.3.5, 5.3.8",
                "Equations 5.3.2-1 to 5.3.2-5, Tables 5.3.2-1, 5.3.2-2, 5.3.5-1 and 5.3.5-2, and the factors for concrete layers.",
            ),
        ),
        related=(
            "mechanical/J-4003",
            "mechanical/J-4004",
            "mechanical/J-4402",
            "mechanical/J-4404",
            "mechanical/J-4408",
            "mechanical/J-4412",
        ),
        formula=_formula,
    )
)
