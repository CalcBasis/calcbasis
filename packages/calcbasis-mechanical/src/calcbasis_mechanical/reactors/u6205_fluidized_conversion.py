"""mechanical/U-6205 — conversion in a bubbling fluidized bed."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import fraction, nonnegative, one_of, own, positive

CALC_ID = "mechanical/U-6205"


def _formula(v, ctx):
    k = v["rate_constant"]
    inside, cloud, rest = v["bubble_solids"], v["cloud_solids"], v["emulsion_solids"]
    solids = inside + cloud + rest
    if solids <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: there are no solids.", hint="Give the solids of U-6201.")
    deep = 1.0 / (1.0 / rest + k / v["exchange_emulsion"]) if rest > 0.0 else 0.0
    outer = cloud + deep
    factor = inside + (1.0 / (k / v["exchange_cloud"] + 1.0 / outer) if outer > 0.0 else 0.0)
    fast = min(solids, inside + v["exchange_cloud"] / k)
    if one_of(CALC_ID, v, ("height", "conversion")) == "conversion":
        x = v["conversion"]
        height = -math.log1p(-x) * v["bubble_velocity"] / (k * factor)
    else:
        height = v["height"]
        x = -math.expm1(-k * factor * height / v["bubble_velocity"])
    passes = k * height / v["bubble_velocity"]
    out = {
        "conversion_result": x,
        "height_result": height,
        "overall_factor": factor,
        "conversion_slow": -math.expm1(-passes * solids),
        "conversion_fast": -math.expm1(-passes * fast),
        "contact_efficiency": factor / solids,
    }
    if v["bed_diameter"] is not None and v["particle_density"] is not None:
        filled = (1.0 - v["bubble_share"]) * (1.0 - v["minimum_porosity"])
        out["catalyst_mass"] = v["particle_density"] * filled * height * math.pi * v["bed_diameter"] ** 2 / 4.0
    if out["contact_efficiency"] < 0.2:
        ctx.warn("bypass", "Less than a fifth of the catalyst works: much of the gas slips through in the bubbles.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Conversion in a bubbling fluidized bed (Kunii-Levenspiel)",
        version="1.0.0",
        summary=(
            "Conversion of a first order reaction in a bubbling fluidized bed from the gas exchange between "
            "bubble, cloud and emulsion, or the bed height and catalyst for a conversion, with the limits for "
            "slow and fast reactions."
        ),
        keywords=(
            "fluidized bed reactor conversion",
            "Kunii Levenspiel",
            "bubbling bed model",
            "gas bypass in bubbles",
            "fluidized bed catalyst mass",
            "流化床反应器转化率",
            "鼓泡床模型",
            "两相模型",
            "气泡短路",
            "流化床催化剂量",
        ),
        inputs=(
            positive("rate_constant", "First order rate constant per volume of catalyst particles.", "1/s", "k_c"),
            positive("bubble_velocity", "Rise velocity of the bubbles (see U-6201).", "m/s", "u_b"),
            fraction("bubble_share", "Share of the bed taken up by bubbles.", "δ"),
            Param(
                "minimum_porosity",
                "Porosity at minimum fluidization.",
                unit="1",
                symbol="ε_mf",
                hard_min=0.3,
                hard_max=0.9,
            ),
            positive("exchange_cloud", "Exchange from bubble to cloud, per volume of bubble.", "1/s", "K_bc"),
            positive("exchange_emulsion", "Exchange from cloud to emulsion, per volume of bubble.", "1/s", "K_ce"),
            nonnegative("bubble_solids", "Solids in the bubbles per volume of bubble.", "1", "γ_b"),
            nonnegative("cloud_solids", "Solids in cloud and wake per volume of bubble.", "1", "γ_c"),
            nonnegative("emulsion_solids", "Solids in the emulsion per volume of bubble.", "1", "γ_e"),
            positive("height", "Height of the bubbling bed. Give this or the conversion.", "m", "h_g", required=False),
            Param(
                "conversion",
                "Wanted conversion.",
                unit="1",
                symbol="X_g",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.99999,
                required=False,
            ),
            positive("bed_diameter", "Diameter of the bed, for the mass of catalyst.", "m", "D_t", required=False),
            positive(
                "particle_density",
                "Density of the catalyst particles, for the mass of catalyst.",
                "kg/m**3",
                "ρ_p",
                required=False,
            ),
        ),
        outputs=(
            Output("conversion_result", "Conversion.", "1", "X"),
            Output("height_result", "Height of the bed.", "m", "h"),
            Output(
                "overall_factor", "Solids per volume of bubble that work as if there were no resistance.", "1", "K_R"
            ),
            Output("conversion_slow", "Conversion if the exchange took no part (slow reaction).", "1", "X_s"),
            Output(
                "conversion_fast",
                "Conversion if all gas that leaves the bubbles reacted at once (fast reaction).",
                "1",
                "X_f",
            ),
            Output("contact_efficiency", "Share of the catalyst that works.", "1", "f_K"),
            Output("catalyst_mass", "Mass of catalyst in the bed.", "kg", "W"),
        ),
        formulas=(
            "1/(K_R − γ_b) = k_c/K_bc + 1/{γ_c + 1/[1/γ_e + k_c/K_ce]}",
            "X = 1 − exp(−k_c·K_R·h/u_b)",
            "slow: K_R = γ_b + γ_c + γ_e; fast: K_R = γ_b + K_bc/k_c; f_K = K_R/(γ_b + γ_c + γ_e)",
            "W = ρ_p·(1 − δ)·(1 − ε_mf)·h·π·D_t²/4",
        ),
        assumptions=(
            "All gas passes with the bubbles; the gas in the emulsion is neglected. No change of moles.",
            "Bubbles of one size that rise in plug flow, first order reaction, one temperature.",
        ),
        limitations=(
            "The result hangs on the bubble size: a factor of two in it changes the exchange about as much.",
            ("The space above the bed, where catalyst is thrown up, and the jets at the distributor convert more gas."),
            "Not for turbulent, fast or slugging beds.",
        ),
        sources=(
            own(
                "Balances of bubble, cloud and emulsion",
                "Steady balances of the reactant in the three regions of the Kunii-Levenspiel model, solved in closed form; the exchange and the solids come from U-6201.",
            ),
        ),
        related=(
            "mechanical/U-6201",
            "mechanical/U-3206",
            "mechanical/U-6012",
        ),
        formula=_formula,
    )
)
