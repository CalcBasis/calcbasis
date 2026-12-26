"""mechanical/U-1104 — heat of reaction from heats of combustion."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import own, positive

CALC_ID = "mechanical/U-1104"


def _formula(v, ctx):
    rows = v["species"]
    if rows[0]["coefficient"] >= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: row 1 must be the key reactant with a negative coefficient.",
            hint="Used species are negative, formed species positive.",
        )
    terms = [-r["coefficient"] * r["combustion_enthalpy"] for r in rows]
    heat = sum(terms)
    out = {"reaction_enthalpy": heat, "per_mole": heat / -rows[0]["coefficient"], "largest_term": max(map(abs, terms))}
    if v["molar_mass"] is not None:
        out["released_mass"] = -1000.0 * out["per_mole"] / v["molar_mass"]
    if abs(heat) < 0.02 * out["largest_term"]:
        ctx.warn("small_difference", "The heat of reaction is below 2 % of the largest term: it is very uncertain.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat of reaction from heats of combustion (Hess)",
        version="1.0.0",
        summary=(
            "Heat of a reaction from the heats of combustion of the reactants and products, for organic reactions "
            "whose heats of formation are not at hand, with the heat per mole and per mass of the key reactant."
        ),
        keywords=(
            "heat of combustion",
            "Hess law",
            "reaction enthalpy from combustion",
            "calorific value reaction heat",
            "organic reaction heat",
            "燃烧热",
            "盖斯定律",
            "由燃烧热求反应热",
            "有机反应热",
            "热值",
        ),
        inputs=(
            Param(
                "species",
                "Species of the balanced equation, the key reactant first. Oxygen, water, carbon dioxide and other products of combustion have the heat of combustion 0.",
                kind="table",
                min_rows=2,
                max_rows=12,
                fields=(
                    Param(
                        "coefficient",
                        "Moles in the equation: negative if used, positive if formed.",
                        unit="1",
                        symbol="ν_i",
                        hard_min=-50.0,
                        hard_max=50.0,
                    ),
                    Param(
                        "combustion_enthalpy",
                        "Heat of combustion: negative, since heat is released. All to liquid water or all to steam.",
                        unit="kJ/mol",
                        symbol="Δ H_c",
                        hard_min=-100000.0,
                        hard_max=0.0,
                    ),
                ),
            ),
            positive(
                "molar_mass", "Molar mass of the key reactant, for the heat per mass.", "g/mol", "M", required=False
            ),
        ),
        outputs=(
            Output(
                "reaction_enthalpy",
                "Heat of reaction for the coefficients as given: negative if heat is released.",
                "kJ/mol",
                "Δ H",
            ),
            Output("per_mole", "The same per mole of the key reactant.", "kJ/mol", "Δ H_1"),
            Output("released_mass", "Heat released per mass of the key reactant.", "kJ/kg", "q_r"),
            Output("largest_term", "Largest single term of the sum: errors in it enter in full.", "kJ/mol", "Δ H_m"),
        ),
        formulas=(
            "ΔH = −Σ ν_i·ΔH_c,i",
            "ΔH_1 = ΔH/|ν_1|, q_r = −1000·ΔH_1/M",
        ),
        assumptions=(
            (
                "All heats of combustion hold for the same temperature, the same state of the water and the state of "
                "matter in the reaction."
            ),
        ),
        limitations=(
            (
                "The heat of reaction is a small difference of large numbers: an error of 0.5 % in one heat of "
                "combustion can change it by a third."
            ),
            "Heats of solution, of mixing and of evaporation are not contained.",
            "Nitrogen, sulfur and halogens must burn to the same products in all values.",
        ),
        sources=(
            own(
                "Law of Hess",
                "Burning the reactants directly or by way of the products gives the same heat; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1102",
            "mechanical/U-1103",
            "mechanical/U-8002",
        ),
        formula=_formula,
    )
)
