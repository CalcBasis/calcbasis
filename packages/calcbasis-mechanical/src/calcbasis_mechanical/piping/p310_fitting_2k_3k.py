"""mechanical/P-310 — fitting resistance by the Hooper 2-K and Darby 3-K methods."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from .p128_fitting_resistance_data import DARBY, FITTINGS, HOOPER

CALC_ID = "mechanical/P-310"
METHODS = ("hooper_2k", "darby_3k")


def _formula(v, ctx):
    method, fitting, re = v["method"], v["fitting"], v["reynolds_number"]
    custom = [v["k1"], v["k_inf"], v["kd"]]
    out = {}
    if method == "hooper_2k":
        if fitting is not None:
            pair = FITTINGS[fitting][1]
            if pair is None:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: no Hooper 2-K coefficients are held for {fitting}. No result is returned.",
                    hint="Use method darby_3k, or give k1 and k_inf yourself.",
                )
            k1, k_inf = pair
        elif custom[0] is not None and custom[1] is not None:
            k1, k_inf = custom[0], custom[1]
        else:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give fitting, or both k1 and k_inf.",
                hint="For example fitting elbow_90_welded_r1d.",
            )
        if v["inside_diameter"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the 2-K method needs inside_diameter.",
                hint="Add inside_diameter, for example 102.26 mm.",
            )
        d_in = v["inside_diameter"] / 25.4
        size_term = k_inf * (1.0 + 1.0 / d_in)
    else:
        if fitting is not None:
            triple = FITTINGS[fitting][2]
            if triple is None:
                raise CalcError(
                    "out_of_scope",
                    f"{CALC_ID}: no Darby 3-K coefficients are held for {fitting}. No result is returned.",
                    hint="Use method hooper_2k, or give k1, k_inf and kd yourself.",
                )
            k1, k_inf, kd = triple
        elif None not in custom:
            k1, k_inf, kd = custom
        else:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: give fitting, or all of k1, k_inf and kd.",
                hint="For example fitting elbow_90_welded_r1d.",
            )
        if v["nominal_size"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the 3-K method needs nominal_size, the nominal pipe size in inches.",
                hint="Add nominal_size, for example 4 for NPS 4 (DN 100).",
            )
        size_term = k_inf * (1.0 + kd / v["nominal_size"] ** 0.3)
        out["kd_used"] = kd
    if fitting is not None and any(c is not None for c in custom):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give either fitting or your own coefficients, not both.",
            hint="Remove k1, k_inf and kd, or remove fitting.",
        )
    k_one = k1 / re + size_term
    out.update(
        k=k_one * v["quantity"],
        k_each=k_one,
        reynolds_term=k1 / re,
        size_term=size_term,
        k1_used=k1,
        k_inf_used=k_inf,
    )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Fitting resistance coefficient: 2-K and 3-K methods",
        version="1.0.0",
        summary=(
            "Resistance coefficient K of a fitting or fully open valve by the Hooper 2-K method, "
            "K = K1/Re + K∞·(1 + 1/d), or the Darby 3-K method, K = K1/Re + Ki·(1 + Kd/Dn^0.3). Both add a "
            "Reynolds-number term, so they hold in laminar and viscous flow where a constant K does not; the "
            "3-K method also scales better to large sizes. Name a fitting to look the coefficients up, or "
            "give your own."
        ),
        keywords=(
            "2-K method",
            "3-K method",
            "Hooper",
            "Darby",
            "fitting loss laminar flow",
            "K factor Reynolds number",
            "viscous flow fittings",
            "二K法",
            "三K法",
            "管件阻力",
            "局部阻力系数",
        ),
        inputs=(
            Param(
                "method",
                "hooper_2k or darby_3k. No default: the two use different coefficients and size measures.",
                kind="choice",
                choices=METHODS,
            ),
            Param(
                "reynolds_number",
                "Reynolds number in the pipe the fitting is in (mechanical/P-301).",
                symbol="Re",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "fitting",
                "Fitting or fully open valve, to look up its coefficients (mechanical/P-128). Leave out to "
                "give your own coefficients.",
                kind="choice",
                choices=tuple(FITTINGS),
                required=False,
            ),
            Param(
                "inside_diameter",
                "Inside diameter of the pipe. Needed for hooper_2k.",
                unit="mm",
                symbol="d",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "nominal_size",
                "Nominal pipe size in inches (4 for NPS 4, DN 100). Needed for darby_3k; a number, not a length.",
                symbol="D_n",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.25,
                soft_max=48.0,
                range_reason="the 3-K coefficients were fitted to data from about NPS 1/4 to NPS 24 and scale "
                "plausibly somewhat beyond.",
            ),
            Param("k1", "Own coefficient K1 (both methods).", symbol="K_1", required=False, hard_min=0.0),
            Param(
                "k_inf",
                "Own coefficient K∞ (2-K) or Ki (3-K).",
                symbol="K_i",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "kd",
                "Own coefficient Kd (3-K only), for the nominal size in inches.",
                symbol="K_d",
                required=False,
                hard_min=0.0,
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
            Output("k_each", "Resistance coefficient of one fitting.", "1", intermediate=True),
            Output("reynolds_term", "K1/Re, the part that matters in laminar flow.", "1", intermediate=True),
            Output("size_term", "The size-dependent part, K at high Reynolds number.", "1", intermediate=True),
            Output("k1_used", "K1 used.", "1", intermediate=True),
            Output("k_inf_used", "K∞ or Ki used.", "1", intermediate=True),
            Output("kd_used", "Kd used (3-K).", "1", intermediate=True),
        ),
        formulas=(
            "K = N·(K_1/Re + K_i·(1 + 1/d_in))  (hooper_2k, d_in = d/25.4 mm)",
            "K = N·(K_1/Re + K_i·(1 + K_d/D_n^0.3))  (darby_3k, D_n in inches)",
        ),
        assumptions=(
            "Newtonian fluid; standard fittings; valves fully open and full bore.",
            "The 2-K method uses the inside diameter in inches, the 3-K method the nominal size in inches.",
        ),
        limitations=(
            "Coefficients are representative; real valves differ by maker.",
            "Not for tees with divided flow, reducers, entrances or exits (mechanical/P-311).",
            "The coefficient data were taken from secondary tabulations (see mechanical/P-128).",
        ),
        sources=(HOOPER, DARBY),
        related=("mechanical/P-128", "mechanical/P-309", "mechanical/P-320"),
        formula=_formula,
    )
)
