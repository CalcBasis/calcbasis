"""mechanical/R-9404 — Concrete pole or small support: bending at the ground (GB/T 50010)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import not_negative, positive
from ..loads._gb_live_sources import gb55001
from ._beam import (
    BARS,
    CONCRETE_GRADE,
    SCOPE,
    gb50010,
    statics,
)
from ._ring import ring_area, ring_strength
from .r9201_tower_shaft_section import gb50342
from .r9202_tower_second_order import tower_sway

CALC_ID = "mechanical/R-9404"


def _formula(v, ctx):
    outer = v["foot_diameter"] / 2.0
    if v["wall"] >= v["top_diameter"] / 2.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the wall is thicker than the radius at the top.",
            hint="Diameter and wall are both in mm.",
        )
    ring = {**v, "outer_radius": outer, "inner_radius": outer - v["wall"]}
    ring_area(ring, CALC_ID)
    factor = v["wind_factor"]
    drag = factor * v["wind_pressure"] * v["drag_factor"] / 1000.0
    loads = {
        **v,
        "base_diameter": v["foot_diameter"],
        "base_wall": v["wall"],
        "top_wall": v["wall"],
        "base_wind": drag * v["foot_diameter"],
        "top_wind": drag * v["top_diameter"],
        "top_force": factor * v["top_wind_force"] + v["line_factor"] * v["line_pull"],
        "unit_weight": v["weight_factor"] * v["unit_weight"],
        "top_weight": v["weight_factor"] * v["top_weight"],
        "sun_difference": 0.0,
        "settlement_movement": 0.0,
        "building_lean": v["lean"],
    }
    found = tower_sway(loads, v["stiffness_factor"])
    if found is None:
        raise CalcError(
            "no_solution",
            f"{CALC_ID}: the pole falls over under its own weight.",
            hint="It is too slender for the weight at its top.",
        )
    turn, extra, weight, bend, _, top = found
    moment = turn + extra
    push = weight
    strength = ring_strength(ring, push, CALC_ID)
    able = strength.concrete + strength.bars
    foot_shear = loads["top_force"] + (loads["base_wind"] + loads["top_wind"]) / 2.0 * v["height"]
    result = {
        "foot_moment": moment / 1e6,
        "load_moment": turn / 1e6,
        "extra_moment": extra / 1e6,
        "foot_force": push / 1000.0,
        "foot_shear": foot_shear,
        "top_movement": top,
        "movement_ratio": v["height"] * 1000.0 / bend if bend > 0.0 else None,
        "moment_strength": able / 1e6,
        "utilization": 100.0 * moment / able,
    }
    if moment > able * (1.0 + 1e-9):
        ctx.warn("too_weak", "The moment at the ground is above the strength. Use more bars or a larger foot.")
    return {name: value for name, value in result.items() if value is not None}


register(
    Calculation(
        id=CALC_ID,
        name="Concrete pole or small support: bending at the ground (GB/T 50010)",
        version="1.0.0",
        summary="Strength at the ground of a hollow round concrete pole that carries a lamp, a line or an antenna, with wind, a pull at the top and the extra moment of its own weight.",
        keywords=(
            "pole",
            "lamp post",
            "mast",
            "antenna",
            "ring section",
            "spun concrete",
            "cantilever",
            "wind",
            "second order",
            "电杆",
            "灯杆",
            "混凝土杆",
            "环形截面",
            "小型支架",
            "根部弯矩",
        ),
        inputs=(
            positive("height", "Height of the pole above the ground.", "m", "H"),
            positive("foot_diameter", "Outer diameter at the ground.", "mm", "d_1"),
            positive("top_diameter", "Outer diameter at the top.", "mm", "d_2"),
            positive("wall", "Thickness of the wall.", "mm", "t"),
            CONCRETE_GRADE,
            BARS,
            positive("bar_radius", "Radius of the circle through the bars at the ground.", "mm", "r_s"),
            positive("bar_area", "Area of all bars at the ground. At least 6 bars, spread evenly.", "mm**2", "A_s"),
            not_negative(
                "wind_pressure", "Wind pressure with its height factor and its gusts, characteristic.", "kPa", "w_k"
            ),
            Param(
                "drag_factor",
                "Shape factor of the round pole.",
                unit="1",
                symbol="μ_s",
                default=0.7,
                default_reason="a rough round pole; check your wind code",
                hard_min=0.3,
                hard_max=2.0,
            ),
            not_negative(
                "top_wind_force", "Wind force on the lamp, sign or antenna at the top, characteristic.", "kN", "F_w"
            ),
            Param(
                "line_pull",
                "Pull of a line at the top, in the direction of the wind, characteristic.",
                unit="kN",
                symbol="F_z",
                default=0.0,
                default_reason="no line",
                hard_min=0.0,
            ),
            not_negative("top_weight", "Weight at the top, characteristic.", "kN", "G_t"),
            Param(
                "unit_weight",
                "Unit weight of the concrete with its bars.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "lean",
                "Lean of the pole from building and from the soil.",
                unit="mm/m",
                symbol="i_b",
                default=5.0,
                default_reason="1/200",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "wind_factor",
                "Load factor of the wind.",
                unit="1",
                symbol="γ_w",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "line_factor",
                "Load factor of the pull of the line.",
                unit="1",
                symbol="γ_z",
                default=1.5,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "weight_factor",
                "Load factor of the weights.",
                unit="1",
                symbol="γ_G",
                default=1.3,
                default_reason="GB 55001, 3.1.13",
                hard_min=1.0,
                hard_max=1.5,
            ),
            Param(
                "stiffness_factor",
                "Stiffness of the pole with cracks over E_c·I.",
                unit="1",
                symbol="k",
                default=0.65,
                default_reason="GB 50342, 7.2.2, ordinary bars",
                hard_min=0.2,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("foot_moment", "Design moment at the ground.", "kN*m", "M"),
            Output("load_moment", "Part of wind and line.", "kN*m", "M_1"),
            Output("extra_moment", "Part of the weights on the bent and leaning pole.", "kN*m", "ΔM"),
            Output("foot_force", "Design force along the pole at the ground.", "kN", "N"),
            Output("foot_shear", "Design shear force at the ground.", "kN", "V"),
            Output("top_movement", "Movement of the top under the design loads.", "mm", "u"),
            Output("movement_ratio", "Height over the movement from wind and line alone.", "1", "H/u_w"),
            Output("moment_strength", "Bending strength at the ground together with N.", "kN*m", "M_u"),
            Output("utilization", "Moment over strength.", "percent", "η"),
        ),
        formulas=(
            "w(z) = γ_w·w_k·μ_s·d(z)",
            "F = γ_w·F_w + γ_z·F_z",
            "M_1 = F·H + ∫w(z)·z dz, V = F + ∫w(z) dz",
            "B = k·E_c·I(z), ΔM = Σγ_G·G_j·Y_j with the full movement Y, repeated until it stands still",
            "N = γ_G·(G_t + ∫γ·A(z) dz)",
            "M = M_1 + ΔM",
            "M_u from GB/T 50010, E.0.3, for a ring with N",
        ),
        assumptions=(
            "The diameter changes in a straight line, and the wall is the same over the height.",
            "The pole is held fully at the ground.",
            "All bars reach the ground section and are spread evenly.",
        ),
        limitations=(
            SCOPE,
            "The inner radius at the ground must be at least half of the outer one.",
            "Check other heights too if bars stop above the ground or if there is a door for cables. A door weakens the section a lot (mechanical/R-9201).",
            "Cracks, shear, torsion from an arm on one side and the foundation are not covered.",
            "For power line poles use the code for overhead lines. It has its own load factors.",
            "The pole swings in the wind. Thin poles can also swing across the wind.",
        ),
        sources=(
            gb50010("E.0.3 and E.0.4", "Ring section."),
            gb50342("7.2.2 to 7.2.4", "Stiffness and extra moment."),
            gb55001("3.1.13", "Load factors."),
            statics,
        ),
        related=(
            "mechanical/R-9202",
            "mechanical/R-9201",
            "mechanical/R-4106",
        ),
        formula=_formula,
    )
)
