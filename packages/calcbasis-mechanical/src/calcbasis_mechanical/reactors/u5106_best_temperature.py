"""mechanical/U-5106 — best temperature of a reversible exothermic reaction."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import GAS_CONSTANT, LECTURE_REVERSIBLE, ZERO, nonnegative, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-5106"


def _formula(v, ctx):
    base, x = v["reference_temperature"] + ZERO, v["conversion"]
    forward = 1000.0 * v["activation_energy"] / GAS_CONSTANT
    heat = -1000.0 * v["reaction_enthalpy"] / GAS_CONSTANT
    # K(T_e) equals the ratio of product to reactant at this conversion.
    inverse = 1.0 / base - math.log(v["equilibrium_constant"] * (1.0 - x) / (v["product_ratio"] + x)) / heat
    if not 1.0 / 5000.0 < inverse < 1.0 / 50.0:
        raise scope_error(CALC_ID, "the equilibrium temperature lies outside a sensible range.", "Check the inputs.")
    best = 1.0 / (inverse + math.log1p(heat / forward) / heat)

    def rate(t):
        turn = 1.0 / base - 1.0 / t
        log = forward * turn
        if abs(log) > 600.0:
            raise scope_error(CALC_ID, "the rate leaves the range of numbers.", "Check the temperatures.")
        # Share of the driving force left: 1 − K(T_e)/K(T)
        back = heat * (inverse - 1.0 / t)
        force = -math.expm1(back) if back < 600.0 else -math.inf
        return v["concentration"] * v["rate_constant"] * math.exp(log) * (1.0 - x) * force

    out = {
        "best_temperature": best - ZERO,
        "equilibrium_temperature": 1.0 / inverse - ZERO,
        "rate_best": rate(best),
    }
    if v["temperature"] is not None:
        t = v["temperature"] + ZERO
        value = rate(t)
        if not math.isfinite(value):
            raise scope_error(CALC_ID, "the temperature is far above the equilibrium.", "Check temperature.")
        out |= {"rate": value, "rate_share": value / out["rate_best"]}
        if value < 0.0:
            ctx.warn("runs_back", "At this temperature the conversion is beyond the equilibrium: it runs back.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Best temperature of a reversible exothermic reaction",
        version="1.0.0",
        summary=(
            "Temperature at which a reversible exothermic reaction runs fastest at a given conversion, from the "
            "equilibrium temperature and the two activation energies, with the rate there and at another "
            "temperature."
        ),
        keywords=(
            "optimum temperature progression",
            "reversible exothermic reaction",
            "locus of maximum rates",
            "best temperature profile",
            "最佳温度",
            "可逆放热反应",
            "最佳温度曲线",
            "平衡温度",
            "最大反应速率",
        ),
        inputs=(
            positive(
                "rate_constant", "Rate constant of the forward reaction at the reference temperature.", "1/min", "k_1"
            ),
            temperature("reference_temperature", "Temperature of the constants.", "t_R"),
            positive("activation_energy", "Activation energy of the forward reaction.", "kJ/mol", "E_a"),
            positive("equilibrium_constant", "Equilibrium constant C_B/C_A at the reference temperature.", "1", "K_R"),
            Param(
                "reaction_enthalpy",
                "Heat of reaction: negative, since heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-1000.0,
                hard_max=-0.001,
            ),
            Param(
                "conversion",
                "Conversion at which the best temperature is wanted.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9999,
            ),
            nonnegative(
                "product_ratio",
                "Moles of product per mole of A in the feed.",
                "1",
                "M_P",
                required=False,
                default=0.0,
                default_reason="feed without product",
            ),
            positive("concentration", "Concentration of A in the feed.", "mol/L", "C_A0"),
            temperature("temperature", "Another temperature for comparison.", "t", required=False),
        ),
        outputs=(
            Output("best_temperature", "Temperature with the highest rate.", "degC", "t_o"),
            Output(
                "equilibrium_temperature", "Temperature at which this conversion is the equilibrium.", "degC", "t_e"
            ),
            Output("rate_best", "Highest rate at this conversion.", "mol/(L*min)", "r_o"),
            Output("rate", "Rate at the other temperature; negative if the reaction runs back.", "mol/(L*min)", "r"),
            Output("rate_share", "Rate there over the highest rate.", "1", "f_r"),
        ),
        formulas=(
            "r = C_A0·k_1(T)·[1 − X − (M_P + X)/K(T)]",
            "k_1(T) = k_1·exp[(E_a/R)·(1/T_R − 1/T)], K(T) = K_R·exp[(ΔH/R)·(1/T_R − 1/T)]",
            "K(T_e) = (M_P + X)/(1 − X)",
            "1/T_o = 1/T_e + R/(−ΔH)·ln[(E_a − ΔH)/E_a]",
        ),
        assumptions=(
            (
                "A ⇌ B, first order both ways, constant density. The heat of reaction does not change with the "
                "temperature."
            ),
            (
                "The equation for the best temperature also holds for other rate laws whose forward and reverse parts "
                "each follow the Arrhenius equation, with the equilibrium temperature of that reaction."
            ),
        ),
        limitations=(
            (
                "At low conversion the best temperature is higher than catalyst or material stand: then run at the "
                "highest allowed temperature."
            ),
            "Side reactions with a higher activation energy ask for a lower temperature.",
        ),
        sources=(
            own("Highest rate over the temperature", "The derivative of the rate by the temperature is set to zero."),
            LECTURE_REVERSIBLE,
        ),
        related=(
            "mechanical/U-1205",
            "mechanical/U-2005",
            "mechanical/U-5103",
        ),
        formula=_formula,
    )
)
