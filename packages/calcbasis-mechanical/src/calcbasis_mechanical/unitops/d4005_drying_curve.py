"""mechanical/D-4005 — drying rate and critical moisture from weighings."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import DRYING_CURVE, positive, scope_error, share

CALC_ID = "mechanical/D-4005"


def _formula(v, ctx):
    rows, dry, area = v["readings"], v["dry_mass"], v["drying_area"]
    points = []  # mean moisture and rate between two weighings
    for a, b in zip(rows, rows[1:], strict=False):
        if b["time"] <= a["time"]:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the time must rise from reading to reading.",
                hint="Give the readings in the order in which they were taken.",
            )
        rate = (a["mass"] - b["mass"]) / (area * (b["time"] - a["time"]))
        points.append((0.5 * (a["mass"] + b["mass"]) / dry - 1.0, rate))
    if min(r["mass"] for r in rows) < dry:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: a reading is lighter than the dry solid.",
            hint="The mass of the readings includes the water; take off the tray.",
        )
    top = max(p[1] for p in points)
    if top <= 0.0:
        raise scope_error(CALC_ID, "the sample does not lose mass.", "Check the order of the readings.")
    limit = v["constant_band"]
    steady = [p for p in points if p[1] >= (1.0 - limit) * top]
    constant = sum(p[1] for p in steady) / len(steady)
    end = min(p[0] for p in steady)
    falling = [p for p in points if p[0] < end]
    out = {
        "initial_moisture": rows[0]["mass"] / dry - 1.0,
        "last_moisture": rows[-1]["mass"] / dry - 1.0,
        "constant_rate": constant,
        "constant_points": len(steady),
        "falling_points": len(falling),
        "water_removed": rows[0]["mass"] - rows[-1]["mass"],
        "last_rate": points[-1][1],
    }
    mean = sum(p[0] for p in falling) / len(falling) if falling else 0.0
    spread = sum((p[0] - mean) ** 2 for p in falling)
    if len(falling) < 2 or spread <= 0.0:
        ctx.warn("no_falling_rate", "Fewer than two points lie in the falling rate, so no critical moisture is given.")
        return out
    level = sum(p[1] for p in falling) / len(falling)
    slope = sum((p[0] - mean) * (p[1] - level) for p in falling) / spread
    if slope <= 0.0:
        ctx.warn("no_falling_rate", "The rate does not fall with the moisture, so no critical moisture is given.")
        return out
    out["falling_slope"] = slope
    out["critical_moisture"] = mean + (constant - level) / slope
    out["zero_rate_moisture"] = mean - level / slope
    if out["zero_rate_moisture"] < 0.0:
        ctx.warn("curved", "The line meets zero rate below zero moisture: the falling rate is curved.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Drying curve and critical moisture from test weighings",
        version="1.0.0",
        summary=(
            "Constant drying rate, critical moisture and the moisture at which drying ends, from the mass of a "
            "sample weighed during a drying test."
        ),
        keywords=(
            "drying curve",
            "critical moisture content",
            "drying rate curve",
            "drying test evaluation",
            "falling rate period",
            "干燥曲线",
            "临界含水率",
            "干燥速率曲线",
            "干燥实验数据",
        ),
        inputs=(
            Param(
                "readings",
                "Mass of the wet sample over the time, in the order of time.",
                symbol="m_i",
                kind="table",
                fields=(
                    Param("time", "Time since the start.", unit="hour", hard_min=0.0),
                    Param("mass", "Mass of the wet sample without its tray.", unit="kg", hard_min=0.0),
                ),
                min_rows=3,
                max_rows=200,
            ),
            positive("dry_mass", "Mass of the dry solid in the sample.", "kg", "m_s"),
            positive("drying_area", "Area that dries.", "m**2", "A"),
            share(
                "constant_band",
                "Rates within this share of the greatest one count as constant.",
                "y_c",
                required=False,
                default=0.1,
                default_reason="common scatter of weighings",
            ),
        ),
        outputs=(
            Output("constant_rate", "Drying rate in the constant period.", "kg/(m**2*hour)", "N_c"),
            Output("critical_moisture", "Moisture at which the rate begins to fall, per kg of dry solid.", "1", "X_c"),
            Output("zero_rate_moisture", "Moisture at which the falling rate line reaches zero.", "1", "X_0"),
            Output("falling_slope", "Slope of the falling rate over the moisture.", "kg/(m**2*hour)", "b_N"),
            Output("initial_moisture", "Moisture at the first reading.", "1", "X_1"),
            Output("last_moisture", "Moisture at the last reading.", "1", "X_2"),
            Output("last_rate", "Drying rate between the last two readings.", "kg/(m**2*hour)", "N_2"),
            Output("water_removed", "Water removed in the test.", "kg", "m_w"),
            Output("constant_points", "Intervals counted to the constant rate.", "1", "n_c"),
            Output("falling_points", "Intervals counted to the falling rate.", "1", "n_f"),
        ),
        formulas=(
            "X_i = m_i/m_s − 1",
            "N_j = (m_i − m_{i+1})/[A·(t_{i+1} − t_i)] at X_j = (X_i + X_{i+1})/2",
            "N_c = mean of all N_j ≥ (1 − y_c)·N_max",
            "N = a_N + b_N·X by least squares for the points with less moisture than those",
            "X_c = (N_c − a_N)/b_N, X_0 = −a_N/b_N",
            "m_w = m_1 − m_n, N_2 = N_{n−1}",
        ),
        assumptions=(
            ("The air, the thickness and the area stay the same during the test."),
            ("The falling rate is one straight line over the moisture."),
        ),
        limitations=(
            (
                "Differences of weighings enlarge every error; take readings with a loss well above the "
                "resolution of the balance."
            ),
            (
                "The critical moisture depends on the thickness and the drying rate; it does not carry over to a "
                "thicker layer."
            ),
        ),
        sources=(DRYING_CURVE,),
        related=(
            "mechanical/D-4001",
            "mechanical/D-4004",
            "mechanical/D-4008",
            "mechanical/D-4010",
        ),
        formula=_formula,
    )
)
