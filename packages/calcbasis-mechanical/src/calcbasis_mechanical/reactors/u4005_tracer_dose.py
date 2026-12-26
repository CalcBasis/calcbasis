"""mechanical/U-4005 — tracer dose and sampling plan."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, own, positive

CALC_ID = "mechanical/U-4005"


def _density(n: int, theta: float) -> float:
    if theta == 0.0:
        return 1.0 if n == 1 else 0.0
    return math.exp(math.log(n) + (n - 1) * math.log(n * theta) - n * theta - math.lgamma(n))


def _inside(n: int, theta: float) -> float:
    x = n * theta
    return sum(math.exp(i * math.log(x) - x - math.lgamma(i + 1)) for i in range(n))


def _formula(v, ctx):
    n = int(v["tanks"])
    mean = 60.0 * v["volume"] / v["flow"]
    best = (n - 1) / n
    peak = v["peak_factor"] * v["detection_limit"]
    dose = peak * v["volume"] / _density(n, best) / 1000.0
    end = bisect(lambda z: v["tail_share"] - _inside(n, z), 1e-9, 50.0)
    last = 1000.0 * dose / v["volume"] * _density(n, end)
    spread = mean / math.sqrt(n)
    out = {
        "dose": dose,
        "peak": peak,
        "mean_time": mean,
        "peak_time": best * mean,
        "spread": spread,
        "duration": end * mean,
        "interval": end * mean / v["samples"],
        "injection_time": v["injection_share"] * spread,
        "concentration_end": last,
    }
    if last < v["detection_limit"] * (1.0 - 1e-9):
        ctx.warn("tail_lost", "The tail falls below the detection limit before sampling stops: use more tracer.")
    if out["interval"] > spread / 2.0:
        ctx.warn("too_few_samples", "The samples are too far apart for the peak: take more.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tracer test: dose of tracer and sampling interval",
        version="1.0.0",
        summary=(
            "Mass of tracer for a pulse test so that the peak stands clear above the detection limit, how fast it "
            "must go in, how long to sample and how often, from the volume, the flow and an expected number of "
            "tanks."
        ),
        keywords=(
            "tracer dose",
            "tracer test design",
            "pulse injection mass",
            "sampling interval RTD",
            "residence time test plan",
            "示踪剂用量",
            "示踪试验",
            "投加量",
            "取样间隔",
            "停留时间分布测定",
        ),
        inputs=(
            positive("volume", "Volume of the vessel that the flow passes through.", "m**3", "V"),
            positive("flow", "Flow during the test.", "m**3/h", "q"),
            Param(
                "tanks",
                "Expected number of equal tanks in a row: 1 for a stirred tank, 10 and more for a tube.",
                unit="1",
                symbol="N",
                hard_min=1.0,
                hard_max=200.0,
                whole=True,
                required=False,
                default=1.0,
                default_reason="stirred tank",
            ),
            positive(
                "detection_limit", "Lowest concentration of tracer that can be told from the background.", "mg/L", "C_d"
            ),
            Param(
                "peak_factor",
                "Peak over the detection limit.",
                unit="1",
                symbol="f_p",
                hard_min=2.0,
                required=False,
                default=100.0,
                default_reason="choice of this calculation, so that the tail can be followed to about 1 %",
            ),
            Param(
                "tail_share",
                "Share of the tracer still inside when sampling stops.",
                unit="1",
                symbol="ε_t",
                hard_min=1e-6,
                hard_max=0.2,
                required=False,
                default=0.01,
                default_reason="choice of this calculation",
            ),
            Param(
                "samples",
                "Number of samples over the test.",
                unit="1",
                symbol="n_s",
                hard_min=5.0,
                hard_max=10000.0,
                whole=True,
                required=False,
                default=30.0,
                default_reason="choice of this calculation",
            ),
            Param(
                "injection_share",
                "Longest injection as a share of the spread of the residence times.",
                unit="1",
                symbol="f_i",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.5,
                required=False,
                default=0.05,
                default_reason="choice of this calculation; adds 0.02 % to the variance",
            ),
        ),
        outputs=(
            Output("dose", "Mass of tracer.", "kg", "M_t"),
            Output("peak", "Highest concentration at the outlet.", "mg/L", "C_p"),
            Output("mean_time", "Mean residence time.", "min", "t_m"),
            Output("peak_time", "Time of the peak.", "min", "t_p"),
            Output("spread", "Standard deviation of the residence times.", "min", "σ_t"),
            Output("duration", "Time over which to sample.", "min", "t_g"),
            Output("interval", "Time between samples.", "min", "Δ t_s"),
            Output("injection_time", "Longest time for the injection.", "min", "t_i"),
            Output("concentration_end", "Concentration when sampling stops.", "mg/L", "C_z"),
        ),
        formulas=(
            "E_θ = N·(N·θ)^(N−1)·exp(−N·θ)/(N − 1)!, θ = t/t_m, t_m = V/q",
            "M_t = f_p·C_d·V/E_θ(θ_p), θ_p = (N − 1)/N, C_p = f_p·C_d",
            "exp(−N·θ_g)·Σ (N·θ_g)^i/i! = ε_t (i = 0 … N − 1), t_g = θ_g·t_m",
            "σ_t = t_m/√N, Δt_s = t_g/n_s, t_i = f_i·σ_t",
        ),
        assumptions=(
            (
                "Constant flow and density. The tracer neither reacts nor sticks, and the vessel behaves about like "
                "the tanks."
            ),
        ),
        limitations=(
            (
                "Dead zones give a longer and thinner tail than planned here: go on sampling while the concentration "
                "can still be measured."
            ),
            "A strong tracer solution that is heavier than the liquid sinks: dilute it.",
            "Around the peak of a tube take samples closer together than the even interval.",
        ),
        sources=(
            own(
                "Test plan from the tanks in series",
                "Peak and tail of the residence time distribution of equal tanks; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-4001",
            "mechanical/U-4002",
            "mechanical/U-4003",
        ),
        formula=_formula,
    )
)
