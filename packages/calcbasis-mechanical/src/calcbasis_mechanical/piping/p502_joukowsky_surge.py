"""mechanical/P-502 — Joukowsky surge pressure and pipe period."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p304_darcy_weisbach import DENSITY

CALC_ID = "mechanical/P-502"
G = 9.80665

JOUKOWSKY = Source(
    title="Joukowsky equation for the pressure change caused by an instantaneous change of velocity",
    license_status="public_domain",
    note="Δp = ρ·a·Δv (Joukowsky, 1898). It applies in full when the velocity changes within one pipe period "
    "2·L/a. For slower changes the proportional estimate Δp·(2·L/a)/t_c is a rough textbook approximation.",
)


def _formula(v, ctx):
    rho, a, dv = v["density"], v["wave_speed"], v["velocity_change"]
    rise = rho * a * dv
    out = {"surge_pressure": rise / 1e3, "surge_head": a * dv / G}
    length, t_close = v["length"], v["closure_time"]
    if t_close is not None and length is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: closure_time needs length, to compare it with the pipe period 2·L/a.",
            hint="Give the length of pipe between the valve and the nearest reservoir or large vessel.",
        )
    effective = rise
    if length is not None:
        period = 2.0 * length / a
        out["pipe_period"] = period
        if t_close is not None:
            out["closure_time_ratio"] = t_close / period
            if t_close > period:
                effective = rise * period / t_close
                out["slow_closure_surge_pressure"] = effective / 1e3
                ctx.warn(
                    "slow_closure_estimate",
                    f"The closure time ({t_close:g} s) is longer than the pipe period ({period:.3g} s), so the "
                    "full Joukowsky pressure is not reached. The reduced value assumes the velocity falls "
                    "linearly with time; real valves cut most of the flow in the last part of their stroke, so "
                    "the true surge can be much closer to the full value. Use it as a first estimate only.",
                )
    if v["operating_pressure"] is not None:
        out["peak_pressure"] = v["operating_pressure"] + effective / 1e3
        out["peak_pressure_rapid_closure"] = v["operating_pressure"] + rise / 1e3
        if effective < rise:
            ctx.warn(
                "peak_uses_slow_closure_estimate",
                f"peak_pressure ({out['peak_pressure']:.4g} kPa) adds the reduced slow-closure estimate, not the "
                f"full Joukowsky surge. With the full surge the peak is {out['peak_pressure_rapid_closure']:.4g} "
                "kPa (peak_pressure_rapid_closure); use that as the upper bound unless the closure law is known.",
            )
        if v["operating_pressure"] + 101.325 - effective / 1e3 < 0.0:
            ctx.warn(
                "column_separation_possible",
                "A pressure drop of the same size on the other side of the valve, or on the return wave, would "
                "fall below absolute zero: the liquid column will separate (vapour cavity) and rejoin with a "
                "further pressure spike that this estimate does not cover.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Joukowsky surge pressure and pipe period",
        version="1.1.0",
        summary=(
            "Pressure rise from a sudden change of liquid velocity (water hammer) by the Joukowsky equation, "
            "Δp = ρ·a·Δv, with the pipe period 2·L/a that separates rapid from slow valve closure and a rough "
            "reduced estimate for slow closure."
        ),
        keywords=(
            "water hammer",
            "Joukowsky",
            "surge pressure",
            "valve closure pressure rise",
            "pipe period",
            "critical closure time",
            "水锤",
            "水击压力",
            "茹科夫斯基",
            "关阀升压",
        ),
        inputs=(
            DENSITY,
            Param(
                "wave_speed",
                "Pressure wave speed in the pipe (mechanical/P-501). No default: about 1000 to 1300 m/s for "
                "water in steel pipe, 250 to 450 m/s in plastic pipe.",
                unit="m/s",
                symbol="a",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_max=1600.0,
                range_reason="the wave speed cannot exceed the speed of sound in the liquid, about 1480 m/s for water.",
            ),
            Param(
                "velocity_change",
                "Change of velocity: the full line velocity for a complete closure or a pump trip.",
                unit="m/s",
                symbol="Δv",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Length of pipe from the valve to the nearest reservoir, tank or other point of constant "
                "pressure. Optional; gives the pipe period.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "closure_time",
                "Effective time over which the velocity changes. Optional; needs length.",
                unit="s",
                symbol="t_c",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "operating_pressure",
                "Gauge pressure at the valve before the event. Optional; gives the peak pressure.",
                unit="kPa",
                symbol="p_0",
                required=False,
            ),
        ),
        outputs=(
            Output("surge_pressure", "Joukowsky pressure change for a rapid velocity change.", "kPa", "Δp"),
            Output("surge_head", "The same as head of the liquid.", "m", "ΔH"),
            Output("pipe_period", "Time for the wave to travel to the reflection point and back, 2·L/a.", "s", "T_r"),
            Output(
                "slow_closure_surge_pressure",
                "Rough estimate of the pressure change when the closure time exceeds the pipe period.",
                "kPa",
            ),
            Output(
                "peak_pressure",
                "Operating pressure plus the surge that applies: the full Joukowsky surge for a closure within "
                "the pipe period (or when no closure time is given), otherwise the reduced slow-closure estimate.",
                "kPa",
                "p_max",
            ),
            Output(
                "peak_pressure_rapid_closure",
                "Operating pressure plus the full Joukowsky surge, whatever the closure time: the upper bound "
                "without column separation.",
                "kPa",
            ),
            Output("closure_time_ratio", "Closure time over pipe period.", "1", intermediate=True),
        ),
        formulas=(
            "Δp = ρ·a·Δv",
            "ΔH = a·Δv/g",
            "T_r = 2·L/a",
            "Δp_slow ≈ Δp·T_r/t_c (t_c > T_r)",
        ),
        assumptions=(
            "A single pipe of uniform properties, full of liquid, frictionless for the first wave.",
            "The velocity change is complete within the stated time.",
        ),
        limitations=(
            "A first estimate, not a surge analysis: no friction, line packing, reflections at changes of "
            "section, pump inertia, air valves or surge vessels.",
            "Column separation and cavity collapse can give pressures above the Joukowsky value.",
            "The slow-closure estimate is non-conservative for valves with non-linear characteristics.",
        ),
        sources=(JOUKOWSKY,),
        related=("mechanical/P-501", "mechanical/P-302"),
        formula=_formula,
    )
)
