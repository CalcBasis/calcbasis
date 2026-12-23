"""mechanical/D-5201 — mixing tank of an extraction stage."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import LAMM_JARBOE, G, positive, scope_error, share

CALC_ID = "mechanical/D-5201"


def drop_size(diameter: float, speed: float, density: float, tension: float, held: float) -> tuple[float, float]:
    """Mean drop size in m and the Weber number; SI units, speed in 1/s."""
    weber = diameter**3 * speed**2 * density / tension
    if weber < 10000.0:
        return 0.052 * diameter * weber**-0.6 * math.exp(4.0 * held), weber
    return 0.39 * diameter * weber**-0.6, weber


def _formula(v, ctx):
    qc, qd = v["continuous_flow"], v["dispersed_flow"]
    held = qd / (qc + qd) if v["dispersed_share"] is None else v["dispersed_share"]
    if not 0.0 < held < 1.0:
        raise scope_error(CALC_ID, "both liquids must be in the tank.", "Give a share between 0 and 1.")
    rho_c, rho_d = v["continuous_density"], v["dispersed_density"]
    gap = abs(rho_c - rho_d)
    if gap < 1e-6 * rho_c:
        raise scope_error(CALC_ID, "liquids of equal density do not separate.", "Choose another solvent.")
    mu_c, mu_d = v["continuous_viscosity"] / 1000.0, v["dispersed_viscosity"] / 1000.0
    tension = v["interfacial_tension"] / 1000.0
    volume = (qc + qd) * v["residence_time"] / 60.0
    tank = (4.0 * volume / math.pi / v["height_ratio"]) ** (1.0 / 3.0)
    d = tank * v["impeller_ratio"]
    rho = rho_c * (1.0 - held) + rho_d * held
    mu = mu_c / (1.0 - held) * (1.0 + 1.5 * mu_d * held / (mu_c + mu_d))
    group = mu**2 * tension / (d**5 * rho * G**2 * gap**2)
    square = 1.03 * v["impeller_ratio"] ** -2.76 * held**0.106 * group**0.084 * G * gap / (rho * d)
    least = math.sqrt(square)  # 1/s
    speed = v["speed_factor"] * least if v["speed"] is None else v["speed"] / 60.0
    if speed < least * (1.0 - 1e-9):
        ctx.warn("not_dispersed", "The impeller turns too slowly to disperse all of the second liquid.")
    if held > 0.6:
        ctx.warn("inversion", "With so much dispersed liquid the phases can change places.")
    drop, weber = drop_size(d, speed, rho_c, tension, held)
    power = v["power_number"] * speed**3 * d**5 * rho  # W
    reynolds = d**2 * speed * rho / mu
    if reynolds < 10000.0:
        ctx.warn("not_turbulent", f"The Reynolds number is {reynolds:.3g}; the relations are for turbulent flow.")
    return {
        "mixer_volume": volume,
        "tank_diameter": tank * 1000.0,
        "liquid_height": tank * v["height_ratio"] * 1000.0,
        "impeller_diameter": d * 1000.0,
        "dispersed_share_result": held,
        "mixture_density": rho,
        "mixture_viscosity": mu * 1000.0,
        "least_speed": least * 60.0,
        "speed_result": speed * 60.0,
        "power": power / 1000.0,
        "power_per_volume": power / 1000.0 / volume,
        "drop_size": drop * 1e6,
        "weber": weber,
        "interfacial_area": 6.0 * held / drop,
        "reynolds": reynolds,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mixer of a mixer-settler: size, least speed and power",
        version="1.0.0",
        summary=(
            "Volume and dimensions of the mixing tank of an extraction stage from the residence time, the speed "
            "that just disperses all of the second liquid, the power and the size of the drops."
        ),
        keywords=(
            "mixer-settler",
            "minimum impeller speed dispersion",
            "complete liquid-liquid dispersion",
            "mixing tank residence time",
            "Sauter mean diameter",
            "two-phase viscosity",
            "混合澄清槽",
            "混合槽",
            "最低转速",
            "完全分散",
            "停留时间",
            "液液分散功率",
        ),
        inputs=(
            positive("continuous_flow", "Flow of the continuous liquid.", "m**3/h", "Q_C"),
            positive("dispersed_flow", "Flow of the liquid that is dispersed as drops.", "m**3/h", "Q_D"),
            positive("residence_time", "Time of the liquids in the tank, from a test.", "min", "t_m"),
            share(
                "dispersed_share",
                "Volume share of the drops in the tank, if it differs from that of the flows.",
                "φ_D",
                required=False,
            ),
            positive("continuous_density", "Density of the continuous liquid.", "kg/m**3", "ρ_C"),
            positive("dispersed_density", "Density of the dispersed liquid.", "kg/m**3", "ρ_D"),
            positive("continuous_viscosity", "Viscosity of the continuous liquid.", "mPa*s", "μ_C"),
            positive("dispersed_viscosity", "Viscosity of the dispersed liquid.", "mPa*s", "μ_D"),
            positive("interfacial_tension", "Interfacial tension between the liquids.", "mN/m", "σ"),
            positive(
                "power_number",
                "Power number of the impeller at high Reynolds numbers, from its maker or a chart.",
                "1",
                "N_p",
            ),
            positive(
                "speed",
                "Speed of the impeller. Leave it out to use a factor on the least speed.",
                "rpm",
                "n",
                required=False,
            ),
            positive(
                "speed_factor",
                "Speed over the least one, used if no speed is given.",
                "1",
                "f_n",
                required=False,
                default=1.1,
                default_reason="a little above the least speed",
                hard_max=20.0,
            ),
            positive(
                "impeller_ratio",
                "Impeller diameter over tank diameter.",
                "1",
                "R_d",
                required=False,
                default=0.3333333333333333,
                default_reason="usual proportion",
                hard_max=0.95,
            ),
            positive(
                "height_ratio",
                "Height of the liquid over the tank diameter.",
                "1",
                "R_h",
                required=False,
                default=1.0,
                default_reason="usual proportion",
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("mixer_volume", "Volume of the liquids in the tank.", "m**3", "V"),
            Output("tank_diameter", "Inner diameter of the tank.", "mm", "D_T"),
            Output("liquid_height", "Height of the liquids.", "mm", "H"),
            Output("impeller_diameter", "Diameter of the impeller.", "mm", "D_i"),
            Output("dispersed_share_result", "Volume share of the drops.", "1", "φ_r"),
            Output("mixture_density", "Density of the mixture.", "kg/m**3", "ρ_M"),
            Output("mixture_viscosity", "Viscosity of the mixture.", "mPa*s", "μ_M"),
            Output("least_speed", "Speed that just disperses all of the liquid.", "rpm", "n_min"),
            Output("speed_result", "Speed used.", "rpm", "n_r"),
            Output("power", "Power of the impeller.", "kW", "P"),
            Output("power_per_volume", "Power per volume.", "kW/m**3", "P_V"),
            Output("drop_size", "Mean drop size by volume over surface.", "um", "d_vs"),
            Output("weber", "Weber number.", "1", "We"),
            Output("interfacial_area", "Surface of the drops per volume of the mixture.", "m**2/m**3", "a"),
            Output("reynolds", "Reynolds number of the mixture.", "1", "Re"),
        ),
        formulas=(
            "V = (Q_C + Q_D)·t_m/60 = (π/4)·D_T²·H, H = R_h·D_T, D_i = R_d·D_T",
            "φ_r = Q_D/(Q_C + Q_D), if it is not given",
            "ρ_M = ρ_C·(1 − φ_r) + ρ_D·φ_r, μ_M = μ_C/(1 − φ_r)·[1 + 1.5·μ_D·φ_r/(μ_C + μ_D)]",
            "N_min²·ρ_M·D_i/(g·Δρ) = 1.03·(D_T/D_i)^2.76·φ_r^0.106·[μ_M²·σ/(D_i⁵·ρ_M·g²·Δρ²)]^0.084",
            "P = N_p·N³·D_i⁵·ρ_M, Re = D_i²·N·ρ_M/μ_M, n = 60·N",
            "We = D_i³·N²·ρ_C/σ",
            "d_vs = 0.052·D_i·We^(−0.6)·exp(4·φ_r) for We < 10 000, else 0.39·D_i·We^(−0.6)",
            "a = 6·φ_r/d_vs",
        ),
        assumptions=(
            ("A closed tank with baffles and one impeller, in turbulent flow."),
            ("The formulas use metres, seconds and kilograms."),
        ),
        limitations=(
            (
                "The two relations for the drop size do not join at a Weber number of 10 000; near it the size is "
                "uncertain."
            ),
            (
                "The residence time comes from a test. Strong mixing makes small drops that settle slowly in the "
                "settler."
            ),
        ),
        sources=(LAMM_JARBOE,),
        related=(
            "mechanical/D-5205",
            "mechanical/D-5206",
            "mechanical/S-5009",
            "mechanical/S-5001",
            "mechanical/D-5103",
        ),
        formula=_formula,
    )
)
