"""mechanical/X-5204 — absorption with a reaction of order m."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._common import own, positive, scope_error

CALC_ID = "mechanical/X-5204"


NPTEL = Source(
    title="Mass Transfer Operation 1, module 4, lecture 7: absorption with chemical reaction",
    publisher="National Programme on Technology Enhanced Learning (NPTEL)",
    license_status="method_cited",
    url="https://archive.nptel.ac.in/content/storage2/courses/103103035/module4/lec7.pdf",
    note="Equations 4.60 to 4.62: rate for an irreversible reaction of order m after Hikita and Asai.",
)
THEORY = own(
    "Film with a reaction of order m",
    "First integral of the diffusion equation; the second integral fixes the gradient at the bottom of the film.",
)
STEPS = 200


def _depth(square: float, rest: float, order: float) -> float:
    """Depth over the film thickness at which the concentration reaches zero. rest = (E² − Ha²)."""
    power = order + 1.0
    split = min(1.0, (rest / square) ** (1.0 / power)) if rest < square else 1.0

    def simpson(f, a: float, b: float) -> float:
        h = (b - a) / STEPS
        inner = sum((4.0 if k % 2 else 2.0) * f(a + k * h) for k in range(1, STEPS))
        return h / 3.0 * (f(a) + inner + f(b))

    # Smooth in w with u = split·w² below the split and in ln u above it
    total = simpson(
        lambda w: 2.0 * split * w / math.sqrt(square * (split * w * w) ** power + rest),
        0.0,
        1.0,
    )
    if split < 1.0:
        total += simpson(
            lambda s: math.exp(s) / math.sqrt(square * math.exp(power * s) + rest),
            math.log(split),
            0.0,
        )
    return total


def _enhancement(hatta: float, order: float) -> float:
    square = hatta * hatta
    if order < 1.0 and 2.0 / ((1.0 - order) * hatta) <= 1.0:
        return hatta  # all gas is used up inside the film
    if hatta > 50.0 and order <= 1.0:
        return hatta
    low, high = -700.0, 0.0  # logarithm of rest/(1 + Ha²); the depth falls with it
    for _ in range(80):
        middle = 0.5 * (low + high)
        if _depth(square, math.exp(middle) * (1.0 + square), order) > 1.0:
            low = middle
        else:
            high = middle
    return math.sqrt(square + math.exp(0.5 * (low + high)) * (1.0 + square))


def _formula(v, ctx):
    order, surface = v["order"], v["interface_concentration"]
    hatta = math.sqrt(2.0 / (order + 1.0) * v["diffusivity"] * v["interface_rate"] / surface) / v["liquid_coefficient"]
    if hatta > 1e4:
        raise scope_error(
            CALC_ID, "the Hatta number is above 10,000.", "Such a reaction is instantaneous: mechanical/X-5203."
        )
    factor = _enhancement(hatta, order) if hatta > 1e-3 else 1.0
    plain = v["liquid_coefficient"] * surface
    out = {
        "hatta": hatta,
        "enhancement": factor,
        "flux": factor * plain,
        "plain_flux": plain,
        "fast_flux": hatta * plain,
        "fast_error": 100.0 * (hatta / factor - 1.0),
    }
    if v["area"] is not None:
        out["absorbed"] = out["flux"] * v["area"]
    if hatta < 0.3:
        ctx.warn("slow_reaction", "The reaction is slow: it runs in the bulk of the liquid, where some gas is left.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absorption with a reaction of any order: Hatta number, enhancement and rate",
        version="1.0.0",
        summary=(
            "Rate at which a gas is absorbed when it reacts in the liquid film with an order other than one, with "
            "the enhancement over plain absorption and the error of the usual short equation."
        ),
        keywords=(
            "absorption reaction order m",
            "mth order reaction absorption",
            "Hatta number order n",
            "second order in gas absorption",
            "enhancement factor order",
            "m 级反应 吸收",
            "反应级数 吸收速率",
            "哈塔数 m 级",
            "化学吸收 级数",
            "亚硫酸盐 氧化",
        ),
        inputs=(
            positive("order", "Order of the reaction in the dissolved gas.", "1", "m", hard_max=5.0),
            positive("interface_rate", "Reaction rate at the concentration of the interface.", "mol/(m**3*s)", "r_i"),
            positive(
                "interface_concentration", "Concentration of the dissolved gas at the interface.", "mol/m**3", "c_i"
            ),
            positive("diffusivity", "Diffusion coefficient of the gas in the liquid.", "m**2/s", "D_l"),
            positive("liquid_coefficient", "Mass transfer coefficient of the liquid without reaction.", "m/s", "k_L"),
            positive("area", "Interfacial area.", "m**2", "A", required=False),
        ),
        outputs=(
            Output("hatta", "Hatta number for the order m.", "1", "Ha"),
            Output("enhancement", "Enhancement factor from the film theory.", "1", "E"),
            Output("flux", "Gas absorbed per area.", "mol/(m**2*s)", "N_g"),
            Output("plain_flux", "Gas absorbed per area without reaction.", "mol/(m**2*s)", "N_p"),
            Output("fast_flux", "Rate of the short equation for a fast reaction.", "mol/(m**2*s)", "N_f"),
            Output("fast_error", "Error of the short equation.", "%", "δ_f"),
            Output("absorbed", "Gas absorbed over the whole area.", "mol/s", "n_g"),
        ),
        formulas=(
            "Ha = √[2/(m + 1)·D_l·r_i/c_i]/k_L",
            "D_l·c″ = r_i·(c/c_i)^m, c = c_i at the interface, c = 0 at the depth D_l/k_L",
            "∫₀¹ du/√(Ha²·u^(m + 1) + E² − Ha²) = 1",
            "N_p = k_L·c_i, N_g = E·N_p, N_f = Ha·N_p",
            "δ_f = 100·(N_f/N_g − 1), n_g = N_g·A",
        ),
        assumptions=(
            "Only the dissolved gas sets the rate: the other reactant is in excess up to the interface.",
            "The liquid behind the film holds no dissolved gas.",
        ),
        limitations=(
            (
                "If the other reactant runs short near the interface the enhancement stays below the value for an "
                "instantaneous reaction: check with mechanical/X-5203."
            ),
            (
                "The rate at the interface is the rate constant times the concentration to the power m, in the units "
                "of the source of the constant."
            ),
        ),
        sources=(
            NPTEL,
            THEORY,
        ),
        related=(
            "mechanical/X-5201",
            "mechanical/X-5203",
            "mechanical/X-5206",
            "mechanical/X-5102",
        ),
        formula=_formula,
    )
)
