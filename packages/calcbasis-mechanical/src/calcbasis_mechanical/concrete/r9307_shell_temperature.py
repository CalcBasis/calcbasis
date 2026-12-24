"""mechanical/R-9307 — Temperature forces in a concrete shell roof (JGJ 22)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._prestress import signed
from ._shell import SCOPE_SHELL, jgj22

CALC_ID = "mechanical/R-9307"


def _formula(v, ctx):
    t = v["thickness"] / 1000.0
    e = 1e6 * v["concrete_modulus"]
    alpha = v["expansion"]
    middle = 0.6 * (v["summer_temperature"] - v["winter_temperature"])
    faces = v["outer_temperature"] - v["inner_temperature"]
    stiff = e * t**3 / (12.0 * (1.0 - v["poisson"] ** 2))
    bend = stiff * alpha * faces / t
    kind = v["support"]
    if kind == "sliding":
        hold = 0.0
    elif kind == "masonry":
        hold = 0.35
    elif kind == "foundation":
        hold = 0.7
    else:
        names = (
            "edge_area",
            "column_inertia",
            "column_height",
            "edge_length" if kind == "columns_rectangle" else "ring_radius",
        )
        lost = [n for n in names if v[n] is None]
        if kind == "columns_ring" and v["column_count"] is None:
            lost.append("column_count")
        if lost:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: this support needs {', '.join(lost)}.",
                hint="These values tell how much the columns hold the edge.",
            )
        high, area, inertia = v["column_height"], v["edge_area"], v["column_inertia"] * 1e-12
        if kind == "columns_rectangle":
            soft = 2.0 * high**3 * area / (3.0 * inertia * v["edge_length"])
        else:
            soft = 2.0 * math.pi * high**3 * area / (3.0 * v["column_count"] * inertia * v["ring_radius"])
        hold = 0.7 / (1.0 + soft)
    force = hold * e * t * alpha * middle
    part = {"hinged": 18.0, "fixed": 6.0}[v["edge"]]
    edge = hold * math.sqrt(3.0) / part * e * t**2 * alpha * middle
    reach = 0.76 * math.sqrt(v["radius"] * t)
    stress = force / t / 1000.0
    return {
        "face_moment": abs(bend),
        "face_stress": 6.0 * abs(bend) / t**2 / 1000.0,
        "edge_force": force,
        "edge_stress": stress,
        "edge_moment": edge,
        "edge_moment_stress": 6.0 * edge / t**2 / 1000.0,
        "hold_factor": hold,
        "middle_change": middle,
        "face_difference": faces,
        "edge_length_c": reach,
        "edge_zone": 3.0 * reach,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Temperature forces in a concrete shell roof (JGJ 22)",
        version="1.0.0",
        summary="Bending of a concrete shell from different temperatures at its two faces, and the edge force and edge moment from the change between summer and winter, to JGJ 22.",
        keywords=(
            "shell temperature",
            "thermal force",
            "shell roof",
            "edge beam restraint",
            "summer and winter",
            "壳体温度",
            "温度应力",
            "边缘构件",
            "壳板",
            "JGJ 22",
        ),
        inputs=(
            positive("thickness", "Thickness of the shell.", "mm", "t"),
            positive("radius", "Radius of the shell.", "m", "r_s"),
            positive("concrete_modulus", "Elastic modulus of the concrete.", "GPa", "E_c"),
            signed("summer_temperature", "Highest mean temperature of the structure.", "degC", "T_s"),
            signed("winter_temperature", "Lowest mean temperature of the structure.", "degC", "T_w"),
            signed("outer_temperature", "Temperature of the outer face.", "degC", "T_e"),
            signed("inner_temperature", "Temperature of the inner face.", "degC", "T_i"),
            Param(
                "support",
                "sliding: edge on slender columns or sliding bearings. masonry: edge on a brick wall. foundation: edge on a foundation in the ground. columns_rectangle, columns_ring: edge member fixed to columns.",
                kind="choice",
                choices=("sliding", "masonry", "foundation", "columns_rectangle", "columns_ring"),
            ),
            Param(
                "edge",
                "hinged: the shell can turn at its edge. fixed: it cannot turn.",
                kind="choice",
                choices=("hinged", "fixed"),
                default="fixed",
                default_reason="the larger moment",
            ),
            positive("edge_area", "columns: area of the edge member or the ring.", "m**2", "A", False),
            positive(
                "column_inertia",
                "columns: second moment of area of a column. columns_rectangle: 25 % of the sum for one edge, if more than two columns carry it.",
                "mm**4",
                "I",
                False,
            ),
            positive("column_height", "columns: height of the columns.", "m", "H", False),
            positive("edge_length", "columns_rectangle: length of the edge member.", "m", "l", False),
            positive("ring_radius", "columns_ring: radius of the ring.", "m", "r_r", False),
            Param(
                "column_count",
                "columns_ring: number of columns.",
                whole=True,
                unit="1",
                symbol="n",
                hard_min=3,
                required=False,
            ),
            Param(
                "expansion",
                "Thermal expansion of concrete.",
                unit="1/K",
                symbol="α_c",
                default=1e-05,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "poisson",
                "Poisson ratio of concrete.",
                unit="1",
                symbol="ν",
                default=0.2,
                default_reason="GB/T 50010, 4.1.8",
                hard_min=0.0,
                hard_max=0.3,
            ),
        ),
        outputs=(
            Output(
                "face_moment",
                "Moment everywhere in the shell from the difference between the faces. The colder face is pulled.",
                "kN*m/m",
                "m",
            ),
            Output("face_stress", "Stress at the faces from it.", "MPa", "σ_m"),
            Output(
                "edge_force",
                "Largest force along the edge from the change of the mean temperature. In winter it is tension.",
                "kN/m",
                "n_max",
            ),
            Output("edge_stress", "Stress from this force.", "MPa", "σ_n"),
            Output("edge_moment", "Largest moment across the edge, without its sign.", "kN*m/m", "m_max"),
            Output("edge_moment_stress", "Stress at the faces from it.", "MPa", "σ_b"),
            Output("hold_factor", "Factor that tells how much the support holds the edge.", "1", "c_t"),
            Output("middle_change", "Change of the mean temperature that counts, up or down.", "delta_degC", "T_1"),
            Output("face_difference", "Outer less inner temperature.", "delta_degC", "T_2"),
            Output("edge_length_c", "Characteristic length of the shell.", "m", "C"),
            Output("edge_zone", "Width of the zone at the edge in which these forces act.", "m", "s_e"),
        ),
        formulas=(
            "T_1 = ±0.6·(T_s − T_w), T_2 = T_e − T_i",
            "m = D·α_c·T_2/t, D = E_c·t³/[12·(1 − ν²)]",
            "n_max = c_t·E_c·t·α_c·T_1",
            "m_max = c_t·√3/18·E_c·t²·α_c·T_1 for a hinged edge, √3/6 for a fixed edge",
            "c_t = 0.7/(1 + 2·H³·A/(3·I·l)) for columns_rectangle",
            "c_t = 0.7/(1 + 2·π·H³·A/(3·n·I·r_r)) for columns_ring",
            "c_t = 0 sliding, 0.35 masonry, 0.7 foundation",
            "C = 0.76·√(r_s·t), s_e = 3·C",
        ),
        assumptions=(
            "Shell without ribs. Both temperature changes are about the same all over the shell.",
            "The concrete is not cracked. The factor 0.6 of the code already covers creep of the concrete.",
        ),
        limitations=(
            SCOPE_SHELL,
            "Take the temperature of the faces from the climate and the insulation (R-9103 shows the steps for a wall).",
            "For a round barrel the code lets the edge moment go. For a shell on a rectangle the corners also get a shear force, 3.7.4.",
            "Expansion joints and ribs are not covered.",
        ),
        sources=(jgj22("3.7.2 to 3.7.5", "Temperature forces of shells."),),
        related=(
            "mechanical/R-9301",
            "mechanical/R-9305",
            "mechanical/R-9306",
        ),
        formula=_formula,
    )
)
