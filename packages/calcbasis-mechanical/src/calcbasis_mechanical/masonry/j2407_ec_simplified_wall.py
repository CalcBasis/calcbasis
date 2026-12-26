"""mechanical/J-2407 — masonry wall by the simplified method (Eurocode 6 Part 3)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC_DESIGN_STRENGTH, EC_SCOPE, between, en1996_3, missing, scope_error

CALC_ID = "mechanical/J-2407"


_SPAN = {"simple": 1.0, "continuous": 0.7, "two_way": 0.7, "two_way_continuous": 0.5}
_WIND = ((0.05, 0.12, 0.017), (0.10, 0.12, 0.019), (0.20, 0.14, 0.022), (0.30, 0.15, 0.025), (0.50, 0.23, 0.031))


def _height_factor(v):
    top = 0.75 if v["floors"] == "rigid" and v["position"] == "intermediate" else 1.0
    if v["held_sides"] == "0":
        return top
    if v["wall_length"] is None:
        raise missing(CALC_ID, "a wall with held sides needs wall_length.", "Give the length to the cross wall.")
    return min(top, (1.5 if v["held_sides"] == "1" else 0.5) * v["wall_length"] / v["height"])


def _check_span(v):
    span, strength, full = v["floor_span"], v["strength"], v["wall_thickness"] * v["strength"]
    if span is None:
        raise missing(CALC_ID, "an end wall needs floor_span.", "Give the span of the floor on the wall.")
    longest = 7.0
    if v["force"] > (0.2 if v["unit_group"] == "1" else 0.1) * full:
        longest = min(4.5 + v["wall_thickness"] / 100.0, 7.0 if strength > 2.5 else 6.0)
    if span > longest * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID,
            f"the simplified method allows a floor span of {longest:.3g} m here.",
            "Use mechanical/J-2401 with the moments from the floor.",
        )
    return span * _SPAN[v["floor_system"]]


def _wind_thickness(v):
    smallest = v["smallest_force"]
    if smallest is None:
        raise missing(CALC_ID, "wind_load needs smallest_force.", "Give the smallest load at the top of the storey.")
    level = max(smallest / (v["wall_thickness"] * v["strength"]), 0.05)
    if level > 0.5:
        raise scope_error(CALC_ID, "Table 4.1 ends at N_min/(t·f_d) = 0.5.", "Use mechanical/J-2401.")
    for (low, one, two), (high, one_next, two_next) in zip(_WIND, _WIND[1:], strict=False):
        if level <= high:
            share = (level - low) / (high - low)
            first, second = between(one, one_next, share), between(two, two_next, share)
            break
    height = v["height"]
    return 1000.0 * (first * v["wind_load"] * height**2 / smallest + second * height)


def _formula(v, ctx):
    thickness, position = v["wall_thickness"], v["position"]
    factor = _height_factor(v)
    slenderness = 1000.0 * factor * v["height"] / (v["effective_thickness"] or thickness)
    if slenderness > 27.0:
        raise scope_error(CALC_ID, "the slenderness ratio is above 27.", "Use a thicker wall or closer cross walls.")
    reduction = 0.85 - 0.0011 * slenderness**2
    needed = 0.0
    if position != "intermediate":
        reduction = min(reduction, 1.3 - _check_span(v) / 8.0)
        if position == "top_end":
            reduction = min(reduction, 0.4)
        if v["wind_load"] > 0.0:
            needed = _wind_thickness(v)
            if needed > thickness:
                ctx.warn("too_thin_for_wind", "The wall is thinner than the simplified method asks for with this wind.")
    capacity = reduction * thickness * v["strength"]
    if v["force"] > capacity:
        ctx.warn("overloaded", "The vertical load is above what the wall carries.")
    return {
        "utilization": v["force"] / capacity,
        "capacity": capacity,
        "reduction_factor": reduction,
        "slenderness": slenderness,
        "height_factor": factor,
        "thickness_for_wind": needed,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Masonry wall by the simplified method (Eurocode 6 Part 3)",
        version="1.0.0",
        summary="Vertical load that a wall in an ordinary building carries, by the simplified method that needs no moments, with its limits for span and wind.",
        keywords=(
            "simplified method",
            "masonry wall",
            "vertical load",
            "small building",
            "end support",
            "简化计算",
            "墙体承载力",
            "端支座",
            "Eurocode 6",
            "EN 1996",
            "欧标砌体",
        ),
        inputs=(
            Param(
                "position",
                "intermediate: floors on both sides. end: the wall is the end support of a floor. top_end: end support of the top floor or roof.",
                kind="choice",
                choices=("intermediate", "end", "top_end"),
            ),
            Param(
                "force",
                "Design load per metre of wall.",
                unit="kN/m",
                symbol="N_Ed",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "wall_thickness",
                "Thickness of the wall or of the loaded leaf.",
                unit="mm",
                symbol="t",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "effective_thickness",
                "Effective thickness, for a cavity wall or one with piers (mechanical/J-1308).",
                unit="mm",
                symbol="t_ef",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "height",
                "Clear storey height.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=4.0,
            ),
            EC_DESIGN_STRENGTH,
            Param(
                "floors",
                "rigid: concrete floors with a bearing of 2/3 of the wall and 85 mm or more. hinged: timber floors or ring beams that hold the wall but let it turn.",
                kind="choice",
                choices=("rigid", "hinged"),
            ),
            Param(
                "held_sides",
                "Upright edges held by cross walls: 0, 1 or 2.",
                kind="choice",
                choices=("0", "1", "2"),
                required=False,
                default="0",
                default_reason="no cross walls count",
            ),
            Param(
                "wall_length",
                "Length between the cross walls, or from the cross wall to the free edge.",
                unit="m",
                symbol="l",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_span",
                "Span of the floor that ends on the wall, up to 7 m. Needed for end and top_end.",
                unit="m",
                symbol="l_f",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "floor_system",
                "simple: one span. continuous: over several spans. two_way or two_way_continuous: spans both ways, on a wall no longer than twice the span.",
                kind="choice",
                choices=("simple", "continuous", "two_way", "two_way_continuous"),
                required=False,
                default="simple",
                default_reason="one span, which is the safe choice",
            ),
            Param(
                "unit_group",
                "Group of the units, 1 or 2 to 4.",
                kind="choice",
                choices=("1", "2_to_4"),
                required=False,
                default="2_to_4",
                default_reason="the safe choice",
            ),
            Param(
                "wind_load",
                "Design wind load on an end wall.",
                unit="kN/m**2",
                symbol="q_w",
                required=False,
                default=0.0,
                default_reason="no wind on this wall",
                hard_min=0.0,
            ),
            Param(
                "smallest_force",
                "Smallest design load per metre at the top of the storey. Needed with wind.",
                unit="kN/m",
                symbol="N_min",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("utilization", "Load over the capacity.", "1", "u"),
            Output("capacity", "Load per metre that the wall carries.", "kN/m", "N_Rd"),
            Output("reduction_factor", "Reduction factor for slenderness and eccentricity.", "1", "Φ_s"),
            Output("slenderness", "Slenderness ratio, at most 27.", "1", "λ"),
            Output("height_factor", "Factor for the effective height.", "1", "ρ_n"),
            Output("thickness_for_wind", "Smallest thickness for the wind load; 0 without wind.", "mm", "t_w"),
        ),
        formulas=(
            "N_Ed ≤ N_Rd = Φ_s·t·f_d",
            "Φ_s = 0.85 − 0.0011·λ², λ = ρ_n·h/t_ef ≤ 27",
            "end support: also Φ_s ≤ 1.3 − l_f,ef/8 ≤ 0.85; top floor or roof: also Φ_s ≤ 0.4",
            "ρ_2 = 0.75 (rigid floors, intermediate), else 1.0; ρ_3 = 1.5·l/h ≤ ρ_2; ρ_4 = l/(2·h) ≤ ρ_2",
            "l_f,ef = l_f (simple), 0.7·l_f (continuous or two_way), 0.5·l_f (two_way_continuous), l_f in m",
            "l_f ≤ 7 m for N_Ed ≤ k_G·t·f_d, else min(4.5 + 10·t, 7 m; 6 m for f_d ≤ 2.5 MPa), k_G = 0.2 (group 1), 0.1",
            "wind: t ≥ c_1·q_w·h²/N_min + c_2·h, c_1, c_2 by N_min/(t·f_d) from Table 4.1",
        ),
        assumptions=(
            "Walls stand above each other, and floors and roof hold them at every storey.",
            "Floors rest on at least 0.4·t and 75 mm of the wall.",
            "Loads on floors and roof are at most 5 kN/m², and the creep coefficient of the masonry is at most 2.",
        ),
        limitations=(
            EC_SCOPE,
            "The height of the building has a limit that each country sets.",
            "The clear storey height is at most 3.2 m; the ground storey may have 4.0 m in a building higher than 7 m.",
            "Floors and roofs span at most 7 m, light roof trusses 14 m.",
        ),
        sources=(en1996_3("4.2, Table 4.1", "Conditions, equations 4.1 to 4.6 and the constants for wind."),),
        related=(
            "mechanical/J-2401",
            "mechanical/J-1308",
            "mechanical/J-1101",
            "mechanical/J-2405",
        ),
        formula=_formula,
    )
)
