"""mechanical/U-9306 — photochemical reactor."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import nonnegative, own, positive
from ._thermal import gauss

CALC_ID = "mechanical/U-9306"


PHOTON = 6.02214076e23 * 6.62607015e-34 * 299792458.0  # J·m/mol, exact in the SI of 2019
LN10 = math.log(10.0)


def _formula(v, ctx):
    energy = PHOTON / (v["wavelength"] * 1e-9)
    photons = 3600.0 * v["light_power"] / energy
    unit, other = v["absorptivity"] * v["path_length"], v["other_absorbance"]

    def useful(c: float) -> float:
        a = unit * c + other
        return -math.expm1(-LN10 * a) * unit * c / a

    c0 = v["concentration"]
    speed = v["quantum_yield"] * photons / v["volume"]
    first = unit * c0 + other
    out = {
        "photon_flow": photons,
        "absorbance": first,
        "absorbed_share": -math.expm1(-LN10 * first),
        "useful_share": useful(c0),
        "rate": speed * useful(c0),
        "energy_photon": energy / 1000.0,
    }
    if v["conversion"] is not None:
        # In ln C the integrand C/f_r stays smooth down to small concentrations.
        depth = -math.log1p(-v["conversion"])
        out["time"] = gauss(lambda y: c0 * math.exp(-y) / useful(c0 * math.exp(-y)), 0.0, depth, 400) / speed
        out["time_full"] = c0 * v["conversion"] / speed
    if out["useful_share"] < 0.5:
        ctx.warn("light_lost", "The reactant absorbs less than half of the light.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Photochemical reactor: absorbed light, rate and time",
        version="1.0.0",
        summary=(
            "Light absorbed in a layer of solution by the law of Beer and Lambert, photon flow of a lamp, rate of "
            "the photoreaction from its quantum yield, and the time of a batch for a conversion."
        ),
        keywords=(
            "photochemical reactor",
            "quantum yield",
            "photon flow",
            "Beer-Lambert absorption",
            "photolysis time",
            "actinometry",
            "光化学反应器",
            "量子产率",
            "光子流",
            "朗伯比尔定律",
            "光解时间",
            "吸光度",
        ),
        inputs=(
            positive("light_power", "Radiant power of the wavelength that enters the solution.", "W", "P_e"),
            Param("wavelength", "Wavelength.", unit="nm", symbol="λ", hard_min=100.0, hard_max=2000.0),
            positive("path_length", "Path of the light through the solution.", "cm", "l_p"),
            positive("absorptivity", "Molar absorption coefficient of the reactant, decadic.", "L/(mol*cm)", "ε_m"),
            positive("concentration", "Concentration of the reactant at the start.", "mol/L", "C_0"),
            nonnegative(
                "other_absorbance",
                "Absorbance of everything else in the solution over this path.",
                "1",
                "A_o",
                required=False,
                default=0.0,
                default_reason="only the reactant absorbs",
            ),
            positive("quantum_yield", "Molecules that react per photon absorbed.", "1", "Φ"),
            positive("volume", "Volume of the solution.", "L", "V"),
            Param(
                "conversion",
                "Wanted conversion, for the time.",
                unit="1",
                symbol="X",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.999999,
                required=False,
            ),
        ),
        outputs=(
            Output("photon_flow", "Photons that enter.", "mol/h", "q_p"),
            Output("absorbance", "Absorbance of the solution at the start.", "1", "A_s"),
            Output("absorbed_share", "Share of the light absorbed at the start.", "1", "f_a"),
            Output("useful_share", "Share of the light absorbed by the reactant at the start.", "1", "f_r"),
            Output("rate", "Rate at the start.", "mol/(L*h)", "r_0"),
            Output("time", "Time for the conversion.", "h", "θ_X"),
            Output("time_full", "Time if all light were absorbed by the reactant all the time.", "h", "θ_m"),
            Output("energy_photon", "Energy of one mole of photons.", "kJ/mol", "E_p"),
        ),
        formulas=(
            "q_p = 3600·P_e/E, E = N_A·h·c/λ",
            "A = ε_m·C·l_p + A_o, f_a = 1 − 10^(−A), f_r = f_a·ε_m·C·l_p/A",
            "r = Φ·q_p·f_r/V",
            "θ_X = V/(Φ·q_p)·∫ dC/f_r(C) from C_0·(1 − X) to C_0, θ_m = C_0·X·V/(Φ·q_p)",
        ),
        assumptions=(
            "Parallel light of one wavelength through a layer of even thickness, solution well mixed.",
            "The products do not absorb, and the other absorbance stays the same.",
        ),
        limitations=(
            "Lamps in the middle of a ring and light that is reflected have paths of different length.",
            "Films on the lamp and scattering particles take light away.",
            "Quantum yields above 1 mean chain reactions, whose yield changes with the light.",
        ),
        sources=(
            own(
                "Photon balance with the law of Beer and Lambert",
                "Photons absorbed by the reactant times the quantum yield; the constants of nature are exact in the SI of 2019.",
            ),
        ),
        related=(
            "mechanical/U-9305",
            "mechanical/U-9304",
            "mechanical/U-3001",
        ),
        formula=_formula,
    )
)
