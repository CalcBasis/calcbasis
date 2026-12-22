"""mechanical/M-1013 — process capability C_p, C_pk and share of parts out of tolerance."""

from __future__ import annotations

from statistics import NormalDist

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive

CALC_ID = "mechanical/M-1013"
NORMAL = Source(
    title="Process capability of a normally distributed size",
    license_status="own_derivation",
    note="C_p compares the tolerance with six standard deviations, C_pk the distance from the mean to the nearer limit with "
    "three. The share out of tolerance follows from the normal distribution.",
)


def _formula(v, ctx):
    low, high, mean, spread = v["lower_limit"], v["upper_limit"], v["mean"], v["standard_deviation"] / 1e3
    if low is None and high is None:
        raise CalcError(
            "missing_input", f"{CALC_ID}: no limit is given.", hint="Give lower_limit, upper_limit or both."
        )
    if low is not None and high is not None and low >= high:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the lower limit is not below the upper limit.",
            hint="Check whether the two limits are swapped.",
        )
    bell = NormalDist()
    out, sides, lost = {}, [], 0.0
    if high is not None:
        out["upper_capability"] = (high - mean) / (3.0 * spread)
        out["share_above"] = bell.cdf(-3.0 * out["upper_capability"]) * 1e6
        sides.append(out["upper_capability"])
        lost += out["share_above"]
    if low is not None:
        out["lower_capability"] = (mean - low) / (3.0 * spread)
        out["share_below"] = bell.cdf(-3.0 * out["lower_capability"]) * 1e6
        sides.append(out["lower_capability"])
        lost += out["share_below"]
    worst = min(sides)
    out |= {"cpk": worst, "share_out": lost, "yield_share": 100.0 * (1.0 - lost / 1e6)}
    if len(sides) == 2:
        out["cp"] = (high - low) / (6.0 * spread)
        out["mean_offset"] = (mean - (high + low) / 2.0) * 1e3
        out["share_out_centred"] = 2.0 * bell.cdf(-3.0 * out["cp"]) * 1e6
    wanted = v["required_capability"]
    if worst > 0.0:
        out["allowed_deviation"] = 1e3 * spread * worst / wanted
    if worst <= 0.0:
        ctx.warn(
            "mean_outside", "The mean lies outside the limits, so at least half of the parts are out of tolerance."
        )
    elif worst < wanted * (1.0 - 1e-9):
        ctx.warn("capability_too_low", f"C_pk is {worst:.3g}, below the {wanted:g} asked for.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Process capability Cp and Cpk",
        version="1.0.0",
        summary="Capability indices of a machined size from its limits, mean and standard deviation, with the share of parts out of "
        "tolerance and the scatter that is allowed for a wanted capability.",
        keywords=(
            "process capability",
            "cpk",
            "cp cpk",
            "ppm out of tolerance",
            "six sigma",
            "工序能力",
            "过程能力指数",
            "cpk 计算",
            "不合格率",
        ),
        inputs=(
            Param(
                "lower_limit",
                "Lower limit of the size. Leave it out for a one-sided limit.",
                unit="mm",
                symbol="L",
                required=False,
            ),
            Param(
                "upper_limit",
                "Upper limit of the size. Leave it out for a one-sided limit.",
                unit="mm",
                symbol="U",
                required=False,
            ),
            Param("mean", "Mean of the measured sizes.", unit="mm", symbol="m"),
            positive("standard_deviation", "Standard deviation of the size.", "um", "σ"),
            Param(
                "required_capability",
                "Wanted C_pk.",
                symbol="C_req",
                default=1.33,
                default_reason="four standard deviations to the nearer limit, a common demand",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("cpk", "Capability with the real mean.", "1", "C_pk"),
            Output("cp", "Capability of the scatter alone, for a mean in the middle.", "1", "C_p"),
            Output("share_out", "Parts out of tolerance per million.", "1", "ppm"),
            Output("yield_share", "Good parts.", "percent", "Y"),
            Output("upper_capability", "Capability towards the upper limit.", "1", "C_U"),
            Output("lower_capability", "Capability towards the lower limit.", "1", "C_L"),
            Output("share_above", "Parts above the upper limit per million.", "1", "ppm_U"),
            Output("share_below", "Parts below the lower limit per million.", "1", "ppm_L"),
            Output("share_out_centred", "Parts out of tolerance per million with a centred mean.", "1", "ppm_0"),
            Output("mean_offset", "Mean minus middle of the tolerance.", "um", "e"),
            Output("allowed_deviation", "Standard deviation that gives the wanted C_pk at this mean.", "um", "σ_req"),
        ),
        formulas=(
            "C_p = (U − L)/(6·σ)",
            "C_U = (U − m)/(3·σ), C_L = (m − L)/(3·σ), C_pk = min(C_U, C_L)",
            "ppm_U = 10⁶·Φ(−3·C_U), ppm_L = 10⁶·Φ(−3·C_L)",
            "ppm = ppm_U + ppm_L, Y = 1 − ppm/10⁶",
            "ppm_0 = 2·10⁶·Φ(−3·C_p)",
            "σ_req = σ·C_pk/C_req, e = m − (U + L)/2",
        ),
        assumptions=(
            "The size is normally distributed and the process is stable.",
            "Mean and standard deviation are those of the process, not only of a small sample.",
        ),
        limitations=(
            "A small sample gives C_pk with a wide uncertainty: with 30 parts about ± 25 %.",
            "Form errors, runout and roughness are often not normally distributed; the shares are then wrong.",
        ),
        sources=(NORMAL,),
        related=("mechanical/M-1011", "mechanical/M-1115"),
        formula=_formula,
    )
)
