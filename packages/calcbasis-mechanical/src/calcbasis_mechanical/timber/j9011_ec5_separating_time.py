"""mechanical/J-9011 — time that a timber frame wall or floor keeps out the heat (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, en1995_fire, missing, on_line, scope_error

CALC_ID = "mechanical/J-9011"


_BOARDS = {  # minutes per mm, and the thicknesses of Tables E3 and E4
    "plywood": (0.95, 9.0, 25.0),
    "particleboard": (1.1, 9.0, 25.0),
    "wood_panelling": (0.5, 15.0, 19.0),
    "gypsum_a_h": (1.4, 9.0, 15.0),
    "gypsum_f": (1.4, 9.0, 15.0),
}
_JOINTS = {  # Tables E6 and E7
    "backed": 1.0,
    "butt": 0.2,
    "half_lap": 0.3,
    "spline": 0.4,
    "tongue_groove": 0.4,
    "double_tongue_groove": 0.6,
    "gypsum_filled": 1.0,
    "gypsum_square": 0.2,
    "gypsum_tapered": 0.15,
}


def _joint(v, side: str) -> float:
    joint, board = v[side + "_joint"], v[side + "_board"]
    if board == "wood_panelling" or joint == "backed":
        return 1.0  # E2.4(1): the joints of panelling are in its basic value
    if joint.startswith("gypsum") != board.startswith("gypsum"):
        raise scope_error(CALC_ID, f"this joint does not belong to the {side} board.", "Choose a joint of that board.")
    return _JOINTS[joint]


def _formula(v, ctx):
    front, back, cavity, deep = v["exposed_board"], v["unexposed_board"], v["cavity"], v["cavity_depth"]
    first, second = v["exposed_thickness"], v["unexposed_thickness"]
    for board, thick in ((front, first), (back, second)):
        if not _BOARDS[board][1] - 1e-9 <= thick <= _BOARDS[board][2] + 1e-9:
            raise scope_error(
                CALC_ID,
                f"the tables cover this board from {_BOARDS[board][1]:.0f} to {_BOARDS[board][2]:.0f} mm.",
                "Use a tested assembly.",
            )
    if cavity == "void":
        if not 45.0 <= deep <= 200.0:
            raise scope_error(CALC_ID, "a void counts from 45 to 200 mm of depth.", "Use a tested assembly.")
        filling = 5.0
        ahead, behind = 0.8, 0.7 if front.startswith("gypsum") else 0.6
    else:
        if v["insulation_density"] is None:
            raise missing(CALC_ID, "insulation needs its density.", "Give insulation_density.")
        if not 45.0 <= deep <= 195.0:
            raise scope_error(CALC_ID, "the tables cover insulation of 45 to 195 mm.", "Use a tested assembly.")
        densities, gains = ((26.0, 50.0), (1.0, 1.1)) if cavity == "rock" else ((15.0, 20.0, 26.0), (0.9, 1.0, 1.2))
        if v["insulation_density"] < densities[0]:
            raise scope_error(CALC_ID, f"the insulation is lighter than {densities[0]:.0f} kg/m³.", "Use tests.")
        gain = on_line(min(v["insulation_density"], densities[-1]), densities, gains)
        filling = (0.2 if cavity == "rock" else 0.1) * deep * gain
        ahead = min(0.02 * first + 0.54, 1.0)
        if cavity == "rock":
            behind = on_line(max(deep, 95.0), (95.0, 145.0, 195.0), (1.5, 3.9, 4.9))
        elif front == "wood_panelling":
            behind = on_line(first, (15.0, 19.0), (0.45, 0.67))
        else:
            behind = 0.07 * first - 0.17
    if front == "gypsum_f":
        filling *= 2.0 if cavity == "glass" else 1.5
    if v["assembly"] == "floor":
        ahead *= 0.8
    one, two = _BOARDS[front][0] * first * ahead, _BOARDS[back][0] * second * behind
    total = one * _joint(v, "exposed") + filling + two * _joint(v, "unexposed")
    out = {
        "separating_time": total,
        "exposed_part": one,
        "cavity_part": filling,
        "unexposed_part": two,
        "exposed_position": ahead,
        "unexposed_position": behind,
    }
    if total > 60.0:
        ctx.warn("beyond_60_minutes", "The method holds for up to 60 minutes. Count on no more than that.")
    if v["required_time"] is not None:
        out["utilization"] = v["required_time"] / min(total, 60.0)
        if v["required_time"] > total * (1.0 + 1e-9):
            ctx.warn("too_short", "The assembly does not keep out the heat long enough.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time that a timber frame wall or floor keeps out the heat (Eurocode 5)",
        version="1.0.0",
        summary="Fire separating time of a timber frame wall or floor with one board on each side, from the boards, the cavity and the joints.",
        keywords=(
            "separating function",
            "insulation time",
            "fire resistance",
            "timber frame wall",
            "隔热时间",
            "分隔构件",
            "耐火隔热性",
            "木骨架墙",
            "EN 1995-1-2",
            "fire",
            "抗火",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param(
                "assembly",
                "wall, or floor with the fire below.",
                kind="choice",
                choices=("wall", "floor"),
                required=False,
                default="wall",
                default_reason="a wall",
            ),
            Param(
                "exposed_board",
                "Board on the side of the fire. plywood from 450 kg/m³, particleboard or fibreboard from 600, wood panelling from 400.",
                kind="choice",
                choices=("plywood", "particleboard", "wood_panelling", "gypsum_a_h", "gypsum_f"),
            ),
            Param(
                "exposed_thickness", "Its thickness.", unit="mm", symbol="h_1", hard_min=0.0, hard_min_exclusive=True
            ),
            Param("cavity", "What lies between the boards.", kind="choice", choices=("void", "rock", "glass")),
            Param(
                "cavity_depth",
                "Depth of the void, or thickness of the insulation.",
                unit="mm",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "insulation_density",
                "Density of the insulation.",
                unit="kg/m**3",
                symbol="ρ_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "unexposed_board",
                "Board on the other side.",
                kind="choice",
                choices=("plywood", "particleboard", "wood_panelling", "gypsum_a_h", "gypsum_f"),
            ),
            Param(
                "unexposed_thickness", "Its thickness.", unit="mm", symbol="h_2", hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "exposed_joint",
                "Worst joint of the exposed board that is not backed by a batten, with gaps up to 2 mm.",
                kind="choice",
                choices=(
                    "backed",
                    "butt",
                    "half_lap",
                    "spline",
                    "tongue_groove",
                    "double_tongue_groove",
                    "gypsum_filled",
                    "gypsum_square",
                    "gypsum_tapered",
                ),
                required=False,
                default="backed",
                default_reason="joints on studs",
            ),
            Param(
                "unexposed_joint",
                "The same for the other board.",
                kind="choice",
                choices=(
                    "backed",
                    "butt",
                    "half_lap",
                    "spline",
                    "tongue_groove",
                    "double_tongue_groove",
                    "gypsum_filled",
                    "gypsum_square",
                    "gypsum_tapered",
                ),
                required=False,
                default="backed",
                default_reason="joints on studs",
            ),
            Param(
                "required_time",
                "Time that is asked for, up to 60 minutes.",
                unit="min",
                symbol="t_req",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=60.0,
            ),
        ),
        outputs=(
            Output("separating_time", "Time until the far side gets too hot.", "min", "t_ins"),
            Output("exposed_part", "Share of the exposed board, without joint.", "min", "t_1"),
            Output("cavity_part", "Share of the cavity.", "min", "t_c"),
            Output("unexposed_part", "Share of the other board, without joint.", "min", "t_2"),
            Output("exposed_position", "Position factor of the exposed board.", "1", "k_p1"),
            Output("unexposed_position", "Position factor of the other board.", "1", "k_p2"),
            Output("utilization", "Time that is asked for over the time that is there.", "1", "u"),
        ),
        formulas=(
            "t_ins = t_1·k_j1 + t_c + t_2·k_j2",
            "t_i = c·h_i·k_pi, c = 0.95 (plywood), 1.1 (particleboard), 0.5 (panelling), 1.4 (gypsum)",
            "t_c = 5 min (void), 0.2·h_c·k_dens (rock) or 0.1·h_c·k_dens (glass), times k_pos",
            "k_p1 = min(0.02·h_1 + 0.54, 1) before insulation, 0.8 before a void, 0.8 times that in floors",
        ),
        assumptions=(
            "The worst path goes through the joints of both boards at the same place. If the joints are shifted this is on the safe side.",
            "Heavier insulation than in Table E2 counts as the heaviest there.",
        ),
        limitations=(
            EC5_FIRE_SCOPE,
            "For one board on each side. Walls with two layers on each side have their own factors in Table E5.",
            "The board on the cool side must be fixed to wood that does not burn.",
            "Sockets, pipes and ducts need their own check.",
            "Load-bearing walls must also carry their load for the same time, see mechanical/J-9010.",
        ),
        sources=(en1995_fire("Annex E", "Equations E.1 to E.10 and Tables E2, E3, E4, E6 and E7."),),
        related=(
            "mechanical/J-9010",
            "mechanical/J-9005",
        ),
        formula=_formula,
    )
)
