"""mechanical/X-5001 — least liquid and ideal stages for a concentrated gas."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._absorber import ideal_stages, inverse, polyline, ratio, share, smallest_ratio, straight
from ._common import inner_fraction, one_of, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5001"


RATIOS = own(
    "Balance in mole ratios and stepping between the lines",
    "Carrier gas and solvent are constant, so the operating line is straight in mole ratios for any concentration.",
)
NPTEL = Source(
    title="Mass Transfer Operation 1, module 4, lectures 1 and 4: operating line, least liquid and number of ideal stages",
    publisher="NPTEL, Indian Institutes of Technology",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module4/lec4.pdf",
    note="Equations 4.19 to 4.21 and the graphical construction.",
)


def _curve(v):
    if one_of(CALC_ID, v, "slope", "equilibrium") == "slope":
        return straight(v["slope"])
    points = [(ratio(row["liquid"]), ratio(row["gas"])) for row in v["equilibrium"]]
    if points[0][0] > 0.0:
        points.insert(0, (0.0, 0.0))
    if any(b[0] <= a[0] or b[1] <= a[1] for a, b in zip(points, points[1:], strict=False)):
        raise value_error(CALC_ID, "both columns of the equilibrium table must rise.", "Sort the table.")
    return polyline(points)


def _formula(v, ctx):
    star, start = _curve(v), ratio(v["liquid_in"])
    rich = ratio(v["gas_in"])
    if one_of(CALC_ID, v, "gas_out", "removal") == "gas_out":
        lean = ratio(v["gas_out"])
        if lean >= rich:
            raise value_error(CALC_ID, "the gas must leave leaner than it enters.", "Exchange gas_in and gas_out.")
    else:
        lean = rich * (1.0 - v["removal"])
    least, touch = smallest_ratio(CALC_ID, star, start, lean, rich)
    line = v["liquid_ratio"]
    if one_of(CALC_ID, v, "liquid_ratio", "excess") == "excess":
        line = v["excess"] * least
    if line <= least * (1.0 + 1e-9):
        raise scope_error(
            CALC_ID, f"the solvent is not above the least amount, a ratio of {least:.5g}.", "Take more liquid."
        )
    end = start + (rich - lean) / line
    out = {
        "minimum_ratio": least,
        "used_ratio": line,
        "gas_out_fraction": share(lean),
        "liquid_out": share(end),
        "pinch": share(touch),
        "stages": ideal_stages(CALC_ID, star, line, start, lean, rich),
    }
    if v["gas_flow"] is not None:
        carrier = v["gas_flow"] * (1.0 - v["gas_in"])
        out["carrier"], out["solvent"] = carrier, line * carrier
        out["absorbed"], out["gas_out_flow"] = carrier * (rich - lean), carrier * (1.0 + lean)
    if touch < 0.99 * inverse(star, rich):
        ctx.warn("inner_pinch", "The least amount is set inside the tower, not at its bottom: stages crowd there.")
    if line < 1.1 * least:
        ctx.warn("near_minimum", "Less than 10 % above the least solvent: the number of stages reacts strongly.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absorption of a concentrated gas: least liquid, loaded liquid and ideal stages",
        version="1.0.0",
        summary=(
            "Least amount of solvent, composition of the loaded liquid and ideal stages of an absorber when the "
            "gas holds so much of the substance that its flow changes, with a straight or a measured equilibrium."
        ),
        keywords=(
            "concentrated gas absorption",
            "minimum liquid gas ratio",
            "mole ratio operating line",
            "absorber stages curved equilibrium",
            "tray absorber graphical stages",
            "solvent rate absorber",
            "浓气体吸收",
            "最小液气比",
            "摩尔比 操作线",
            "吸收塔理论级数",
            "图解法 吸收",
            "平衡线弯曲",
        ),
        inputs=(
            Param(
                "gas_in",
                "Mole fraction of the substance in the entering gas.",
                symbol="y_1",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
            ),
            Param(
                "gas_out",
                "The same in the leaving gas.",
                symbol="y_2",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.95,
                required=False,
            ),
            inner_fraction("removal", "Share of the substance that is absorbed.", "η", required=False),
            Param(
                "liquid_in",
                "Mole fraction of the substance in the entering liquid.",
                symbol="x_2",
                default=0.0,
                default_reason="fresh solvent",
                hard_min=0.0,
                hard_max=0.95,
            ),
            Param(
                "slope",
                "Slope of the equilibrium line, mole fraction in the gas over that in the liquid.",
                symbol="m",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1e6,
                required=False,
            ),
            Param(
                "equilibrium",
                "Equilibrium data in place of a slope, with rising liquid fraction.",
                kind="table",
                min_rows=2,
                max_rows=20,
                required=False,
                fields=(
                    Param("liquid", "Mole fraction in the liquid.", symbol="x_i", hard_min=0.0, hard_max=0.99),
                    Param("gas", "Mole fraction in the gas in equilibrium.", symbol="y_i", hard_min=0.0, hard_max=0.99),
                ),
            ),
            positive(
                "liquid_ratio",
                "Solvent over carrier gas, both without the substance, in moles.",
                "1",
                "l_G",
                required=False,
            ),
            positive("excess", "Solvent over the least amount, above 1.", "1", "f_L", required=False, hard_max=1000.0),
            positive("gas_flow", "Entering gas with the substance.", "kmol/h", "G_1", required=False),
        ),
        outputs=(
            Output("minimum_ratio", "Least solvent over carrier gas.", "1", "l_m"),
            Output("used_ratio", "Solvent over carrier gas.", "1", "l_u"),
            Output("gas_out_fraction", "Mole fraction in the leaving gas.", "1", "y_o"),
            Output("liquid_out", "Mole fraction in the loaded liquid.", "1", "x_1"),
            Output("pinch", "Mole fraction in the liquid where the least amount touches the equilibrium.", "1", "x_p"),
            Output("stages", "Ideal stages; the last one is counted as a part.", "1", "N_S"),
            Output("absorbed", "Substance absorbed.", "kmol/h", "n_A"),
            Output("carrier", "Carrier gas.", "kmol/h", "G_S"),
            Output("solvent", "Solvent without the substance.", "kmol/h", "L_S"),
            Output("gas_out_flow", "Leaving gas.", "kmol/h", "G_2"),
        ),
        formulas=(
            "Y = y/(1 − y), X = x/(1 − x)",
            "Y = Y_2 + l_u·(X − X_2)",
            "Y_2 = Y_1·(1 − η)",
            "l_m = largest (Y* − Y_2)/(X − X_2) up to Y* = Y_1",
            "equilibrium: y* = m·x or the table, Y* = y*/(1 − y*)",
            "stage: Y_n = Y*(X_n), Y_{n+1} = Y_2 + l_u·(X_n − X_2)",
            "G_S = G_1·(1 − y_1), L_S = l_u·G_S, n_A = G_S·(Y_1 − Y_2)",
        ),
        assumptions=(
            "Only one substance passes; carrier gas and solvent stay in their phases.",
            "Constant temperature. Straight lines between the points of a table, in mole ratios.",
        ),
        limitations=(
            (
                "A concentrated gas heats the liquid: look at mechanical/X-5301 before trusting the least amount of "
                "solvent."
            ),
            "For a dilute gas with a straight equilibrium mechanical/S-4108 gives the same number of stages.",
        ),
        sources=(
            RATIOS,
            NPTEL,
        ),
        related=(
            "mechanical/S-4108",
            "mechanical/X-5003",
            "mechanical/X-5301",
            "mechanical/X-1501",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)
