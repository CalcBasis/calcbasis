"""mechanical/C-8703 — Tension in the anchors of a group (JGJ 145)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._anchors import SCOPE
from ._gb import jgj145, not_negative

CALC_ID = "mechanical/C-8703"


def _formula(v, ctx):
    rows = [{"y": r["y"] / 1000.0, "count": r["count"]} for r in v["rows"]]  # m
    if any(r["count"] < 1 or abs(r["count"] - round(r["count"])) > 1e-9 for r in rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: each row needs a whole number of anchors.",
            hint="count is the number of anchors at this y.",
        )
    total, force = sum(r["count"] for r in rows), v["tension"]
    centre = sum(r["count"] * r["y"] for r in rows) / total
    place = centre if v["load_y"] is None else v["load_y"] / 1000.0
    turn = v["moment"] + force * (place - centre)
    if force <= 0.0 and v["moment"] <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: there is no load.", hint="Give tension, moment or both.")
    if turn < -1e-9 * (force + v["moment"]):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the load pulls the anchors at small y more.",
            hint="Count y the other way, so that the moment about the centre pulls the rows at large y.",
        )
    spread = sum(r["count"] * (r["y"] - centre) ** 2 for r in rows)
    low = min(r["y"] for r in rows)
    if spread < 1e-12 and turn > 1e-9 * (force + v["moment"]):
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: one row of anchors cannot carry a moment.",
            hint="Add a second row, or treat the lever between anchors and pressed edge with C-4508.",
        )
    slope = turn / spread if spread > 1e-12 else 0.0
    if force / total + slope * (low - centre) >= -1e-12 * (force + turn):
        state = 1.0
        pulls = [force / total + slope * (r["y"] - centre) for r in rows]
    else:
        state = 2.0
        arms = sum(r["count"] * (r["y"] - low) ** 2 for r in rows)
        pulls = [(force * (place - low) + v["moment"]) * (r["y"] - low) / arms for r in rows]
    group = sum(r["count"] * p for r, p in zip(rows, pulls, strict=True))
    pulled = [r for r, p in zip(rows, pulls, strict=True) if p > 1e-9 * max(pulls)]
    number = sum(r["count"] for r in pulled)
    middle = sum(r["count"] * r["y"] for r in pulled) / number
    resultant = sum(r["count"] * p * r["y"] for r, p in zip(rows, pulls, strict=True)) / group
    highest = max(max(pulls), 1.1 * force / total)
    result = {
        "highest_tension": highest,
        "group_tension": group,
        "eccentricity": 1000.0 * abs(resultant - middle),
        "tension_count": number,
        "state": state,
        "elastic_tension": max(pulls),
        "compression": group - force,
        "centre_y": 1000.0 * centre,
    }
    if state == 2.0 and len(pulled) == 1:
        ctx.warn("one_row_pulled", "Only the outer row is pulled. The row on the pressed side carries no tension here.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Tension in the anchors of a group (JGJ 145)",
        version="1.0.0",
        summary="Tension in each row of a group of post-installed anchors under tension and bending, the total tension and its eccentricity for the check of the concrete cone, to JGJ 145-2013, 5.2.",
        keywords=(
            "which anchor is pulled the most",
            "anchor of a base plate",
            "哪个锚栓受拉最大",
            "anchor group",
            "post-installed anchor",
            "anchor tension",
            "eccentric tension",
            "base plate",
            "fixture",
            "后锚固",
            "群锚",
            "锚栓拉力",
            "偏心受拉",
            "受力最大锚栓",
            "轴心受拉",
            "锚栓群",
            "JGJ 145",
        ),
        inputs=(
            Param(
                "rows",
                "Rows of anchors across the plane of the moment.",
                kind="table",
                min_rows=1,
                max_rows=20,
                fields=(
                    Param(
                        "y",
                        "Place of the row, from any fixed line. The moment pulls the rows at large y.",
                        unit="mm",
                        symbol="y_i",
                    ),
                    Param(
                        "count",
                        "Number of anchors in the row.",
                        unit="1",
                        symbol="n_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            not_negative("tension", "Design tension on the fixture.", "kN", "N"),
            not_negative(
                "moment",
                "Design moment on the fixture, which pulls the rows at large y.",
                "kN*m",
                "M",
                default=0.0,
                default_reason="tension alone",
            ),
            Param(
                "load_y",
                "Place of the tension on the same scale as y. Without it the tension acts at the centre of the anchors.",
                unit="mm",
                symbol="y_N",
                required=False,
            ),
        ),
        outputs=(
            Output("highest_tension", "Design tension of the most loaded anchor.", "kN", "N_h"),
            Output("group_tension", "Sum of the tension of all pulled anchors.", "kN", "N_g"),
            Output("eccentricity", "Distance from the resultant to the centre of the pulled anchors.", "mm", "e_N"),
            Output("tension_count", "Number of pulled anchors.", "1", "n_t"),
            Output("state", "1: all anchors are pulled, 2: the row at smallest y is pressed.", "1", "k_s"),
            Output("elastic_tension", "Largest tension without the allowance for uneven load.", "kN", "N_e"),
            Output("compression", "Force between fixture and concrete.", "kN", "C"),
            Output("centre_y", "Centre of all anchors.", "mm", "y_c"),
        ),
        formulas=(
            "M_c = M + N·(y_N − y_c)",
            "N_i = N/n + M_c·(y_i − y_c)/Σ(y_i − y_c)², when no N_i is below 0",
            "N_i = (N·L + M)·y_i'/Σy_i'², otherwise; L = y_N − y_min, y_i' = y_i − y_min",
            "N_g = Σ N_i, C = N_g − N",
            "N_h = max(N_i, 1.1·N/n)",
            "e_N = Σ(N_i·y_i)/N_g − mean(y_i), pulled anchors only",
        ),
        assumptions=(
            "The fixture is stiff, and all anchors are equal.",
            "When part of the anchors is pulled, the fixture turns about the outer row on the pressed side, as the standard has it.",
        ),
        limitations=(
            SCOPE,
            "The factor 1.1 for uneven load is written for pure tension (5.2.1). It also sets the least value here.",
            "For bending in two directions the eccentricity is found for each direction alone (5.2.4).",
            "A fixture that is pressed on needs the balance of the concrete below it (C-4508).",
            "A thin fixture bends and adds prying forces, which are not in here.",
        ),
        sources=(jgj145("5.2.1 to 5.2.4", "Tension of the most loaded anchor, total tension and eccentricity."),),
        related=(
            "mechanical/C-8704",
            "mechanical/C-8705",
            "mechanical/C-8707",
            "mechanical/C-4508",
        ),
        formula=_formula,
    )
)
