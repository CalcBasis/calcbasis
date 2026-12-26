"""mechanical/Y-5002 — stripping, pushing and ejecting force and total press force."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import FORCE_SUM, STAMPING, many, need, reject_unused

CALC_ID = "mechanical/Y-5002"


def _formula(v, ctx):
    force, build = v["blanking_force"], v["die_build"]
    out = {"stripping_force": v["stripping_factor"] * force}
    if build == "spring_stripper_eject_up":
        need(CALC_ID, v, ("ejecting_factor",), "ejecting upwards")
        reject_unused(CALC_ID, v, ("pushing_factor", "die_land"), "a die that ejects upwards")
        out["ejecting_force"] = v["ejecting_factor"] * force
        total = force + out["stripping_force"] + out["ejecting_force"]
    else:
        need(CALC_ID, v, ("pushing_factor", "die_land", "thickness"), "pushing the blanks down")
        reject_unused(CALC_ID, v, ("ejecting_factor",), "a die that pushes the blanks down")
        stuck = many(CALC_ID, v["die_land"] / v["thickness"], "blanks in the die")
        out |= {"blanks_in_die": stuck, "pushing_force": stuck * v["pushing_factor"] * force}
        total = force + out["pushing_force"]
        if build == "spring_stripper_push_down":
            total += out["stripping_force"]
    out["total_force"] = total
    if v["press_capacity"] is not None:
        out["capacity_use"] = total / v["press_capacity"]
        if out["capacity_use"] > 1.0:
            ctx.warn("press_too_small", "The total force is above the capacity of the press.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stripping, pushing and ejecting force and total press force",
        version="1.0.0",
        summary="Forces to strip the sheet from the punch and to push or eject the blank, and the total force on the press for the build of the die.",
        keywords=(
            "stripping force",
            "ejecting force",
            "knockout",
            "total press force",
            "卸料力",
            "推件力",
            "顶件力",
            "总冲压力",
        ),
        inputs=(
            Param("blanking_force", "Blanking force.", unit="kN", symbol="F", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "die_build",
                "Build of the die.",
                kind="choice",
                choices=("fixed_stripper_push_down", "spring_stripper_push_down", "spring_stripper_eject_up"),
            ),
            Param(
                "stripping_factor",
                "Stripping force over blanking force, from a table for material and thickness.",
                symbol="k_s",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "pushing_factor",
                "Pushing force for one blank over blanking force.",
                symbol="k_p",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "ejecting_factor",
                "Ejecting force over blanking force.",
                symbol="k_e",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "die_land",
                "Height of the straight wall of the die opening.",
                unit="mm",
                symbol="h",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "thickness",
                "Thickness of the sheet.",
                unit="mm",
                symbol="t",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "press_capacity",
                "Nominal force of the press.",
                unit="kN",
                symbol="F_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("stripping_force", "Force to strip the sheet from the punch.", "kN", "F_s"),
            Output("pushing_force", "Force to push the blanks down through the die.", "kN", "F_p"),
            Output("ejecting_force", "Force to eject the blank upwards.", "kN", "F_e"),
            Output("blanks_in_die", "Number of blanks that stick in the die.", "1", "n"),
            Output("total_force", "Force on the press.", "kN", "F_t"),
            Output("capacity_use", "Total force over the capacity.", "1", "u_F"),
        ),
        formulas=(
            "F_s = k_s·F, F_e = k_e·F",
            "F_p = n·k_p·F, n = h/t",
            "F_t = F + F_p (fixed stripper)",
            "F_t = F + F_s + F_p, F_t = F + F_s + F_e (spring stripper)",
        ),
        assumptions=(
            "A fixed stripper works on the way up and does not load the press during the cut; springs are pressed together during the cut.",
            "The number of blanks in the die is rounded up.",
        ),
        limitations=(
            "The factors depend on material, thickness, clearance and lubrication; take them from one table.",
            "A die opening that widens right below the edge holds at most one blank.",
        ),
        sources=(
            STAMPING,
            FORCE_SUM,
        ),
        related=(
            "mechanical/Y-5001",
            "mechanical/Y-5006",
            "mechanical/M-3601",
        ),
        formula=_formula,
    )
)
