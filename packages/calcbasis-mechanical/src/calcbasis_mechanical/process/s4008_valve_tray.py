"""mechanical/S-4008 — number of valves on a valve tray."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import VALVE_TRAY, positive

CALC_ID = "mechanical/S-4008"


def _formula(v, ctx):
    flow, root = v["vapor_flow"] / 3600.0, math.sqrt(v["vapor_density"])
    hole = math.pi * (v["hole_diameter"] / 1000.0) ** 2 / 4.0
    wanted = v["kinetic_factor"] / root
    needed = max(1, math.ceil(flow / (hole * wanted) - 1e-9))
    n = needed if v["valves"] is None else v["valves"]
    u = flow / (n * hole)
    factor = u * root
    weep = 5.5 / root * n * hole
    out = {
        "wanted_velocity": wanted,
        "needed_valves": float(needed),
        "hole_velocity": u,
        "actual_factor": factor,
        "weep_flow": weep * 3600.0,
        "turndown": factor / 5.5,
    }
    if v["column_diameter"] is not None:
        out["open_share"] = n * (v["hole_diameter"] / v["column_diameter"]) ** 2
    level = v["kinetic_factor"] if v["valves"] is None else factor
    if level > 12.0 * (1.0 + 1e-9):
        ctx.warn("too_few_valves", "The kinetic factor is above the usual 9 to 12; take more valves.")
    elif level < 5.5 * (1.0 - 1e-9):
        ctx.warn("weeping", "The vapour is too slow; more than about 10 per cent of the liquid weeps through.")
    elif level < 9.0 * (1.0 - 1e-9):
        ctx.warn("many_valves", "The kinetic factor is below the usual 9 to 12, so the valves are partly open.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Valve tray: number of valves from the kinetic factor",
        version="1.0.0",
        summary=(
            "Number of float valves on a tray from the vapour flow and the kinetic factor in the holes, with the "
            "factor that a chosen number gives and the vapour flow at which the tray starts to weep."
        ),
        keywords=(
            "valve tray",
            "float valve tray",
            "number of valves",
            "F1 valve",
            "valve hole F-factor",
            "valve tray turndown",
            "浮阀塔",
            "浮阀数",
            "阀孔动能因子",
            "阀孔气速",
            "F1型浮阀",
            "浮阀塔板",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the conditions on the tray.", "m**3/h", "Q_v"),
            positive("vapor_density", "Density of the vapour.", "kg/m**3", "ρ_v"),
            positive(
                "kinetic_factor",
                "Wanted kinetic factor in the holes; usual 9 to 12 for F1 valves.",
                "kg**0.5/(m**0.5*s)",
                "F_0",
                required=False,
                default=10.5,
                default_reason="middle of the usual range",
            ),
            positive(
                "hole_diameter",
                "Diameter of a valve hole.",
                "mm",
                "d_0",
                required=False,
                default=39,
                default_reason="F1 valve",
            ),
            positive(
                "valves",
                "Number of valves of an existing or drawn tray.",
                "1",
                "N_g",
                required=False,
                whole=True,
                hard_max=100000,
            ),
            positive(
                "column_diameter",
                "Inside diameter of the column, for the share of open area.",
                "mm",
                "D",
                required=False,
            ),
        ),
        outputs=(
            Output("wanted_velocity", "Velocity in the holes for the wanted factor.", "m/s", "u_w"),
            Output("needed_valves", "Number of valves for the wanted factor.", "1", "N"),
            Output("hole_velocity", "Velocity in the holes of the tray.", "m/s", "u_0"),
            Output("actual_factor", "Kinetic factor of the tray.", "kg**0.5/(m**0.5*s)", "F_a"),
            Output(
                "weep_flow",
                "Vapour flow at a factor of 5.5, where about 10 per cent of the liquid weeps.",
                "m**3/h",
                "Q_w",
            ),
            Output("turndown", "Vapour flow over the one at the weeping limit.", "1", "x_t"),
            Output("open_share", "Area of the holes over that of the column.", "1", "φ"),
        ),
        formulas=(
            "u_w = F_0/ρ_v^0.5",
            "N = 4·Q_v/(π·d_0²·u_w), rounded up",
            "u_0 = 4·Q_v/(π·d_0²·N), F_a = u_0·ρ_v^0.5, with N_g if given",
            "Q_w = 5.5·π·d_0²·N/(4·ρ_v^0.5), x_t = F_a/5.5",
            "φ = N·(d_0/D)²",
        ),
        assumptions=(
            ("All valves carry the same flow."),
            ("The weeping limit is the middle of 5 to 6 in the source."),
        ),
        limitations=(
            (
                "The range of 9 to 12 holds for F1 valves with holes of 39 mm. For other valves enter the value "
                "of the maker."
            ),
            ("Pressure loss, flooding and the layout of the valves on the tray are not part of it."),
        ),
        sources=(VALVE_TRAY,),
        related=(
            "mechanical/S-4001",
            "mechanical/S-4005",
            "mechanical/S-4003",
        ),
        formula=_formula,
    )
)
