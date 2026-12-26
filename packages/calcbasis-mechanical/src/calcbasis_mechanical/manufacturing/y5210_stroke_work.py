"""mechanical/Y-5210 — work and power of a pressing stroke."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import STROKE_WORK, scope_error

CALC_ID = "mechanical/Y-5210"


def _formula(v, ctx):
    rows = v["curve"]
    if any(b["depth"] <= a["depth"] for a, b in zip(rows, rows[1:], strict=False)):
        raise scope_error(CALC_ID, "the depth must grow from row to row.", "Sort the rows and remove doubles.")
    top = max(r["force"] for r in rows)
    if top <= 0.0:
        raise scope_error(CALC_ID, "all forces are zero.", "Give the forces of the curve.")
    depth = rows[-1]["depth"] - rows[0]["depth"]
    # kN·mm = J
    work = sum(
        (a["force"] + b["force"]) / 2.0 * (b["depth"] - a["depth"]) for a, b in zip(rows, rows[1:], strict=False)
    )
    total = work + v["holder_force"] * depth
    out = {
        "work": total,
        "forming_work": work,
        "largest_force": top + v["holder_force"],
        "mean_force": work / depth,
        "fullness": work / (top * depth),
    }
    if v["stroke_rate"] is not None:
        out["power"] = total * v["stroke_rate"] / 60000.0 / v["efficiency"]
    if v["press_energy"] is not None:
        out["energy_use"] = 100.0 * total / v["press_energy"]
        if total > v["press_energy"] * (1.0 + 1e-9):
            ctx.warn("too_little_energy", "The press cannot give this work in one stroke: it slows down and may stall.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Work and power of a pressing stroke",
        version="1.0.0",
        summary="Work of drawing or forming from the force measured or computed at several depths, with the blank holder, the ratio to the largest force times the depth, the mean force and the power of the press.",
        keywords=(
            "drawing work",
            "press energy",
            "force-stroke curve",
            "press power",
            "拉深功",
            "压力机选择",
            "力行程曲线",
            "变形功",
            "电机功率",
        ),
        inputs=(
            Param(
                "curve",
                "Force over depth, in order of depth, starting at contact.",
                kind="table",
                fields=(
                    Param(
                        "depth", "Depth of the punch below the first contact.", unit="mm", symbol="h_i", hard_min=0.0
                    ),
                    Param("force", "Force of the punch at this depth.", unit="kN", symbol="F_i", hard_min=0.0),
                ),
                min_rows=2,
                max_rows=300,
            ),
            Param(
                "holder_force",
                "Force of the blank holder where the same drive carries it.",
                unit="kN",
                symbol="F_h",
                required=False,
                default=0.0,
                default_reason="not on this drive",
                hard_min=0.0,
            ),
            Param(
                "stroke_rate",
                "Working strokes per minute.",
                unit="1/min",
                symbol="n_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "efficiency",
                "Efficiency from motor to slide.",
                symbol="η",
                required=False,
                default=1.0,
                default_reason="power at the slide",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
            ),
            Param(
                "press_energy",
                "Work that the press gives in one stroke.",
                unit="J",
                symbol="W_x",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("work", "Work of one stroke.", "J", "W"),
            Output("forming_work", "Work of the punch force alone.", "J", "W_f"),
            Output("largest_force", "Largest force with the blank holder.", "kN", "F_x"),
            Output("mean_force", "Mean punch force over the depth.", "kN", "F_m"),
            Output("fullness", "Work of the punch over largest punch force times depth.", "1", "C"),
            Output("power", "Mean power of the motor.", "kW", "P"),
            Output("energy_use", "Work over the work the press can give.", "percent", "u_W"),
        ),
        formulas=(
            "W_f = Σ(F_i + F_(i+1))/2·(h_(i+1) − h_i)",
            "W = W_f + F_h·h",
            "C = W_f/(F_max·h)",
            "P = W·n_s/(60000·η)",
        ),
        assumptions=("The force runs straight from one point to the next.",),
        limitations=(
            "A press must also allow the force at the height where it occurs, long before the bottom of the stroke: check mechanical/Y-6010.",
            "Work stored in springs and cushions comes back only in part.",
        ),
        sources=(STROKE_WORK,),
        related=(
            "mechanical/Y-5203",
            "mechanical/Y-5006",
            "mechanical/Y-6010",
        ),
        formula=_formula,
    )
)
