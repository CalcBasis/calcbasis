"""mechanical/G-3602 — equal-span continuous beams with dead load and live load in the worst patterns."""

from __future__ import annotations

from itertools import product

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .g3603_continuous_beam_three_moment import analyse

CALC_ID = "mechanical/G-3602"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

MECHANICS = Source(
    title="Continuous beams of equal spans: moment, shear and reaction coefficients with pattern loading "
    "(structural analysis; three-moment equation)",
    license_status="public_domain",
    note="The coefficients tabulated in structural handbooks (for example 0.125·w·L² over the support of two "
    "spans and 0.100·w·L² for three) follow from the three-moment equation. Here every arrangement of live load "
    "on whole spans is solved and the envelope taken.",
)


def envelope(count: int, span: float, dead: float, live: float) -> dict[str, float]:
    """Envelope of the action effects over all arrangements of live load on whole spans."""
    lengths = [span] * count
    best = {"support": 0.0, "span": 0.0, "shear": 0.0, "reaction": 0.0, "defl_ei": 0.0, "min_reaction": float("inf")}
    patterns = [(1,) * count] if live == 0.0 else product((0, 1), repeat=count)
    for pattern in patterns:
        r = analyse(lengths, [dead + live * on for on in pattern])
        best["support"] = max(best["support"], max(-m for m in r["moments"]))
        best["span"] = max(best["span"], max(r["span_moment"]))
        best["shear"] = max(best["shear"], max(abs(s) for s in r["left_shear"] + r["right_shear"]))
        best["reaction"] = max(best["reaction"], max(r["reactions"]))
        best["min_reaction"] = min(best["min_reaction"], min(r["reactions"]))
        best["defl_ei"] = max(best["defl_ei"], max(r["defl_ei"]))
    return best


def _formula(v, ctx):
    count = int(v["span_count"])
    span = v["span"] * 1000.0
    dead, live = v["dead_load"], v["live_load"]
    if dead + live == 0.0:
        raise CalcError("invalid_value", "Both loads are zero.", hint="Give a dead load, a live load or both.")
    r = envelope(count, span, dead, live)
    total = dead + live
    out = {
        "max_support_moment": r["support"] / 1.0e6,
        "max_span_moment": r["span"] / 1.0e6,
        "max_shear": r["shear"] / 1000.0,
        "max_reaction": r["reaction"] / 1000.0,
        "min_reaction": r["min_reaction"] / 1000.0,
        "support_coefficient": r["support"] / (total * span**2),
        "span_coefficient": r["span"] / (total * span**2),
    }
    if out["min_reaction"] < 0.0:
        ctx.warn(
            "uplift_at_support",
            f"With the live load in its worst pattern a reaction is negative ({out['min_reaction']:.1f} kN): the "
            "beam must be held down at that support.",
        )
    e, inertia = v["elastic_modulus"], v["inertia"]
    if (e is None) != (inertia is None):
        raise CalcError(
            "missing_input",
            "Give both elastic_modulus and inertia to get the deflection, or neither.",
            hint="E is about 200,000 to 210,000 MPa for steel, depending on the standard.",
        )
    if e is not None:
        out["max_deflection"] = r["defl_ei"] / (e * inertia)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equal-span continuous beam with pattern live load",
        version="1.0.0",
        summary=(
            "Design moments, shear, reaction and deflection of a continuous beam with two to five equal spans "
            "under a uniform dead load on all spans and a uniform live load placed on whichever spans give the "
            "worst effect. Every arrangement of live load on whole spans is analysed and the largest value of "
            "each effect reported. With live load zero it returns the familiar handbook coefficients."
        ),
        keywords=(
            "continuous beam",
            "equal spans",
            "pattern loading",
            "moment coefficients",
            "alternate span loading",
            "two-span beam",
            "three-span beam",
            "0.125 wL2",
            "等跨连续梁",
            "活荷载最不利布置",
            "弯矩系数",
            "内力系数",
            "两跨连续梁",
        ),
        inputs=(
            Param(
                "span_count",
                "Number of equal spans.",
                kind="choice",
                choices=("2", "3", "4", "5"),
            ),
            Param("span", "Length of each span.", unit="m", symbol="L", **_POS),
            Param(
                "dead_load",
                "Uniform load present on all spans at once.",
                unit="kN/m",
                symbol="g",
                hard_min=0.0,
            ),
            Param(
                "live_load",
                "Uniform load that may be on or off each span independently.",
                unit="kN/m",
                symbol="q",
                default=0.0,
                default_reason="no pattern loading unless you give a live load",
                hard_min=0.0,
            ),
            Param(
                "elastic_modulus",
                "Modulus of elasticity, for the deflection. Optional; no default because standards differ.",
                unit="MPa",
                symbol="E",
                required=False,
                **_POS,
            ),
            Param(
                "inertia",
                "Second moment of area, for the deflection. Optional.",
                unit="mm**4",
                symbol="I",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("max_support_moment", "Largest hogging moment over a support (magnitude).", "kN*m", "M_s"),
            Output("max_span_moment", "Largest sagging moment in a span.", "kN*m", "M_f"),
            Output("max_shear", "Largest shear force.", "kN", "V_max"),
            Output("max_reaction", "Largest support reaction.", "kN", "R_max"),
            Output("max_deflection", "Largest deflection (when E and I are given).", "mm", "δ_max"),
            Output(
                "min_reaction", "Smallest reaction over all patterns; negative means uplift.", "kN", intermediate=True
            ),
            Output("support_coefficient", "M_s/((g + q)·L²).", "1", intermediate=True),
            Output("span_coefficient", "M_f/((g + q)·L²).", "1", intermediate=True),
        ),
        formulas=(
            "envelope of all live-load patterns",
            "two spans, all loaded: M_s = 0.125·w·L²,   M_f = 0.0703·w·L²",
            "three spans, all loaded: M_s = 0.100·w·L²,   M_f = 0.080·w·L²",
            "largest reaction, all loaded: 1.25·w·L (two spans),   1.10·w·L (three spans)",
        ),
        assumptions=(
            "Elastic, prismatic beam on rigid supports that can hold the beam down; ends simply supported.",
            "Loads are applied to whole spans; the factored values must be given if design effects are wanted.",
        ),
        limitations=(
            "Unequal spans or loads that differ by span use mechanical/G-3603.",
            "Plastic redistribution of moments is not applied.",
            "Deflection is found by sampling and uses the same pattern search.",
        ),
        sources=(MECHANICS,),
        related=("mechanical/G-3603", "mechanical/G-3601"),
        formula=_formula,
    )
)
