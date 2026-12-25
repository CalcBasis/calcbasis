"""mechanical/H-5111 — best added thickness over existing insulation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._insulation import AMBIENT, BODY, DIAMETER, SURFACE, base_diameter, cover

CALC_ID = "mechanical/H-5111"


ECONOMY = own(
    "Lowest sum of the cost of heat and the yearly charge of the insulation",
    "Derived by minimising the yearly cost; the flat wall has a closed solution, the cylinder is solved numerically.",
)


def _formula(v, ctx):
    d = base_diameter(CALC_ID, v)
    drop = abs(v["wall_temperature"] - v["ambient_temperature"])
    if drop == 0.0:
        raise scope_error(CALC_ID, "wall and air have the same temperature.", "Check the temperatures.")
    s0, k, h = v["existing_thickness"], v["conductivity"], v["coefficient"]
    old, wide = cover(d, s0, v["existing_conductivity"])
    under = None if d is None else d + 2.0 * s0
    value = v["operating_hours"] * v["energy_price"] / v["supply_efficiency"] / 1000.0  # per W and year

    def state(x):
        """Heat flux and investment per bare area with an added layer of x mm."""
        layer, grown = cover(under, x, k)
        flux = drop / (old + layer / wide + 1.0 / (h * wide * grown))
        volume = x / 1000.0 if d is None else x * (under + x) / d / 1000.0
        return flux, v["insulation_price"] * volume + v["cladding_price"] * wide * grown + v["fixed_price"]

    def cost(x):
        flux, spent = state(x)
        return flux * value + v["annual_charge_rate"] * spent

    if d is None:
        best = 1000.0 * (math.sqrt(drop * value * k / (v["annual_charge_rate"] * v["insulation_price"])))
        best = max(best - 1000.0 * k * (old + 1.0 / h), 0.0)
    else:
        grid = [0.0] + [0.01 * 1.02**i for i in range(700)]  # up to 10 m
        place = min(range(len(grid)), key=lambda i: cost(grid[i]))
        if place == len(grid) - 1:
            raise scope_error(CALC_ID, "the best thickness lies above 10 m.", "Check the prices.")
        low, high = grid[max(place - 1, 0)], grid[place + 1]
        for _ in range(200):
            a, b = low + (high - low) / 3.0, high - (high - low) / 3.0
            low, high = (a, high) if cost(a) > cost(b) else (low, b)
        best = 0.0 if place == 0 and cost(0.0) <= cost(high) else (low + high) / 2.0
    before = drop / (old + 1.0 / (h * wide))
    if best == 0.0:
        ctx.warn("no_layer", "The insulation in place is already as thick as pays: no layer should be added.")
        return {
            "added_thickness": 0.0,
            "annual_cost": before * value,
            "present_cost": before * value,
            "annual_saving": 0.0,
            "investment": 0.0,
            "heat_flux_before": before,
            "heat_flux_after": before,
        }
    after, spent = state(best)
    saving = before * value - cost(best)
    if saving <= 0.0:
        ctx.warn("does_not_pay", "Cladding and fixed cost eat up the saving: leave the insulation as it is.")
    out = {
        "added_thickness": best,
        "annual_cost": cost(best),
        "present_cost": before * value,
        "annual_saving": saving,
        "investment": spent,
        "heat_flux_before": before,
        "heat_flux_after": after,
    }
    if after < before:
        out["payback"] = spent / ((before - after) * value)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best added thickness over existing insulation",
        version="1.0.0",
        summary=(
            "Thickness of a second layer over insulation that is already there that gives the lowest yearly cost, "
            "the saving against leaving it as it is, and whether the work pays at all once scaffolding and new "
            "cladding are counted."
        ),
        keywords=(
            "optimum additional insulation thickness",
            "insulation upgrade economics",
            "retrofit insulation thickness",
            "add insulation over existing",
            "economic thickness retrofit",
            "保温改造附加厚度",
            "加厚保温最佳厚度",
            "保温改造经济厚度",
            "旧保温外加层",
            "节能改造保温",
        ),
        inputs=(
            BODY,
            DIAMETER,
            positive("existing_thickness", "Thickness of the insulation in place.", "mm", "s_0"),
            positive("existing_conductivity", "Its thermal conductivity today, aged or damp.", "W/(m*K)", "k_0"),
            positive("conductivity", "Thermal conductivity of the added insulation.", "W/(m*K)", "k"),
            SURFACE,
            temperature("wall_temperature", "Temperature under the insulation.", "t_w"),
            AMBIENT,
            positive("operating_hours", "Hours per year at temperature.", "h", "τ", hard_max=8784.0),
            positive(
                "energy_price", "Price of the energy bought, per kilowatt-hour, in any currency.", "1/(kW*h)", "c_E"
            ),
            Param(
                "supply_efficiency",
                "Heat delivered over energy bought.",
                unit="1",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=20.0,
            ),
            positive("insulation_price", "Price of the added insulation in place, per volume.", "1/m**3", "c_V"),
            Param(
                "cladding_price", "Price of the new cladding per outer area.", unit="1/m**2", symbol="c_A", hard_min=0.0
            ),
            Param(
                "fixed_price",
                "Scaffolding, removal of the old cladding and other cost per bare area that does not depend on the thickness.",
                unit="1/m**2",
                symbol="c_F",
                hard_min=0.0,
                default=0.0,
                default_reason="none",
            ),
            positive(
                "annual_charge_rate",
                "Share of the investment charged to each year: interest, depreciation and upkeep.",
                "1",
                "b",
            ),
        ),
        outputs=(
            Output("added_thickness", "Added thickness of lowest yearly cost.", "mm", "x"),
            Output("annual_cost", "Yearly cost per bare area with it.", "1/m**2", "K"),
            Output("present_cost", "Yearly cost per bare area as it is.", "1/m**2", "K_0"),
            Output(
                "annual_saving", "Saving per year and bare area; negative when the work does not pay.", "1/m**2", "S"
            ),
            Output("investment", "Investment per bare area.", "1/m**2", "C"),
            Output("payback", "Investment over the energy cost saved per year.", "year", "T"),
            Output("heat_flux_before", "Heat flux now, per bare area.", "W/m**2", "q_0"),
            Output("heat_flux_after", "Heat flux with the added layer, per bare area.", "W/m**2", "q"),
        ),
        formulas=(
            "q(x) = |t_w − t_a|/(R_0 + R(x) + 1/(h·x_o))",
            (
                "flat: R_0 = s_0/k_0, R = x/k, x_o = 1; cylinder: D_1 = D + 2·s_0, D_o = D_1 + 2·x, R_0 = "
                "D/(2·k_0)·ln(D_1/D), R = D/(2·k)·ln(D_o/D_1), x_o = D_o/D"
            ),
            "C(x) = c_V·V(x) + c_A·x_o + c_F; flat: V = x; cylinder: V = (D_o² − D_1²)/(4·D)",
            "K(x) = q(x)·τ·c_E/η + b·C(x), smallest at x",
            "flat: x = √(|t_w − t_a|·τ·c_E·k/(η·b·c_V)) − k·(R_0 + 1/h)",
            "K_0 = q_0·τ·c_E/η, S = K_0 − K, T = C/((q_0 − q)·τ·c_E/η)",
        ),
        assumptions=(
            "Prices and temperatures stay as they are over the life of the insulation.",
            "The old insulation stays in place and keeps its conductivity.",
        ),
        limitations=(
            "Wet insulation has to be removed: a new layer over it locks the water in.",
            "The minimum is flat: take the next commercial thickness.",
        ),
        sources=(ECONOMY,),
        related=(
            "mechanical/P-806",
            "mechanical/H-5109",
            "mechanical/H-5102",
        ),
        formula=_formula,
    )
)
