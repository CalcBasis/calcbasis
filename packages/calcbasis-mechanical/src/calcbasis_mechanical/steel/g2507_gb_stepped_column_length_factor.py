"""mechanical/G-2507 — GB 50017 effective length of stepped columns of single-storey mill buildings."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-2507"

_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB_50017 = Source(
    title="GB 50017-2017, Standard for design of steel structures (钢结构设计标准)",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="8.3.3, expressions (8.3.3-4) to (8.3.3-6), Table 8.3.3; Annex E, E.0.3 to E.0.6 with the notes to "
    "Tables E.0.3 to E.0.6",
    note="Stepped columns fixed at the base. The effective length factor of the bottom segment is the value of "
    "Annex E times the reduction factor of Table 8.3.3 (0.9, 0.8 or 0.7 by building type), and the segments "
    "above use that factor divided by η_1 or η_2. The notes to Tables E.0.3 to E.0.6 give the buckling "
    "equations the tabulated values were computed from; these are solved here, so the tables themselves are "
    "not stored. Method cited; text and tables not reproduced. Checked against a public online copy of the "
    "text of GB 50017-2017 on 2026-12-19.",
)

# building -> reduction factor of Table 8.3.3
REDUCTIONS = {
    "single_span_up_to_6_columns": 0.9,
    "single_span_other_roof_unbraced": 0.9,
    "single_span_other_roof_braced": 0.8,
    "single_span_large_panel_roof": 0.8,
    "multi_span_other_roof_unbraced": 0.8,
    "multi_span_other_roof_braced": 0.7,
    "multi_span_large_panel_roof": 0.7,
}
TOPS = ("free", "no_rotation")


def _first_root(fn) -> float:
    """Smallest positive x at which fn changes sign; fn has no poles."""
    step, x_0 = 1e-3, 1e-6
    sign = fn(x_0) > 0.0
    x = x_0
    while x < 200.0:
        nxt = x + step
        if (fn(nxt) > 0.0) != sign:
            lo, hi = x, nxt
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                if (fn(mid) > 0.0) == sign:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        x = nxt
    raise CalcError(
        "out_of_scope",
        "No buckling solution was found for these proportions.",
        hint="Check the heights, moments of inertia and axial forces of the segments.",
    )


def single_step_factor(top: str, k_1: float, eta_1: float) -> float:
    """μ of the lower segment of a single-stepped column: notes to Tables E.0.3 (free) and E.0.4 (no rotation).

    The equations are multiplied through by the cosines so that they have no poles.
    """
    sin, cos = math.sin, math.cos
    if top == "free":

        def fn(x):
            return eta_1 * k_1 * sin(x) * sin(eta_1 * x) - cos(x) * cos(eta_1 * x)
    else:

        def fn(x):
            return sin(eta_1 * x) * cos(x) + eta_1 * k_1 * sin(x) * cos(eta_1 * x)

    return math.pi / _first_root(fn)


def double_step_factor(top: str, k_1: float, k_2: float, eta_1: float, eta_2: float) -> float:
    """μ of the bottom segment of a double-stepped column: notes to Tables E.0.5 (free) and E.0.6 (no rotation)."""
    sin, cos = math.sin, math.cos
    ratio = eta_1 * k_1 / (eta_2 * k_2)
    if top == "free":

        def fn(x):
            a, b = eta_1 * x, eta_2 * x
            return (
                ratio * sin(a) * sin(b) * cos(x)
                + eta_1 * k_1 * sin(a) * cos(b) * sin(x)
                + eta_2 * k_2 * sin(b) * sin(x) * cos(a)
                - cos(a) * cos(b) * cos(x)
            )
    else:

        def fn(x):
            a, b = eta_1 * x, eta_2 * x
            return (
                ratio * cos(a) * cos(b) * sin(x)
                + ratio / (eta_2 * k_2) * cos(a) * sin(b) * cos(x)
                + cos(b) * sin(a) * cos(x) / (eta_2 * k_2)
                - sin(a) * sin(b) * sin(x)
            )

    return math.pi / _first_root(fn)


def _formula(v, ctx):
    top = v["top"]
    h_u, h_l = v["height_upper"], v["height_lower"]
    i_u, i_l = v["inertia_upper"], v["inertia_lower"]
    n_u, n_l = v["force_upper"], v["force_lower"]
    middle = [v[n] for n in ("height_middle", "inertia_middle", "force_middle")]
    given = [m for m in middle if m is not None]
    if given and len(given) < 3:
        raise CalcError(
            "invalid_value",
            "A double-stepped column needs the height, moment of inertia and axial force of the middle segment.",
            hint="Enter height_middle, inertia_middle and force_middle together, or none for a single step.",
        )
    k_1 = i_u / i_l * h_l / h_u
    eta_1 = h_u / h_l * math.sqrt(n_u / n_l * i_l / i_u)
    out = {"stiffness_ratio_1": k_1, "eta_1": eta_1}
    if given:
        h_m, i_m, n_m = middle
        k_2 = i_m / i_l * h_l / h_m
        eta_2 = h_m / h_l * math.sqrt(n_m / n_l * i_l / i_m)
        table = double_step_factor(top, k_1, k_2, eta_1, eta_2)
        out.update(stiffness_ratio_2=k_2, eta_2=eta_2)
    else:
        table = single_step_factor(top, k_1, eta_1)
    reduction = REDUCTIONS[v["building"]]
    lower = reduction * table
    out.update(
        unreduced_factor=table,
        reduction_factor=reduction,
        lower_factor=lower,
        lower_length=lower * h_l,
        upper_factor=lower / eta_1,
        upper_length=lower / eta_1 * h_u,
    )
    if given:
        out["middle_factor"] = lower / eta_2
        out["middle_length"] = lower / eta_2 * h_m
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length of stepped columns (GB 50017)",
        version="1.0.0",
        summary=(
            "In-plane effective length factors of the segments of a single- or double-stepped column of a "
            "single-storey mill building, fixed at the base, per GB 50017 clause 8.3.3: the Annex E value for "
            "the bottom segment from the buckling equations behind Tables E.0.3 to E.0.6, the building "
            "reduction factor of Table 8.3.3, and the factors of the segments above."
        ),
        keywords=(
            "GB 50017 stepped column effective length",
            "crane column effective length factor",
            "single stepped column mill building",
            "double stepped column effective length",
            "阶形柱计算长度",
            "单阶柱计算长度系数",
            "双阶柱计算长度系数",
            "厂房柱计算长度折减系数",
        ),
        inputs=(
            Param(
                "top",
                "free: column top pinned to the roof girder (Tables E.0.3, E.0.5). no_rotation: top rigidly "
                "connected to a truss-type girder, free to translate but not to rotate (Tables E.0.4, E.0.6).",
                kind="choice",
                choices=TOPS,
            ),
            Param(
                "building",
                "Building type of Table 8.3.3: span count, number of columns in a row within a temperature "
                "section, roof type (large concrete panels or other), and whether both sides have continuous "
                "longitudinal horizontal roof bracing.",
                kind="choice",
                choices=tuple(REDUCTIONS),
            ),
            Param("height_upper", "Height of the upper segment.", unit="mm", symbol="H_u", **_POS),
            Param("height_lower", "Height of the bottom segment.", unit="mm", symbol="H_l", **_POS),
            Param("inertia_upper", "Moment of inertia of the upper segment.", unit="mm**4", symbol="I_u", **_POS),
            Param("inertia_lower", "Moment of inertia of the bottom segment.", unit="mm**4", symbol="I_l", **_POS),
            Param("force_upper", "Axial force in the upper segment.", unit="kN", symbol="N_u", **_POS),
            Param("force_lower", "Axial force in the bottom segment.", unit="kN", symbol="N_l", **_POS),
            Param(
                "height_middle",
                "Double-stepped column: height of the middle segment.",
                unit="mm",
                symbol="H_m",
                required=False,
                **_POS,
            ),
            Param(
                "inertia_middle",
                "Moment of inertia of the middle segment.",
                unit="mm**4",
                symbol="I_m",
                required=False,
                **_POS,
            ),
            Param(
                "force_middle", "Axial force in the middle segment.", unit="kN", symbol="N_m", required=False, **_POS
            ),
        ),
        outputs=(
            Output("lower_factor", "Effective length factor of the bottom segment, with the reduction.", "1", "μ_l"),
            Output("upper_factor", "Effective length factor of the upper segment, μ_l/η_1.", "1", "μ_u"),
            Output("middle_factor", "Effective length factor of the middle segment, μ_l/η_2.", "1", "μ_m"),
            Output("lower_length", "μ_l·H_l.", "mm", "H_0l"),
            Output("upper_length", "μ_u·H_u.", "mm", "H_0u"),
            Output("middle_length", "μ_m·H_m.", "mm", "H_0m"),
            Output("unreduced_factor", "Annex E value for the bottom segment.", "1", "μ_E", intermediate=True),
            Output("reduction_factor", "Reduction factor of Table 8.3.3.", "1", "ψ", intermediate=True),
            Output("stiffness_ratio_1", "K_1 = (I_u/I_l)·(H_l/H_u).", "1", "K_1", intermediate=True),
            Output("eta_1", "η_1 = (H_u/H_l)·√(N_u/N_l·I_l/I_u).", "1", "η_1", intermediate=True),
            Output("stiffness_ratio_2", "K_2 = (I_m/I_l)·(H_l/H_m).", "1", "K_2", intermediate=True),
            Output("eta_2", "η_2 = (H_m/H_l)·√(N_m/N_l·I_l/I_m).", "1", "η_2", intermediate=True),
        ),
        formulas=(
            "K_1 = (I_u/I_l)·(H_l/H_u), η_1 = (H_u/H_l)·√(N_u/N_l·I_l/I_u)",
            "single step, free top, x = π/μ_E: η_1·K_1·tan x·tan(η_1·x) − 1 = 0",
            "single step, top not rotating: tan(η_1·x) + η_1·K_1·tan x = 0",
            "K_2 = (I_m/I_l)·(H_l/H_m), η_2 = (H_m/H_l)·√(N_m/N_l·I_l/I_m), a = η_1·x, b = η_2·x",
            "double step, free top: (η_1·K_1/(η_2·K_2))·tan a·tan b + η_1·K_1·tan a·tan x + η_2·K_2·tan b·tan x − 1 = 0",
            "double step, top not rotating: (η_1·K_1/(η_2·K_2))·cot a·cot b + (η_1·K_1/(η_2·K_2)²)·cot a·cot x "
            "+ cot b·cot x/(η_2·K_2) − 1 = 0",
            "μ_l = ψ·μ_E, μ_u = μ_l/η_1, μ_m = μ_l/η_2",
        ),
        assumptions=(
            "Column base rigidly fixed; segments numbered in the standard from the top (1) to the bottom (2 or 3).",
            "The largest effective length factor (lowest buckling load) that satisfies the equation is used.",
        ),
        limitations=(
            "A single-stepped column rigidly connected to a solid-web girder, expression (8.3.3-2), is not "
            "covered; its factor lies between the two top conditions given here.",
            "Out of the plane of the frame the effective length is the distance between points of support.",
        ),
        sources=(GB_50017,),
        related=("mechanical/G-2503", "mechanical/G-8215", "mechanical/G-2302"),
        formula=_formula,
    )
)
