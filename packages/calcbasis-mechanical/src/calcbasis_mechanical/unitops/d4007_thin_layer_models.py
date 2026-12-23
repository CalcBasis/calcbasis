"""mechanical/D-4007 — moisture over time from a thin layer model."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import THIN_LAYER, bisect, positive, scope_error

CALC_ID = "mechanical/D-4007"

MODELS = ("newton", "page", "henderson_pabis", "logarithmic", "two_term", "midilli")
NEEDED = {
    "newton": ("k",),
    "page": ("k", "n"),
    "henderson_pabis": ("k", "a"),
    "logarithmic": ("k", "a", "c"),
    "two_term": ("k", "a", "k2", "b"),
    "midilli": ("k", "n", "b"),
}


def ratio(model: str, c: dict, t: float) -> float:
    """Moisture ratio at t in the time unit of the constants."""
    k = c["k"]
    if model == "newton":
        return math.exp(-k * t)
    if model == "page":
        return math.exp(-k * t ** c["n"])
    if model == "henderson_pabis":
        return c["a"] * math.exp(-k * t)
    if model == "logarithmic":
        return c["a"] * math.exp(-k * t) + c["c"]
    if model == "two_term":
        return c["a"] * math.exp(-k * t) + c["b"] * math.exp(-c["k2"] * t)
    return math.exp(-k * t ** c["n"]) + c["b"] * t


def _formula(v, ctx):
    model = v["model"]
    c = {n: v["constant_" + n] for n in NEEDED[model]}
    lost = [n for n in c if c[n] is None]
    if lost:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the model {model} needs constant_{lost[0]}.",
            hint=f"It uses {', '.join('constant_' + n for n in c)}.",
        )
    unit = 60.0 if v["time_unit"] == "minute" else 1.0
    x0, xe = v["initial_moisture"], v["equilibrium_moisture"]
    if x0 <= xe:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the moisture at the start must be above the equilibrium.",
            hint="Both are kg of water per kg of dry solid.",
        )
    out = {}
    start = ratio(model, c, 0.0)
    out["start_ratio"] = start
    if abs(start - 1.0) > 0.05:
        ctx.warn("start", f"With these constants the model starts at {start:.3g} instead of 1.")
    if v["drying_time"] is None and v["final_moisture"] is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give a drying time, a final moisture or both.",
            hint="The time gives the moisture, the moisture gives the time.",
        )
    if v["drying_time"] is not None:
        value = ratio(model, c, v["drying_time"] * unit)
        if not math.isfinite(value) or not -0.05 <= value <= 1.5:
            raise scope_error(
                CALC_ID,
                f"the model gives a moisture ratio of {value:.4g} at this time.",
                "Stay within the time of the tests and check the time unit of the constants.",
            )
        out["moisture_ratio"] = value
        out["moisture"] = xe + value * (x0 - xe)
    if v["final_moisture"] is not None:
        if not xe < v["final_moisture"] < x0:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the final moisture must lie between the equilibrium and the start.",
                hint="The product cannot get drier than the equilibrium.",
            )
        goal = (v["final_moisture"] - xe) / (x0 - xe)
        out["wanted_ratio"] = goal
        low, high = 0.0, 1e-3
        while ratio(model, c, high) > goal:
            low, high = high, high * 1.2
            if high > 1e5:
                raise scope_error(CALC_ID, "the model never gets this dry.", "Check the constants and their time unit.")
        out["time_needed"] = bisect(lambda t: goal - ratio(model, c, t), low, high) / unit
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thin layer drying models (Page, Newton, Henderson-Pabis and others)",
        version="1.0.0",
        summary=(
            "Moisture of a product after a drying time, or the time to a wanted moisture, with one of six thin "
            "layer models and the constants fitted to a test."
        ),
        keywords=(
            "thin layer drying",
            "Page model",
            "Newton Lewis model",
            "Henderson and Pabis",
            "Midilli model",
            "moisture ratio",
            "薄层干燥",
            "Page 模型",
            "水分比",
            "干燥动力学模型",
            "农产品干燥",
        ),
        inputs=(
            Param(
                "model",
                "Form of the model.",
                kind="choice",
                choices=("newton", "page", "henderson_pabis", "logarithmic", "two_term", "midilli"),
                required=True,
            ),
            positive(
                "constant_k", "Constant k, in one over the time unit, to the power n for the models with n.", "1", "k_1"
            ),
            positive(
                "constant_n", "Exponent n of the models of Page and Midilli.", "1", "n", required=False, hard_max=10.0
            ),
            Param(
                "constant_a",
                "Factor a of the models that have it.",
                unit="1",
                symbol="a_1",
                required=False,
                hard_min=-10.0,
                hard_max=10.0,
            ),
            Param(
                "constant_b",
                "Second factor of the two term model, or the linear term of the Midilli model per time unit.",
                unit="1",
                symbol="b_1",
                required=False,
                hard_min=-10.0,
                hard_max=10.0,
            ),
            Param(
                "constant_c",
                "Constant term of the logarithmic model.",
                unit="1",
                symbol="c_1",
                required=False,
                hard_min=-10.0,
                hard_max=10.0,
            ),
            positive("constant_k2", "Second rate constant of the two term model.", "1", "k_2", required=False),
            Param(
                "time_unit",
                "Time unit in which the constants were fitted.",
                kind="choice",
                choices=("hour", "minute"),
                required=False,
                default="hour",
                default_reason="common in papers",
            ),
            Param(
                "initial_moisture",
                "Moisture at the start, kg of water per kg of dry solid.",
                unit="1",
                symbol="X_0",
                hard_min=0.0,
            ),
            Param(
                "equilibrium_moisture",
                "Moisture in balance with the air, per kg of dry solid.",
                unit="1",
                symbol="X_e",
                required=False,
                default=0.0,
                default_reason="far below the moisture of the product",
                hard_min=0.0,
            ),
            Param(
                "drying_time",
                "Drying time, to find the moisture.",
                unit="hour",
                symbol="t",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "final_moisture",
                "Moisture wanted, to find the time.",
                unit="1",
                symbol="X_2",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("moisture_ratio", "Moisture ratio after the drying time.", "1", "M_R"),
            Output("moisture", "Moisture after the drying time, per kg of dry solid.", "1", "X"),
            Output("time_needed", "Time to the wanted moisture.", "hour", "t_2"),
            Output("wanted_ratio", "Moisture ratio at the wanted moisture.", "1", "M_2"),
            Output("start_ratio", "Moisture ratio that the model gives at the start.", "1", "M_0"),
        ),
        formulas=(
            "M_R = (X − X_e)/(X_0 − X_e)",
            "Newton: M_R = exp(−k·t); Page: M_R = exp(−k·tⁿ)",
            "Henderson and Pabis: M_R = a·exp(−k·t); logarithmic: M_R = a·exp(−k·t) + c",
            "Two term: M_R = a·exp(−k·t) + b·exp(−k_2·t); modified Midilli: M_R = exp(−k·tⁿ) + b·t",
            "X = X_e + M_R·(X_0 − X_e)",
            "M_R(t_2) = (X_2 − X_e)/(X_0 − X_e)",
        ),
        assumptions=(
            ("Every particle meets the same air, as in a layer one or a few particles thick."),
            ("The time in the models is counted in the time unit of the constants."),
        ),
        limitations=(
            (
                "The constants hold only for the product, the air temperature, humidity and speed and the "
                "thickness of the test."
            ),
            ("Do not use the models beyond the longest time of the test."),
        ),
        sources=(THIN_LAYER,),
        related=(
            "mechanical/D-4008",
            "mechanical/D-4009",
            "mechanical/D-4005",
            "mechanical/D-4006",
        ),
        formula=_formula,
    )
)
