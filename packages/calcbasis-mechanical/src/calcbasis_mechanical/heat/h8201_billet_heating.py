"""mechanical/H-8201 — heating time of billets and slabs in a furnace."""

from __future__ import annotations

import math
from itertools import pairwise

from calcbasis import Calculation, Output, Param, register

from ._common import own, positive, scope_error, temperature
from ._convection import simpson
from ._radiation import AHTT_ENCLOSURE, emissive_power, emissivity
from ._transient import SOLID

CALC_ID = "mechanical/H-8201"


CELLS = 40
HEATING = own(
    "Heating of a slab or bar by radiation and convection",
    "Derived from Fourier's equation in 40 layers with implicit steps of the second order; compared with the exact "
    "series for convection alone and with a finer explicit solution for radiation.",
)


class _Body:
    """Slab or bar in equal layers from the core to the surface."""

    def __init__(self, v):
        self.round = v["shape"] == "round"
        self.reach = v["size"] / 1000.0 / (1.0 if v["shape"] == "slab_one_side" else 2.0)
        self.step = dx = self.reach / CELLS
        k, heat = v["conductivity"], v["density"] * v["specific_heat"]
        edges = [i * dx if self.round else 1.0 for i in range(CELLS + 1)]
        self.volume = [heat * dx * ((a + b) / 2.0 if self.round else 1.0) for a, b in pairwise(edges)]
        self.link = [k / dx * e for e in edges[1:]]  # to the next layer; the last one counts twice, to the surface
        self.link[-1] *= 2.0
        self.edge = edges[-1]
        self.t = [v["start_temperature"]] * CELLS

    def advance(self, dt: float, flux, surface: float, held: bool) -> float:
        """One TR-BDF2 step; returns the new surface temperature."""
        g = 2.0 - math.sqrt(2.0)
        old = self.t
        rate = [0.0] * CELLS
        flows = [self.link[i] * (old[i + 1] - old[i]) for i in range(CELLS - 1)]
        flows.append(self.link[-1] * (surface - old[-1]))
        for i in range(CELLS):
            rate[i] = flows[i] - (flows[i - 1] if i else 0.0)
        a = g * dt / 2.0
        middle, _ = self._solve(a, [m * t + a * r for m, t, r in zip(self.volume, old, rate, strict=True)], flux, held)
        w1, w0 = 1.0 / (g * (2.0 - g)), (1.0 - g) ** 2 / (g * (2.0 - g))
        known = [m * (w1 * x - w0 * t) for m, x, t in zip(self.volume, middle, old, strict=True)]
        self.t, surface = self._solve((1.0 - g) / (2.0 - g) * dt, known, flux, held)
        return surface

    def _solve(self, a: float, known: list[float], flux, held: bool):
        """Implicit stage volume·t − a·(flows) = known; the last layer is left open and joined to the surface."""
        slope, value = [0.0] * CELLS, [0.0] * CELLS  # t_i = value_i + slope_i·t_(i+1), t_CELLS: surface
        for i in range(CELLS):
            before = a * self.link[i - 1] if i else 0.0
            after = a * self.link[i]
            pivot = self.volume[i] + before + after - (before * slope[i - 1] if i else 0.0)
            slope[i] = after / pivot
            value[i] = (known[i] + (before * value[i - 1] if i else 0.0)) / pivot
        if held:
            surface = flux
        else:
            # link·(t_s − t_last) = edge·q(t_s): the left side grows and the right side falls with t_s
            low, high = flux.bounds
            for _ in range(60):
                surface = (low + high) / 2.0
                if self.link[-1] * (surface - value[-1] - slope[-1] * surface) < self.edge * flux(surface):
                    low = surface
                else:
                    high = surface
        t = [0.0] * CELLS
        after = surface
        for i in reversed(range(CELLS)):
            after = t[i] = value[i] + slope[i] * after
        return t, surface

    def core(self) -> float:
        """Temperature at the core, where the gradient is zero."""
        return self.t[0] - (self.t[1] - self.t[0]) / 8.0

    def mean(self) -> float:
        return sum(m * t for m, t in zip(self.volume, self.t, strict=True)) / sum(self.volume)


