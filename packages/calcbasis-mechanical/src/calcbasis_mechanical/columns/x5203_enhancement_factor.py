"""mechanical/X-5203 — enhancement of absorption by a reaction in the liquid."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import bisect, own, positive, scope_error

CALC_ID = "mechanical/X-5203"


FILM = own(
    "Diffusion with a second order reaction in a film",
    "Derived from the film model with the reactant taken constant at its value at the interface, the approach of van "
    "Krevelen and Hoftijzer (1948). The verification cases compare it with a numerical solution of the film equations.",
)


def _formula(v, ctx):
    kl, da, cb, ca = v["film_coefficient"], v["gas_diffusivity"], v["reactant"], v["interface_concentration"]
    hatta = math.sqrt(v["rate_constant"] * cb * da) / kl
    limit = 1.0 + v["reactant_diffusivity"] * cb / (v["stoichiometry"] * da * ca)

    def film(number):
        return number / math.tanh(number) if number > 1e-6 else 1.0 + number**2 / 3.0

    if limit - 1.0 < 1e-12:
        raise scope_error(CALC_ID, "there is almost no reactant.", "The gas is absorbed physically.")

    def excess(left):
        """Falls with the share of reactant left at the interface."""
        return limit - left * (limit - 1.0) - film(hatta * math.sqrt(left))

    left = bisect(lambda x: -excess(x), 0.0, 1.0)
    factor = film(hatta * math.sqrt(left))
    out = {
        "hatta": hatta,
        "instant_factor": limit,
        "enhancement": factor,
        "fast_factor": film(hatta),
        "reactant_left": left,
        "flux": factor * kl * ca,
        "film_thickness": da / kl * 1e6,
    }
    if v["interfacial_area"] is not None:
        out["volumetric_rate"] = out["flux"] * v["interfacial_area"]
    if hatta < 0.3:
        ctx.warn("slow", "Ha below 0.3: slow reaction, mostly in the bulk of the liquid; the film is hardly enhanced.")
    elif hatta > 10.0 * limit:
        ctx.warn("instantaneous", "Ha above 10·E_i: instantaneous reaction; diffusion of the reactant decides.")
    elif hatta > 3.0 and limit > 5.0 * hatta:
        ctx.warn("fast", "Ha above 3 and well below E_i: fast reaction in the film; the flux no longer depends on k_L.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absorption with chemical reaction: Hatta number, enhancement factor and regime",
        version="1.0.0",
        summary=(
            "How much faster a gas is absorbed when it reacts in the liquid film with a dissolved reactant "
            "(second order), with the Hatta number, the limit for an instantaneous reaction and the flux."
        ),
        keywords=(
            "Hatta number",
            "enhancement factor chemical absorption",
            "van Krevelen Hoftijzer",
            "instantaneous reaction absorption",
            "fast pseudo first order reaction regime",
            "reactive absorption film theory",
            "CO2 absorption with reaction",
            "八田数",
            "增强因子",
            "化学吸收",
            "快速反应",
            "瞬间反应",
            "拟一级反应",
        ),
        inputs=(
            positive(
                "rate_constant",
                "Rate constant of second order for the dissolved gas and the reactant.",
                "m**3/(mol*s)",
                "k_2",
            ),
            positive("reactant", "Concentration of the reactant in the bulk of the liquid.", "mol/m**3", "c_B"),
            positive(
                "interface_concentration",
                "Concentration of the dissolved gas at the interface, from the partial pressure and the Henry constant.",
                "mol/m**3",
                "c_A",
            ),
            positive("gas_diffusivity", "Diffusion coefficient of the dissolved gas in the liquid.", "m**2/s", "D_A"),
            positive("reactant_diffusivity", "Diffusion coefficient of the reactant.", "m**2/s", "D_B"),
            positive(
                "film_coefficient", "Mass transfer coefficient of the liquid film without reaction.", "m/s", "k_L"
            ),
            positive(
                "stoichiometry",
                "Moles of reactant used per mole of gas.",
                "1",
                "ν",
                default=1.0,
                default_reason="one to one",
            ),
            positive("interfacial_area", "Interface per volume of the column.", "1/m", "a", required=False),
        ),
        outputs=(
            Output("hatta", "Hatta number.", "1", "Ha"),
            Output("instant_factor", "Enhancement factor for an instantaneous reaction, the upper limit.", "1", "E_i"),
            Output("enhancement", "Enhancement factor.", "1", "E"),
            Output("fast_factor", "Enhancement factor if the reactant did not run short in the film.", "1", "E_1"),
            Output("reactant_left", "Reactant at the interface over that in the bulk.", "1", "x_B"),
            Output("flux", "Flux of absorption into a bulk without dissolved gas.", "mol/(m**2*s)", "N_A"),
            Output("volumetric_rate", "Absorption per volume of the column.", "mol/(m**3*s)", "r_V"),
            Output("film_thickness", "Thickness of the liquid film in the film model.", "um", "δ"),
        ),
        formulas=(
            "Ha = (k_2·c_B·D_A)^(1/2)/k_L",
            "E_i = 1 + D_B·c_B/(ν·D_A·c_A)",
            "x_B = (E_i − E)/(E_i − 1)",
            "E = Ha·x_B^(1/2)/tanh(Ha·x_B^(1/2))",
            "E_1 = Ha/tanh Ha",
            "N_A = E·k_L·c_A, r_V = N_A·a, δ = D_A/k_L",
        ),
        assumptions=(
            "Film model, irreversible reaction of first order in each of the two, no dissolved gas in the bulk.",
            ("The reactant in the reaction zone is taken at its value at the interface (van Krevelen and Hoftijzer)."),
            "Constant temperature over the film.",
        ),
        limitations=(
            (
                "The implicit equation differs from the full solution of the film equations by up to 3 % for Hatta "
                "numbers of 0.3 to 100 and limits of 1.1 to 100."
            ),
            "Reversible reactions, such as carbon dioxide with loaded amines or carbonate, are enhanced less.",
            (
                "In the slow regime the reaction goes on in the bulk: the volume of liquid then counts, and dissolved "
                "gas may stay in the bulk."
            ),
            ("The surface renewal model gives a slightly different limit, with the square root of the diffusivities."),
            "Resistance in the gas is not included.",
        ),
        sources=(FILM,),
        related=(
            "mechanical/X-5102",
            "mechanical/S-4107",
            "mechanical/X-1502",
            "mechanical/X-6001",
        ),
        formula=_formula,
    )
)
