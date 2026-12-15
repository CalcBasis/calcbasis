"""mechanical/P-309 — fitting resistance by the K (Crane) and equivalent-length methods."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from .p128_fitting_resistance_data import CRANE, FITTINGS

CALC_ID = "mechanical/P-309"
STEEL_ROUGHNESS = 0.046  # mm, clean commercial steel (0.00015 ft), the pipe f_T refers to

COMPLETE_TURBULENCE = Source(
    title="Friction factor in the zone of complete turbulence (von Kármán rough-pipe law), "
    "f_T = 0.25/(log10(ε/(3.7·d)))²",
    license_status="method_cited",
    note="Crane TP-410 defines f_T as the friction factor of clean commercial steel pipe of the fitting's size "
    "in complete turbulence and tabulates it rounded by nominal size. Here it is computed from the rough-pipe "
    "law with ε = 0.046 mm, which agrees with the tabulated values to within about 0.002.",
)


def f_turbulent(d_mm: float) -> float:
    return 0.25 / math.log10(STEEL_ROUGHNESS / (3.7 * d_mm)) ** 2


def _formula(v, ctx):
    fitting, n = v["fitting"], v["l_over_d"]
    if (fitting is None) == (n is None):
        raise CalcError(
            "missing_input" if n is None else "invalid_value",
            f"{CALC_ID}: give either fitting (to look up its equivalent length) or l_over_d, "
            + ("neither was given." if n is None else "not both."),
            hint="For example fitting elbow_90_welded_r1d, or l_over_d 20.",
        )
    if n is None:
        n = FITTINGS[fitting][0]
        if n is None:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: no Crane equivalent length is held for {fitting}. No result is returned.",
                hint="Give l_over_d yourself, or use mechanical/P-310 (2-K or 3-K), which covers this fitting.",
            )
    d = v["inside_diameter"]
    ft = f_turbulent(d)
    k_one = n * ft
    count = v["quantity"]
    out = {
        "k": k_one * count,
        "k_each": k_one,
        "turbulent_friction_factor": ft,
        "l_over_d_used": n,
        "equivalent_length": n * d * 1.0e-3 * count,
    }
    if d < 10.0 or d > 650.0:
        ctx.warn(
            "outside_size_range",
            f"A bore of {d:g} mm is outside the DN 15 to DN 600 range that the Crane data cover.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fitting resistance coefficient: Crane K and equivalent length",
        version="1.0.0",
        summary=(
            "Resistance coefficient K of a fitting or fully open valve by the Crane method, K = n·f_T, where n "
            "is the equivalent length in pipe diameters and f_T the complete-turbulence friction factor of "
            "clean steel pipe of that size. Also returns the equivalent length n·d. Name a fitting to look n "
            "up, or give n. The result goes into mechanical/P-320 as part of ΣK."
        ),
        keywords=(
            "fitting K factor",
            "resistance coefficient",
            "equivalent length",
            "L/D method",
            "Crane K",
            "minor loss",
            "elbow pressure drop",
            "valve pressure drop",
            "局部阻力",
            "阻力系数",
            "当量长度法",
            "管件压降",
        ),
        inputs=(
            Param(
                "inside_diameter",
                "Inside diameter of the pipe the fitting is in.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fitting",
                "Fitting or fully open valve, to look up its equivalent length (mechanical/P-128). "
                "Give this or l_over_d.",
                kind="choice",
                choices=tuple(k for k, row in FITTINGS.items() if row[0] is not None),
                required=False,
            ),
            Param(
                "l_over_d",
                "Equivalent length in pipe diameters, n = L_e/d, instead of a named fitting.",
                symbol="n",
                required=False,
                hard_min=0.0,
                soft_max=1000.0,
                range_reason="published equivalent lengths run from 3 (ball valve) to several hundred (globe "
                "and lift check valves).",
            ),
            Param(
                "quantity",
                "Number of identical fittings.",
                symbol="N",
                default=1.0,
                default_reason="a single fitting",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("k", "Resistance coefficient of all N fittings, referred to the velocity in this pipe.", "1", "K"),
            Output("equivalent_length", "Equivalent length of straight pipe for all N fittings.", "m", "L_e"),
            Output("k_each", "Resistance coefficient of one fitting.", "1", intermediate=True),
            Output(
                "turbulent_friction_factor", "Complete-turbulence friction factor f_T.", "1", "f_T", intermediate=True
            ),
            Output("l_over_d_used", "Equivalent length in diameters used.", "1", intermediate=True),
        ),
        formulas=(
            "f_T = 0.25/(log10(ε/(3.7·d)))², ε = 0.046 mm",
            "K = N·n·f_T",
            "L_e = N·n·d",
        ),
        assumptions=(
            "Fully turbulent flow, so that K does not depend on the Reynolds number.",
            "f_T is for clean commercial steel whatever the actual pipe material, as in the Crane method.",
            "Valves fully open and full bore.",
        ),
        limitations=(
            "At low Reynolds number K rises; use mechanical/P-310 (2-K or 3-K) for laminar or viscous flow.",
            "The equivalent length gives the right loss only when used with a friction factor near f_T.",
            "f_T is computed, not read from the Crane table; the difference is at most about 0.002.",
        ),
        sources=(CRANE, COMPLETE_TURBULENCE),
        related=("mechanical/P-128", "mechanical/P-310", "mechanical/P-320"),
        formula=_formula,
    )
)
