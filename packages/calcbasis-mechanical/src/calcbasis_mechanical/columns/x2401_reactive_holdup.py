"""mechanical/X-2401 — liquid needed for a reaction in a column."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import fraction, inner_fraction, own, positive, scope_error

CALC_ID = "mechanical/X-2401"


BALANCE = own(
    "Rate of the reaction times the liquid on the trays",
    "Balance of the reactants over the reactive trays with a rate law in mole fractions.",
)


def _formula(v, ctx):
    moles = v["trays"] * v["tray_liquid"] * v["molar_density"]
    ahead = v["first_reactant"] * v["second_reactant"]
    approach = 0.0
    if v["equilibrium_constant"] is not None:
        approach = v["first_product"] * v["second_product"] / (ahead * v["equilibrium_constant"])
    if approach >= 1.0 - 1e-9:
        raise scope_error(
            CALC_ID,
            "with these mole fractions the reaction stands still or runs backwards.",
            "Check the products and the equilibrium constant.",
        )
    force = ahead * (1.0 - approach)
    number = v["rate_constant"] * moles / v["feed"]
    out = {
        "holdup": moles,
        "damkohler": number,
        "contact_time": 60.0 * moles / v["feed"],
        "equilibrium_approach": approach,
        "driving_force": force,
        "reacted": number * force * v["feed"],
        "reacted_share": 100.0 * number * force,
    }
    area = v["active_area"]
    if area is not None:
        out["clear_liquid"] = 1000.0 * v["tray_liquid"] / area
    if v["wanted_reaction"] is not None:
        needed = v["wanted_reaction"] / (v["rate_constant"] * v["trays"] * v["molar_density"] * force)
        out["needed_tray_liquid"] = needed
        if area is not None:
            out["needed_height"] = 1000.0 * needed / area
            if out["needed_height"] > 100.0:
                ctx.warn(
                    "deep_trays",
                    "The trays would need more than 100 mm of clear liquid: ordinary trays are too shallow.",
                )
    if out["reacted_share"] > 100.0:
        ctx.warn(
            "above_feed", "More would react than the feed brings: the mole fractions do not fit to this much liquid."
        )
    if number < 0.1:
        ctx.warn("slow_reaction", "Da below 0.1: the reaction is too slow for this column.")
    elif number > 10.0 and approach > 0.9:
        ctx.warn(
            "near_equilibrium",
            "Fast and near equilibrium: more liquid brings nothing, only taking off the product does.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Reactive distillation: Damköhler number and the liquid that the trays must hold",
        version="1.0.0",
        summary=(
            "Whether a reaction is fast enough for a column: Damköhler number of the reactive trays, what reacts "
            "on them, and the liquid each tray must hold for the conversion that is wanted."
        ),
        keywords=(
            "Damkohler number reactive distillation",
            "reactive distillation holdup",
            "residence time reactive column",
            "kinetically controlled reactive distillation",
            "反应精馏 持液量",
            "达姆科勒数 反应精馏",
            "反应段 停留时间",
            "反应段 塔板 液量",
        ),
        inputs=(
            positive("feed", "Feed of the column.", "kmol/h", "F"),
            positive(
                "rate_constant",
                "Rate constant of the forward reaction for mole fractions, per mole of liquid on the trays.",
                "1/h",
                "k_f",
            ),
            positive("trays", "Number of trays with the reaction.", "1", "N_r", whole=True, hard_max=500.0),
            positive("tray_liquid", "Liquid on one of these trays that takes part.", "m**3", "V_t"),
            positive("molar_density", "Moles per volume of the liquid.", "kmol/m**3", "c_l"),
            inner_fraction("first_reactant", "Mean mole fraction of the first reactant on these trays.", "x_A"),
            Param(
                "second_reactant",
                "Mean mole fraction of the second reactant.",
                symbol="x_B",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0,
                default=1.0,
                default_reason="only one reactant",
            ),
            fraction(
                "first_product",
                "Mean mole fraction of the first product.",
                "x_C",
                default=0.0,
                default_reason="taken off at once",
            ),
            fraction(
                "second_product",
                "Mean mole fraction of the second product.",
                "x_D",
                default=1.0,
                default_reason="only one product",
            ),
            positive(
                "equilibrium_constant",
                "Equilibrium constant in mole fractions. Without it the reaction does not run backwards.",
                "1",
                "K_x",
                required=False,
            ),
            positive(
                "wanted_reaction",
                "Moles that shall react in an hour, for the reactant with the coefficient 1.",
                "kmol/h",
                "n_R",
                required=False,
            ),
            positive("active_area", "Active area of one tray.", "m**2", "A_a", required=False),
        ),
        outputs=(
            Output("holdup", "Liquid on all reactive trays.", "kmol", "H_l"),
            Output("damkohler", "Damköhler number: contact time times rate constant.", "1", "Da"),
            Output("contact_time", "Contact time of the feed on these trays.", "min", "t_c"),
            Output(
                "equilibrium_approach",
                "How near the liquid is to chemical equilibrium: 1 when it is reached.",
                "1",
                "φ",
            ),
            Output("driving_force", "Reaction term with the reaction backwards.", "1", "r_x"),
            Output("reacted", "Moles that react in an hour.", "kmol/h", "n_r"),
            Output("reacted_share", "The same over the feed.", "%", "s_r"),
            Output("clear_liquid", "Clear liquid on a tray.", "mm", "h_L"),
            Output("needed_tray_liquid", "Liquid that a tray must hold for the wanted reaction.", "m**3", "V_n"),
            Output("needed_height", "Clear liquid that this needs on the active area.", "mm", "h_n"),
        ),
        formulas=(
            "H_l = N_r·V_t·c_l",
            "Da = k_f·H_l/F, t_c = H_l/F",
            "φ = x_C·x_D/(x_A·x_B·K_x), 0 without K_x",
            "r_x = x_A·x_B·(1 − φ)",
            "n_r = k_f·H_l·r_x, s_r = 100·n_r/F",
            "V_n = n_R/(k_f·N_r·c_l·r_x)",
            "h_L = V_t/A_a, h_n = V_n/A_a",
        ),
        assumptions=(
            (
                "The reaction runs in the liquid only and is of the first order in each reactant and product. The "
                "mean composition stands for all reactive trays."
            ),
            "The rate constant holds for the temperature on these trays and for their amount of catalyst.",
        ),
        limitations=(
            (
                "Below Da = 0.1 no more than about a tenth of the feed can react, however good the separation: the "
                "column works like one without a reaction. Far above Da = 10 the liquid is nearly in equilibrium and "
                "mechanical/X-2402 describes it."
            ),
            (
                "Clear liquid above about 100 mm costs much pressure. If more is needed, use deep trays, packing with "
                "catalyst or a reactor beside the column."
            ),
            (
                "For a rate per mass of catalyst put the product of catalyst per mole of liquid and that rate "
                "constant here."
            ),
        ),
        sources=(BALANCE,),
        related=(
            "mechanical/X-2402",
            "mechanical/X-2403",
            "mechanical/S-4004",
            "mechanical/U-4101",
        ),
        formula=_formula,
    )
)
