"""mechanical/J-9010 — studs and joists in insulated walls and floors in fire (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, en1995_fire, missing, on_line, scope_error

CALC_ID = "mechanical/J-9010"


_DEPTHS = (95.0, 145.0, 195.0, 220.0)
_FACTORS = {  # Tables C2 and C4, fire on one side
    "tension_side": ((0.60, 0.68, 0.73, 0.76), (0.46, 0.49, 0.51, 0.51)),
    "compression_side": ((0.46, 0.55, 0.65, 0.67), (0.37, 0.40, 0.48, 0.47)),
    "compression": ((0.46, 0.55, 0.65, 0.67), (0.37, 0.40, 0.48, 0.47)),
    "buckling_out": ((0.50, 0.60, 0.68), (0.79, 0.84, 0.77)),
    "buckling_in": ((0.54, 0.66, 0.73), (0.49, 0.55, 0.63)),
}


def _formula(v, ctx):
    kind, board, inner = v["cladding"], v["board_thickness"], v["inner_board"]
    member = v["member_rate"] * 1.5 * on_line(v["width"], (38.0, 45.0, 60.0), (1.4, 1.3, 1.1))
    behind = 0.0
    if kind == "wood_panel":
        if inner > 0.0:
            raise scope_error(CALC_ID, "two layers are only covered for gypsum.", "Give the whole panel as one.")
        start = fall = max(board / v["panel_rate"] - 4.0, 0.0)
    elif kind == "gypsum_a":
        if v["board_joint"] == "open":
            raise scope_error(CALC_ID, "gypsum A with open joints has no rule here.", "Close the joints to 2 mm.")
        start = fall = max(2.8 * (board + 0.5 * inner) - 14.0, 0.0)
    else:
        total, joint = board + inner, v["board_joint"]
        start = max(2.8 * (board + 0.8 * inner) - (23.0 if joint == "open" else 14.0), 0.0)
        behind = member * max(1.05 - 0.0073 * total if joint == "none" else 0.86 - 0.0037 * total, 0.0)
        ends = [] if v["failure_time"] is None else [v["failure_time"]]
        if v["fastener_length"] is not None:
            grip = v["fastener_length"] - 10.0 - total
            if grip < 0.0:
                raise scope_error(CALC_ID, "the fasteners reach less than 10 mm into the member.", "Use longer ones.")
            ends.append(start + grip / (behind * (1.0 if joint == "none" else 1.15)))
        if not ends:
            raise missing(CALC_ID, "gypsum F needs failure_time or fastener_length.", "Give one or both.")
        if v["failure_time"] is None:
            ctx.warn("no_test_value", "Gypsum F also fails by its own damage. Get that time from tests.")
        fall = min(ends)
        start = min(start, fall)
    after = member * (0.036 * fall + 1.0)
    time = v["time"]
    char = behind * max(min(time, fall) - start, 0.0) + after * max(time - fall, 0.0)
    if v["insulation"] == "glass" and time > fall:
        ctx.warn("insulation_lost", "Glass fibre melts once the lining is gone: the member counts as failed at t_f.")
        char = v["depth"]
    out = {
        "char_depth": min(char, v["depth"]),
        "residual_depth": max(v["depth"] - char, 0.0),
        "charring_start": start,
        "lining_failure": fall,
        "rate_behind_lining": behind,
        "rate_after_failure": after,
    }
    first, second = _FACTORS[v["use"]]
    depths = _DEPTHS[: len(first)]
    if not depths[0] <= v["depth"] <= depths[-1]:
        raise scope_error(
            CALC_ID,
            f"the factors cover depths of {depths[0]:.0f} to {depths[-1]:.0f} mm.",
            "Use tests or another member.",
        )
    factor = on_line(v["depth"], depths, first) - on_line(v["depth"], depths, second) * out["char_depth"] / v["depth"]
    out["strength_factor"] = 0.0 if char >= v["depth"] else max(factor, 0.0)
    if char >= v["depth"]:
        ctx.warn("burnt_through", "Nothing of the member can be counted on.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Studs and joists in insulated walls and floors in fire (Eurocode 5)",
        version="1.0.0",
        summary="Charring and strength of studs and joists between batts of insulation behind wood panels or gypsum boards in the standard fire, up to 60 minutes.",
        keywords=(
            "timber frame fire",
            "insulated wall",
            "stud",
            "joist",
            "gypsum board failure",
            "轻型木结构抗火",
            "填充墙",
            "墙骨柱",
            "石膏板",
            "岩棉",
            "EN 1995-1-2",
            "fire",
            "抗火",
            "Eurocode 5",
            "timber",
            "木结构",
        ),
        inputs=(
            Param("time", "Time in the standard fire.", unit="min", symbol="t", hard_min=0.0, hard_max=60.0),
            Param(
                "width",
                "Width of the stud or joist, on the side of the fire.",
                unit="mm",
                symbol="b",
                hard_min=38.0,
                hard_max=60.0,
            ),
            Param("depth", "Depth of the stud or joist.", unit="mm", symbol="h", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "cladding",
                "Lining on the side of the fire.",
                kind="choice",
                choices=("wood_panel", "gypsum_a", "gypsum_f"),
            ),
            Param(
                "board_thickness",
                "Thickness of the lining, of the outer layer if there are two.",
                unit="mm",
                symbol="h_p",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inner_board",
                "Thickness of a second layer of the same gypsum board.",
                unit="mm",
                symbol="h_i",
                required=False,
                default=0.0,
                default_reason="one layer",
                hard_min=0.0,
            ),
            Param(
                "board_joint",
                "Joint of the gypsum boards on this member. tight: gaps up to 2 mm. open: wider gaps. none: no joint, or one in the inner layer only.",
                kind="choice",
                choices=("none", "tight", "open"),
                required=False,
                default="tight",
                default_reason="boards meet on the studs",
            ),
            Param(
                "panel_rate",
                "Charring rate of a wood panel, along its thickness.",
                unit="mm/min",
                symbol="β_p",
                required=False,
                default=1.0,
                default_reason="plywood",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "insulation",
                "Batts that fill the cavity.",
                kind="choice",
                choices=("rock", "glass"),
                required=False,
                default="rock",
                default_reason="stays in place after the lining falls",
            ),
            Param(
                "failure_time",
                "Time at which gypsum F falls off by its own damage, from tests.",
                unit="min",
                symbol="t_f,test",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fastener_length",
                "Length of the fasteners of gypsum F, for their pull-out.",
                unit="mm",
                symbol="l_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "member_rate",
                "Charring rate of the member along one direction.",
                unit="mm/min",
                symbol="β_0",
                required=False,
                default=0.65,
                default_reason="softwood from 290 kg/m³",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "use",
                "What the factor is for. tension_side: bending, fire on the tension side. compression_side: bending, fire on the compression side. compression: strength of studs. buckling_out: stiffness for buckling out of the wall. buckling_in: within the wall.",
                kind="choice",
                choices=("tension_side", "compression_side", "compression", "buckling_out", "buckling_in"),
                required=False,
                default="tension_side",
                default_reason="floor joists above a fire",
            ),
        ),
        outputs=(
            Output("char_depth", "Notional depth of the char.", "mm", "d_char,n"),
            Output("residual_depth", "Depth that is left.", "mm", "h_r"),
            Output("strength_factor", "Factor for the strength or the stiffness of what is left.", "1", "k_mod,fi"),
            Output("charring_start", "Time at which the member starts to char.", "min", "t_ch"),
            Output("lining_failure", "Time at which the lining falls off.", "min", "t_f"),
            Output("rate_behind_lining", "Charring rate while the lining holds.", "mm/min", "β_1"),
            Output("rate_after_failure", "Charring rate after the lining has gone.", "mm/min", "β_2"),
        ),
        formulas=(
            "β_1 = k_s·k_2·1.5·β_0, β_2 = k_s·k_3·1.5·β_0",
            "k_2 = 1.05 - 0.0073·h_p (no joint) or 0.86 - 0.0037·h_p, k_3 = 0.036·t_f + 1",
            "t_f = h_p/β_p - 4 (wood) or 2.8·h_p - 14 (gypsum A)",
            "t_f = t_ch + (l_f - 10 - h_p)/(k_s·k_2·1.5·k_j·β_0) (gypsum F)",
            "k_mod,fi = a_0 - a_1·d_char,n/h",
        ),
        assumptions=(
            "The batts fill the cavity and stay in place, and the fire burns on one side.",
            "Without char the member already loses strength from heat, so the factor starts below 1.",
        ),
        limitations=(
            EC5_FIRE_SCOPE,
            "For the standard fire up to 60 minutes. Studs must be held against buckling within the wall, and joists against tipping.",
            "Fire on both sides of a wall has other factors, which the standard gives only for studs of 145 mm.",
            "Cavities without insulation follow Annex D and mechanical/J-9005.",
            "The wall or floor must also keep out heat and flames, see mechanical/J-9011.",
        ),
        sources=(
            en1995_fire(
                "Annex C and 3.4.3.3",
                "Equations C.1 to C.14, Tables C1, C2 and C4, and the start of charring behind gypsum.",
            ),
        ),
        related=(
            "mechanical/J-9011",
            "mechanical/J-9005",
            "mechanical/J-9012",
            "mechanical/J-8206",
        ),
        formula=_formula,
    )
)
