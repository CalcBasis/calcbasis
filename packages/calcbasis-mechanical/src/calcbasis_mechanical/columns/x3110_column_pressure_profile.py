"""mechanical/X-3110 — pressure from top to bottom of a column."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import one_of, own, positive, scope_error

CALC_ID = "mechanical/X-3110"


SUM = own("Sum of the losses", "Pressure rises downwards by the loss of each section.")


def _formula(v, ctx):
    losses = [row["elements"] * row["loss"] / 1000.0 for row in v["sections"]]
    total = sum(losses)
    if one_of(CALC_ID, v, "top_pressure", "bottom_pressure") == "top_pressure":
        top = v["top_pressure"]
    else:
        top = v["bottom_pressure"] - total
        if top <= 0.0:
            raise scope_error(CALC_ID, "the losses use up all the pressure.", "Check the losses and their unit.")
    out, pressure = {}, top
    for i, loss in enumerate(losses, 1):
        pressure += loss
        out[f"pressure_{i}"] = pressure
    if v["gas_flow"] is not None:
        out["flow_power"] = v["gas_flow"] * total / 3600.0
    if total > 0.1 * pressure:
        ctx.warn("large_share", "The loss is more than 10 % of the pressure: gas density and boiling points change.")
    return {
        "total_loss": total,
        "upper_pressure": top,
        "lower_pressure": pressure,
        "mean_pressure": 0.5 * (top + pressure),
        "relative_loss": total / pressure,
        **out,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure profile of a column from the losses of its sections",
        version="1.0.0",
        summary=(
            "Pressure below every section of a column with trays, packing, distributors or demisters, and the "
            "total loss, from the pressure at the top or at the bottom."
        ),
        keywords=(
            "column pressure profile",
            "pressure drop of a tower",
            "pressure per tray",
            "total pressure drop distillation column",
            "pressure at feed stage",
            "blower head for absorber",
            "全塔压降",
            "塔内压力分布",
            "逐板压降累加",
            "塔顶塔釜压力",
            "进料板压力",
            "吸收塔风机压头",
        ),
        inputs=(
            Param(
                "sections",
                "Sections from the top to the bottom.",
                kind="table",
                min_rows=1,
                max_rows=8,
                fields=(
                    positive("elements", "Number of trays, metres of packing, or 1 for a single part.", "1", "n_i"),
                    Param("loss", "Pressure loss of the gas in one of them.", unit="Pa", symbol="Δp_i", hard_min=0.0),
                ),
            ),
            positive("top_pressure", "Pressure above the first section.", "kPa", "P_T", required=False),
            positive("bottom_pressure", "Pressure below the last section.", "kPa", "P_B", required=False),
            Param(
                "gas_flow",
                "Volume flow of the gas at the bottom, for the power of a blower.",
                unit="m**3/h",
                symbol="V_G",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("total_loss", "Pressure loss of the column.", "kPa", "Δp"),
            Output("upper_pressure", "Pressure at the top.", "kPa", "P_1"),
            Output("lower_pressure", "Pressure at the bottom.", "kPa", "P_2"),
            Output("mean_pressure", "Mean of the two.", "kPa", "P_m"),
            Output("relative_loss", "Loss over the pressure at the bottom.", "1", "r_p"),
            Output(
                "flow_power", "Power that the gas needs for the loss, without the efficiency of a blower.", "kW", "P_G"
            ),
            Output("pressure_1", "Pressure below section 1.", "kPa", "p_1"),
            Output("pressure_2", "Pressure below section 2.", "kPa", "p_2"),
            Output("pressure_3", "Pressure below section 3.", "kPa", "p_3"),
            Output("pressure_4", "Pressure below section 4.", "kPa", "p_4"),
            Output("pressure_5", "Pressure below section 5.", "kPa", "p_5"),
            Output("pressure_6", "Pressure below section 6.", "kPa", "p_6"),
            Output("pressure_7", "Pressure below section 7.", "kPa", "p_7"),
            Output("pressure_8", "Pressure below section 8.", "kPa", "p_8"),
        ),
        formulas=(
            "Δp = Σn_i·Δp_i",
            "p_i = P_1 + Σn_k·Δp_k for k = 1 to i",
            "P_2 = P_1 + Δp, P_m = (P_1 + P_2)/2",
            "r_p = Δp/P_2",
            "P_G = V_G·Δp",
        ),
        assumptions=("The loss of an element is the same all over its section. Split a section where loads change.",),
        limitations=(
            (
                "The weight of the vapour between the sections is left out; it matters only for tall columns under "
                "high pressure."
            ),
            ("Losses of trays and packing come from mechanical/S-4004, S-4102 or S-4110, at the load of the section."),
        ),
        sources=(SUM,),
        related=(
            "mechanical/S-4004",
            "mechanical/S-4102",
            "mechanical/S-4110",
            "mechanical/X-2309",
            "mechanical/X-7303",
        ),
        formula=_formula,
    )
)
