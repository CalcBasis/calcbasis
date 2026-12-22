"""mechanical/L-2012 — internal pressure coefficient and large volume reduction, ASCE 7-02 6.5.11.1."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import FT, asce7_02, warn_edition

CALC_ID = "mechanical/L-2012"

COEFFICIENT = {"open": 0.0, "partially_enclosed": 0.55, "enclosed": 0.18}  # Figure 6-5


def reduction(volume, openings):
    """Eq. 6-16, ft³ and ft²."""
    return min(1.0, 0.5 * (1.0 + (1.0 + volume / (22800.0 * openings)) ** -0.5))


def _formula(v, ctx):
    warn_edition(ctx)
    gcpi, ri = COEFFICIENT[v["enclosure"]], 1.0
    volume, openings = v["volume"], v["openings"]
    if (volume is None) != (openings is None):
        raise CalcError(
            "missing_input", f"{CALC_ID}: the reduction needs both volume and openings.", hint="Give both, or neither."
        )
    if volume is not None:
        if v["enclosure"] == "partially_enclosed":
            ri = reduction(volume / FT**3, openings / FT**2)
        else:
            ctx.warn("no_reduction", "The large volume reduction applies to partially enclosed buildings only.")
    out = {"internal_coefficient": ri * gcpi, "reduction_factor": ri}
    if v["velocity_pressure"] is not None:
        q = v["velocity_pressure"]
        out["internal_pressure"] = ri * gcpi * q
        out["internal_suction"] = -ri * gcpi * q
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Internal wind pressure and large volume reduction R_i (ASCE 7-02)",
        version="1.0.0",
        summary="Internal pressure coefficient GC_pi for enclosed, partially enclosed and open buildings to ASCE 7-02, reduced for a large unpartitioned volume, and the internal pressures.",
        keywords=(
            "ASCE 7-02",
            "internal pressure coefficient",
            "GCpi",
            "large volume reduction factor",
            "Ri",
            "partially enclosed",
            "美标风荷载",
            "内压系数",
            "大体积折减",
            "室内风压",
        ),
        inputs=(
            Param("enclosure", "Enclosure class (mechanical/L-2011).", kind="choice", choices=tuple(COEFFICIENT)),
            Param(
                "volume",
                "Partially enclosed: volume of the single unpartitioned space.",
                unit="m^3",
                symbol="V_i",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "openings",
                "Partially enclosed: total area of openings in walls and roof.",
                unit="m^2",
                symbol="A_og",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "velocity_pressure",
                "Velocity pressure for the internal pressure, q_h or q_z (mechanical/L-2007).",
                unit="kN/m^2",
                symbol="q_i",
                required=False,
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output(
                "internal_coefficient",
                "Internal pressure coefficient after the reduction, to use with both signs.",
                "1",
                "GC_pi",
            ),
            Output("reduction_factor", "Large volume reduction factor.", "1", "R_i"),
            Output("internal_pressure", "Internal pressure, acting towards the inner surfaces.", "kN/m^2", "p_i+"),
            Output("internal_suction", "Internal suction, acting away from the inner surfaces.", "kN/m^2", "p_i-"),
        ),
        formulas=(
            "GC_pi = 0 (open), ±0.55 R_i (partially enclosed), ±0.18 (enclosed)",
            "R_i = 0.5 (1 + 1/√(1 + V_i/(22800 A_og))) ≤ 1.0 (ft³, ft²)",
            "p_i = ±GC_pi q_i",
        ),
        assumptions=("The two signs are separate load cases and act on all inner surfaces at once.",),
        limitations=(
            "q_i is q_h, except that q_z at the highest opening may be used for positive internal pressure of partially enclosed buildings.",
            "This follows the 2002 edition; compare the rules of the edition your building code adopts.",
        ),
        sources=(
            asce7_02(
                "6.5.11.1, 6.5.11.1.1, Eq. 6-16, Figure 6-5, 6.5.12.2.1",
                "Internal pressure coefficients and the reduction for large volumes.",
            ),
        ),
        related=(
            "mechanical/L-2011",
            "mechanical/L-2007",
        ),
        formula=_formula,
    )
)
