"""mechanical/C-6304 — Drilled shaft: settlement from normalized load curves (FHWA)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import fhwa_soils, positive, zero

CALC_ID = "mechanical/C-6304"
SCOPE = "Follows the FHWA manual NHI-06-089. The curves come from load tests on drilled shafts and scatter."
# Share of the ultimate resistance (low, mean, high) over the settlement in percent of the diameter, read from the figures.
CLAY_SIDE = (
    (0, 0, 0, 0),
    (0.05, 0.157, 0.23, 0.467),
    (0.1, 0.293, 0.446, 0.724),
    (0.15, 0.418, 0.62, 0.855),
    (0.2, 0.523, 0.732, 0.921),
    (0.25, 0.606, 0.805, 0.956),
    (0.3, 0.675, 0.852, 0.978),
    (0.4, 0.776, 0.909, 1.002),
    (0.5, 0.835, 0.94, 1.015),
    (0.6, 0.866, 0.954, 1.02),
    (0.7, 0.883, 0.958, 1.02),
    (0.8, 0.89, 0.955, 1.02),
    (0.9, 0.886, 0.949, 1.006),
    (1.0, 0.877, 0.94, 1.004),
    (1.2, 0.849, 0.919, 0.994),
    (1.4, 0.82, 0.897, 0.98),
    (1.6, 0.789, 0.872, 0.964),
    (1.8, 0.757, 0.847, 0.947),
    (2.0, 0.729, 0.82, 0.933),
)
SAND_SIDE = (
    (0, 0, 0, 0),
    (0.05, 0.09, 0.232, 0.65),
    (0.1, 0.181, 0.355, 0.817),
    (0.15, 0.256, 0.472, 0.884),
    (0.2, 0.33, 0.574, 0.916),
    (0.25, 0.405, 0.66, 0.938),
    (0.3, 0.48, 0.74, 0.956),
    (0.35, 0.551, 0.81, 0.969),
    (0.4, 0.624, 0.857, 0.98),
    (0.5, 0.749, 0.904, 0.993),
    (0.6, 0.803, 0.935, 1.0),
    (0.7, 0.842, 0.953, 1.004),
    (0.8, 0.871, 0.965, 1.007),
    (0.9, 0.893, 0.971, 1.009),
    (1.0, 0.912, 0.974, 1.01),
    (1.2, 0.944, 0.973, 1.01),
    (1.4, 0.93, 0.963, 1.01),
    (1.6, 0.908, 0.943, 1.01),
    (1.72, 0.892, 0.932, 1.01),
)
GRAVEL_SIDE = (
    (0, 0, 0, 0),
    (0.2, 0.28, 0.3535, 0.427),
    (0.25, 0.313, 0.387, 0.461),
    (0.3, 0.344, 0.412, 0.48),
    (0.4, 0.397, 0.4575, 0.518),
    (0.5, 0.44, 0.4945, 0.549),
    (0.6, 0.479, 0.5285, 0.578),
    (0.7, 0.513, 0.5585, 0.604),
    (0.8, 0.541, 0.5855, 0.63),
    (0.9, 0.568, 0.6105, 0.653),
    (1.0, 0.589, 0.632, 0.675),
    (1.2, 0.628, 0.672, 0.716),
    (1.4, 0.66, 0.7075, 0.755),
    (1.6, 0.686, 0.7375, 0.789),
    (1.72, 0.701, 0.7555, 0.81),
)
CLAY_BASE = (
    (0, 0, 0, 0),
    (0.2, 0.109, 0.17, 0.243),
    (0.4, 0.185, 0.29, 0.505),
    (0.6, 0.26, 0.4, 0.642),
    (0.8, 0.333, 0.5, 0.716),
    (1.0, 0.408, 0.584, 0.772),
    (1.25, 0.495, 0.657, 0.825),
    (1.5, 0.575, 0.717, 0.87),
    (2.0, 0.69, 0.803, 0.935),
    (2.5, 0.769, 0.86, 0.963),
    (3.0, 0.824, 0.902, 0.979),
    (3.5, 0.867, 0.925, 0.987),
    (4.0, 0.898, 0.946, 0.992),
    (5.0, 0.938, 0.967, 0.993),
    (6.0, 0.954, 0.975, 0.993),
    (7.0, 0.963, 0.98, 0.993),
    (8.0, 0.967, 0.981, 0.993),
    (10.0, 0.975, 0.981, 0.993),
)
SAND_BASE = (
    (0, 0, 0, 0),
    (0.5, 0.106, 0.152, 0.247),
    (0.75, 0.161, 0.22, 0.36),
    (1.0, 0.213, 0.286, 0.461),
    (1.5, 0.32, 0.441, 0.611),
    (2.0, 0.424, 0.566, 0.701),
    (2.5, 0.522, 0.659, 0.771),
    (3.0, 0.619, 0.742, 0.836),
    (4.0, 0.792, 0.87, 0.954),
    (5.0, 0.92, 0.988, 1.063),
    (6.0, 1.019, 1.095, 1.174),
    (7.0, 1.112, 1.196, 1.285),
    (8.0, 1.191, 1.293, 1.395),
    (9.0, 1.265, 1.378, 1.505),
    (10.0, 1.33, 1.46, 1.616),
)


def share(curve, percent: float, column: int) -> float:
    """Share of the ultimate resistance; beyond the last point the last value holds."""
    if percent >= curve[-1][0]:
        return curve[-1][column]
    i = next(k for k in range(1, len(curve)) if percent <= curve[k][0])
    a, b = curve[i - 1], curve[i]
    return a[column] + (b[column] - a[column]) * (percent - a[0]) / (b[0] - a[0])


def _loads(v, percent, column):
    side = sum(
        v[name] * share(curve, percent, column)
        for name, curve in (("clay_side", CLAY_SIDE), ("sand_side", SAND_SIDE), ("gravel_side", GRAVEL_SIDE))
    )
    return side, v["base"] * share(CLAY_BASE if v["base_soil"] == "clay" else SAND_BASE, percent, column)


def settle(v, column: int) -> float | None:
    """Smallest settlement in percent of the diameter at which the shaft carries the load. All curves are straight between points."""
    curves = (CLAY_SIDE, SAND_SIDE, GRAVEL_SIDE, CLAY_BASE if v["base_soil"] == "clay" else SAND_BASE)
    last, carried = 0.0, 0.0
    for stop in sorted({p[0] for c in curves for p in c})[1:]:
        now = sum(_loads(v, stop, column))
        if now >= v["load"] * (1.0 - 1e-12):
            return last + (stop - last) * min((v["load"] - carried) / (now - carried), 1.0)
        last, carried = stop, now
    return None


def _formula(v, ctx):
    if v["clay_side"] + v["sand_side"] + v["gravel_side"] + v["base"] <= 0.0:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the shaft has no resistance.",
            hint="Give the ultimate side and base resistance (C-6302, C-6303).",
        )
    if v["base"] > 0.0 and v["base_soil"] is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: the base resistance needs base_soil.", hint="Choose clay or sand."
        )
    size = 10.0 * v["diameter"]  # mm per percent of the diameter
    ratio = settle(v, 2)
    if ratio is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the shaft does not carry {v['load']:.4g} kN at a settlement of 10 % of its diameter.",
            hint="Make the shaft longer or wider.",
        )
    side, base = _loads(v, ratio, 2)
    result = {
        "settlement": ratio * size,
        "settlement_ratio": ratio,
        "side_load": side,
        "base_load": base,
        "side_share": 100.0 * side / v["load"],
    }
    result["least_settlement"] = settle(v, 3) * size
    worst = settle(v, 1)
    if worst is None:
        ctx.warn("may_fail", "With the lowest curves the shaft does not carry this load at all.")
    else:
        result["largest_settlement"] = worst * size
    if v["allowed_settlement"] is not None:
        percent = v["allowed_settlement"] / size
        if percent > 10.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the curves end at 10 % of the diameter.",
                hint="Give a smaller allowed_settlement.",
            )
        result["load_at_allowed"] = sum(_loads(v, percent, 2))
        if worst is not None:
            result["utilization"] = 100.0 * worst * size / v["allowed_settlement"]
        if worst is None or result["utilization"] > 100.0 * (1.0 + 1e-9):
            ctx.warn("settles_too_much", "With the lowest curves the shaft settles more than allowed.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Drilled shaft: settlement from normalized load curves (FHWA)",
        version="1.0.0",
        summary="Settlement of a drilled shaft under a load, and the shares of the shaft and the base, from the normalized load transfer curves of FHWA NHI-06-089, 9.12.",
        keywords=(
            "钻孔灌注桩沉降",
            "灌注桩受荷后会沉多少",
            "钻孔灌注桩会沉多少",
            "drilled shaft",
            "bored pile",
            "settlement",
            "load transfer",
            "t-z curve",
            "normalized curve",
            "side resistance",
            "base resistance",
            "FHWA",
            "钻孔桩",
            "灌注桩",
            "沉降",
            "荷载沉降曲线",
            "侧阻力",
            "端阻力",
            "荷载传递",
        ),
        inputs=(
            positive("diameter", "Diameter of the shaft.", "m", "D"),
            positive("load", "Load on the head of the shaft, without load factors.", "kN", "Q"),
            zero("clay_side", "Ultimate side resistance in clay.", "kN", "R_sc", "no clay along the shaft"),
            zero("sand_side", "Ultimate side resistance in sand.", "kN", "R_ss", "no sand along the shaft"),
            zero("gravel_side", "Ultimate side resistance in gravel.", "kN", "R_sg", "no gravel along the shaft"),
            zero("base", "Ultimate base resistance.", "kN", "R_b", "the base is left out, on the safe side"),
            Param("base_soil", "Soil below the base.", kind="choice", choices=("clay", "sand"), required=False),
            positive("allowed_settlement", "Settlement that the building allows.", "mm", "s_a", False),
        ),
        outputs=(
            Output("settlement", "Settlement with the mean curves.", "mm", "s"),
            Output("largest_settlement", "Settlement with the lowest curves.", "mm", "s_max"),
            Output("least_settlement", "Settlement with the highest curves.", "mm", "s_min"),
            Output("utilization", "Largest settlement over the allowed one.", "percent", "η"),
            Output("load_at_allowed", "Load at the allowed settlement, mean curves.", "kN", "Q_s"),
            Output("settlement_ratio", "Settlement over the diameter.", "percent", "s_r"),
            Output("side_load", "Part of the load that the side carries.", "kN", "Q_c"),
            Output("base_load", "Part of the load that the base carries.", "kN", "Q_b"),
            Output("side_share", "Share of the side in the load.", "percent", "p_s"),
        ),
        formulas=(
            "Q = R_sc·f_c(s_r) + R_ss·f_s(s_r) + R_sg·f_g(s_r) + R_b·f_b(s_r)",
            "s = s_r·D",
            "η = s_max/s_a",
        ),
        assumptions=(
            "The shaft is stiff, so head and base settle by the same amount.",
            "The curves f were read from Figures 9-50 to 9-53 of the manual, to about 2 %. Straight lines join the points.",
            "For sand the lowest and highest curves cover both kinds of response in the figure, with and without a drop after the peak.",
            "For gravel the manual gives only a range. The mean curve is the middle of it.",
            "Beyond the end of a side curve, at about 2 % of the diameter, its last value holds.",
        ),
        limitations=(
            SCOPE,
            "The curves hold for shafts in the ground for a short time. Clay that is pressed together settles more over the years.",
            "The shortening of the shaft itself comes on top. For a long shaft add Q·L/(E·A) with the right load.",
            "A group of shafts settles more than one (C-6701 to C-6707).",
            "The curves do not hold for rock.",
        ),
        sources=(fhwa_soils("9.12, Figures 9-50 to 9-53", "Normalized load transfer curves of drilled shafts."),),
        related=(
            "mechanical/C-6302",
            "mechanical/C-6303",
            "mechanical/C-6701",
        ),
        formula=_formula,
    )
)
