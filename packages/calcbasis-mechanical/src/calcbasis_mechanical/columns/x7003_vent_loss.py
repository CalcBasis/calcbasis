"""mechanical/X-7003 — product lost with inert gas at the condenser."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._antoine import ANTOINE, BASIS, antoine, constants
from ._common import fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-7003"


DALTON = own("Partial pressures in a saturated gas", "The inert gas takes along the vapour that its volume can hold.")


def _formula(v, ctx):
    curve, total = antoine(CALC_ID, v), v["pressure"]

    def carried(t):
        y = v["liquid_fraction"] * curve.pressure(t) / total
        if y >= 1.0:
            raise scope_error(
                CALC_ID, f"at {t:.4g} °C the product boils at this pressure.", "Cool the vent or raise the pressure."
            )
        return y, v["inert_flow"] * y / (1.0 - y)

    y, moles = carried(v["temperature"])
    mass, hours = moles * v["molar_mass"], v["operating_hours"]
    out = {
        "partial_pressure": y * total,
        "product_fraction": y,
        "lost_moles": moles,
        "lost_mass": mass,
        "yearly_loss": mass * hours / 1000.0,
        "vent_flow": v["inert_flow"] + moles,
    }
    if v["colder_temperature"] is not None:
        if v["colder_temperature"] >= v["temperature"]:
            raise value_error(CALC_ID, "the further condenser must be colder than the vent.", "Lower its temperature.")
        rest = carried(v["colder_temperature"])[1] * v["molar_mass"]
        out["colder_loss"] = rest
        out["yearly_saving"] = (mass - rest) * hours / 1000.0
        if mass > 0.0:
            out["saved_share"] = 1.0 - rest / mass
    if y > 0.5:
        ctx.warn("rich_vent", "More than half of the vent gas is product: a colder vent condenser is worth a look.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Product lost with the inert gas at the vent of a condenser",
        version="1.0.0",
        summary=(
            "Vapour that inert gas or leaking air carries out of the vent of a condenser or a tank, from the "
            "vapour pressure at the temperature of the vent, with the loss per year and what a colder vent "
            "condenser would save."
        ),
        keywords=(
            "vent condenser loss",
            "inert gas product loss",
            "non-condensable gas purge",
            "solvent loss through vent",
            "vacuum column vent",
            "vent gas saturation",
            "不凝气",
            "塔顶放空",
            "放空损失",
            "尾气冷凝器",
            "产品损失",
            "惰性气体带走",
        ),
        inputs=(
            *constants(),
            *BASIS,
            positive("inert_flow", "Inert gas or air that leaves.", "kmol/h", "n_I"),
            positive("pressure", "Pressure at the vent.", "kPa", "P"),
            temperature("temperature", "Temperature of the gas at the vent.", "t"),
            fraction(
                "liquid_fraction",
                "Mole fraction of the product in the condensate, times its activity coefficient.",
                "x",
                default=1.0,
                default_reason="pure product",
            ),
            positive("molar_mass", "Molar mass of the product.", "g/mol", "M"),
            Param(
                "operating_hours",
                "Hours of operation per year.",
                unit="h",
                symbol="τ_a",
                default=8000.0,
                default_reason="continuous plant",
                hard_min=0.0,
                hard_max=8784.0,
            ),
            temperature("colder_temperature", "Temperature behind a further condenser.", "t_K", required=False),
        ),
        outputs=(
            Output("partial_pressure", "Partial pressure of the product.", "kPa", "p_A"),
            Output("product_fraction", "Mole fraction of the product in the vent gas.", "1", "y"),
            Output("lost_moles", "Product lost.", "kmol/h", "n_A"),
            Output("lost_mass", "The same as a mass flow.", "kg/h", "m_A"),
            Output("yearly_loss", "Loss per year.", "t", "m_a"),
            Output("vent_flow", "Gas that leaves the vent.", "kmol/h", "n_V"),
            Output("colder_loss", "Loss behind the further condenser.", "kg/h", "m_K"),
            Output("yearly_saving", "Product saved per year.", "t", "Δm_a"),
            Output("saved_share", "Share of the loss that is saved.", "1", "s_K"),
        ),
        formulas=(
            "p_A = x·p_sat(t), y = p_A/P",
            "n_A = n_I·y/(1 − y)",
            "m_A = n_A·M, m_a = m_A·τ_a, n_V = n_I + n_A",
            "m_K = n_I·M·y_K/(1 − y_K), y_K = x·p_sat(t_K)/P",
            "Δm_a = (m_A − m_K)·τ_a, s_K = 1 − m_K/m_A",
        ),
        assumptions=(
            "The gas leaves saturated with vapour at the temperature of the vent; ideal gas.",
            "The inert gas does not dissolve in the condensate.",
        ),
        limitations=(
            "Mist that is carried along comes on top.",
            "A gas that has cooled quickly can hold more vapour than saturation.",
            (
                "When the partial pressure comes near the pressure at the vent, hardly anything condenses; the "
                "calculation refuses."
            ),
        ),
        sources=(
            ANTOINE,
            DALTON,
        ),
        related=(
            "mechanical/X-1001",
            "mechanical/X-7002",
            "mechanical/X-5010",
            "mechanical/X-6107",
        ),
        formula=_formula,
    )
)
