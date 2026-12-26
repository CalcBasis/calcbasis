"""mechanical/N-5114 — fan pressure of an air handling unit."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import GB_50736_WATER, own, scope_error
from ._smoke import AIR

CALC_ID = "mechanical/N-5114"


def _formula(v, ctx):
    inside, ducts = sum(s["pressure_loss"] for s in v["sections"]), v["supply_loss"] + v["return_loss"]
    if inside + ducts <= 0.0:
        raise scope_error(CALC_ID, "all losses are zero.", "Give the losses of the sections and of the ducts.")
    total = (1.0 + v["margin"]) * (inside + ducts)
    if total > 5000.0:
        raise scope_error(CALC_ID, f"the fan would need {total:.0f} Pa.", "Check the units of the losses.")
    out = {
        "total_pressure": total,
        "external_pressure": total - inside,
        "internal_loss": inside,
        "duct_loss": ducts,
        "internal_share": inside / (inside + ducts),
    }
    if v["outlet_velocity"] is not None:
        dynamic = v["air_density"] * v["outlet_velocity"] ** 2 / 2.0
        if dynamic >= total:
            raise scope_error(CALC_ID, "the outlet velocity uses up the whole pressure.", "Lower outlet_velocity.")
        out["static_pressure"] = total - dynamic
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Air handling unit: fan pressure and external static pressure",
        version="1.0.0",
        summary=(
            "Total pressure of the fan of an air handling unit from the losses of its sections and of the ducts, "
            "the external pressure that the unit must be ordered with, and the static pressure of the fan."
        ),
        keywords=(
            "external static pressure",
            "air handling unit fan",
            "fan total pressure",
            "AHU pressure drop",
            "duct loss allowance",
            "fan static pressure",
            "机外余压",
            "空调箱全压",
            "风机全压",
            "空调机组阻力",
            "机外静压",
        ),
        inputs=(
            Param(
                "sections",
                "Sections inside the unit: dampers, filters, coils, humidifier and so on.",
                kind="table",
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "pressure_loss",
                        "Pressure loss of the section; for a filter the loss when it is due for change.",
                        unit="Pa",
                        symbol="Δp_i",
                        hard_min=0.0,
                    ),
                ),
            ),
            Param(
                "supply_loss",
                "Pressure loss of the supply ducts with the outlets.",
                unit="Pa",
                symbol="Δp_s",
                hard_min=0.0,
            ),
            Param(
                "return_loss",
                "Pressure loss of the return and fresh air ducts, if this fan has to overcome it.",
                unit="Pa",
                symbol="Δp_r",
                hard_min=0.0,
                default=0.0,
                default_reason="a return fan or no return duct",
            ),
            Param(
                "margin",
                "Allowance on the calculated loss.",
                symbol="m_p",
                hard_min=0.0,
                hard_max=0.5,
                soft_max=0.15,
                range_reason="clause 6.5.1 of GB 50736 gives 10 to 15 % for fans of fixed speed",
                default=0.1,
                default_reason="lower value of clause 6.5.1 of GB 50736 for fans of fixed speed",
            ),
            Param(
                "outlet_velocity",
                "Air velocity in the outlet of the fan.",
                unit="m/s",
                symbol="v_f",
                hard_min=0.0,
                hard_max=40.0,
                required=False,
            ),
            AIR,
        ),
        outputs=(
            Output("total_pressure", "Total pressure of the fan.", "Pa", "p_t"),
            Output("external_pressure", "External pressure of the unit.", "Pa", "p_e"),
            Output("internal_loss", "Loss inside the unit.", "Pa", "Δp_in"),
            Output("duct_loss", "Loss of the ducts.", "Pa", "Δp_ex"),
            Output("internal_share", "Share of the unit in the calculated loss.", "1", "s_in"),
            Output("static_pressure", "Static pressure of the fan.", "Pa", "p_st"),
        ),
        formulas=(
            "Δp_in = Σ Δp_i",
            "Δp_ex = Δp_s + Δp_r",
            "p_t = (1 + m_p)·(Δp_in + Δp_ex)",
            "p_e = p_t − Δp_in",
            "s_in = Δp_in/(Δp_in + Δp_ex)",
            "p_st = p_t − ρ·v_f²/2",
        ),
        assumptions=(
            "All losses are for the design flow and belong to one fan.",
            "The allowance is on the whole loss and is given to the ducts.",
        ),
        limitations=(
            (
                "For a fan with variable speed clause 6.5.1 of GB 50736 takes the calculated loss without allowance: "
                "set margin to 0."
            ),
            "Do not add an allowance that the losses of the ducts already contain.",
            "Catalogues give the external pressure as total or as static pressure. Ask which one.",
            "For the power use mechanical/Q-6103, for its limit per air flow mechanical/N-5110.",
        ),
        sources=(
            GB_50736_WATER,
            own(
                "Sum of the pressure losses along the path of the air",
                "The fan gives the total pressure that the air loses in the unit and in the ducts.",
            ),
        ),
        related=(
            "mechanical/N-5110",
            "mechanical/N-5108",
            "mechanical/Q-6105",
        ),
        formula=_formula,
    )
)
