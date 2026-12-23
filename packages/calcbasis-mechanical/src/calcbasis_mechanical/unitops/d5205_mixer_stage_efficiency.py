"""mechanical/D-5205 — mass transfer and efficiency of a mixing stage."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import LAMM_JARBOE, G, positive, scope_error, share

CALC_ID = "mechanical/D-5205"


def _formula(v, ctx):
    held = v["dispersed_share"]
    if not 0.0 < held < 1.0:
        raise scope_error(CALC_ID, "both liquids must be in the tank.", "Give a share between 0 and 1.")
    drop, d, tank = v["drop_size"] * 1e-6, v["impeller_diameter"] / 1000.0, v["tank_diameter"] / 1000.0
    if d >= tank:
        raise scope_error(CALC_ID, "the impeller is wider than the tank.", "Check the two diameters.")
    if drop > 0.1 * d:
        raise scope_error(CALC_ID, "drops this large are no dispersion.", "Take the drop size from D-5201.")
    speed, tension = v["speed"] / 60.0, v["interfacial_tension"] / 1000.0
    rho, mu = v["continuous_density"], v["continuous_viscosity"] / 1000.0
    schmidt = mu / (rho * v["continuous_diffusivity"])
    reynolds = d**2 * speed * rho / mu
    froude = d * speed**2 / G
    eotvos = v["dispersed_density"] * drop**2 * G / tension
    sherwood = 1.237e-5 * schmidt ** (1.0 / 3.0) * reynolds ** (2.0 / 3.0) * held**-0.5
    sherwood *= froude ** (5.0 / 12.0) * (d / drop) ** 2 * (drop / tank) ** 0.5 * eotvos**1.25
    kd = 6.6 * v["dispersed_diffusivity"] / drop
    kc = sherwood * v["continuous_diffusivity"] / drop
    m = v["distribution_ratio"]
    overall = 1.0 / (1.0 / kd + 1.0 / (m * kc))
    area = 6.0 * held / drop
    units = overall * area * v["mixer_volume"] / (v["dispersed_flow"] / 3600.0)
    if reynolds < 10000.0:
        ctx.warn("not_turbulent", f"The Reynolds number is {reynolds:.3g}; the relations are for turbulent flow.")
    out = {
        "stage_efficiency": units / (1.0 + units),
        "transfer_units": units,
        "overall_coefficient": overall,
        "dispersed_coefficient": kd,
        "continuous_coefficient": kc,
        "sherwood": sherwood,
        "drop_resistance_share": overall / kd,
        "interfacial_area": area,
        "volume_for_wanted": None,
    }
    wanted = v["wanted_efficiency"]
    if wanted is None:
        del out["volume_for_wanted"]
    elif not 0.0 < wanted < 1.0:
        raise scope_error(CALC_ID, "a mixer reaches equilibrium only in endless time.", "Give a value below 1.")
    else:
        out["volume_for_wanted"] = v["mixer_volume"] * wanted / (1.0 - wanted) / units
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Stage efficiency of an extraction mixer",
        version="1.0.0",
        summary=(
            "Mass transfer coefficients inside and outside the drops of a stirred mixer, and the Murphree "
            "efficiency of the stage that follows from them."
        ),
        keywords=(
            "Murphree efficiency extraction",
            "mass transfer coefficient liquid-liquid",
            "mixer-settler efficiency",
            "Sherwood number drops",
            "dispersed phase resistance",
            "级效率",
            "默弗里效率",
            "液液传质系数",
            "混合澄清槽效率",
        ),
        inputs=(
            positive("mixer_volume", "Volume of the liquids in the mixer.", "m**3", "V"),
            positive("dispersed_flow", "Flow of the dispersed liquid.", "m**3/h", "Q_D"),
            share("dispersed_share", "Volume share of the drops in the mixer.", "φ_D"),
            positive("drop_size", "Mean drop size, from mechanical/D-5201 or mechanical/S-5009.", "um", "d_vs"),
            positive("impeller_diameter", "Diameter of the impeller.", "mm", "D_i"),
            positive("tank_diameter", "Inner diameter of the tank.", "mm", "D_T"),
            positive("speed", "Speed of the impeller.", "rpm", "n"),
            positive("continuous_density", "Density of the continuous liquid.", "kg/m**3", "ρ_C"),
            positive("dispersed_density", "Density of the dispersed liquid.", "kg/m**3", "ρ_D"),
            positive("continuous_viscosity", "Viscosity of the continuous liquid.", "mPa*s", "μ_C"),
            positive("interfacial_tension", "Interfacial tension between the liquids.", "mN/m", "σ"),
            positive(
                "continuous_diffusivity",
                "Diffusivity of the solute in the continuous liquid.",
                "m**2/s",
                "D_C",
                hard_max=0.0001,
            ),
            positive(
                "dispersed_diffusivity", "Diffusivity of the solute in the drops.", "m**2/s", "D_D", hard_max=0.0001
            ),
            positive(
                "distribution_ratio",
                "Concentration in the continuous liquid over that in the drops in equilibrium.",
                "1",
                "m",
            ),
            share("wanted_efficiency", "Efficiency wanted, to find the volume for it.", "E_w", required=False),
        ),
        outputs=(
            Output("stage_efficiency", "Murphree efficiency of the dispersed liquid.", "1", "E_MD"),
            Output("transfer_units", "Transfer units of the mixer.", "1", "N_OD"),
            Output("overall_coefficient", "Overall coefficient, based on the drops.", "m/s", "K_OD"),
            Output("dispersed_coefficient", "Coefficient inside the drops.", "m/s", "k_D"),
            Output("continuous_coefficient", "Coefficient outside the drops.", "m/s", "k_C"),
            Output("sherwood", "Sherwood number outside the drops.", "1", "Sh"),
            Output("drop_resistance_share", "Share of the resistance that lies inside the drops.", "1", "y_D"),
            Output("interfacial_area", "Surface of the drops per volume.", "m**2/m**3", "a"),
            Output("volume_for_wanted", "Volume for the wanted efficiency.", "m**3", "V_w"),
        ),
        formulas=(
            "Sc = μ_C/(ρ_C·D_C), Re = D_i²·N·ρ_C/μ_C, Fr = D_i·N²/g, Eo = ρ_D·d_vs²·g/σ",
            "Sh = 1.237·10⁻⁵·Sc^(1/3)·Re^(2/3)·φ_D^(−1/2)·Fr^(5/12)·(D_i/d_vs)²·(d_vs/D_T)^(1/2)·Eo^(5/4)",
            "k_D = 6.6·D_D/d_vs, k_C = Sh·D_C/d_vs",
            "1/K_OD = 1/k_D + 1/(m·k_C), y_D = K_OD/k_D",
            "a = 6·φ_D/d_vs, N_OD = K_OD·a·V/Q_D",
            "E_MD = N_OD/(1 + N_OD)",
            "V_w = V·E_w/(1 − E_w)/N_OD",
        ),
        assumptions=(
            ("Both liquids are fully mixed and the drops have one size with a still inside."),
            ("The formulas use metres, seconds and kilograms, with N = n/60."),
        ),
        limitations=(
            (
                "Impurities at the surface of the drops slow the transfer; a slow chemical reaction, as with "
                "metals, is not included."
            ),
            ("Use the efficiency for a first estimate and a test for the design."),
        ),
        sources=(LAMM_JARBOE,),
        related=(
            "mechanical/D-5201",
            "mechanical/D-5206",
            "mechanical/D-5106",
            "mechanical/S-5009",
        ),
        formula=_formula,
    )
)
