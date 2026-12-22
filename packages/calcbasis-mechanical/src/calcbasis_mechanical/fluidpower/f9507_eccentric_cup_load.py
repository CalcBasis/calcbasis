"""mechanical/F-9507 — suction cups under a load off centre."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._oil import positive
from ._vacuum import ACCELERATION, MASS, SCHMALZ_FORCE, VACUUM, G, cup_area

CALC_ID = "mechanical/F-9507"

CUP_GRID = Source(
    title="CalcBasis derivation: rigid part on a grid of equal springs",
    license_status="own_derivation",
    note="Even share of the weight plus a part that grows with the distance from the middle, as for a group of bolts.",
)


def _spread(count: int, spacing: float | None) -> float:
    # Sum of the squared distances of one row from its middle.
    return 0.0 if count == 1 else spacing**2 * count * (count**2 - 1) / 12.0


def _formula(v, ctx):
    nx, ny = int(round(v["cups_x"])), int(round(v["cups_y"]))
    ex, ey = v["offset_x"], v["offset_y"]
    for count, axis, offset in ((nx, "x", ex), (ny, "y", ey)):
        if count > 1 and v["spacing_" + axis] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give spacing_{axis} for {count} cups in that direction.",
                hint="The distance from the middle of one cup to the middle of the next.",
            )
        if count == 1 and offset > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a single row of cups cannot hold a load beside it in the {axis} direction. No result is "
                "returned.",
                hint="Put the row over the centre of gravity, or add a second row.",
            )
    force = v["mass"] * (G + v["acceleration"])
    n = nx * ny
    extra = 0.0
    if nx > 1:
        extra += ex * (nx - 1) * v["spacing_x"] / 2.0 / (ny * _spread(nx, v["spacing_x"]))
    if ny > 1:
        extra += ey * (ny - 1) * v["spacing_y"] / 2.0 / (nx * _spread(ny, v["spacing_y"]))
    highest, lowest = force * (1.0 / n + extra), force * (1.0 / n - extra)
    if lowest < 0.0:
        ctx.warn(
            "cups_pressed",
            "The load lies so far out that the cups on the other side are pressed instead of pulled. Real cups give way "
            "there, so the far cups carry more than shown: move the gripper over the centre of gravity.",
        )
    need = highest * v["safety_factor"]
    out = {
        "highest_cup_force": highest,
        "lowest_cup_force": lowest,
        "uneven_factor": highest * n / force,
        "cup_diameter_needed": 10.0 * math.sqrt(4.0 * need / (10.0 * v["vacuum"]) / math.pi),
        "total_force": force,
    }
    if v["cup_diameter"] is not None:
        hold = 10.0 * v["vacuum"] * cup_area(v["cup_diameter"])
        out["safety"] = hold / highest
        if hold < need * (1.0 - 1e-9):
            ctx.warn(
                "cup_too_small",
                f"The outer cup reaches a safety of {out['safety']:.2f}, below the {v['safety_factor']:g} asked for.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Suction cups with the load off centre: force on the outer cup",
        version="1.0.0",
        summary=(
            "Force on the most and the least loaded cup of a rectangular suction gripper when the centre of "
            "gravity of the part lies beside its middle, with the cup diameter this needs."
        ),
        keywords=(
            "eccentric load vacuum gripper",
            "off-centre load",
            "centre of gravity suction cups",
            "uneven cup load",
            "vacuum gripper layout",
            "吸盘偏心载荷",
            "吸盘布置",
            "重心偏移吸盘",
            "偏载吸盘",
            "吸盘受力不均",
        ),
        inputs=(
            MASS,
            ACCELERATION,
            Param("cups_x", "Cups in a row along x.", symbol="n_x", hard_min=1.0, whole=True),
            Param("cups_y", "Rows along y.", symbol="n_y", hard_min=1.0, whole=True),
            positive("spacing_x", "Distance between neighbouring cups along x.", "mm", "s_x", required=False),
            positive("spacing_y", "Distance between neighbouring rows along y.", "mm", "s_y", required=False),
            Param(
                "offset_x",
                "Distance of the centre of gravity from the middle of the cups along x.",
                unit="mm",
                symbol="e_x",
                hard_min=0.0,
            ),
            Param(
                "offset_y",
                "The same along y.",
                unit="mm",
                symbol="e_y",
                required=False,
                default=0.0,
                default_reason="in the middle along y",
                hard_min=0.0,
            ),
            VACUUM,
            Param(
                "safety_factor",
                "Safety factor of the holding force.",
                symbol="S",
                required=False,
                default=2.0,
                default_reason="Schmalz gives 1.5 for smooth, dense parts and 2 or more for others",
                hard_min=1.0,
            ),
            positive("cup_diameter", "Effective diameter of the cups, to get the safety.", "mm", "d", required=False),
        ),
        outputs=(
            Output("highest_cup_force", "Pull on the most loaded cup.", "N", "F_max"),
            Output("lowest_cup_force", "Pull on the least loaded cup; negative when it is pressed.", "N", "F_min"),
            Output("uneven_factor", "Highest cup force over an even share.", "1", "k_e"),
            Output("cup_diameter_needed", "Effective cup diameter for the outer cup.", "mm", "d_S"),
            Output("safety", "Safety of the outer cup.", "1", "S_c"),
            Output("total_force", "Weight and acceleration of the part.", "N", "F", intermediate=True),
        ),
        formulas=(
            "F = m·(g + a), n = n_x·n_y",
            "J_x = n_y·s_x²·n_x·(n_x² − 1)/12, J_y = n_x·s_y²·n_y·(n_y² − 1)/12",
            "k = e_x·(n_x − 1)·s_x/(2·J_x) + e_y·(n_y − 1)·s_y/(2·J_y)",
            "F_max = F·(1/n + k), F_min = F·(1/n − k)",
            "k_e = n·F_max/F",
            "d_S = √[4·S·F_max/(π·p_u)]",
            "S_c = π/4·d²·p_u/F_max",
        ),
        assumptions=(
            ("The part is stiff, level and lifted from above; all cups are equal and equally springy."),
            ("The holding force acts on the full effective area of a cup."),
        ),
        limitations=(
            ("Thin sheets bend and load the cups in the middle more."),
            (
                "For parts held on an upright face use mechanical/F-9502 and keep the centre of gravity close to "
                "the cups."
            ),
        ),
        sources=(
            CUP_GRID,
            SCHMALZ_FORCE,
        ),
        related=(
            "mechanical/F-9502",
            "mechanical/F-9503",
            "mechanical/F-9501",
        ),
        formula=_formula,
    )
)
