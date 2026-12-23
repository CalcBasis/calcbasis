"""mechanical/D-3202 — growth and nucleation rate from a sieve analysis."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MSMPR_FIT, positive, scope_error

CALC_ID = "mechanical/D-3202"


def _formula(v, ctx):
    rows = v["fractions"]
    shape, rho, magma = v["volume_factor"], v["crystal_density"], v["magma_density"]
    total = sum(r["mass_share"] for r in rows)
    if total > 1.0 + 1e-6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the mass shares add up to {total:.4g}.",
            hint="Give shares of the whole crystal mass; they may add up to less than 1.",
        )
    points = []
    for r in rows:
        low, high = r["lower_size"], r["upper_size"]
        if high <= low:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: a fraction from {low:.4g} to {high:.4g} µm has no width.",
                hint="The upper size of each fraction must be above its lower size.",
            )
        size, width = 0.5e-6 * (low + high), 1e-6 * (high - low)
        points.append((size, math.log(magma * r["mass_share"] / (rho * shape * size**3 * width))))
    n = len(points)
    mx, my = sum(p[0] for p in points) / n, sum(p[1] for p in points) / n
    sxx = sum((p[0] - mx) ** 2 for p in points)
    syy = sum((p[1] - my) ** 2 for p in points)
    if sxx <= 1e-6 * mx**2:
        raise scope_error(CALC_ID, "all fractions have the same size.", "Give at least three different fractions.")
    slope = sum((p[0] - mx) * (p[1] - my) for p in points) / sxx  # 1/m
    if slope >= 0.0:
        raise scope_error(
            CALC_ID,
            "the number of crystals does not fall with the size.",
            "The model of the mixed crystallizer does not fit these data; leave out broken or classified fractions.",
        )
    length = -1.0 / slope  # G·τ in m
    start = my - slope * mx
    if start > 300.0:
        raise scope_error(CALC_ID, "the line gives no usable number of nuclei.", "Check the sizes and the shares.")
    density = math.exp(start)
    growth = length / v["residence_time"]  # m/h
    fitted = 6.0 * shape * rho * density * length**4
    fit = 1.0 if syy <= 0.0 else 1.0 - sum((p[1] - start - slope * p[0]) ** 2 for p in points) / syy
    if fit < 0.95:
        ctx.warn("poor_fit", "The points scatter around the line; growth may depend on the size or crystals break.")
    return {
        "growth_rate": growth * 1e6,
        "nuclei_density": density,
        "nucleation": density * growth / 3600.0,
        "dominant_size": 3.0 * length * 1e6,
        "fit_quality": fit,
        "fitted_magma_density": fitted,
        "magma_ratio": fitted / magma,
        "share_given": total,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Crystal growth and nucleation rate from a sieve analysis",
        version="1.0.0",
        summary=(
            "Growth rate and nucleation rate of a continuous mixed crystallizer from the sieve fractions of its "
            "product, by a straight line of the logarithm of the population density over the size."
        ),
        keywords=(
            "MSMPR",
            "population density",
            "crystal size distribution",
            "nucleation kinetics",
            "sieve analysis crystals",
            "粒数衡算",
            "筛分数据",
            "成核速率",
            "晶体生长速率",
            "粒数密度回归",
        ),
        inputs=(
            Param(
                "fractions",
                "Sieve fractions of the crystals in the slurry, at least three.",
                symbol="w_i",
                kind="table",
                fields=(
                    Param("lower_size", "Lower sieve of the fraction.", unit="um", hard_min=0.0),
                    Param("upper_size", "Upper sieve of the fraction.", unit="um", hard_min=0.0),
                    Param(
                        "mass_share",
                        "Share of the crystal mass in the fraction.",
                        hard_min=0.0,
                        hard_max=1.0,
                        hard_min_exclusive=True,
                    ),
                ),
                min_rows=3,
                max_rows=50,
            ),
            positive("magma_density", "Mass of crystals per volume of slurry.", "kg/m**3", "M_T"),
            positive("crystal_density", "Density of the crystals.", "kg/m**3", "ρ_c"),
            positive("residence_time", "Volume of the crystallizer over the flow of slurry.", "hour", "τ"),
            positive(
                "volume_factor",
                "Volume of a crystal over the cube of its size.",
                "1",
                "k_v",
                required=False,
                default=0.5235987755982988,
                default_reason="spheres, π/6",
                hard_max=10.0,
            ),
        ),
        outputs=(
            Output("growth_rate", "Growth rate of the crystal size.", "um/h", "G"),
            Output("nuclei_density", "Population density at size zero.", "1/m**4", "n_0"),
            Output("nucleation", "Nucleation rate.", "1/(m**3*s)", "B_0"),
            Output("dominant_size", "Size that holds the most mass.", "um", "L_D"),
            Output("fit_quality", "Coefficient of determination of the line.", "1", "R_2"),
            Output("fitted_magma_density", "Mass of crystals per volume that the line gives.", "kg/m**3", "M_f"),
            Output("magma_ratio", "That mass over the measured one.", "1", "R_M"),
            Output("share_given", "Sum of the mass shares used.", "1", "y_w"),
        ),
        formulas=(
            "n_i = M_T·w_i/(ρ_c·k_v·L_i³·ΔL_i), with the mean size L_i and the width ΔL_i of each fraction",
            "ln n = ln n_0 − L/(G·τ), by least squares",
            "B_0 = n_0·G/3600, with G in m/h",
            "L_D = 3·G·τ",
            "M_f = 6·k_v·ρ_c·n_0·(G·τ)⁴, R_M = M_f/M_T",
        ),
        assumptions=(
            (
                "The crystallizer is well mixed, runs steadily, is fed without crystals and the product has the "
                "size distribution of the slurry."
            ),
            ("All crystals grow at the same rate and do not break or stick together."),
        ),
        limitations=(
            ("Narrow fractions are needed: the mean of a wide one does not stand for its number of crystals."),
            ("A magma ratio far from 1 shows that the line does not hold for all sizes."),
        ),
        sources=(MSMPR_FIT,),
        related=(
            "mechanical/D-3201",
            "mechanical/D-3206",
            "mechanical/D-3101",
            "mechanical/D-3104",
        ),
        formula=_formula,
    )
)
