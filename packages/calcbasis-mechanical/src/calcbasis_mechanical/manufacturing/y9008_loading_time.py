"""mechanical/Y-9008 — time to load and clamp a part by hand."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import POLGAR, scope_error

CALC_ID = "mechanical/Y-9008"


POUND = 0.45359237
SMALL, LARGE, LATHE, DRILL = (
    (1.0, 2.5, 5.0, 10.0, 15.0),
    (3.0, 8.0, 12.0, 25.0, 35.0),
    (0.2, 5.2, 20.0, 45.0),
    (0.5, 1.0, 2.5, 5.0, 10.0, 15.0),
)
VISE, QUICK, CLAMPS = (0.20, 0.22, 0.25, 0.28, 0.31), (0.13, 0.15, 0.18, 0.21, 0.24), (0.71, 0.74, 0.77, 0.81, 0.84)
TIMES = {  # weights in pounds, minutes
    "mill_vise": (SMALL, VISE),
    "mill_quick_vise": (SMALL, QUICK),
    "mill_clamps": (SMALL, CLAMPS),
    "cnc_vise": (LARGE, VISE),
    "cnc_quick_vise": (LARGE, QUICK),
    "cnc_clamps": (LARGE, CLAMPS),
    "lathe_chuck": (LATHE, (0.27, 0.39, 0.53, 0.88)),
    "lathe_collet": (LATHE[:3], (0.17, 0.26, 0.35)),
    "drill_vise": (DRILL, (0.13, 0.15, 0.17, 0.20, 0.22, 0.25)),
    "drill_quick_vise": (DRILL, (0.10, 0.12, 0.14, 0.17, 0.19, 0.22)),
    "saw_vise": (LARGE, (0.23, 0.28, 0.33, 0.41, 0.70)),
    "saw_quick_vise": (LARGE, (0.15, 0.20, 0.25, 0.33, 0.62)),
    "grinder_magnet": (LATHE[:3], (0.04, 0.09, 0.14)),
}


def _formula(v, ctx):
    weights, times = TIMES[v["fixture"]]
    pounds = v["weight"] / POUND
    if pounds > weights[-1] * (1.0 + 1.0e-6):
        raise scope_error(
            CALC_ID,
            f"the table for this clamping ends at {weights[-1] * POUND:.1f} kg.",
            "Heavier parts need a hoist; measure the time.",
        )
    pounds = min(pounds, weights[-1])
    if pounds < weights[0]:
        ctx.warn("light_part", "The part is lighter than the first one in the table; its time is used.")
        single = times[0]
    else:
        k = next(i for i in range(1, len(weights)) if pounds <= weights[i])
        single = times[k - 1] + (times[k] - times[k - 1]) * (pounds - weights[k - 1]) / (weights[k] - weights[k - 1])
    total = single * v["clampings"]
    cutting = v["cutting_time"] or 0.0
    each = total + cutting + v["setup_time"] / v["lot_size"]
    out = {
        "loading_time": single,
        "clamping_total": total,
        "part_time": each,
        "lot_time": each * v["lot_size"] / 60.0,
    }
    if v["cutting_time"] is not None:
        out["cutting_share"] = 100.0 * cutting / each
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Time to load and clamp a part by hand",
        version="1.0.0",
        summary="Time to pick up a part and clamp it in a vise, chuck, collet or with clamps, by the weight of the part, after the tables of an MIT booklet.",
        keywords=(
            "loading time",
            "clamping time",
            "fixturing time",
            "part handling",
            "装夹时间",
            "上下料时间",
            "辅助时间",
            "工时定额",
        ),
        inputs=(
            Param(
                "fixture",
                "Machine and way of clamping. The mill rows are for a manual vertical mill, the cnc rows for a CNC mill or a horizontal mill.",
                kind="choice",
                choices=(
                    "mill_vise",
                    "mill_quick_vise",
                    "mill_clamps",
                    "cnc_vise",
                    "cnc_quick_vise",
                    "cnc_clamps",
                    "lathe_chuck",
                    "lathe_collet",
                    "drill_vise",
                    "drill_quick_vise",
                    "saw_vise",
                    "saw_quick_vise",
                    "grinder_magnet",
                ),
            ),
            Param("weight", "Weight of the part.", unit="kg", symbol="m", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "clampings",
                "Number of times that the part is clamped.",
                symbol="n",
                required=False,
                default=1.0,
                default_reason="clamped once",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "setup_time",
                "Time to set up the machine for the lot.",
                unit="min",
                symbol="t_r",
                required=False,
                default=0.0,
                default_reason="machine is ready",
                hard_min=0.0,
            ),
            Param(
                "lot_size",
                "Parts in the lot.",
                symbol="N",
                required=False,
                default=1.0,
                default_reason="single part",
                hard_min=1.0,
                whole=True,
            ),
            Param(
                "cutting_time",
                "Cutting time per part.",
                unit="min",
                symbol="t_m",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("loading_time", "Time for one clamping.", "min", "t_l"),
            Output("clamping_total", "Time for all clampings of a part.", "min", "t_a"),
            Output("part_time", "Time per part with set-up share and cutting.", "min", "t_p"),
            Output("lot_time", "Time for the lot.", "hour", "t_N"),
            Output("cutting_share", "Cutting time over the time per part.", "percent", "x"),
        ),
        formulas=(
            "t_l = t_i + (t_j − t_i)·(m − m_i)/(m_j − m_i)",
            "t_a = n·t_l",
            "t_p = t_a + t_m + t_r/N",
        ),
        assumptions=(
            "The part is lifted by hand and clamped without aligning it with a dial gauge.",
            "Between two weights of the table the time grows evenly.",
        ),
        limitations=(
            "The times come from a booklet for a model shop of 1996. A pallet, a robot or a hydraulic fixture changes them fully.",
            "Unloading, cleaning and measuring are not named in the source and may come on top.",
        ),
        sources=(POLGAR,),
        related=(
            "mechanical/Y-9001",
            "mechanical/Y-9007",
            "mechanical/Y-9101",
        ),
        formula=_formula,
    )
)
