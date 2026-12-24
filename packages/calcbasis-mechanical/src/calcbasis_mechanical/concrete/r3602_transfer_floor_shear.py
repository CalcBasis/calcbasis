"""mechanical/R-3602 — Shear in the plane of a transfer floor (JGJ 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    crushing,
    cube,
    jgj3,
)
from ._wall import GAMMA, SCOPE_WALL

CALC_ID = "mechanical/R-3602"


def _formula(v, ctx):
    wide, thick = v["floor_width"] * 1000.0, v["thickness"]
    factor = {"6": 1.0, "7": 1.5, "8": 2.0}[v["intensity"]]
    shear = factor * v["shear"] * 1000.0
    fy = STEEL[v["steel"]][1]
    stress = 0.1 * crushing(v["concrete"]) * CONCRETE[v["concrete"]][0]
    limit = stress * wide * thick / GAMMA
    steel = GAMMA * shear / fy
    result = {
        "design_shear": shear / 1000.0,
        "section_limit": limit / 1000.0,
        "utilization": 100.0 * shear / limit,
        "needed_thickness": max(GAMMA * shear / (stress * wide), 180.0),
        "needed_steel": steel,
        "steel_per_metre": 1000.0 * steel / wide,
        "least_layer": 1000.0 * 0.0025 * thick,
        "edge_beam_width": 2.0 * thick,
        "edge_beam_steel": 0.01 * 2.0 * thick * v["edge_beam_height"] if v["edge_beam_height"] is not None else 0.0,
    }
    if v["edge_beam_height"] is None:
        del result["edge_beam_steel"]
    if v["given_steel"] is not None:
        result["steel_utilization"] = 100.0 * steel / v["given_steel"]
        if v["given_steel"] < steel * (1.0 - 1e-9):
            ctx.warn("too_little_steel", "The bars that cross the joint with the wall are too few.")
    if shear > limit * (1.0 + 1e-9):
        ctx.warn(
            "floor_too_thin",
            "The shear force is above the limit of the floor. Make it thicker or use stronger concrete.",
        )
    if thick < 180.0:
        ctx.warn("below_180_mm", "A transfer floor should be at least 180 mm thick (10.2.23).")
    if cube(v["concrete"]) < 30.0:
        ctx.warn("weak_concrete", "GB/T 50011, E.1.1, asks for concrete of C30 or better.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear in the plane of a transfer floor (JGJ 3)",
        version="1.0.0",
        summary="Thickness and bars of the floor that leads the shear force of walls that end above it to the walls that go down to the ground, to JGJ 3, 10.2.23 and 10.2.24.",
        keywords=(
            "transfer floor",
            "diaphragm",
            "in-plane shear",
            "frame-supported shear wall",
            "earthquake",
            "JGJ 3",
            "框支层楼板",
            "转换层楼板",
            "楼板平面内受剪",
            "落地剪力墙",
            "楼板剪力",
        ),
        inputs=(
            positive(
                "shear",
                "Design shear force that the floor hands over at one wall that goes down, worked out with a stiff floor, before the factor of this rule.",
                "kN",
                "V_f0",
            ),
            Param("intensity", "Seismic intensity of the design.", kind="choice", choices=("6", "7", "8")),
            positive("floor_width", "Width of the floor at the section that is checked.", "m", "b_f"),
            positive("thickness", "Thickness of the floor.", "mm", "t_f"),
            CONCRETE_GRADE,
            BARS,
            positive(
                "given_steel",
                "Area of all bars of slabs and beams that cross the joint with the wall, for a check.",
                "mm**2",
                "A_s",
                False,
            ),
            positive("edge_beam_height", "Height of the edge beam, for its least bars.", "mm", "h_e", False),
        ),
        outputs=(
            Output("design_shear", "Design shear force with the factor.", "kN", "V_f"),
            Output("section_limit", "Largest shear force of the floor.", "kN", "V_max"),
            Output("utilization", "Shear force over this limit.", "percent", "η"),
            Output("needed_thickness", "Least thickness.", "mm", "t_req"),
            Output(
                "needed_steel", "Bars of slabs and beams that must cross the joint with the wall.", "mm**2", "A_req"
            ),
            Output("steel_utilization", "Needed bars over the given bars.", "percent", "η_s"),
            Output("steel_per_metre", "The same per metre of width.", "mm**2/m", "a_req"),
            Output("least_layer", "Least bars of each layer in each direction.", "mm**2/m", "a_min"),
            Output("edge_beam_width", "Least width of beams at the edges and at large openings.", "mm", "b_e"),
            Output("edge_beam_steel", "Least bars of such a beam.", "mm**2", "A_e"),
        ),
        formulas=(
            "V_f = k·V_f0, k = 1.0, 1.5, 2.0 for intensity 6, 7, 8",
            "V_max = 0.1·β_c·f_c·b_f·t_f/γ_RE, γ_RE = 0.85",
            "η = V_f/V_max",
            "t_req = max(γ_RE·V_f/(0.1·β_c·f_c·b_f), 180 mm)",
            "A_req = γ_RE·V_f/f_y, a_req = A_req/b_f, η_s = A_req/A_s",
            "a_min = 0.25 %·t_f",
            "b_e = 2·t_f, A_e = 1 %·b_e·h_e",
        ),
        assumptions=("The floor is a rectangle and the shear spreads evenly over its width.",),
        limitations=(
            SCOPE_WALL,
            "For buildings where some walls end on a frame. Not for the check of the walls that go down, which needs no factor.",
            "The code names no factor for intensity 6. Here it is 1.0.",
            "Long or irregular floors also need a check in bending within their plane, see R-3603.",
        ),
        sources=(
            jgj3("10.2.23 to 10.2.25", "Transfer floors."),
            gb50011("E.1.1 to E.1.3", "The same rules for frame-supported walls."),
        ),
        related=(
            "mechanical/R-3603",
            "mechanical/R-4307",
            "mechanical/R-5404",
        ),
        formula=_formula,
    )
)
