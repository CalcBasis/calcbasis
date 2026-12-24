"""mechanical/R-3601 — Stiff and soft floors: shares of three walls (GB/T 50011)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ..loads._gb_seismic_sources import gb50011
from ._beam import (
    statics,
)

CALC_ID = "mechanical/R-3601"


def _formula(v, ctx):
    first, second = v["first_bay"], v["second_bay"]
    length = first + second
    shear = v["shear"]
    load = shear / length
    stiff = (v["first_stiffness"], v["middle_stiffness"], v["last_stiffness"])
    places = (0.0, first, length)
    whole = sum(stiff)
    centre = sum(k * x for k, x in zip(stiff, places, strict=True)) / whole
    turn = sum(k * (x - centre) ** 2 for k, x in zip(stiff, places, strict=True))
    offset = length / 2.0 - centre
    rigid = [shear * k * (1.0 / whole + offset * (x - centre) / turn) for k, x in zip(stiff, places, strict=True)]
    soft = [load * first / 2.0, load * length / 2.0, load * second / 2.0]
    if v["floor"] == "rigid":
        forces = rigid
    elif v["floor"] == "flexible":
        forces = soft
    else:
        forces = [(a + b) / 2.0 for a, b in zip(rigid, soft, strict=True)]
    peaks = [forces[0] * first - load * first**2 / 2.0]
    for force, bay in ((forces[0], first), (forces[2], second)):
        if 0.0 < force / load < bay:
            peaks.append(force**2 / (2.0 * load))
    moment = max(abs(m) for m in peaks)
    cuts = (forces[0], forces[0] - load * first, forces[2], forces[2] - load * second)
    result = {
        "first_force": forces[0],
        "middle_force": forces[1],
        "last_force": forces[2],
        "floor_moment": moment,
        "middle_moment": peaks[0],
        "floor_shear": max(abs(c) for c in cuts),
        "rigid_middle": rigid[1],
        "flexible_middle": soft[1],
        "stiffness_centre": centre,
        "offset": offset,
    }
    if v["floor_depth"] is not None:
        result["chord_force"] = moment / (0.9 * v["floor_depth"])
    if min(forces) < 0.0:
        ctx.warn(
            "wall_pulls_back",
            "A wall gets a force against the load, because the building turns strongly. Move the stiff walls.",
        )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stiff and soft floors: shares of three walls (GB/T 50011)",
        version="1.0.0",
        summary="Shear force of three walls or frames in a row for a stiff, a soft and a half-stiff floor, and the bending moment of the floor in its own plane, to GB/T 50011, 5.2.6.",
        keywords=(
            "rigid diaphragm",
            "flexible diaphragm",
            "storey shear distribution",
            "floor in-plane moment",
            "earthquake",
            "GB/T 50011",
            "刚性楼盖",
            "柔性楼盖",
            "半刚性楼盖",
            "层剪力分配",
            "从属面积",
            "楼板平面内弯矩",
        ),
        inputs=(
            positive("shear", "Shear force of the storey, spread evenly along the floor.", "kN", "V"),
            positive("first_bay", "Distance from the first wall to the middle wall.", "m", "a"),
            positive("second_bay", "Distance from the middle wall to the last wall.", "m", "b"),
            positive("first_stiffness", "Stiffness of the first wall. Only the ratios count.", "kN/mm", "K_1"),
            positive("middle_stiffness", "Stiffness of the middle wall.", "kN/mm", "K_2"),
            positive("last_stiffness", "Stiffness of the last wall.", "kN/mm", "K_3"),
            Param(
                "floor",
                "rigid: concrete floors cast in place or precast with a topping. flexible: timber floors. semi_rigid: usual precast floors without a topping.",
                kind="choice",
                choices=("rigid", "semi_rigid", "flexible"),
                default="rigid",
                default_reason="floors cast in place",
            ),
            positive(
                "floor_depth",
                "Depth of the floor in the direction of the load, for the force at its edges.",
                "m",
                "B",
                False,
            ),
        ),
        outputs=(
            Output("first_force", "Force of the first wall.", "kN", "F_1"),
            Output("middle_force", "Force of the middle wall.", "kN", "F_2"),
            Output("last_force", "Force of the last wall.", "kN", "F_3"),
            Output("floor_moment", "Largest moment of the floor in its plane.", "kN*m", "M"),
            Output("middle_moment", "Moment at the middle wall, negative if the floor bends over it.", "kN*m", "M_2"),
            Output("floor_shear", "Largest shear force in the floor.", "kN", "V_f"),
            Output("chord_force", "Force at the edges of the floor.", "kN", "C"),
            Output("rigid_middle", "Force of the middle wall with a stiff floor.", "kN", "F_2r"),
            Output("flexible_middle", "Force of the middle wall with a soft floor.", "kN", "F_2s"),
            Output("stiffness_centre", "Centre of stiffness, from the first wall.", "m", "x_c"),
            Output("offset", "Distance of the load from this centre.", "m", "e"),
        ),
        formulas=(
            "q = V/(a + b)",
            "rigid: F_i = V·K_i/ΣK + V·e·K_i·(x_i - x_c)/ΣK·(x - x_c)²",
            "flexible: F_1 = q·a/2, F_2 = q·(a + b)/2, F_3 = q·b/2",
            "semi_rigid: mean of the two",
            "x_c = ΣK·x/ΣK, e = (a + b)/2 - x_c",
            "M_2 = F_1·a - q·a²/2, M = max(|M_2|, F_1²/(2·q), F_3²/(2·q)); the last two only inside their bays",
            "C = M/(0.9·B)",
        ),
        assumptions=(
            "The mass spreads evenly along the floor, so the shares by gravity load are the shares by area.",
            "The walls across give no help against turning. Together with the walls here the floor is then in full balance.",
        ),
        limitations=(
            "Follows GB/T 50011-2010 with its partial revision of 2024.",
            "5.2.6 names only the share by stiffness for stiff floors. The part from turning is added here from statics.",
            "The end walls stand at the ends of the floor.",
            "5.2.6 lets you change the shares for the bending of the floor and for walls that crack.",
        ),
        sources=(
            gb50011("5.2.6", "Shares of the walls for stiff, soft and half-stiff floors."),
            statics,
        ),
        related=(
            "mechanical/R-3602",
            "mechanical/R-3603",
            "mechanical/R-5301",
        ),
        formula=_formula,
    )
)
