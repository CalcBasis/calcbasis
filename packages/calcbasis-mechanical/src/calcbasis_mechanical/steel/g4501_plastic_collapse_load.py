"""mechanical/G-4501 — plastic collapse load of beams and continuous-beam spans by the mechanism method."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-4501"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

PLASTIC = Source(
    title="Plastic analysis of beams by the mechanism (kinematic) method (Neal, The Plastic Methods of "
    "Structural Analysis; Horne, Plastic Theory of Structures)",
    license_status="public_domain",
    note="Virtual work on a beam mechanism with plastic hinges at the supports and in the span. For a uniform "
    "load on a span with one continuous end the span hinge forms at (√2 − 1)·L = 0.414·L from the simple end "
    "and w_c = (6 + 4·√2)·M_p/L² = 11.66·M_p/L².",
)

# support condition -> (uniform coefficient on M_p/L², midspan point coefficient on M_p/L, hinges)
CASES = {
    "simple": (8.0, 4.0, 1),
    "one_end_continuous": (6.0 + 4.0 * math.sqrt(2.0), 6.0, 2),
    "both_ends_continuous": (16.0, 8.0, 3),
}


def collapse_coefficients(support):
    """Coefficients of M_p/L² (uniform load) and M_p/L (midspan point load) at collapse."""
    if support not in CASES:
        raise CalcError("invalid_value", f"Unknown support {support!r}.", hint="Use one of: " + ", ".join(CASES) + ".")
    return CASES[support]


def _formula(v, ctx):
    uniform, point, hinges = collapse_coefficients(v["support"])
    mp, span = v["plastic_moment"], v["span"]
    out = {
        "collapse_uniform_load": uniform * mp / span**2,
        "collapse_point_load": point * mp / span,
        "uniform_coefficient": uniform,
        "point_coefficient": point,
        "hinge_count": float(hinges),
    }
    if v["support"] == "one_end_continuous":
        out["span_hinge_position"] = (math.sqrt(2.0) - 1.0) * span
    else:
        out["span_hinge_position"] = span / 2.0
    if v["uniform_load"] is not None:
        out["load_factor"] = out["collapse_uniform_load"] / v["uniform_load"]
        if out["load_factor"] < 1.0 - 1e-9:
            ctx.warn(
                "collapse_load_exceeded",
                f"The applied load is above the collapse load (load factor {out['load_factor']:.2f}).",
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Plastic collapse load of beams and continuous-beam spans",
        version="1.0.0",
        summary=(
            "Load at which a beam span turns into a mechanism of plastic hinges, by the mechanism method. "
            "Covers a simple span, an end span of a continuous beam (one end continuous) and an interior span "
            "or fixed-ended beam, under a uniform load or a point load at midspan. For a uniform load the "
            "coefficients of M_p/L² are 8, 11.66 and 16."
        ),
        keywords=(
            "plastic collapse load",
            "mechanism method",
            "plastic hinge",
            "plastic analysis",
            "continuous beam plastic design",
            "11.66 Mp/L2",
            "16 Mp/L2",
            "limit load",
            "塑性极限荷载",
            "机构法",
            "塑性铰",
            "连续梁塑性设计",
            "极限分析",
        ),
        inputs=(
            Param(
                "support",
                "simple: both ends free to rotate; one_end_continuous: end span of a continuous beam, or a "
                "propped cantilever; both_ends_continuous: interior span, or fixed at both ends.",
                kind="choice",
                choices=tuple(CASES),
            ),
            Param(
                "plastic_moment",
                "Plastic moment of the section (design value), the same along the beam.",
                unit="kN*m",
                symbol="M_p",
                **_POS,
            ),
            Param("span", "Span.", unit="m", symbol="L", **_POS),
            Param(
                "uniform_load",
                "Applied factored uniform load, to get the load factor against collapse. Optional.",
                unit="kN/m",
                symbol="w",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("collapse_uniform_load", "Uniform load that causes collapse.", "kN/m", "w_c"),
            Output("collapse_point_load", "Point load at midspan that causes collapse (acting alone).", "kN", "P_c"),
            Output("load_factor", "w_c/w, when the applied load is given.", "1"),
            Output(
                "span_hinge_position",
                "Position of the span hinge under uniform load, from the simple (or left) end.",
                "m",
                intermediate=True,
            ),
            Output("uniform_coefficient", "w_c·L²/M_p.", "1", intermediate=True),
            Output("point_coefficient", "P_c·L/M_p.", "1", intermediate=True),
            Output("hinge_count", "Number of plastic hinges in the mechanism.", "1", intermediate=True),
        ),
        formulas=(
            "simple span: w_c = 8·M_p/L²,   P_c = 4·M_p/L",
            "one end continuous: w_c = (6 + 4·√2)·M_p/L² = 11.66·M_p/L²,   P_c = 6·M_p/L",
            "both ends continuous: w_c = 16·M_p/L²,   P_c = 8·M_p/L",
        ),
        assumptions=(
            "The section is compact enough (class 1, or plastic design section) and braced well enough to form and rotate at plastic hinges.",
            "The same M_p applies at the supports and in the span, and the adjacent spans can supply the support moment.",
        ),
        limitations=(
            "Uniform load and point load are separate cases; they are not combined.",
            "Shear, axial force and deflection at working load are not checked.",
        ),
        sources=(PLASTIC,),
        related=("mechanical/G-3602", "mechanical/G-3601", "mechanical/G-3101"),
        formula=_formula,
    )
)
