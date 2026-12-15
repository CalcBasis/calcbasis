"""mechanical/P-313 — loss coefficients of tees and wyes with dividing or combining flow (Crane form)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/P-313"
PATTERNS = ("converging", "diverging")

CRANE_TEES = Source(
    title="Crane Co., Flow of Fluids Through Valves, Fittings, and Pipe, Technical Paper No. 410 (2009): "
    "resistance of tees and wyes with converging and diverging flow",
    license_status="method_cited",
    note="Loss coefficients of the branch and run paths as functions of the branch flow fraction, the "
    "branch-to-run area ratio and the branch angle, all referred to the velocity in the combined leg. Crane "
    "TP-410 was not read for this entry: the formulas and constants were taken from the fluids library (MIT "
    "licence, C. Bell), which cites the 2009 edition and its errata and reproduces its examples 7-35 and 7-36. "
    "Three choices differ from fluids and are ours: the angle term is 2·cos θ exactly (the tabulated factors "
    "1.74, 1.41, 1.0, 0 are 2·cos θ rounded); angles between 60° and 90° are refused rather than switched at "
    "75°; and for a 90° diverging branch the constant H changes at the same area ratio (β² = 2/3) as G.",
    url="https://github.com/CalebBell/fluids/blob/master/fluids/fittings.py",
)


def converging(q: float, beta2: float, angle: float) -> tuple[float, float]:
    """K of the branch and run paths for combining flow; q is branch flow over combined flow."""
    f = 2.0 * math.cos(math.radians(angle))
    if beta2 <= 0.35:
        c = 1.0
    elif q <= 0.4:
        c = 0.9 * (1.0 - q)
    else:
        c = 0.55
    k_branch = c * (1.0 + (q / beta2) ** 2 - 2.0 * (1.0 - q) ** 2 - f / beta2 * q * q)
    if angle == 90.0:
        k_run = 1.55 * q - q * q
    else:
        k_run = 1.0 - (1.0 - q) ** 2 - f / beta2 * q * q
    return k_branch, k_run


def diverging(q: float, beta2: float, angle: float) -> tuple[float, float]:
    """K of the branch and run paths for dividing flow; q is branch flow over combined flow."""
    if angle == 90.0:
        if beta2 <= 2.0 / 3.0:
            g, h, j = 1.0, 1.0, 2.0
        else:
            g, h, j = 1.0 + 0.3 * q * q, 0.3, 0.0
    else:
        h, j = 1.0, 2.0
        if beta2 <= 0.35:
            g = 1.1 - 0.7 * q if q <= 0.4 else 0.85
        else:
            g = 1.0 - 0.6 * q if q <= 0.6 else 0.6
    k_branch = g * (1.0 + h * (q / beta2) ** 2 - j * (q / beta2) * math.cos(math.radians(angle)))
    if beta2 <= 0.4:
        m = 0.4
    elif q <= 0.5:
        m = 2.0 * (2.0 * q - 1.0)
    else:
        m = 0.3 * (2.0 * q - 1.0)
    return k_branch, m * q * q


def _formula(v, ctx):
    d_run, d_branch, angle = v["run_diameter"], v["branch_diameter"], v["branch_angle"]
    if d_branch > d_run:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the branch ({d_branch:g} mm) is larger than the run "
            f"({d_run:g} mm). No result is returned.",
            hint="The run is the straight-through pipe; swap the diameters if they were entered the other way.",
        )
    if angle != 90.0 and not 30.0 <= angle <= 60.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID} does not apply to these inputs: the method covers 90° tees and wyes of 30° to 60°, "
            f"not {angle:g}°. No result is returned.",
            hint="Use the nearer of 60° and 90° as a bound, or data for the actual fitting.",
        )
    q_branch, q_run = v["branch_flow"], v["run_flow"]
    q_comb = q_branch + q_run
    q = q_branch / q_comb
    beta2 = (d_branch / d_run) ** 2
    k_branch, k_run = (converging if v["flow_pattern"] == "converging" else diverging)(q, beta2, angle)
    velocity = q_comb / 3600.0 / (math.pi / 4.0 * (d_run * 1e-3) ** 2)
    out = {
        "branch_loss_coefficient": k_branch,
        "run_loss_coefficient": k_run,
        "branch_flow_fraction": q,
        "area_ratio": beta2,
        "combined_velocity": velocity,
    }
    if v["density"] is not None:
        dynamic = 0.5 * v["density"] * velocity**2 / 1e3
        out["branch_pressure_loss"] = k_branch * dynamic
        out["run_pressure_loss"] = k_run * dynamic
    if k_branch < 0.0 or k_run < 0.0:
        ctx.warn(
            "negative_coefficient",
            "A loss coefficient is negative: that stream gains mechanical energy from the other one in the "
            "junction. This is physical for the slower stream; the two streams together still lose energy.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Tee and wye losses with dividing or combining flow",
        version="1.0.0",
        summary=(
            "Loss coefficients of the branch path and the run path of a 90° tee or a 30° to 60° wye when the "
            "flow divides or combines, from the flow split and the branch-to-run diameter ratio. Both "
            "coefficients refer to the velocity in the leg that carries the combined flow."
        ),
        keywords=(
            "tee loss coefficient flow split",
            "dividing tee",
            "combining tee",
            "wye junction pressure loss",
            "branch run K",
            "三通阻力系数",
            "分流三通",
            "合流三通",
        ),
        inputs=(
            Param(
                "flow_pattern",
                "converging: branch and run streams join into the combined leg. diverging: the combined stream "
                "splits into branch and run. No default.",
                kind="choice",
                choices=PATTERNS,
            ),
            Param(
                "run_diameter",
                "Inside diameter of the straight-through run; the combined leg has the same bore.",
                unit="mm",
                symbol="d_run",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "branch_diameter",
                "Inside diameter of the branch, not larger than the run.",
                unit="mm",
                symbol="d_br",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "branch_flow",
                "Volumetric flow in the branch.",
                unit="m**3/h",
                symbol="Q_br",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "run_flow",
                "Volumetric flow in the straight leg that does not carry the combined flow.",
                unit="m**3/h",
                symbol="Q_run",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "branch_angle",
                "Angle between the branch and the run: 90° for a tee, 30° to 60° for a wye (lateral).",
                unit="degree",
                symbol="θ",
                default=90.0,
                default_reason="a tee, by far the most common junction; a wye must be stated",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=90.0,
            ),
            Param(
                "density",
                "Fluid density, to get the pressure losses. Optional.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output(
                "branch_loss_coefficient",
                "Loss coefficient between the branch and the combined leg, on the combined-leg velocity.",
                "1",
                "K_br",
            ),
            Output(
                "run_loss_coefficient",
                "Loss coefficient between the run and the combined leg, on the combined-leg velocity.",
                "1",
                "K_run",
            ),
            Output(
                "branch_pressure_loss",
                "Total-pressure loss on the branch path, when a density is given.",
                "kPa",
                "Δp_br",
            ),
            Output(
                "run_pressure_loss", "Total-pressure loss on the run path, when a density is given.", "kPa", "Δp_run"
            ),
            Output("combined_velocity", "Velocity in the leg carrying the combined flow.", "m/s", "v_c"),
            Output("branch_flow_fraction", "Branch flow over combined flow.", "1", "q", intermediate=True),
            Output("area_ratio", "Branch area over run area, (d_br/d_run)².", "1", "β²", intermediate=True),
        ),
        formulas=(
            "q = Q_br/(Q_br + Q_run);  β² = (d_br/d_run)²",
            "converging: K_br = C·[1 + (q/β²)² − 2·(1 − q)² − 2·cos θ·q²/β²]",
            "converging: K_run = 1.55·q − q² (90°);  K_run = 1 − (1 − q)² − 2·cos θ·q²/β² (wye)",
            "diverging: K_br = G·[1 + H·(q/β²)² − J·(q/β²)·cos θ]",
            "diverging: K_run = M·q²",
            "Δp = K·ρ·v_c²/2",
        ),
        assumptions=(
            "Run and combined legs have the same bore; the branch is the same size or smaller.",
            "Fully turbulent flow; sharp-edged junction of standard proportions.",
            "The coefficients give the loss of total pressure (static plus velocity pressure) along each path.",
        ),
        limitations=(
            "Covers 90° tees and wyes of 30° to 60° only; no data between 60° and 90°.",
            "C: 1 for β² ≤ 0.35, else 0.9·(1 − q) for q ≤ 0.4 and 0.55 above. G, H, J and M step with β² and q "
            "in the same way, so the coefficients jump slightly at those thresholds.",
            "Not for flow entering through both run ends or leaving through both (bullhead tees), nor for "
            "laminar flow.",
            "When one flow is zero use the fixed fitting values of mechanical/P-309 or P-310.",
        ),
        sources=(CRANE_TEES,),
        related=("mechanical/P-309", "mechanical/P-310", "mechanical/P-312", "mechanical/P-320"),
        formula=_formula,
    )
)
