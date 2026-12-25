"""mechanical/H-2011 — slab with a heat source that changes with depth."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._common import coefficient, own, positive, scope_error, temperature
from ._transient import diffusivity, series

CALC_ID = "mechanical/H-2011"


TMX1442 = Source(
    title="NASA TM X-1442, Transient heat conduction in finite slabs with position-dependent heat generation",
    publisher="NASA Lewis Research Center",
    year=1967,
    license_status="public_domain",
    section="Equations 1 to 23",
    url="https://ntrs.nasa.gov/api/citations/19670028932/downloads/19670028932.pdf",
    note="Read for the slab with one insulated face and for its solution by a cosine transform with even, linear and "
    "exponential sources; its source in the form of a cosine is left out.",
)
STEADY_PART = own(
    "Final state split off from the series",
    "The final temperatures are integrated in closed form, so that only the part that dies away is summed.",
)


class _Source:
    """Heat source over the distance z from the insulated face, from 0 to 1."""

    def __init__(self, kind: str, cooled: float, insulated: float) -> None:
        self.low, self.rise, self.beta = insulated, cooled - insulated, 0.0
        if kind == "exponential" and abs(math.log(cooled / insulated)) > 1e-4:
            self.beta = math.log(cooled / insulated)

    def once(self, z: float) -> float:
        """Integral from 0 to z."""
        if self.beta:
            return self.low * math.expm1(self.beta * z) / self.beta
        return self.low * z + self.rise * z**2 / 2.0

    def twice(self, z: float) -> float:
        """Integral of the integral."""
        if self.beta:
            return self.low * (math.expm1(self.beta * z) - self.beta * z) / self.beta**2
        return self.low * z**2 / 2.0 + self.rise * z**3 / 6.0

    def cosine(self, w: float) -> float:
        """Integral of the source times cos(w·z) from 0 to 1."""
        s, c, b = math.sin(w), math.cos(w), self.beta
        if b:
            return self.low * (math.exp(b) * (b * c + w * s) - b) / (b**2 + w**2)
        return self.low * s / w + self.rise * (s / w + (c - 1.0) / w**2)


def _formula(v, ctx):
    thick, k, h = v["thickness"] / 1000.0, v["conductivity"], v["coefficient"]
    kind, first, last = v["source_shape"], v["source_cooled"], v["source_insulated"]
    if kind == "even":
        if last is not None and last != first:
            raise CalcError(
                "invalid_value", f"{CALC_ID}: an even source has one value.", hint="Leave out source_insulated."
            )
        last = first
    elif last is None:
        raise CalcError("missing_input", f"{CALC_ID}: {kind} needs source_insulated.", hint="Give both values.")
    if kind == "exponential" and min(first, last) <= 0.0:
        raise scope_error(CALC_ID, "an exponential source is nowhere zero.", "Give a small value, or use linear.")
    depth = v["depth"]
    if depth is not None and depth > v["thickness"] * (1.0 + 1e-9):
        raise scope_error(CALC_ID, "the point lies outside the slab.", "The depth counts from the cooled face.")
    source, offset = _Source(kind, 1000.0 * first, 1000.0 * last), v["initial_temperature"] - v["fluid_temperature"]
    if offset == 0.0 and first == last == 0.0:
        raise scope_error(CALC_ID, "without a source and a difference nothing changes.", "Check the inputs.")
    fourier, biot = diffusivity(v) * v["time"] / thick**2, math.inf if h is None else h * thick / k
    parts = []
    for w, _, _ in series(CALC_ID, "plate", biot, fourier):
        size = offset * math.sin(w) / w - source.cosine(w) * thick**2 / (k * w**2)
        fade = math.exp(-min(w**2 * fourier, 700.0))
        parts.append((w, size * 2.0 * w / (w + math.sin(w) * math.cos(w)) * fade))
    whole = thick * source.once(1.0)

    def final(z):
        film = 0.0 if h is None else whole / h
        return v["fluid_temperature"] + film + thick**2 / k * (source.twice(1.0) - source.twice(z))

    def at(z):
        return final(z) + sum(size * math.cos(w * z) for w, size in parts)

    leaving = whole + k / thick * sum(size * w * math.sin(w) for w, size in parts)
    out = {
        "cooled_face": at(1.0) if h is not None else v["fluid_temperature"],
        "insulated_face": at(0.0),
        "final_insulated_face": final(0.0),
        "heat_flux": leaving / 1000.0,
        "heat_set_free": whole / 1000.0,
        "fourier": fourier,
    }
    if h is not None:
        out["biot"] = biot
    if depth is not None:
        out["point_temperature"] = at(max(1.0 - depth / v["thickness"], 0.0))
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Slab with heat set free unevenly: temperatures over time",
        version="1.0.0",
        summary=(
            "Temperatures in a slab in which heat is set free evenly, or more on one side than on the other, from "
            "the start on, with one face cooled and the other insulated: radiation absorbed in a wall, curing, "
            "dielectric heating, shields."
        ),
        keywords=(
            "transient slab internal heat generation",
            "position dependent heat source",
            "exponential heat generation",
            "gamma heating of a wall",
            "radiation shield heating",
            "slab heated from inside transient",
            "随位置变化的内热源",
            "平板内热源瞬态温度",
            "指数衰减内热源",
            "辐照发热壁面",
            "屏蔽层发热",
        ),
        inputs=(
            Param(
                "source_shape",
                "Heat set free evenly, changing in a straight line, or changing by the same share per depth.",
                kind="choice",
                choices=("even", "linear", "exponential"),
            ),
            Param(
                "source_cooled",
                "Heat set free per volume at the cooled face; the only value when it is even.",
                unit="kW/m**3",
                symbol="G_0",
                hard_min=0.0,
            ),
            Param(
                "source_insulated",
                "Heat set free per volume at the insulated face.",
                unit="kW/m**3",
                symbol="G_L",
                hard_min=0.0,
                required=False,
            ),
            positive("thickness", "Thickness of the slab.", "mm", "L"),
            positive("conductivity", "Thermal conductivity of the slab.", "W/(m*K)", "k"),
            positive("density", "Density of the slab.", "kg/m**3", "ρ"),
            positive("specific_heat", "Specific heat of the slab.", "J/(kg*K)", "c"),
            temperature("initial_temperature", "Even temperature of the slab at the start.", "t_i"),
            temperature(
                "fluid_temperature",
                "Temperature of the coolant when a coefficient is given, else that at which the cooled face is held.",
                "t_f",
            ),
            coefficient(
                "coefficient",
                "Surface coefficient at the cooled face; without it the face is held at the temperature.",
                "h",
                required=False,
            ),
            positive("time", "Time since the start.", "s", "τ"),
            Param(
                "depth",
                "Distance of a point from the cooled face.",
                unit="mm",
                symbol="x",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output("cooled_face", "Temperature of the cooled face.", "degC", "t_w"),
            Output("insulated_face", "Temperature of the insulated face.", "degC", "t_b"),
            Output("point_temperature", "Temperature at the depth.", "degC", "t_x"),
            Output("final_insulated_face", "Temperature that the insulated face reaches in the end.", "degC", "t_e"),
            Output("heat_flux", "Heat flux that leaves through the cooled face at this time.", "kW/m**2", "q"),
            Output("heat_set_free", "Heat set free in the slab per area and time.", "kW/m**2", "q_G"),
            Output("fourier", "Fourier number.", "1", "Fo"),
            Output("biot", "Biot number.", "1", "Bi"),
        ),
        formulas=(
            "Fo = k·τ/(ρ·c·L²), Bi = h·L/k, λ_n·tan(λ_n) = Bi, z = 1 − x/L",
            "G = G_0 (even), G = G_L + (G_0 − G_L)·z (linear), G = G_L·(G_0/G_L)^z (exponential)",
            (
                "t = t_s(z) + Σ [(t_i − t_f)·sin(λ_n)/λ_n − g_n·L²/(k·λ_n²)]·2·λ_n/(λ_n + "
                "sin(λ_n)·cos(λ_n))·exp(−λ_n²·Fo)·cos(λ_n·z)"
            ),
            "g_n = ∫ G·cos(λ_n·z) dz from 0 to 1",
            "t_s = t_f + q_G/h + (L²/k)·∫ (∫ G dz from 0 to z) dz from z to 1",
            "q_G = L·∫ G dz from 0 to 1, q = −k·dt/dx at x = 0, counted out of the slab",
        ),
        assumptions=(
            "The slab is uniform, starts at one temperature and loses heat through one face only.",
            "The source, the coolant and the coefficient stay the same from the start on.",
        ),
        limitations=(
            "A slab cooled on both sides alike with an even source: take half its thickness.",
            "For a source on for a short time, subtract the same solution shifted by that time.",
            "A Fourier number of at least 0.0001 is needed.",
        ),
        sources=(
            TMX1442,
            STEADY_PART,
        ),
        related=(
            "mechanical/H-1101",
            "mechanical/H-1105",
            "mechanical/H-2004",
            "mechanical/H-2010",
        ),
        formula=_formula,
    )
)