class _Flux:
    def __init__(self, v):
        self.furnace, self.factor, self.h = (
            v["furnace_temperature"],
            v["exchange_factor"],
            v["convection_coefficient"],
        )
        self.source = emissive_power(self.furnace)
        self.bounds = (v["start_temperature"], self.furnace)

    def __call__(self, t: float) -> float:
        return self.factor * (self.source - emissive_power(t)) + self.h * (self.furnace - t)


def _formula(v, ctx):
    start, furnace, target = v["start_temperature"], v["furnace_temperature"], v["surface_target"]
    if not start < target < furnace:
        raise scope_error(
            CALC_ID, "start, target and furnace temperature have to rise in this order.", "Cooling is not covered."
        )
    if furnace - target < 1e-3 * (furnace - start):
        raise scope_error(CALC_ID, "the target is too close to the furnace temperature.", "It is hardly ever reached.")
    body, flux = _Body(v), _Flux(v)
    parts = 2.0 if body.round else 1.0
    heat = v["density"] * v["specific_heat"]
    thin = heat * body.reach / parts * simpson(lambda t: 1.0 / flux(t), start, target, 400)
    diffusion = body.reach**2 / (v["conductivity"] / heat)
    unit = min(thin, diffusion) / 200.0
    if flux(start) * body.reach / v["conductivity"] > 1e4 * (furnace - start):
        raise scope_error(CALC_ID, "the surface takes the furnace temperature at once.", "Use mechanical/H-2008.")
    largest = 0.0

    def run(until, held, surface):
        """Steps until the condition holds; the last step is shortened until it just holds."""
        nonlocal largest
        outer = target if held else flux
        time, dt = 0.0, unit / 1000.0
        for _ in range(20000):
            before = body.t
            after = body.advance(dt, outer, surface, held)
            if until(after):
                low, high = 0.0, dt
                for _ in range(40):
                    body.t, middle = before, (low + high) / 2.0
                    after = body.advance(middle, outer, surface, held)
                    low, high = (low, middle) if until(after) else (middle, high)
                return time + high
            surface = after
            time += dt
            largest = max(largest, surface - body.core())
            dt = min(1.2 * dt, max(unit, time / 100.0))
        raise scope_error(CALC_ID, "the temperature is not reached.", "Raise furnace_temperature.")

    first = run(lambda t: t >= target, False, start)
    core = body.core()
    out = {
        "heating_time": first / 60.0,
        "core_temperature": core,
        "difference": target - core,
        "largest_difference": max(largest, target - core),
        "mean_temperature": body.mean(),
        "heat_per_mass": v["specific_heat"] * (body.mean() - start) / 1000.0,
        "flux_start": flux(start) / 1000.0,
        "flux_end": flux(target) / 1000.0,
        "thin_time": thin / 60.0,
    }
    limit = v["even_limit"]
    if limit is not None:
        second = run(lambda t: t - body.core() <= limit, True, target) if target - core > limit else 0.0
        out |= {"soaking_time": second / 60.0, "total_time": (first + second) / 60.0}
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Heating time of a billet, slab or bar in a furnace with radiation",
        version="1.0.0",
        summary=(
            "Time to heat a slab or round bar in a furnace to a surface temperature, with radiation by the fourth "
            "power and convection, the temperature inside at that time, the soaking time until the core has "
            "caught up, and the heat taken up."
        ),
        keywords=(
            "billet heating time furnace",
            "slab reheating time",
            "steel heating time radiation",
            "soaking time billet",
            "ingot heating core temperature",
            "钢坯加热时间",
            "板坯加热",
            "均热时间",
            "工件透热时间",
            "加热炉加热时间计算",
            "钢锭心部温度",
        ),
        inputs=(
            Param(
                "shape",
                "Slab heated from both sides, slab heated from above alone, or round bar.",
                kind="choice",
                choices=("slab_both_sides", "slab_one_side", "round"),
            ),
            positive("size", "Thickness of the slab or diameter of the bar.", "mm", "d"),
            temperature("start_temperature", "Even temperature at the start.", "t_0"),
            temperature("furnace_temperature", "Temperature of the furnace, for radiation and convection.", "t_f"),
            temperature("surface_target", "Surface temperature wanted.", "t_s"),
            emissivity(
                "exchange_factor",
                "Factor of the radiation between furnace and work, at most the emissivity of its surface.",
                "ε",
            ),
            Param(
                "convection_coefficient",
                "Coefficient of convection from the furnace gas.",
                unit="W/(m**2*K)",
                symbol="h_c",
                hard_min=0.0,
                default=0.0,
                default_reason="radiation alone",
            ),
            *SOLID,
            Param(
                "even_limit",
                "Difference between surface and core permitted at the end.",
                unit="delta_degC",
                symbol="Δt_m",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),
        ),
        outputs=(
            Output("heating_time", "Time until the surface reaches its target.", "minute", "τ_1"),
            Output(
                "core_temperature", "Temperature of the core, or of the insulated face, at that time.", "degC", "t_c"
            ),
            Output("difference", "Surface less core at that time.", "delta_degC", "Δt"),
            Output("largest_difference", "Largest difference on the way.", "delta_degC", "Δt_x"),
            Output("mean_temperature", "Mean temperature at that time.", "degC", "t_m"),
            Output("heat_per_mass", "Heat taken up per mass by that time.", "kJ/kg", "e"),
            Output(
                "soaking_time",
                "Time at the target surface temperature until the difference is within its limit.",
                "minute",
                "τ_2",
            ),
            Output("total_time", "Heating and soaking time.", "minute", "τ"),
            Output("flux_start", "Heat flux at the start.", "kW/m**2", "q_0"),
            Output("flux_end", "Heat flux when the surface reaches its target.", "kW/m**2", "q_1"),
            Output("thin_time", "Time with an even temperature inside, for comparison.", "minute", "τ_0"),
        ),
        formulas=(
            "ρ·c·∂t/∂τ = 1/r^n·∂/∂r(r^n·k·∂t/∂r), n = 0: slab, n = 1: round",
            "q(t) = ε·σ·(T_f⁴ − T⁴) + h_c·(t_f − t), k·∂t/∂r = q at the surface, 0 at the core",
            "X = d/2 (both sides, round) or d (one side)",
            "solved with 40 layers and implicit steps in time",
            "τ_1: t(surface) = t_s; then the surface is held at t_s until t(surface) − t(core) = Δt_m",
            "e = c·(t_m − t_0), τ_0 = ρ·c·X/(n + 1)·∫dt/q(t) from t_0 to t_s",
        ),
        assumptions=(
            (
                "Conductivity, density and specific heat are constant: take means over the range, with the heat of "
                "transformation of steel in the specific heat."
            ),
            "The furnace keeps one temperature, and the piece lies free without shading by its neighbours.",
            "No scale forms.",
        ),
        limitations=(
            (
                "The conductivity and the specific heat of steel change much between cold and rolling temperature: "
                "with constant means the time is a first estimate."
            ),
            "Heating alloyed steel too fast cracks it: compare largest_difference with experience for the grade.",
            "A slab much wider than thick, and a bar much longer than its diameter; short pieces are quicker.",
        ),
        sources=(
            HEATING,
            AHTT_ENCLOSURE,
        ),
        related=(
            "mechanical/H-2004",
            "mechanical/H-2005",
            "mechanical/H-2002",
            "mechanical/H-4203",
        ),
        formula=_formula,
    )
)
