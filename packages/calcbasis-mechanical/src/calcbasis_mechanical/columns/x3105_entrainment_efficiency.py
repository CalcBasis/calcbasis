"""mechanical/X-3105 — tray efficiency with entrainment."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-3105"


BALANCE = own(
    "Tray balance with liquid carried to the tray above",
    "Solution of the balance for straight lines; for λ = 1 it becomes the equation that A. P. Colburn gave in 1936.",
)


def _gain(e: float, factor: float, carried: float) -> float:
    """Factor of the distance from tray to tray: root of (1 + c)·g² + b·g + c·(1 − E) = 0 that tends to 1 − E + E·λ."""
    b = (1.0 + carried) * (e - 1.0) - carried - e * factor
    last = carried * (1.0 - e)
    return (-b + math.sqrt(max(0.0, b * b - 4.0 * (1.0 + carried) * last))) / (2.0 * (1.0 + carried))


def _formula(v, ctx):
    e, factor = v["dry_efficiency"] / 100.0, v["stripping_factor"]
    carried = v["entrainment"] / (1.0 - v["entrainment"])
    if 1.0 + e * (factor - 1.0) < 1e-6:
        raise scope_error(CALC_ID, "the vapour would pass the equilibrium on every tray.", "Check E_M and λ.")
    colburn = e / (1.0 + carried * e)
    level = abs(factor - 1.0) < 1e-6
    gain = _gain(e, factor, carried)
    wet = colburn if level else (gain - 1.0) / (factor - 1.0)
    out = {
        "wet_efficiency": 100.0 * wet,
        "colburn_efficiency": 100.0 * colburn,
        "loss": 100.0 * (1.0 - wet / e),
        "carried_ratio": carried,
    }
    if v["trays"] is not None:
        ratio = e / wet if level else math.log1p(e * (factor - 1.0)) / math.log(gain)
        out["trays_needed"] = v["trays"] * ratio
    if v["entrainment"] > 0.1:
        ctx.warn("high_entrainment", "More than a tenth of the liquid goes upwards: the tray is close to flooding.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tray efficiency with entrainment: how much liquid carried upwards costs",
        version="1.0.0",
        summary=(
            "Murphree efficiency that is left when the vapour carries liquid to the tray above, after Colburn and "
            "for a sloping operating line, with the extra trays this needs."
        ),
        keywords=(
            "entrainment efficiency",
            "Colburn entrainment",
            "wet Murphree efficiency",
            "fractional entrainment effect",
            "雾沫夹带 板效率",
            "夹带 效率 折减",
            "湿板效率",
            "液沫夹带 影响",
            "Colburn 夹带",
        ),
        inputs=(
            Param(
                "dry_efficiency",
                "Murphree efficiency of the tray for the vapour without this loss.",
                unit="%",
                symbol="E_M",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=150.0,
            ),
            inner_fraction(
                "entrainment",
                "Liquid carried upwards over all liquid that flows down from the tray, the carried part included.",
                "ψ",
            ),
            positive(
                "stripping_factor",
                "Slope of the equilibrium line times vapour over liquid, m·V/L.",
                "1",
                "λ",
                default=1.0,
                default_reason="mean of a whole column",
                hard_max=20.0,
            ),
            positive("trays", "Trays needed without entrainment.", "1", "N_T", required=False, hard_max=1000.0),
        ),
        outputs=(
            Output("wet_efficiency", "Murphree efficiency with entrainment.", "%", "E_W"),
            Output("colburn_efficiency", "Value of the equation of Colburn, for λ = 1.", "%", "E_C"),
            Output("loss", "Efficiency lost.", "%", "δ_E"),
            Output("carried_ratio", "Liquid carried upwards over the net liquid flow of the column.", "1", "r_E"),
            Output("trays_needed", "Trays needed with entrainment.", "1", "N_W"),
        ),
        formulas=(
            "r_E = ψ/(1 − ψ)",
            "E_C = E/(1 + r_E·E), E = E_M/100",
            "E·λ·g/(g − 1 + E) = (1 + r_E)·g − r_E",
            "E_W = 100·(g − 1)/(λ − 1); for λ = 1: E_W = 100·E_C",
            "δ_E = 100·(1 − E_W/E_M), N_W = N_T·ln[1 + E·(λ − 1)]/ln g; for λ = 1: N_T·E_M/E_W",
        ),
        assumptions=(
            (
                "Equilibrium line and operating line are straight. The liquid on a tray is mixed and droplets have "
                "its composition."
            ),
            (
                "g is the factor by which the distance of the vapour from the point where both lines meet changes "
                "from tray to tray."
            ),
        ),
        limitations=(
            (
                "The entrainment itself comes from mechanical/S-4006. Above ψ = 0.1 trays are usually called "
                "entrained: enlarge the column."
            ),
            "Droplets that carry colour or salts upwards spoil a product long before the efficiency suffers.",
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/S-4006",
            "mechanical/X-3203",
            "mechanical/X-3106",
            "mechanical/S-4010",
        ),
        formula=_formula,
    )
)
