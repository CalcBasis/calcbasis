"""mechanical/X-6105 — transfer units and liquid to gas ratio of a spray scrubber."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-6105"


UNITS = own(
    "Definition of the transfer unit without back pressure",
    "The power law for the influence of liquid and gas is fitted to tests of the same scrubber.",
)


def _formula(v, ctx):
    units = -math.log1p(-v["test_removal"])
    second = [v["second_removal"], v["second_ratio"]]
    if (second[0] is None) != (second[1] is None) or (second[0] is None) == (v["ratio_exponent"] is None):
        raise CalcError(
            "missing_input" if v["ratio_exponent"] is None else "invalid_value",
            f"{CALC_ID}: give either ratio_exponent or a second test with removal and ratio.",
            hint="The second test must differ in the ratio of liquid to gas.",
        )
    if v["new_ratio"] is None and v["wanted_removal"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give new_ratio or wanted_removal.", hint="Both are possible too.")
    power, tested = v["ratio_exponent"], [v["test_ratio"]]
    if power is None:
        if abs(second[1] / v["test_ratio"] - 1.0) < 0.02:
            raise scope_error(CALC_ID, "the two tests differ by less than 2 %.", "Take ratios farther apart.")
        power = math.log(-math.log1p(-second[0]) / units) / math.log(second[1] / v["test_ratio"])
        tested.append(second[1])
        if not 0.01 <= power <= 2.0:
            raise scope_error(
                CALC_ID, f"the tests give an exponent of {power:.3g}, which makes no sense.", "Check the readings."
            )
    speed = v["velocity_ratio"] ** v["velocity_exponent"]
    out = {"test_units": units, "exponent": power}
    ratios = []
    if v["new_ratio"] is not None:
        out["new_units"] = units * (v["new_ratio"] / v["test_ratio"]) ** power * speed
        out["new_removal"] = -math.expm1(-out["new_units"])
        ratios.append(v["new_ratio"])
    if v["wanted_removal"] is not None:
        out["wanted_units"] = -math.log1p(-v["wanted_removal"])
        log = math.log(out["wanted_units"] / (units * speed)) / power
        if abs(log) > 5.0:
            raise scope_error(CALC_ID, "the wanted removal is far from the test.", "Test closer to it.")
        out["wanted_ratio"] = v["test_ratio"] * math.exp(log)
        ratios.append(out["wanted_ratio"])
    if max(ratios) > 1.5 * max(tested) or min(ratios) < min(tested) / 1.5:
        ctx.warn("extrapolated", "The ratio lies more than 1.5 times outside the tests.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Transfer units of a spray scrubber: removal at another liquid to gas ratio",
        version="1.0.0",
        summary=(
            "Transfer units behind the removal of a scrubber, the removal at another ratio of liquid to gas and "
            "another gas velocity, and the liquid needed for a wanted removal, from one or two tests."
        ),
        keywords=(
            "scrubber number of transfer units",
            "liquid to gas ratio removal",
            "FGD liquid gas ratio",
            "spray tower removal efficiency",
            "L/G ratio scrubber",
            "脱硫塔液气比",
            "脱硫效率 传质单元数",
            "喷淋塔 液气比",
            "脱硫塔 NTU",
            "液气比 脱硫效率",
        ),
        inputs=(
            inner_fraction("test_removal", "Share removed in the test.", "η_0"),
            positive("test_ratio", "Ratio of liquid to gas in the test.", "L/m**3", "l_0"),
            Param(
                "ratio_exponent",
                "Exponent of the liquid to gas ratio on the transfer units.",
                symbol="a_l",
                hard_min=0.01,
                hard_max=2.0,
                required=False,
            ),
            inner_fraction(
                "second_removal", "Share removed in a second test, in place of the exponent.", "η_1", required=False
            ),
            positive("second_ratio", "Ratio of liquid to gas in the second test.", "L/m**3", "l_1", required=False),
            positive("new_ratio", "Ratio of liquid to gas in question.", "L/m**3", "l", required=False),
            inner_fraction("wanted_removal", "Share that is to be removed.", "η_w", required=False),
            positive(
                "velocity_ratio",
                "New gas velocity over the one of the test.",
                "1",
                "r_u",
                default=1.0,
                default_reason="same velocity",
                hard_max=10.0,
            ),
            Param(
                "velocity_exponent",
                "Exponent of the gas velocity on the transfer units.",
                symbol="a_u",
                default=0.0,
                default_reason="no influence known",
                hard_min=-2.0,
                hard_max=2.0,
            ),
        ),
        outputs=(
            Output("test_units", "Transfer units in the test.", "1", "N_0"),
            Output("exponent", "Exponent of the ratio of liquid to gas.", "1", "a_l1"),
            Output("new_units", "Transfer units with the new ratio.", "1", "N_1"),
            Output("new_removal", "Share removed with the new ratio.", "1", "η"),
            Output("wanted_units", "Transfer units for the wanted removal.", "1", "N_w"),
            Output("wanted_ratio", "Ratio of liquid to gas for it.", "L/m**3", "l_w"),
        ),
        formulas=(
            "N_0 = −ln(1 − η_0)",
            "a_l1 = ln(N_2/N_0)/ln(l_1/l_0), N_2 = −ln(1 − η_1)",
            "N_1 = N_0·(l/l_0)^a_l1·r_u^a_u",
            "η = 1 − exp(−N_1)",
            "N_w = −ln(1 − η_w)",
            "l_w = l_0·[N_w/(N_0·r_u^a_u)]^(1/a_l1)",
        ),
        assumptions=(
            "The gas over the liquid holds next to nothing of the substance, so that N = ln(c_1/c_2).",
            "pH, droplet size and inlet concentration stay as in the test.",
        ),
        limitations=(
            (
                "With much sulfur dioxide the alkalinity of the liquid runs out and the removal falls: test at the "
                "highest inlet concentration."
            ),
            "Stay near the tested range; the exponent changes beyond it.",
        ),
        sources=(UNITS,),
        related=(
            "mechanical/X-6103",
            "mechanical/X-6106",
            "mechanical/X-5203",
            "mechanical/S-4107",
        ),
        formula=_formula,
    )
)
