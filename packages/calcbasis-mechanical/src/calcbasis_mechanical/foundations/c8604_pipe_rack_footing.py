"""mechanical/C-8604 — Pipe rack footing: load combinations and size (GB 51006)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import base_pressure, gb50007, gb51006, jgj6, not_negative, positive, zero

CALC_ID = "mechanical/C-8604"
SCOPE = "Follows GB 51006-2014 for the loads and GB 50007-2011 for the soil. Regional and company rules may set other values."


def _cases(v):
    """Vertical load, thrust and moment at the top of the footing for each combination of 8.2.7."""
    dead, live, share = v["dead_load"], v["live_load"], v["test_wind_share"]
    wind = (v["wind_vertical"], v["wind_shear"], v["wind_moment"])
    states = {
        "operation": (v["operating_load"], v["operating_shear"], v["operating_moment"], 1.0),
        "shutdown": (0.0, 0.0, 0.0, 1.0),
    }
    if v["test_load"] is not None:
        states["water test"] = (v["test_load"], 0.0, 0.0, share)
    for name, (load, shear, moment, strength) in states.items():
        for blow, use in ((1.0, 0.7), (1.0, 0.0), (0.6, 1.0)):
            for sign in (1.0, -1.0):
                w = blow * strength
                yield (name, dead + load + use * live + sign * w * wind[0], shear + w * wind[1], moment + w * wind[2])


def _check(v, b, length):
    """Worst values of all combinations for one base, or None when it tips over."""
    own = b * length * v["depth"] * v["fill_unit_weight"]
    worst = {
        "use": 0.0,
        "max": 0.0,
        "mean": 0.0,
        "contact": 1.0,
        "sliding": 1e9,
        "tipping": 1e9,
        "least": 1e12,
        "case": "",
    }
    for name, load, shear, moment in _cases(v):
        total, turn = load + own, moment + shear * v["depth"]
        if total <= 0.0 or turn / total >= b / 2.0:
            return None
        p = base_pressure(total, turn, b, length, CALC_ID)
        use = max(p["mean"] / v["soil_capacity"], p["max"] / (1.2 * v["soil_capacity"]))
        if use > worst["use"]:
            worst["use"], worst["case"] = use, name
        worst["max"], worst["mean"] = max(worst["max"], p["max"]), max(worst["mean"], p["mean"])
        worst["contact"] = min(worst["contact"], p["contact"] / b)
        worst["least"] = min(worst["least"], load)
        if shear > 0.0:
            worst["sliding"] = min(worst["sliding"], v["friction"] * total / shear)
        if turn > 0.0:
            worst["tipping"] = min(worst["tipping"], total * b / 2.0 / turn)
    return worst


def _passes(v, w):
    slack = 1.0 + 1e-9
    return (
        w is not None
        and w["use"] <= slack
        and w["contact"] * slack >= v["least_contact"] / 100.0
        and w["sliding"] * slack >= 1.3
        and w["tipping"] * slack >= 1.5
    )


def _formula(v, ctx):
    shape = v["side_ratio"]
    needed = next((b for b in (i / 10.0 for i in range(5, 301)) if _passes(v, _check(v, b, b * shape))), None)
    b, length = v["width"], v["length"]
    if (b is None) != (length is None):
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give both width and length, or neither.",
            hint="Without them the smallest base that passes is used.",
        )
    if b is None:
        if needed is None:
            raise CalcError(
                "out_of_scope", f"{CALC_ID}: no base up to 30 m passes.", hint="Check the loads, or use piles."
            )
        b, length = needed, needed * shape
    w = _check(v, b, length)
    if w is None:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the footing of {b:g} m tips over.",
            hint="Make it wider or deeper, or leave out width and length to get a size that passes.",
        )
    if not _passes(v, w):
        ctx.warn(
            "footing_fails",
            f"The footing fails: pressure at {100.0 * w['use']:.3g} % of the capacity (worst in {w['case']}), {100.0 * w['contact']:.3g} % of the base in contact, sliding {w['sliding']:.3g} (1.3), overturning {w['tipping']:.3g} (1.5).",
        )
    if w["least"] < 0.0:
        ctx.warn(
            "column_uplift",
            "The column pulls upwards in one combination. Check the anchor bolts and the steel at the top of the footing.",
        )
    result = {
        "used_width": b,
        "used_length": length,
        "largest_pressure": w["max"],
        "largest_mean_pressure": w["mean"],
        "utilization": 100.0 * w["use"],
        "contact": 100.0 * w["contact"],
        "smallest_column_load": w["least"],
    }
    if needed is not None:
        result["needed_width"] = needed
    if w["sliding"] < 1e9:
        result["sliding_safety"] = w["sliding"]
    if w["tipping"] < 1e9:
        result["overturning_safety"] = w["tipping"]
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Pipe rack footing: load combinations and size (GB 51006)",
        version="1.0.0",
        summary="Soil pressure, sliding and overturning of the footing below a pipe rack column for operation, shutdown and water test, and the smallest base that passes, with the combinations of GB 51006-2014, 8.2.",
        keywords=(
            "管架柱",
            "管架柱基础",
            "管架下面的基础",
            "pipe rack foundation",
            "pipe rack footing",
            "pipeway foundation",
            "load combination",
            "water test",
            "footing size",
            "管架基础",
            "管廊基础",
            "荷载组合",
            "停产检修",
            "充水试压",
            "独立基础尺寸",
            "标准组合",
            "GB 51006",
        ),
        inputs=(
            positive("dead_load", "Weight of the rack and of the empty pipes on this column.", "kN", "G_k"),
            not_negative(
                "operating_load",
                "Weight of the contents of the pipes in operation, with other vertical operating loads.",
                "kN",
                "O_k",
            ),
            zero(
                "operating_shear",
                "Horizontal load from hot pipes at the foot of the column in operation (G-9404).",
                "kN",
                "V_O",
                "no thrust from pipes",
            ),
            zero(
                "operating_moment",
                "Moment from this load at the foot of the column.",
                "kN*m",
                "M_O",
                "no moment from pipes",
            ),
            zero("live_load", "Live load of platforms on this column.", "kN", "Q_k", "no platform"),
            zero("wind_shear", "Horizontal wind load at the foot of the column (L-4402).", "kN", "V_W", "no wind"),
            zero(
                "wind_moment", "Moment from the wind at the foot of the column.", "kN*m", "M_W", "no moment from wind"
            ),
            zero(
                "wind_vertical",
                "Vertical load from the wind, down on one side of the rack and up on the other.",
                "kN",
                "N_W",
                "no vertical part",
            ),
            positive(
                "test_load",
                "Weight of the water in the pipes during the test, instead of the contents.",
                "kN",
                "T_k",
                False,
            ),
            Param(
                "test_wind_share",
                "Wind during the water test over the full wind.",
                unit="1",
                symbol="s_w",
                default=1.0,
                default_reason="full wind, on the safe side; 7.4.1 allows a basic pressure of 0.15 kPa during the test",
                hard_min=0.0,
                hard_max=1.0,
            ),
            positive(
                "soil_capacity", "Bearing capacity of the soil, corrected for width and depth (C-2101).", "kPa", "f_a"
            ),
            positive("depth", "Depth of the underside of the footing below the foot of the column.", "m", "d"),
            positive(
                "fill_unit_weight",
                "Mean unit weight of the footing and the soil on it.",
                "kN/m**3",
                "γ_G",
                default=20.0,
                default_reason="usual mean above the water table",
            ),
            positive(
                "friction",
                "Friction factor between base and soil.",
                "1",
                "μ",
                default=0.25,
                default_reason="the lowest value of GB 50007, Table 6.7.5-2",
            ),
            Param(
                "least_contact",
                "Least part of the base that must press on the soil.",
                unit="percent",
                symbol="κ_min",
                default=100.0,
                default_reason="no lift-off, on the safe side",
                hard_min=50.0,
                hard_max=100.0,
            ),
            Param(
                "side_ratio",
                "Length over width when a size is looked for.",
                unit="1",
                symbol="s_l",
                default=1.0,
                default_reason="a square base",
                hard_min=0.3,
                hard_max=3.0,
            ),
            positive(
                "width", "Side of the base along the moment. Leave out width and length to get a size.", "m", "b", False
            ),
            positive("length", "Other side of the base.", "m", "l", False),
        ),
        outputs=(
            Output("needed_width", "Smallest width that passes, in steps of 0.1 m.", "m", "b_n"),
            Output("used_width", "Width behind the results below.", "m", "b_u"),
            Output("used_length", "Length behind the results below.", "m", "l_u"),
            Output("largest_pressure", "Largest pressure at the edge.", "kPa", "p_max"),
            Output("largest_mean_pressure", "Largest mean pressure.", "kPa", "p_k"),
            Output("utilization", "Worst of p_k/f_a and p_max/(1.2·f_a).", "percent", "η"),
            Output("contact", "Smallest part of the base in contact.", "percent", "κ"),
            Output("sliding_safety", "Smallest safety against sliding, 1.3 is needed.", "1", "K_s"),
            Output("overturning_safety", "Smallest safety against overturning, 1.5 is needed.", "1", "K_o"),
            Output(
                "smallest_column_load", "Smallest load at the foot of the column, negative for uplift.", "kN", "N_min"
            ),
        ),
        formulas=(
            "operation: N = G_k + O_k + ψ_Q·Q_k ± ψ_W·N_W",
            "shutdown: N = G_k + ψ_Q·Q_k ± ψ_W·N_W",
            "water test: N = G_k + T_k + ψ_Q·Q_k ± s_w·ψ_W·N_W",
            "(ψ_W, ψ_Q) = (1.0, 0.7), (1.0, 0) and (0.6, 1.0)",
            "V = V_O + ψ_W·V_W, M = M_O + ψ_W·M_W + V·d",
            "p_k = (N + G_f)/(b·l) ≤ f_a, p_max ≤ 1.2·f_a, G_f = γ_G·b·l·d",
            "K_s = μ·(N + G_f)/V ≥ 1.3, K_o = (N + G_f)·b/(2·M) ≥ 1.5",
        ),
        assumptions=(
            "All loads are characteristic values, as the check of the soil needs them.",
            "Wind and pipe thrust act in the same direction, about one axis of the footing.",
            "The combination factors come from Table 8.2.10: 1.0 for operating and test loads, 0.6 for wind, 0.7 for platforms. Each load in turn is the leading one.",
            "The limits 1.3 and 1.5 are those of JGJ 6 for sliding and overturning.",
        ),
        limitations=(
            SCOPE,
            "Earthquake is not included. Use C-2501 for the capacity of the soil under earthquake.",
            "Settlement, the strength of the footing and the anchor bolts are separate checks (C-3001, C-4101 to C-4104).",
            "For moments about both axes at once use C-2007 or check the axes one by one with a reserve.",
            "Partial factors belong to the design of the strength and are not used here.",
        ),
        sources=(
            gb51006("7.4.1, 8.1.1, 8.2.7, 8.2.10", "States to check, combination of characteristic loads, factors."),
            gb50007("5.2.1, 5.2.2, 6.7.5", "Limits of the soil pressure, friction factors."),
            jgj6("5.5.1, 5.5.2", "Safety against sliding and overturning."),
        ),
        related=(
            "mechanical/G-9404",
            "mechanical/L-4402",
            "mechanical/C-2101",
            "mechanical/C-2001",
        ),
        formula=_formula,
    )
)
