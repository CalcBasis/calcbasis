"""mechanical/F-9101 — theoretical force and load ratio of a pneumatic cylinder."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import ROD_FITS, SMC_SELECTION, areas
from ._pneumatic import AIR_BORE, AIR_PRESSURE, AIR_ROD

CALC_ID = "mechanical/F-9101"

# Highest load ratio advised by the maker's selection guide, by kind of work.
LOAD_RATIO_LIMIT = {"static": 0.7, "dynamic": 0.5, "guided_horizontal": 1.0}


def _formula(v, ctx):
    a1, a2, _ = areas(v["bore_diameter"], v["rod_diameter"])
    push, pull = 10.0 * v["supply_pressure"] * a1, 10.0 * v["supply_pressure"] * a2
    limit = LOAD_RATIO_LIMIT[v["work"]]
    out = {
        "push_force": push,
        "pull_force": pull,
        "load_ratio_limit": limit,
        "usable_push_force": limit * push,
        "usable_pull_force": limit * pull,
    }
    if v["load"] is not None:
        out["push_load_ratio"] = v["load"] / push
        out["pull_load_ratio"] = v["load"] / pull
        for side in ("push", "pull"):
            ratio = out[f"{side}_load_ratio"]
            if ratio > limit:
                ctx.warn(
                    f"{side}_load_ratio_high",
                    f"The load ratio of the {side} stroke ({ratio:.2f}) is above {limit:g}, the most the selection "
                    f"guide advises for {v['work'].replace('_', ' ')} work.",
                )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Pneumatic cylinder force and load ratio",
        version="1.0.0",
        summary=(
            "Theoretical pushing force p·A_1 and pulling force p·A_2 of a double-acting air cylinder and the load "
            "ratio, load over theoretical force, compared with the most a maker's selection guide advises: 0.7 for "
            "static work such as clamping, 0.5 for moving a load, 1.0 for a load moved horizontally on a guide."
        ),
        keywords=(
            "pneumatic cylinder force",
            "air cylinder",
            "theoretical output",
            "load ratio",
            "load factor",
            "cylinder thrust",
            "clamping",
            "气缸推力",
            "气缸拉力",
            "负载率",
            "理论输出力",
        ),
        inputs=(
            AIR_BORE,
            AIR_ROD,
            AIR_PRESSURE,
            Param(
                "load",
                "Force the cylinder has to move or hold, for the load ratio.",
                unit="N",
                symbol="F",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "work",
                "Kind of work: static (clamping, pressing at low speed), dynamic (moving a load), or "
                "guided_horizontal (load carried by a guide, the cylinder overcomes its friction only).",
                kind="choice",
                choices=tuple(LOAD_RATIO_LIMIT),
                default="dynamic",
                default_reason="moving a load is the common case and the stricter one",
            ),
        ),
        outputs=(
            Output("push_force", "Theoretical pushing force.", "N", "F_1"),
            Output("pull_force", "Theoretical pulling force.", "N", "F_2"),
            Output("push_load_ratio", "Load over pushing force.", "1", "η_1"),
            Output("pull_load_ratio", "Load over pulling force.", "1", "η_2"),
            Output("usable_push_force", "Largest advised load when pushing.", "N", "F_1,max"),
            Output("usable_pull_force", "Largest advised load when pulling.", "N", "F_2,max"),
            Output("load_ratio_limit", "Largest advised load ratio for the kind of work.", "1", "η_max"),
        ),
        formulas=(
            "F_1 = p·π·D²/4",
            "F_2 = p·π·(D² − d²)/4",
            "η_1 = F/F_1, η_2 = F/F_2",
            "F_1,max = η_max·F_1, F_2,max = η_max·F_2",
        ),
        assumptions=(
            "The other side of the piston is vented to atmosphere, and seal friction is covered by the load ratio.",
        ),
        limitations=(
            "Double-acting cylinders; in a single-acting one the spring force has to be subtracted.",
            "For fast strokes the guide advises lower load ratios than 0.5. Cushioning, side load and buckling of "
            "the rod are separate checks.",
        ),
        checks=(ROD_FITS,),
        sources=(SMC_SELECTION,),
        related=("mechanical/F-9103", "mechanical/F-3002"),
        formula=_formula,
    )
)
