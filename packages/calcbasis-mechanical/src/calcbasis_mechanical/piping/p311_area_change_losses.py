"""mechanical/P-311 — losses at enlargements, contractions, pipe entrances and exits."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-311"
KINDS = (
    "sudden_enlargement",
    "sudden_contraction",
    "gradual_enlargement",
    "gradual_contraction",
    "entrance_sharp_flush",
    "entrance_inward_projecting",
    "entrance_well_rounded",
    "exit",
)
FIXED = {
    "entrance_sharp_flush": 0.5,
    "entrance_inward_projecting": 0.78,
    "entrance_well_rounded": 0.04,
    "exit": 1.0,
}

BORDA_CARNOT = Source(
    title="Borda-Carnot loss at a sudden enlargement, K = (1 − β²)² on the upstream velocity",
    license_status="public_domain",
    note="Momentum balance across the enlargement; in every fluid mechanics text. An exit into a large vessel "
    "is the limit β → 0, K = 1.",
)
CRANE = Source(
    title="Crane Co., Flow of Fluids Through Valves, Fittings, and Pipe, Technical Paper No. 410",
    license_status="method_cited",
    note="Sudden contraction K = 0.5·(1 − β²); gradual contraction 0.8·sin(θ/2)·(1 − β²) up to an included "
    "angle of 45° and 0.5·√sin(θ/2)·(1 − β²) above; gradual enlargement 2.6·sin(θ/2)·(1 − β²)² up to 45° and "
    "(1 − β²)² above; all on the velocity in the smaller pipe. Pipe entrance: 0.5 sharp-edged flush, 0.78 "
    "projecting inward, 0.04 well rounded (r/d ≥ 0.15); exit 1.0. Entered from memory of the paper and "
    "compared with the same formulas in the MIT-licensed fluids library; not re-read against the paper.",
)


def _formula(v, ctx):
    kind = v["kind"]
    d1, d2, angle = v["small_diameter"], v["large_diameter"], v["included_angle"]
    out = {}
    if kind in FIXED:
        k = FIXED[kind]
        if d1 is not None or d2 is not None or angle is not None:
            ctx.warn("inputs_ignored", f"The diameters and angle are not used for {kind}; K is a fixed value.")
        out["k_small"] = k
        return out
    if d1 is None or d2 is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: {kind} needs small_diameter and large_diameter.",
            hint="For example small_diameter 52.5 mm and large_diameter 102.26 mm.",
        )
    if d1 >= d2:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: small_diameter ({d1:g} mm) must be smaller than "
            f"large_diameter ({d2:g} mm). No result is returned.",
            hint="Swap the two diameters; the direction of flow is set by kind, not by their order.",
        )
    beta2 = (d1 / d2) ** 2
    if kind.startswith("gradual"):
        if angle is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: {kind} needs included_angle, the full cone angle.",
                hint="For a concentric reducer of length L: included_angle = 2·atan((d2 − d1)/(2·L)).",
            )
        s = math.sin(math.radians(angle) / 2.0)
        if kind == "gradual_contraction":
            k = 0.8 * s * (1.0 - beta2) if angle <= 45.0 else 0.5 * math.sqrt(s) * (1.0 - beta2)
        else:
            k = 2.6 * s * (1.0 - beta2) ** 2 if angle <= 45.0 else (1.0 - beta2) ** 2
    else:
        if angle is not None:
            ctx.warn("inputs_ignored", f"included_angle is not used for {kind}.")
        k = 0.5 * (1.0 - beta2) if kind == "sudden_contraction" else (1.0 - beta2) ** 2
    out["k_small"] = k
    out["k_large"] = k / beta2**2
    out["diameter_ratio"] = math.sqrt(beta2)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Enlargement, contraction, entrance and exit losses",
        version="1.0.0",
        summary=(
            "Resistance coefficient K of a change of pipe size or of a pipe end: sudden and gradual "
            "enlargements and contractions from the diameter ratio and cone angle, and fixed values for a "
            "pipe entrance (sharp, inward-projecting, well rounded) and exit. K is returned on the velocity in "
            "the smaller pipe and, for size changes, also on the velocity in the larger pipe, so that it can be "
            "added to the right ΣK in mechanical/P-320."
        ),
        keywords=(
            "sudden expansion loss",
            "sudden contraction loss",
            "reducer pressure drop",
            "diffuser loss",
            "entrance loss",
            "exit loss",
            "Borda-Carnot",
            "突扩",
            "突缩",
            "渐扩",
            "渐缩",
            "异径管阻力",
            "入口损失",
            "出口损失",
        ),
        inputs=(
            Param(
                "kind",
                "What the flow passes: an enlargement or contraction (sudden or gradual), a pipe entrance from "
                "a vessel, or an exit into a vessel.",
                kind="choice",
                choices=KINDS,
            ),
            Param(
                "small_diameter",
                "Inside diameter of the smaller pipe. Needed for enlargements and contractions.",
                unit="mm",
                symbol="d_1",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "large_diameter",
                "Inside diameter of the larger pipe. Needed for enlargements and contractions.",
                unit="mm",
                symbol="d_2",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "included_angle",
                "Full cone angle of a gradual enlargement or contraction (twice the half angle); 180° is a "
                "sudden change.",
                unit="deg",
                symbol="θ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=180.0,
            ),
        ),
        outputs=(
            Output(
                "k_small", "K on the velocity in the smaller pipe (or the pipe, for entrance and exit).", "1", "K_1"
            ),
            Output("k_large", "The same loss as a K on the velocity in the larger pipe, K_1/β⁴.", "1", "K_2"),
            Output("diameter_ratio", "β = d_1/d_2.", "1", "β", intermediate=True),
        ),
        formulas=(
            "β = d_1/d_2",
            "K_1 = (1 − β²)²  (sudden enlargement; gradual with θ > 45°)",
            "K_1 = 2.6·sin(θ/2)·(1 − β²)²  (gradual enlargement, θ ≤ 45°)",
            "K_1 = 0.5·(1 − β²)  (sudden contraction)",
            "K_1 = 0.8·sin(θ/2)·(1 − β²)  (gradual contraction, θ ≤ 45°)",
            "K_1 = 0.5·√sin(θ/2)·(1 − β²)  (gradual contraction, θ > 45°)",
            "K_2 = K_1/β⁴",
            "K = 0.5 (sharp flush entrance), 0.78 (inward projecting), 0.04 (well rounded), 1.0 (exit)",
        ),
        assumptions=(
            "Turbulent flow with a developed velocity profile approaching the change.",
            "K covers the irreversible loss only. The reversible pressure change from the change of velocity "
            "(Bernoulli) is separate and must be added when the static pressures at the two sizes are compared.",
        ),
        limitations=(
            "The formulas are simple fits; diffuser losses in particular depend on inlet conditions and length.",
            "Not for laminar flow, where these losses are larger and depend on the Reynolds number.",
            "A rounded entrance with r/d below 0.15 lies between 0.04 and 0.5; intermediate values are not given here.",
        ),
        sources=(BORDA_CARNOT, CRANE),
        related=("mechanical/P-309", "mechanical/P-320", "mechanical/P-302"),
        formula=_formula,
    )
)
