"""mechanical/U-1106 — adiabatic temperature rise of a liquid reaction."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import ZERO, fraction, missing, own, positive, scope_error, temperature

CALC_ID = "mechanical/U-1106"


def _formula(v, ctx):
    if v["mass_heat"] is not None:
        if any(v[n] is not None for n in ("reaction_enthalpy", "concentration", "density")):
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: give mass_heat or the heat of reaction with concentration and density, not both.",
                hint="Remove one of them.",
            )
        heat = v["mass_heat"]
    else:
        if any(v[n] is None for n in ("reaction_enthalpy", "concentration", "density")):
            raise missing(
                CALC_ID, "the heat is not known.", "Give reaction_enthalpy, concentration and density, or mass_heat."
            )
        heat = -1000.0 * v["reaction_enthalpy"] * v["concentration"] / v["density"]
    full = heat / v["specific_heat"]
    rise = v["share"] * full
    end = v["temperature"] + rise
    if end <= -ZERO:
        raise scope_error(CALC_ID, "the mixture would cool below absolute zero.", "Check the heat of reaction.")
    out = {"rise_full": full, "rise": rise, "end_temperature": end, "heat_per_mass": heat}
    limit = v["limit_temperature"]
    if limit is not None:
        out["margin"] = limit - end
        if full > 0.0:
            out["share_max"] = min(max((limit - v["temperature"]) / full, 0.0), 1.0)
        if end >= limit:
            ctx.warn("limit_reached", "Without cooling the mixture reaches the temperature that must not be reached.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Adiabatic temperature rise of a reaction in a liquid",
        version="1.0.0",
        summary=(
            "Temperature that a reacting liquid reaches if the cooling fails, from the heat of reaction and the "
            "concentration or from the heat per mass measured in a calorimeter, with the distance to a "
            "temperature that must not be reached."
        ),
        keywords=(
            "adiabatic temperature rise liquid",
            "cooling failure temperature",
            "heat of reaction per mass",
            "reaction calorimeter",
            "accumulated reactant temperature",
            "MTSR",
            "绝热温升",
            "液相反应",
            "冷却失效温度",
            "反应量热",
            "物料累积",
        ),
        inputs=(
            Param(
                "reaction_enthalpy",
                "Heat of reaction per mole of the key reactant: negative if heat is released.",
                unit="kJ/mol",
                symbol="Δ H",
                hard_min=-10000.0,
                hard_max=10000.0,
                required=False,
            ),
            positive(
                "concentration",
                "Key reactant in the whole mixture, as if all of it were there at once.",
                "mol/L",
                "C_A0",
                required=False,
            ),
            positive("density", "Density of the mixture.", "kg/m**3", "ρ", required=False),
            positive(
                "mass_heat",
                "Heat released per mass of the mixture, for example from a calorimeter, instead of the three above.",
                "kJ/kg",
                "q_g",
                required=False,
            ),
            positive("specific_heat", "Specific heat capacity of the mixture.", "kJ/(kg*K)", "c_p"),
            fraction(
                "share",
                "Share of the reactant that is still there when the cooling fails and then reacts.",
                "X_a",
                required=False,
                default=1.0,
                default_reason="all of it is still there",
            ),
            temperature("temperature", "Temperature of the process.", "t_0"),
            temperature(
                "limit_temperature",
                "Temperature that must not be reached: boiling point or start of a decomposition.",
                "t_g",
                required=False,
            ),
        ),
        outputs=(
            Output("rise_full", "Adiabatic rise if the whole reactant reacts.", "delta_degC", "Δ t_ad"),
            Output("rise", "Adiabatic rise with the share that is there.", "delta_degC", "Δ t"),
            Output("end_temperature", "Temperature after the reaction without cooling.", "degC", "t_1"),
            Output("heat_per_mass", "Heat released per mass of the mixture by the whole reactant.", "kJ/kg", "q"),
            Output("margin", "Distance to the temperature that must not be reached.", "delta_degC", "Δ t_g"),
            Output("share_max", "Largest share that keeps the end below that temperature.", "1", "X_g"),
        ),
        formulas=(
            "q = 1000·(−ΔH)·C_A0/ρ",
            "Δt_ad = q/c_p, Δt = X_a·Δt_ad, t_1 = t_0 + Δt",
            "Δt_g = t_g − t_1, X_g = (t_g − t_0)/Δt_ad",
        ),
        assumptions=(
            "No heat is lost and the vessel wall takes up none, which is on the safe side for a large vessel.",
            "Constant specific heat capacity; nothing boils.",
        ),
        limitations=(
            (
                "Decomposition or side reactions that start at the higher temperature add their own heat, which is "
                "not included."
            ),
            "The result is no classification of the hazard. That needs calorimetric data and the rules in force.",
        ),
        sources=(
            own(
                "Heat balance of a vessel without cooling",
                "The heat of the reaction stays in the mixture; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1102",
            "mechanical/U-3101",
            "mechanical/U-5006",
            "mechanical/U-5009",
        ),
        formula=_formula,
    )
)
