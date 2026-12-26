"""mechanical/X-1401 — bubble and dew point of a mixture."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import bisect, fraction, one_of, own, positive, temperature, value_error

CALC_ID = "mechanical/X-1401"


RAOULT = own(
    "Raoult's law with activity coefficients",
    "Derived from equal partial pressures of each component over the liquid and in the ideal vapour.",
)


def _formula(v, ctx):
    name = one_of(CALC_ID, v, "pressure", "temperature")
    rows = v["components"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    parts = [(row["fraction"] / whole, row["activity_coefficient"], antoine(CALC_ID, v, row)) for row in rows]
    used = [part for part in parts if part[0] > 0.0]

    def bubble(t):
        return sum(z * g * fluid.pressure(t) for z, g, fluid in used)

    def dew(t):
        return 1.0 / sum(z / (g * fluid.pressure(t)) for z, g, fluid in used)

    out = {}
    if name == "pressure":
        pressure = v["pressure"]
        ends = [fluid.temperature(pressure / g) for _, g, fluid in used]
        low, high = min(ends), max(ends)
        at_bubble = bisect(lambda t: bubble(t) - pressure, low, high, 100)
        at_dew = bisect(lambda t: dew(t) - pressure, low, high, 100)
        out.update(bubble_temperature=at_bubble, dew_temperature=at_dew, glide=at_dew - at_bubble)
        over, under = pressure, pressure
    else:
        at_bubble = at_dew = v["temperature"]
        over, under = bubble(at_bubble), dew(at_dew)
        out.update(bubble_pressure=over, dew_pressure=under)
    for i, (z, g, fluid) in enumerate(parts, 1):
        out[f"vapor_{i}"] = z * g * fluid.pressure(at_bubble) / over if z else 0.0
        out[f"liquid_{i}"] = z * under / (g * fluid.pressure(at_dew)) if z else 0.0
    if max(over, under) > 1000.0:
        ctx.warn("high_pressure", "Above about 10 bar the vapour is no ideal gas: use an equation of state.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bubble point and dew point of a mixture of up to eight components",
        version="1.0.0",
        summary=(
            "Temperature at which a mixture starts to boil and to condense at a pressure, or the two pressures at "
            "a temperature, with the composition of the first bubble and of the first drop."
        ),
        keywords=(
            "bubble point calculation",
            "dew point calculation mixture",
            "Raoult law multicomponent",
            "condensing temperature of a vapour mixture",
            "boiling range of a solvent mixture",
            "temperature glide mixture",
            "泡点计算",
            "露点计算",
            "拉乌尔定律",
            "多组分汽液平衡",
            "混合溶剂沸点",
            "泡点压力",
            "露点压力",
        ),
        inputs=(
            Param(
                "components",
                "The components of the mixture.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the mixture.", "z_i"),
                    *constants(),
                    positive(
                        "activity_coefficient",
                        "Activity coefficient in the liquid.",
                        "1",
                        "γ_i",
                        default=1.0,
                        default_reason="ideal liquid (Raoult)",
                    ),
                ),
            ),
            *BASIS,
            positive("pressure", "Absolute pressure, for the two temperatures.", "kPa", "P", required=False),
            temperature("temperature", "Temperature, for the two pressures.", "t", required=False),
        ),
        outputs=(
            Output("bubble_temperature", "Temperature at which the first bubble forms.", "degC", "t_b"),
            Output("dew_temperature", "Temperature at which the first drop forms.", "degC", "t_d"),
            Output("glide", "Dew point less bubble point.", "K", "Δt_g"),
            Output("bubble_pressure", "Pressure at which the first bubble forms.", "kPa", "P_b"),
            Output("dew_pressure", "Pressure at which the first drop forms.", "kPa", "P_d"),
            *(
                Output(f"vapor_{i}", f"Mole fraction of component {i} in the first bubble.", "1", f"y_{i}")
                for i in range(1, 9)
            ),
            *(
                Output(f"liquid_{i}", f"Mole fraction of component {i} in the first drop.", "1", f"x_{i}")
                for i in range(1, 9)
            ),
        ),
        formulas=(
            "log p_i = A_i − B_i/(T + C_i), K_i = γ_i·p_i/P",
            "bubble point: Σ z_i·K_i(t_b) = 1, y_i = z_i·K_i(t_b)",
            "dew point: Σ z_i/K_i(t_d) = 1, x_i = z_i/K_i(t_d)",
            "at a temperature: P_b = Σ z_i·γ_i·p_i, P_d = 1/Σ [z_i/(γ_i·p_i)]",
            "Δt_g = t_d − t_b",
        ),
        assumptions=(
            "The vapour is an ideal gas: pressures up to a few bar.",
            "The activity coefficients are constants that you give; without them the liquid is ideal.",
            "The whole vapour, or the whole liquid, still has the composition of the mixture.",
        ),
        limitations=(
            (
                "Mixtures of alcohols or water with hydrocarbons are far from ideal: take the coefficients from "
                "mechanical/X-1203 at the composition of the liquid."
            ),
            "A gas above its critical temperature has no vapour pressure; the equation then only extrapolates.",
            "Components that do not mix, such as water and oil, boil as in mechanical/X-2307.",
        ),
        sources=(
            RAOULT,
            ANTOINE,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-1203",
            "mechanical/X-1213",
            "mechanical/X-2307",
        ),
        formula=_formula,
    )
)
