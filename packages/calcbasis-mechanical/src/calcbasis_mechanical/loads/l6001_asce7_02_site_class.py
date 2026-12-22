"""mechanical/L-6001 — seismic site class, ASCE 7-02 9.4.1.2."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition

CALC_ID = "mechanical/L-6001"

DEPTH = 30.0  # m, 100 ft
CLASSES = "ABCDEF"
VELOCITY = ((1500.0, 1), (760.0, 2), (370.0, 3), (180.0, 4))  # above the limit: A, B, C, D
STIFF_BLOWS, FIRM_BLOWS = 50.0, 15.0
STIFF_SU, FIRM_SU = 100.0, 50.0  # kPa


def harmonic(rows, cap=None):
    """Σ d / Σ (d/x), Eq. 9.4.1.2-1 to 9.4.1.2-4."""
    return sum(r["thickness"] for r in rows) / sum(
        r["thickness"] / (min(r["value"], cap) if cap else r["value"]) for r in rows
    )


def by_velocity(vs):
    return next((c for limit, c in VELOCITY if vs > limit), 5)


def by_blows(n):
    return 3 if n > STIFF_BLOWS else 4 if n >= FIRM_BLOWS else 5


def by_strength(su):
    return 3 if su > STIFF_SU else 4 if su >= FIRM_SU else 5


def _need(v, name):
    if not v[name]:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: the method {v['method']} needs {name}.",
            hint=f"Give {name} with thickness and value of each layer.",
        )
    return v[name]


def _depth(rows):
    total = sum(r["thickness"] for r in rows)
    if not 0.97 * DEPTH <= total <= 1.03 * DEPTH:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the layers add up to {total:g} m; the rule covers the top 30 m (100 ft).",
            hint="Give layers for exactly the top 30 m of the profile.",
        )


def _formula(v, ctx):
    warn_edition(ctx)
    out = {}
    if v["method"] == "shear_wave_velocity":
        rows = _need(v, "velocity_layers")
        _depth(rows)
        out["mean_velocity"] = harmonic(rows)
        index = by_velocity(out["mean_velocity"])
        if index <= 2:
            ctx.warn(
                "rock",
                "Classes A and B need confirmation of the rock, and not more than 3 m of soil between rock and footing.",
            )
    elif v["method"] == "blow_count":
        rows = _need(v, "blow_count_layers")
        _depth(rows)
        out["mean_blow_count"] = harmonic(rows, 100.0)
        index = by_blows(out["mean_blow_count"])
    else:
        clay = _need(v, "strength_layers")
        sand = v["blow_count_layers"] or []
        _depth(clay + sand)
        out["mean_strength"] = harmonic(clay, 240.0)
        index = by_strength(out["mean_strength"])
        if sand:
            out["mean_blow_count"] = harmonic(sand, 100.0)
            index = max(index, by_blows(out["mean_blow_count"]))
    if v["soft_clay"] == "yes":
        index = max(index, 5)
    if v["special_soil"] == "yes":
        index = 6
        ctx.warn("site_specific", "Site Class F needs a site-specific evaluation.")
    ctx.warn(f"class_{CLASSES[index - 1].lower()}", f"Site Class {CLASSES[index - 1]}.")
    return {"site_class": float(index), **out}


register(
    Calculation(
        id=CALC_ID,
        name="Seismic site class A to F (ASCE 7-02)",
        version="1.0.0",
        summary="Site class for earthquake loads to ASCE 7-02 from the mean shear wave velocity, blow count or undrained shear strength of the top 30 m, with the rules for soft clay and special soils.",
        keywords=(
            "ASCE 7-02",
            "site class",
            "vs30",
            "shear wave velocity",
            "blow count N",
            "undrained shear strength",
            "soft clay",
            "美标地震",
            "场地类别",
            "剪切波速",
        ),
        inputs=(
            Param(
                "method",
                "Method: shear_wave_velocity, blow_count (all layers), or shear_strength (clay layers by strength, sand layers by blow count).",
                kind="choice",
                choices=("shear_wave_velocity", "blow_count", "shear_strength"),
            ),
            Param(
                "velocity_layers",
                "Layers with shear wave velocity.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "value",
                        "Shear wave velocity.",
                        unit="m/s",
                        symbol="v_si",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "blow_count_layers",
                "Layers with blow count; for shear_strength only the cohesionless layers.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "value",
                        "Standard penetration resistance, blows per foot, uncorrected; counted up to 100.",
                        symbol="N_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "strength_layers",
                "Cohesive layers with undrained shear strength.",
                kind="table",
                required=False,
                min_rows=1,
                max_rows=30,
                fields=(
                    Param(
                        "thickness",
                        "Thickness of the layer.",
                        unit="m",
                        symbol="d_i",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                    Param(
                        "value",
                        "Undrained shear strength; counted up to 240 kPa.",
                        unit="kPa",
                        symbol="s_ui",
                        hard_min=0.0,
                        hard_min_exclusive=True,
                    ),
                ),
            ),
            Param(
                "soft_clay",
                "More than 3 m of soft clay: PI > 20, water content of at least 40 % and undrained strength below 25 kPa.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No such layer reported.",
            ),
            Param(
                "special_soil",
                "Soil of Site Class F: liquefiable, quick or collapsible soil, more than 3 m of peat, more than 7.6 m of clay with PI > 75, or more than 37 m of soft to medium clay.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No such soil reported.",
            ),
        ),
        outputs=(
            Output("site_class", "Site class: 1 = A, 2 = B, 3 = C, 4 = D, 5 = E, 6 = F.", "1", "class"),
            Output("mean_velocity", "Mean shear wave velocity.", "m/s", "v_s"),
            Output("mean_blow_count", "Mean blow count.", "1", "N"),
            Output("mean_strength", "Mean undrained shear strength of the clay layers.", "kPa", "s_u"),
        ),
        formulas=(
            "v_s = Σ d_i / Σ (d_i/v_si); likewise N and s_u",
            "v_s > 1500: A, > 760: B, > 370: C, > 180: D, otherwise E (m/s)",
            "N > 50: C, 15 to 50: D, < 15: E; s_u > 100: C, 50 to 100: D, < 50: E (kPa)",
            "more than 3 m of soft clay: at least E; special soils: F",
        ),
        assumptions=(
            "At a limit value the softer class is taken.",
            "With the strength method the softer of the two results counts.",
        ),
        limitations=(
            "Without enough soil data the standard uses Class D, unless Class E is present.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "9.4.1.2.1 to 9.4.1.2.3, Table 9.4.1.2, Eq. 9.4.1.2-1 to -4",
                "Site classes, steps of the classification and mean values.",
            ),
        ),
        related=(
            "mechanical/L-6004",
            "mechanical/L-7001",
        ),
        formula=_formula,
    )
)
