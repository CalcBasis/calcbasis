"""mechanical/X-5107 — two gases diffusing through a third."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import R_GAS, ZERO, bisect, fraction, own, positive, scope_error, temperature, value_error

CALC_ID = "mechanical/X-5107"


THEORY = own(
    "Maxwell-Stefan equations for two gases in a resting third one",
    "The sum of the equations gives the resting gas; the first equation is then linear and solved in closed form.",
)


def _mean(a: float, b: float) -> float:
    """Integral of e^(a·(1 − z))·e^(b·z) for z from 0 to 1."""
    half = 0.5 * (a - b)
    small = 1.0 + half * half / 6.0 if abs(half) < 1e-4 else math.sinh(half) / half
    return math.exp(0.5 * (a + b)) * small


def _formula(v, ctx):
    kelvin = v["temperature"] + ZERO
    if kelvin <= 0.0:
        raise value_error(CALC_ID, "the temperature must be above absolute zero.", "Check the temperature.")
    first, last = 1.0 - v["start_1"] - v["start_2"], 1.0 - v["end_1"] - v["end_2"]
    if min(first, last) < 1e-9:
        raise value_error(
            CALC_ID, "the resting gas must be present at both ends.", "The fractions must add up to less than 1."
        )
    total = 1000.0 * v["pressure"] / (R_GAS * kelvin)
    scale = total * 1e-4 / (v["length"] / 1000.0)  # flux for a diffusion coefficient of 1 cm²/s
    d12, d13, d23 = v["diffusivity_12"], v["diffusivity_13"], v["diffusivity_23"]
    slope = math.log(last / first)

    def other(n: float) -> float:
        return d23 * (slope - n / d13)

    def end(n: float) -> float:
        """Fraction of gas 1 at the end for the flux n of gas 1 (both over the scale)."""
        rate = (n + other(n)) / d12
        return (
            v["start_1"] * math.exp(rate)
            - n / d12 * _mean(rate, 0.0)
            + n * (1.0 / d12 - 1.0 / d13) * first * _mean(rate, slope)
        )

    centre = d13 * slope * 0.5
    step = 0.1 * max(d12, d13, d23) * (abs(slope) + 1.0)
    low = high = centre
    try:
        for _ in range(60):
            low, high = low - step, high + step
            if (end(low) - v["end_1"]) * (end(high) - v["end_1"]) <= 0.0:
                break
            step *= 1.5
        else:
            raise OverflowError
    except OverflowError:
        raise scope_error(CALC_ID, "no fluxes fit these fractions.", "Check the diffusion coefficients.") from None
    sign = 1.0 if end(high) > end(low) else -1.0
    root = bisect(lambda n: sign * (end(n) - v["end_1"]), low, high)
    out = {"flux_1": scale * root, "flux_2": scale * other(root), "concentration": total}
    out["alone_1"] = scale * d13 * math.log((1.0 - v["end_1"]) / (1.0 - v["start_1"]))
    out["alone_2"] = scale * d23 * math.log((1.0 - v["end_2"]) / (1.0 - v["start_2"]))
    for k, name in ((1, "gas 1"), (2, "gas 2")):
        if out[f"flux_{k}"] * (v[f"start_{k}"] - v[f"end_{k}"]) < 0.0:
            ctx.warn("against_gradient", f"The other gas drags {name} towards its higher fraction.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Two gases that diffuse through a resting third gas (Maxwell-Stefan)",
        version="1.0.0",
        summary=(
            "Fluxes of two gases or vapours through a layer of a third gas that rests, with the coupling between "
            "them that Fick's law leaves out. The usual case is a mixture evaporating into air."
        ),
        keywords=(
            "Maxwell-Stefan",
            "multicomponent diffusion",
            "ternary diffusion",
            "Stefan tube",
            "diffusion of two vapours in air",
            "多组分扩散",
            "麦克斯韦 斯蒂芬",
            "三元 扩散",
            "斯蒂芬管",
            "双组分 蒸发 扩散",
        ),
        inputs=(
            temperature("temperature", "Temperature of the gas.", "t"),
            positive("pressure", "Pressure (absolute).", "kPa", "P"),
            positive("length", "Length of the diffusion path.", "mm", "L"),
            fraction("start_1", "Mole fraction of gas 1 at the start of the path.", "y_1"),
            fraction("start_2", "Mole fraction of gas 2 at the start of the path.", "y_2"),
            fraction("end_1", "Mole fraction of gas 1 at the end of the path.", "y_A"),
            fraction("end_2", "Mole fraction of gas 2 at the end of the path.", "y_B"),
            positive("diffusivity_12", "Diffusion coefficient of the pair 1 and 2.", "cm**2/s", "D_1"),
            positive("diffusivity_13", "Diffusion coefficient of gas 1 in the resting gas.", "cm**2/s", "D_2"),
            positive("diffusivity_23", "Diffusion coefficient of gas 2 in the resting gas.", "cm**2/s", "D_3"),
        ),
        outputs=(
            Output("flux_1", "Molar flux of gas 1 towards the end of the path.", "mol/(m**2*s)", "N_1"),
            Output("flux_2", "Molar flux of gas 2 towards the end of the path.", "mol/(m**2*s)", "N_2"),
            Output("alone_1", "Flux of gas 1 if gas 2 were not there.", "mol/(m**2*s)", "N_A"),
            Output("alone_2", "Flux of gas 2 if gas 1 were not there.", "mol/(m**2*s)", "N_B"),
            Output("concentration", "Molar concentration of the gas.", "mol/m**3", "c_t"),
        ),
        formulas=(
            "c_t = P/(R·T)",
            "c_t·dy_i/dz = Σ_j (y_i·N_j − y_j·N_i)/D_ij, N_3 = 0",
            "N_1/D_2 + N_2/D_3 = (c_t/L)·ln[(1 − y_A − y_B)/(1 − y_1 − y_2)]",
            "N_A = (c_t·D_2/L)·ln[(1 − y_A)/(1 − y_1)], N_B = (c_t·D_3/L)·ln[(1 − y_B)/(1 − y_2)]",
        ),
        assumptions=(
            (
                "Ideal gas at constant temperature and pressure, steady state, diffusion in one direction without "
                "currents."
            ),
            "The third gas does not move because it cannot enter the liquid or the surface at one end.",
        ),
        limitations=(
            "The resting gas must be present at both ends.",
            "For a gas with more components take the effective coefficient of mechanical/X-1108.",
        ),
        sources=(THEORY,),
        related=(
            "mechanical/X-1101",
            "mechanical/X-1108",
            "mechanical/X-5101",
            "mechanical/X-5102",
        ),
        formula=_formula,
    )
)
