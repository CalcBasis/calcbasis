"""mechanical/D-3001 — crystal yield from cooling and evaporation, with hydrates."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import BALANCE, COMPANION_CRYSTALS, one_of, positive, scope_error, share

CALC_ID = "mechanical/D-3001"

WATER_MOLAR_MASS = 18.015


def _formula(v, ctx):
    feed, s = v["feed_mass"], v["solubility"]
    if one_of(CALC_ID, v, ("feed_fraction", "feed_ratio")) == "feed_fraction":
        x = v["feed_fraction"]
    else:
        x = v["feed_ratio"] / (1.0 + v["feed_ratio"])
    salt = feed * x
    water = feed - salt - v["water_evaporated"]
    if water < 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: more water is evaporated than the feed holds ({feed - salt:.4g} kg).",
            hint="Check the mass fraction of the feed and the water evaporated.",
        )
    ratio = 1.0
    if v["hydration_water"] > 0.0:
        if v["salt_molar_mass"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a hydrate needs salt_molar_mass, the molar mass without water.",
                hint="Sodium carbonate has 106.0 g/mol, magnesium sulfate 120.37 g/mol.",
            )
        ratio += v["hydration_water"] * WATER_MOLAR_MASS / v["salt_molar_mass"]
    left = 1.0 - s * (ratio - 1.0)
    free = salt - s * water
    out = {"hydrate_ratio": ratio, "salt_in_feed": salt}
    if free <= 0.0:
        ctx.warn("no_crystals", "The solution is not saturated at the end: nothing crystallizes.")
        out.update(crystal_mass=0.0, mother_liquor=salt + water, salt_yield=0.0, water_in_liquor=water)
        if s > 0.0:
            out["evaporation_to_saturation"] = v["water_evaporated"] + water - salt / s
        return out
    if left <= 0.0 or ratio * free / left > salt + water:
        raise scope_error(
            CALC_ID,
            "no mother liquor would be left: the crystals bind or need more water than there is.",
            "Evaporate less, or check the solubility and the hydrate.",
        )
    crystals = ratio * free / left
    out.update(
        crystal_mass=crystals,
        mother_liquor=salt + water - crystals,
        salt_yield=crystals / ratio / salt,
        water_in_liquor=water - crystals * (1.0 - 1.0 / ratio),
        solids_share=crystals / (salt + water),
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crystal yield from cooling or evaporation",
        version="1.0.0",
        summary=(
            "Mass of crystals and mother liquor when a solution is cooled, loses water, or both, down to the "
            "solubility at the end. Works for salts without water and for hydrates, which take water out of the "
            "solution."
        ),
        keywords=(
            "crystallization yield",
            "crystal yield",
            "hydrated salt crystals",
            "mother liquor",
            "cooling crystallization",
            "evaporative crystallization",
            "solubility",
            "sodium carbonate decahydrate",
            "结晶收率",
            "冷却结晶",
            "蒸发结晶",
            "母液",
            "水合盐",
            "溶解度",
            "析晶量",
        ),
        inputs=(
            positive("feed_mass", "Mass of the solution. Masses can also be read as kg/h.", "kg", "F"),
            share(
                "feed_fraction",
                "Mass fraction of the salt in the feed, without water of hydration. Give this or the ratio.",
                "x_F",
                required=False,
            ),
            Param(
                "feed_ratio",
                "Salt without water of hydration in the feed, kg per kg of water.",
                unit="1",
                symbol="X_F",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "solubility",
                "Solubility at the final temperature: salt without water of hydration, kg per kg of water (35.5 kg per 100 kg is 0.355).",
                unit="1",
                symbol="s",
                hard_min=0.0,
            ),
            Param(
                "water_evaporated",
                "Water that evaporates during the process.",
                unit="kg",
                symbol="W",
                required=False,
                default=0.0,
                default_reason="cooling in a closed vessel",
                hard_min=0.0,
            ),
            Param(
                "hydration_water",
                "Molecules of water bound in the crystal per molecule of salt, for example 10 for washing soda.",
                unit="1",
                symbol="n_h",
                required=False,
                default=0.0,
                default_reason="crystals without water",
                hard_min=0.0,
                hard_max=30.0,
            ),
            positive(
                "salt_molar_mass",
                "Molar mass of the salt without water, needed for a hydrate.",
                "g/mol",
                "M_s",
                required=False,
            ),
        ),
        outputs=(
            Output("crystal_mass", "Crystals formed, with their bound water.", "kg", "C"),
            Output("mother_liquor", "Saturated solution left.", "kg", "L"),
            Output("salt_yield", "Share of the salt that crystallizes.", "1", "y"),
            Output("hydrate_ratio", "Mass of the crystal over that of its salt.", "1", "R_h"),
            Output("salt_in_feed", "Salt in the feed, without water.", "kg", "m_s"),
            Output("water_in_liquor", "Water left in the mother liquor.", "kg", "m_w"),
            Output("solids_share", "Mass share of crystals in the slurry.", "1", "x_c"),
            Output(
                "evaporation_to_saturation", "Water that must evaporate in total before crystals appear.", "kg", "W_0"
            ),
        ),
        formulas=(
            "m_s = F·x_F, x_F = X_F/(1 + X_F)",
            "R_h = 1 + 18.015·n_h/M_s",
            "m_f = F − m_s − W",
            "C = R_h·(m_s − s·m_f)/[1 − s·(R_h − 1)]",
            "L = m_s + m_f − C, y = C/(R_h·m_s)",
            "m_w = m_f − C·(1 − 1/R_h), x_c = C/(C + L)",
            "W_0 = F − m_s − m_s/s",
        ),
        assumptions=(("The mother liquor is saturated at the end, and the crystals are pure."),),
        limitations=(
            ("A real batch stays somewhat supersaturated, and washing dissolves some of the crystals."),
            ("Make sure which hydrate is stable at the final temperature."),
        ),
        sources=(
            COMPANION_CRYSTALS,
            BALANCE,
        ),
        related=(
            "mechanical/D-3006",
            "mechanical/D-3301",
            "mechanical/D-3201",
        ),
        formula=_formula,
    )
)
