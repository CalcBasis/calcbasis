"""mechanical/D-3101 — critical size and rate of nucleation."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import NUCLEATION, positive, scope_error, share

CALC_ID = "mechanical/D-3101"

BOLTZMANN = 1.380649e-23
AVOGADRO = 6.02214076e23


def _formula(v, ctx):
    ratio = v["supersaturation_ratio"]
    if ratio <= 1.0:
        raise scope_error(CALC_ID, "no crystals form in a solution that is not supersaturated.", "Use a ratio above 1.")
    kt = BOLTZMANN * (v["temperature"] + 273.15)
    gamma = v["interfacial_energy"] / 1000.0
    size = v["molar_volume"] * 1e-6 / AVOGADRO  # m³ per formula unit
    ions, factor = v["ion_count"], v["contact_factor"]
    if factor <= 0.0:
        raise scope_error(CALC_ID, "without a barrier the theory gives no rate.", "It is 1 for free nucleation.")
    drive = ions * kt * math.log(ratio)  # J per formula unit
    radius = 2.0 * gamma * size / drive
    work = factor * 16.0 * math.pi * gamma**3 * size**2 / (3.0 * drive**2)
    barrier = work / kt
    out = {
        "critical_radius": radius * 1e9,
        "critical_units": 4.0 / 3.0 * math.pi * radius**3 / size,
        "barrier": work * AVOGADRO / 1000.0,
        "barrier_over_kt": barrier,
        "volume_energy": drive / size / 1e6,
    }
    if out["critical_units"] < 5.0:
        ctx.warn("tiny_nucleus", "A critical nucleus of a few units has no surface in the sense of the theory.")
    pre = v["rate_constant"]
    if pre is not None:
        log = math.log(pre) - barrier
        out["log_rate"] = log / math.log(10.0)
        out["nucleation"] = math.exp(max(log, -700.0))
        wanted = v["noticeable_rate"]
        if wanted < pre:
            log_ratio = (
                math.sqrt(factor * 16.0 * math.pi * gamma**3 * size**2 / (3.0 * kt**3 * math.log(pre / wanted))) / ions
            )
            if log_ratio > 700.0:
                ctx.warn(
                    "no_metastable_limit",
                    "The supersaturation ratio for the noticeable rate is beyond 10^300: with this barrier the "
                    "solution does not nucleate by itself, and metastable_ratio is left out.",
                )
            else:
                out["metastable_ratio"] = math.exp(log_ratio)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Primary nucleation rate and critical nucleus size",
        version="1.0.1",
        summary=(
            "Size of the critical nucleus, the energy barrier and the nucleation rate after the classical theory, "
            "with the supersaturation at which nucleation becomes noticeable."
        ),
        keywords=(
            "classical nucleation theory",
            "critical radius",
            "nucleation barrier",
            "homogeneous nucleation",
            "metastable zone",
            "成核速率",
            "临界晶核半径",
            "均相成核",
            "成核能垒",
            "介稳区",
        ),
        inputs=(
            Param(
                "supersaturation_ratio",
                "Concentration, or activity, over the solubility.",
                unit="1",
                symbol="S",
                hard_min=0.0,
                hard_max=1000000.0,
            ),
            Param("temperature", "Temperature.", unit="degC", symbol="t", hard_min=-100.0, hard_max=1000.0),
            positive(
                "interfacial_energy",
                "Energy of the surface between crystal and solution.",
                "mJ/m**2",
                "γ",
                hard_max=2000.0,
            ),
            positive(
                "molar_volume",
                "Volume of one mole of the crystal, its molar mass over its density.",
                "cm**3/mol",
                "V_m",
                hard_max=100000.0,
            ),
            Param(
                "ion_count",
                "Ions per formula unit, 1 for molecules.",
                symbol="ν",
                hard_min=1,
                whole=True,
                required=False,
                default=1,
                default_reason="molecules",
                hard_max=10,
            ),
            share(
                "contact_factor",
                "Barrier on a foreign surface over the free one.",
                "f_c",
                required=False,
                default=1.0,
                default_reason="free nucleation",
            ),
            positive(
                "rate_constant",
                "Rate without a barrier, for the nucleation rate.",
                "1/(m**3*s)",
                "A_J",
                required=False,
                hard_max=1e60,
            ),
            positive(
                "noticeable_rate",
                "Rate that counts as the beginning of nucleation.",
                "1/(m**3*s)",
                "J_n",
                required=False,
                default=1000000.0,
                default_reason="one nucleus per cubic centimetre and second",
            ),
        ),
        outputs=(
            Output("critical_radius", "Radius of the critical nucleus.", "nm", "r_c"),
            Output("critical_units", "Formula units in it.", "1", "n_c"),
            Output("barrier", "Work to form one mole of critical nuclei.", "kJ/mol", "E_c"),
            Output("barrier_over_kt", "The barrier over the thermal energy.", "1", "β_c"),
            Output("volume_energy", "Energy gained per volume of crystal.", "MJ/m**3", "Δg"),
            Output("nucleation", "Nucleation rate.", "1/(m**3*s)", "J"),
            Output("log_rate", "Decimal logarithm of the nucleation rate in 1/(m³·s).", "1", "y_J"),
            Output("metastable_ratio", "Supersaturation ratio at which the noticeable rate is reached.", "1", "S_m"),
        ),
        formulas=(
            "v_1 = V_m/N_A, Δg = ν·k·T·ln S/v_1",
            "r_c = 2·γ/Δg, n_c = (4/3)·π·r_c³/v_1",
            "β_c = f_c·16·π·γ³/(3·Δg²·k·T), E_c = N_A·k·T·β_c",
            "J = A_J·exp(−β_c), y_J = log J",
            "ln S_m = {f_c·16·π·γ³·v_1²/[3·(k·T)³·ln(A_J/J_n)]}^(1/2)/ν",
        ),
        assumptions=(
            ("The nucleus is a sphere with the surface energy and the density of a large crystal."),
            ("The solution is ideal, so that the driving force is the logarithm of the concentration ratio."),
        ),
        limitations=(
            (
                "The rate depends on the third power of the interfacial energy; an error of ten percent there can "
                "change it by powers of ten. Fit the energy and the rate constant to measured rates."
            ),
            ("In plants most nuclei come from crystals that are already there, see mechanical/D-3201."),
        ),
        sources=(NUCLEATION,),
        related=(
            "mechanical/D-3006",
            "mechanical/D-3104",
            "mechanical/D-3107",
            "mechanical/D-3201",
        ),
        formula=_formula,
    )
)
