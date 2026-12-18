"""mechanical/G-2504 — effective length of frame columns by Wood's method (distribution factors)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2504"

WOOD = Source(
    title="R. H. Wood, Effective lengths of columns in multi-storey buildings, The Structural Engineer, 1974; "
    "as used in ENV 1993-1-1:1992 annex E, BS 5950-1 annex E and SCI/Access Steel NCCI SN008",
    license_status="method_cited",
    note="Distribution factors η = (K_c + K_1)/(K_c + K_1 + K_11 + K_12) at each end, 0 for a fixed end and 1 "
    "for a pinned end. Non-sway: l/L = 0.5 + 0.14·(η_1 + η_2) + 0.055·(η_1 + η_2)². Sway: "
    "l/L = √[(1 − 0.2·(η_1 + η_2) − 0.12·η_1·η_2)/(1 − 0.8·(η_1 + η_2) + 0.6·η_1·η_2)]. Method cited; the "
    "two fitted expressions are written from memory of ENV 1993-1-1 annex E.",
)

MODES = ("non_sway", "sway")


def length_ratio(mode, eta_1, eta_2):
    """l/L by the fitted expressions of ENV 1993-1-1 annex E."""
    total, product = eta_1 + eta_2, eta_1 * eta_2
    if mode == "non_sway":
        return 0.5 + 0.14 * total + 0.055 * total**2
    if mode != "sway":
        raise CalcError("invalid_value", f"Unknown mode {mode!r}.", hint="Use 'non_sway' or 'sway'.")
    denominator = 1.0 - 0.8 * total + 0.6 * product
    if denominator <= 1e-9:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: a sway column pinned at both ends is a mechanism and "
            "has no finite effective length. No result is returned.",
            hint="At least one end needs rotational restraint in a sway frame.",
        )
    return math.sqrt((1.0 - 0.2 * total - 0.12 * product) / denominator)


def _formula(v, ctx):
    ratio = length_ratio(v["mode"], v["eta_top"], v["eta_bottom"])
    out = {"length_ratio": ratio}
    if v["length"] is not None:
        out["effective_length"] = ratio * v["length"]
    if v["mode"] == "sway" and ratio > 3.0:
        ctx.warn(
            "very_flexible_restraint",
            f"l/L = {ratio:.2f}: the column has very little rotational restraint for a sway frame.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length of frame columns by Wood's method",
        version="1.0.0",
        summary=(
            "Buckling length ratio l/L of a column in a continuous frame from the distribution factors η at "
            "its two ends, for the non-sway and the sway mode, by Wood's method as given in ENV 1993-1-1 "
            "annex E and BS 5950. η is the share of the joint stiffness that belongs to the columns: 0 for a "
            "fixed end, 1 for a pinned end."
        ),
        keywords=(
            "Wood method",
            "effective length",
            "buckling length",
            "distribution factor",
            "sway frame",
            "non-sway frame",
            "annex E",
            "column in frame",
            "欧标",
            "计算长度",
            "框架柱",
            "分配系数",
            "有侧移与无侧移",
        ),
        inputs=(
            Param("mode", "non_sway (braced) or sway buckling mode.", kind="choice", choices=MODES),
            Param(
                "eta_top",
                "Distribution factor at the top: (K_c + K_1)/(K_c + K_1 + K_11 + K_12), with K = I/L of the "
                "column, the column above and the two beams.",
                unit="1",
                symbol="η_1",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "eta_bottom",
                "Distribution factor at the bottom; 0 for a fixed base, 1 for a pinned base.",
                unit="1",
                symbol="η_2",
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "length",
                "System length of the column. Optional.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("length_ratio", "Buckling length over system length.", "1", "l/L"),
            Output("effective_length", "Buckling length, when L is given.", "m", "l"),
        ),
        formulas=(
            "η = (K_c + K_1)/(K_c + K_1 + K_11 + K_12)",
            "non-sway: l/L = 0.5 + 0.14·(η_1 + η_2) + 0.055·(η_1 + η_2)²",
            "sway: l/L = √[(1 − 0.2·(η_1 + η_2) − 0.12·η_1·η_2)/(1 − 0.8·(η_1 + η_2) + 0.6·η_1·η_2)]",
        ),
        assumptions=(
            "Beam stiffness K is the effective value for its far-end condition and mode: for example 0.5·I/L "
            "in the non-sway mode and 1.5·I/L in the sway mode for a beam fixed to columns at both ends, as "
            "the references tabulate.",
            "Beams carry no significant axial force.",
        ),
        limitations=(
            "The expressions are fits to Wood's charts and can differ from them by a few per cent.",
            "EN 1993-1-1:2005 no longer contains the method; it is non-contradictory complementary information.",
        ),
        sources=(WOOD,),
        related=("mechanical/G-2502", "mechanical/G-2201", "mechanical/G-4305"),
        formula=_formula,
    )
)
