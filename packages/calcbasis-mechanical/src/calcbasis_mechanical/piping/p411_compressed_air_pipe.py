"""mechanical/P-411 — compressed air pipe pressure drop and sizing (empirical formula)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-411"

ATM_BAR = 1.01325

FORMULA = Source(
    title="Empirical pressure drop formula for compressed air pipes (Atlas Copco Compressed Air Manual, air "
    "distribution section)",
    license_status="method_cited",
    note="Δp = 450·q_c^1.85·l/(d⁵·p) with Δp in bar, the free air delivery q_c in L/s, the length l in m, the "
    "bore d in mm and the absolute inlet pressure p in bar. The manual itself was not read; on 2026-12-15 the "
    "formula, its units and a worked example (20 L/s, 32 mm, 100 m, 8 bar(a): 0.04278 bar) were checked against "
    "a published calculator page that cites the manual (Firgelli Automations), and the variable definitions "
    "against Atlas Copco's own article 'Sizing compressed air pipe'. That article also gives the guidance "
    "used for the warnings: not more than 0.1 bar between the compressor and the most remote point of use, "
    "and 6 m/s or less in headers (British Compressed Air Society).",
    url="https://www.atlascopco.com/en-ie/compressors/air-compressor-blog/sizing-compressed-air-pipe",
)


def _formula(v, ctx):
    q, length, p = v["free_air_delivery"], v["length"], v["inlet_pressure"]
    d, allow = v["inside_diameter"], v["allowable_pressure_drop"]
    if d is None and allow is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give inside_diameter (to get the pressure drop), allowable_pressure_drop (to get the "
            "smallest bore), or both.",
            hint="0.1 bar is the usual allowance for the whole fixed network.",
        )
    out = {}
    if allow is not None:
        out["minimum_diameter"] = (450.0 * q**1.85 * length / (allow * p)) ** 0.2
    if d is not None:
        dp = 450.0 * q**1.85 * length / (d**5 * p)
        if dp >= p:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID} does not apply to these inputs: the calculated drop ({dp:.3g} bar) is not below the "
                f"inlet pressure ({p:g} bar). No result is returned.",
                hint="The pipe is far too small for this flow; check the units of the flow and the bore.",
            )
        velocity = q * 1e-3 * ATM_BAR / p / (math.pi / 4.0 * (d * 1e-3) ** 2)
        out["pressure_drop"] = dp
        out["velocity"] = velocity
        limit = allow if allow is not None else 0.1
        if dp > limit:
            ctx.warn(
                "pressure_drop_high",
                f"The pressure drop ({dp:.3f} bar) is above "
                + (
                    "the allowable drop given."
                    if allow is not None
                    else "0.1 bar, the usual allowance for the whole fixed network."
                ),
            )
        if dp > 0.1 * p:
            ctx.warn(
                "drop_large_against_pressure",
                "The drop is more than 10 % of the inlet pressure; the formula uses the inlet density throughout "
                "and underestimates. Use mechanical/P-405.",
            )
        if velocity > 6.0:
            ctx.warn(
                "velocity_high",
                f"The velocity ({velocity:.1f} m/s at inlet pressure) is above 6 m/s, at which moisture and debris are "
                "carried past drain legs.",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Compressed air pipe pressure drop and sizing",
        version="1.0.0",
        summary=(
            "Pressure drop of a compressed air line from the free air delivery, length, bore and absolute "
            "pressure by the empirical formula Δp = 450·q_c^1.85·l/(d⁵·p), or the smallest bore for an allowable "
            "drop, with the velocity at line pressure."
        ),
        keywords=(
            "compressed air pipe sizing",
            "compressed air pressure drop",
            "free air delivery",
            "air main diameter",
            "ring main sizing",
            "压缩空气管径",
            "压缩空气管道压降",
            "空压管路选型",
        ),
        inputs=(
            Param(
                "free_air_delivery",
                "Air flow as free air delivery (volume at inlet conditions of the compressor, about 1 bar(a)).",
                unit="L/s",
                symbol="q_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "length",
                "Pipe length including the equivalent length of fittings and valves.",
                unit="m",
                symbol="l",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "inlet_pressure",
                "Absolute pressure at the pipe inlet (gauge pressure plus about 1 bar).",
                unit="bar",
                symbol="p",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=3.0,
                soft_max=16.0,
                range_reason="the formula is meant for industrial compressed air networks, roughly 3 to 16 bar(a).",
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe. Give this to get the pressure drop.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "allowable_pressure_drop",
                "Allowable pressure drop over the length. Give this to get the smallest bore.",
                unit="bar",
                symbol="Δp_allow",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure drop over the length.", "bar", "Δp"),
            Output("minimum_diameter", "Smallest bore for the allowable drop.", "mm", "d_min"),
            Output("velocity", "Air velocity at the inlet pressure.", "m/s", "v"),
        ),
        formulas=(
            "Δp = 450·q_c^1.85·l/(d⁵·p)   (bar, L/s, m, mm, bar(a))",
            "d_min = (450·q_c^1.85·l/(Δp_allow·p))^(1/5)",
            "v = q_c·(1.01325/p)/(π·d²/4)",
        ),
        assumptions=(
            "Air near ambient temperature in commercial steel or similar pipe; the formula has no roughness or "
            "temperature term.",
            "The pressure drop is small against the absolute pressure, so the density is that at the inlet.",
        ),
        limitations=(
            "An empirical formula with fixed units; for other gases, temperatures or large drops use mechanical/P-405.",
            "Fittings enter only through the equivalent length added by the user.",
            "Choose the next standard bore above d_min and check the result with it.",
        ),
        sources=(FORMULA,),
        related=("mechanical/P-405", "mechanical/P-401", "mechanical/P-309"),
        formula=_formula,
    )
)
