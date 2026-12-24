"""mechanical/C-5101 — Eccentricity of the loads on a raft (GB 50007, JGJ 6)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import SCOPE, gb50007, jgj6, positive, zero

CALC_ID = "mechanical/C-5101"


def _formula(v, ctx):
    length, width, rows = v["length"], v["width"], v["columns"]
    for r in rows:
        if not (0.0 <= r["x"] <= length and 0.0 <= r["y"] <= width):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a column at ({r['x']:g}, {r['y']:g}) m is not on the raft.",
                hint="Measure x and y from one corner of the raft.",
            )
    own = v["raft_weight"]
    load = sum(r["load"] for r in rows)
    total = load + own
    if total <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the loads pull the raft up.",
            hint="Give loads that press down as positive numbers.",
        )
    turn_x = sum(r["load"] * (r["x"] - length / 2.0) + r["moment_x"] for r in rows)
    turn_y = sum(r["load"] * (r["y"] - width / 2.0) + r["moment_y"] for r in rows)
    ex, ey = turn_x / total, turn_y / total
    limit_x, limit_y = length / 60.0, width / 60.0
    use = 100.0 * max(abs(ex) / limit_x, abs(ey) / limit_y)
    if use > 100.0 * (1.0 + 1e-9):
        ctx.warn(
            "too_far_from_the_centre",
            "The resultant lies farther from the centre than 0.1·W/A. Move an edge of the raft by the given length, or move the loads.",
        )
    reach = 6.0 * abs(ex) / length + 6.0 * abs(ey) / width
    if reach > 1.0 + 1e-9:
        ctx.warn(
            "edge_lifts",
            "The resultant is outside the core of the base, so a corner lifts. The largest and smallest pressure are left out.",
        )
    mean = total / (length * width)
    result = {
        "utilization": use,
        "eccentricity_x": ex,
        "eccentricity_y": ey,
        "limit_x": limit_x,
        "limit_y": limit_y,
        "extension_x": 2.0 * abs(ex),
        "extension_y": 2.0 * abs(ey),
        "total_load": total,
        "mean_pressure": mean,
    }
    if reach <= 1.0 + 1e-9:
        result.update(max_pressure=mean * (1.0 + reach), min_pressure=max(mean * (1.0 - reach), 0.0))
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Eccentricity of the loads on a raft (GB 50007, JGJ 6)",
        version="1.0.0",
        summary="Place of the resultant of all column loads on a rectangular raft, its distance from the centre of the base, and the check against 0.1·W/A of GB 50007-2011, 8.4.2, and JGJ 6-2011, 5.1.3.",
        keywords=(
            "raft eccentricity",
            "mat foundation",
            "centre of gravity of loads",
            "resultant of column loads",
            "tilt",
            "raft layout",
            "筏形基础",
            "偏心距",
            "基底形心",
            "荷载重心",
            "准永久组合",
            "0.1W/A",
            "GB 50007",
            "JGJ 6",
        ),
        inputs=(
            positive("length", "Side of the raft along x.", "m", "L"),
            positive("width", "Side of the raft along y.", "m", "B"),
            Param(
                "columns",
                "Loads on the raft in the quasi-permanent combination.",
                kind="table",
                min_rows=1,
                max_rows=200,
                fields=(
                    Param("x", "Place along the length, from a corner of the raft.", unit="m", symbol="x_i"),
                    Param("y", "Place along the width, from the same corner.", unit="m", symbol="y_i"),
                    Param("load", "Load of the column or wall.", unit="kN", symbol="N_i"),
                    Param(
                        "moment_x",
                        "Moment that presses the end at x = L down.",
                        unit="kN*m",
                        symbol="M_xi",
                        default=0.0,
                        default_reason="no moment along the length",
                    ),
                    Param(
                        "moment_y",
                        "Moment that presses the side at y = B down.",
                        unit="kN*m",
                        symbol="M_yi",
                        default=0.0,
                        default_reason="no moment along the width",
                    ),
                ),
            ),
            zero(
                "raft_weight",
                "Weight that acts at the centre of the raft: the raft itself and even loads on it.",
                "kN",
                "G",
                "the weight of the raft is left out, which gives a larger eccentricity",
            ),
        ),
        outputs=(
            Output("utilization", "Larger eccentricity over its limit.", "percent", "η"),
            Output(
                "eccentricity_x",
                "Distance of the resultant from the centre along the length. Positive towards x = L.",
                "m",
                "e_x",
            ),
            Output("eccentricity_y", "The same along the width. Positive towards y = B.", "m", "e_y"),
            Output("limit_x", "Limit along the length.", "m", "e_xl"),
            Output("limit_y", "Limit along the width.", "m", "e_yl"),
            Output(
                "extension_x", "Length to add at the end towards the resultant to bring the centre below it.", "m", "ΔL"
            ),
            Output("extension_y", "Width to add at the side towards the resultant.", "m", "ΔB"),
            Output("total_load", "All loads.", "kN", "N_t"),
            Output("mean_pressure", "Mean pressure below the raft.", "kPa", "p_m"),
            Output("max_pressure", "Pressure at the most loaded corner, if the whole base presses.", "kPa", "p_max"),
            Output("min_pressure", "Pressure at the opposite corner.", "kPa", "p_min"),
        ),
        formulas=(
            "N_t = Σ N_i + G",
            "e_x = Σ(N_i·(x_i − L/2) + M_xi)/N_t",
            "e_y = Σ(N_i·(y_i − B/2) + M_yi)/N_t",
            "e ≤ 0.1·W/A: e_xl = L/60, e_yl = B/60",
            "η = max(e_x/e_xl, e_y/e_yl), both without sign",
            "ΔL = 2·|e_x|, ΔB = 2·|e_y|",
            "p_m = N_t/(L·B)",
            "p_max, p_min = p_m·(1 ± 6·|e_x|/L ± 6·|e_y|/B)",
        ),
        assumptions=(
            "The raft is a rectangle and rigid, and each direction is checked by itself.",
            "The soil below the raft is the same everywhere.",
        ),
        limitations=(
            SCOPE,
            "The rule is for a single building on even soil. It keeps the tilt small; the settlement and the tilt need their own check.",
            "For another outline, find the centre and W/A of the outline yourself.",
            "The rule speaks of the lasting vertical loads. Leave wind and earthquake out.",
        ),
        sources=(
            gb50007("8.4.2", "Limit of the eccentricity in the quasi-permanent combination."),
            jgj6("5.1.3", "The same limit for rafts and box foundations."),
        ),
        related=(
            "mechanical/C-5007",
            "mechanical/C-2001",
            "mechanical/C-3305",
            "mechanical/C-1002",
        ),
        formula=_formula,
    )
)
