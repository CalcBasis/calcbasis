"""mechanical/X-7303 — fouling and flooding seen from the pressure loss."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive, scope_error, value_error

CALC_ID = "mechanical/X-7303"


SQUARE = own("Loss of an orifice at two loads", "The blocked share is the one that explains the measured loss.")


def _formula(v, ctx):
    wet = v["liquid_loss"]
    if wet >= min(v["clean_loss"], v["measured_loss"]):
        raise value_error(CALC_ID, "the loss from the liquid is larger than a total loss.", "Lower liquid_loss.")
    dry = (v["clean_loss"] - wet) * (v["measured_load"] / v["clean_load"]) ** 2
    rise = (v["measured_loss"] - wet) / dry
    free = 1.0 / math.sqrt(rise)
    out = {
        "expected_loss": wet + dry,
        "excess_loss": v["measured_loss"] / (wet + dry) - 1.0,
        "dry_ratio": rise,
        "open_share": free,
        "blocked_share": 1.0 - free,
    }
    second = [v[name] for name in ("second_loss", "second_load")]
    if (second[0] is None) != (second[1] is None):
        raise CalcError("missing_input", f"{CALC_ID}: a second reading needs loss and load.", hint="Give both.")
    if second[0] is not None:
        if second[0] <= wet:
            raise value_error(CALC_ID, "the loss from the liquid is larger than the second loss.", "Lower liquid_loss.")
        if abs(second[1] / v["measured_load"] - 1.0) < 0.02:
            raise scope_error(CALC_ID, "the two loads differ by less than 2 %.", "Take readings farther apart.")
        power = math.log((second[0] - wet) / (v["measured_loss"] - wet)) / math.log(second[1] / v["measured_load"])
        out["load_exponent"] = power
        if power > 3.0:
            ctx.warn(
                "flooding", "The loss grows much faster than the square of the load: the column is about to flood."
            )
    if free < 0.9:
        ctx.warn("blocked", "More than 10 % of the open area seems to be blocked.")
    elif free > 1.05:
        ctx.warn("too_low", "The loss is lower than when clean: check the reading, and for missing trays or packing.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fouling or flooding of a column seen from its pressure loss",
        version="1.0.0",
        summary=(
            "Compares a measured pressure loss with a clean one at another load: how much of the open area is "
            "blocked, and from two readings whether the loss grows faster than the square of the load, as it does "
            "before flooding."
        ),
        keywords=(
            "column fouling pressure drop",
            "flooding detection",
            "tray blockage",
            "pressure drop diagnosis",
            "plugged packing",
            "troubleshooting distillation column",
            "塔板堵塞",
            "液泛判断",
            "压降诊断",
            "填料堵塞",
            "塔故障诊断",
            "压降升高",
        ),
        inputs=(
            positive("clean_loss", "Pressure loss of the clean column.", "kPa", "Δp_0"),
            positive("clean_load", "Its vapour load, for example the F factor or the vapour flow.", "1", "F_0"),
            positive("measured_loss", "Pressure loss now.", "kPa", "Δp_1"),
            positive("measured_load", "Vapour load now, in the same measure.", "1", "F_1"),
            Param(
                "liquid_loss",
                "Part of the loss that comes from the liquid and hardly depends on the load.",
                unit="kPa",
                symbol="Δp_l",
                default=0.0,
                default_reason="packing: all of the loss follows the square of the load",
                hard_min=0.0,
            ),
            positive("second_loss", "Pressure loss of a second reading now.", "kPa", "Δp_2", required=False),
            positive("second_load", "Its vapour load.", "1", "F_2", required=False),
        ),
        outputs=(
            Output("expected_loss", "Loss of the clean column at the load of now.", "kPa", "Δp_e"),
            Output("excess_loss", "Measured loss over the expected one, less 1.", "1", "e_p"),
            Output("dry_ratio", "The same for the part that follows the square of the load.", "1", "r_d"),
            Output("open_share", "Share of the open area that is still free.", "1", "φ_f"),
            Output("blocked_share", "Share of the open area that is blocked.", "1", "φ_b"),
            Output(
                "load_exponent", "Power of the load with which the loss grows between the two readings.", "1", "n_F"
            ),
        ),
        formulas=(
            "Δp_e = Δp_l + (Δp_0 − Δp_l)·(F_1/F_0)^2",
            "e_p = Δp_1/Δp_e − 1",
            "r_d = (Δp_1 − Δp_l)/(Δp_e − Δp_l)",
            "φ_f = 1/√r_d, φ_b = 1 − φ_f",
            "n_F = ln[(Δp_2 − Δp_l)/(Δp_1 − Δp_l)]/ln(F_2/F_1)",
        ),
        assumptions=(
            (
                "The loss of the gas grows with the square of its velocity through the open area; the loss from the "
                "liquid stays the same."
            ),
            "The clean value was measured at a similar liquid load.",
        ),
        limitations=(
            (
                "A high loss alone does not tell fouling from flooding: a loss that rises much faster than the square "
                "of the load, or that swings, points to flooding; one that is high at every load points to blockage."
            ),
            "A loss below the clean one can mean that trays or packing are missing, or a wrong reading.",
        ),
        sources=(SQUARE,),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4102",
            "mechanical/X-3110",
            "mechanical/X-7301",
        ),
        formula=_formula,
    )
)
