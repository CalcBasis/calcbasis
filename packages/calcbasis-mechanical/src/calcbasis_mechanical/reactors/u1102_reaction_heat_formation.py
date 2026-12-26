"""mechanical/U-1102 — heat of reaction from enthalpies of formation."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import nonnegative, own
from ._thermo import NASA

CALC_ID = "mechanical/U-1102"


def _formula(v, ctx):
    rows = v["species"]
    key = rows[0]
    if key["coefficient"] >= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: row 1 must be the key reactant with a negative coefficient.",
            hint="Used species are negative, formed species positive.",
        )
    if all(r["molar_mass"] > 0.0 for r in rows):
        used = sum(max(-r["coefficient"], 0.0) * r["molar_mass"] for r in rows)
        made = sum(max(r["coefficient"], 0.0) * r["molar_mass"] for r in rows)
        if abs(used - made) > 0.005 * max(used, made):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: the equation is not balanced: {used:.5g} g used, {made:.5g} g formed.",
                hint="Check the coefficients and the molar masses.",
            )
    heat = sum(r["coefficient"] * r["formation_enthalpy"] for r in rows)
    per_key = heat / -key["coefficient"]
    out = {"reaction_heat": heat, "per_key": per_key}
    if key["molar_mass"] > 0.0:
        out["per_mass"] = -1000.0 * per_key / key["molar_mass"]
    if v["reacted"] is not None:
        out["heat_flow"] = -v["reacted"] * per_key / 3.6
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heat of reaction from enthalpies of formation",
        version="1.0.0",
        summary=(
            "Standard heat of reaction from the enthalpies of formation of up to eight species, per mole of the "
            "equation, per mole and per kilogram of a key reactant, with the heat flow at a given throughput."
        ),
        keywords=(
            "heat of reaction",
            "standard enthalpy of reaction",
            "enthalpy of formation",
            "Hess law",
            "exothermic endothermic",
            "reaction enthalpy per kg",
            "反应热",
            "标准反应热",
            "生成焓",
            "赫斯定律",
            "放热反应",
            "吸热反应",
        ),
        inputs=(
            Param(
                "species",
                "Species of the equation, the key reactant first.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    Param(
                        "coefficient",
                        "Moles in the equation: negative if used, positive if formed.",
                        unit="1",
                        symbol="ν_i",
                        hard_min=-100.0,
                        hard_max=100.0,
                    ),
                    Param(
                        "formation_enthalpy",
                        "Enthalpy of formation at 25 °C in the state it has in the reaction; 0 for elements.",
                        unit="kJ/mol",
                        symbol="H_i",
                        hard_min=-20000.0,
                        hard_max=20000.0,
                    ),
                    nonnegative(
                        "molar_mass",
                        "Molar mass, for the check of the balance; needed in row 1 for the heat per mass.",
                        "g/mol",
                        "M_i",
                        default=0.0,
                        default_reason="no check",
                    ),
                ),
            ),
            nonnegative("reacted", "Key reactant that reacts per time.", "kmol/h", "F_r", required=False),
        ),
        outputs=(
            Output(
                "reaction_heat",
                "Heat of reaction for the coefficients as given: negative if heat is released.",
                "kJ/mol",
                "Δ H",
            ),
            Output("per_key", "Heat of reaction per mole of the key reactant.", "kJ/mol", "Δ H_A"),
            Output("per_mass", "Heat released per mass of the key reactant.", "kJ/kg", "q_m"),
            Output("heat_flow", "Heat released by the reaction.", "kW", "Q"),
        ),
        formulas=(
            "ΔH = Σν_i·H_i",
            "ΔH_A = ΔH/|ν_1|, q_m = −1000·ΔH_A/M_1",
            "Q = −F_r·ΔH_A/3.6",
            "check: Σν_i·M_i = 0",
        ),
        assumptions=(
            (
                "All enthalpies of formation refer to 25 °C and to the state of the species in the reaction: gas, "
                "liquid, solid or dissolved."
            ),
        ),
        limitations=(
            (
                "Heats of solution, dilution and evaporation are only included if the enthalpies of formation contain "
                "them."
            ),
            (
                "For another temperature go on with mechanical/U-1103. For gases of the NASA list mechanical/U-1201 "
                "needs no enthalpies."
            ),
        ),
        sources=(
            NASA,
            own(
                "Hess's law",
                "The enthalpy depends on the state only, so the heat of reaction is the difference of the enthalpies of formation.",
            ),
        ),
        related=(
            "mechanical/U-1101",
            "mechanical/U-1103",
            "mechanical/U-1106",
            "mechanical/U-5001",
        ),
        formula=_formula,
    )
)
