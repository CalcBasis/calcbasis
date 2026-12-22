"""mechanical/L-8005 — seismic influence coefficient α(T) with damping adjustment, GB/T 50011 5.1.5."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_seismic_sources import GB_50011_515, GB_55002_42
from .l8003_gb_seismic_alpha_max import ACCELERATIONS, LEVELS, alpha_max
from .l8004_gb_characteristic_period import GROUPS, SITE_CLASSES, characteristic_period

CALC_ID = "mechanical/L-8005"
T_MAX = 6.0


def damping_factors(zeta: float) -> tuple[float, float, float, bool, bool]:
    """γ, η1, η2 of expressions (5.1.5-1) to (5.1.5-3), with flags for the floors on η1 and η2."""
    gamma = 0.9 + (0.05 - zeta) / (0.3 + 6.0 * zeta)
    eta1 = 0.02 + (0.05 - zeta) / (4.0 + 32.0 * zeta)
    eta2 = 1.0 + (0.05 - zeta) / (0.08 + 1.6 * zeta)
    return gamma, max(eta1, 0.0), max(eta2, 0.55), eta1 < 0.0, eta2 < 0.55


def seismic_coefficient(period: float, tg: float, amax: float, zeta: float = 0.05) -> tuple[float, str]:
    gamma, eta1, eta2, _, _ = damping_factors(zeta)
    if period < 0.1:
        return amax * (0.45 + (eta2 - 0.45) * period / 0.1), "rising"
    if period <= tg:
        return eta2 * amax, "plateau"
    if period <= 5.0 * tg:
        return (tg / period) ** gamma * eta2 * amax, "curved"
    return (eta2 * 0.2**gamma - eta1 * (period - 5.0 * tg)) * amax, "linear"


def resolve(v) -> tuple[float, float]:
    """αmax and Tg from the inputs, given directly or from the tables of L-8003 and L-8004."""
    level = v["earthquake_level"]
    amax = v["alpha_max"]
    if amax is None:
        if v["design_acceleration"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: give alpha_max or design_acceleration.",
                            hint="design_acceleration with earthquake_level gives αmax of GB 55002 Table 4.2.2-1.")  # fmt: skip
        amax = alpha_max(v["design_acceleration"], level)
    tg = v["characteristic_period"]
    if tg is None:
        if v["design_group"] is None or v["site_class"] is None:
            raise CalcError("missing_input", f"{CALC_ID}: give characteristic_period, or design_group and site_class.",
                            hint="Tg of GB 55002 Table 4.2.2-2 needs both the design group and the site class.")  # fmt: skip
        tg = characteristic_period(v["design_group"], v["site_class"], level)
    return amax, tg


def _formula(v, ctx):
    amax, tg = resolve(v)
    zeta = v["damping_ratio"]
    period = v["period"]
    gamma, eta1, eta2, eta1_floor, eta2_floor = damping_factors(zeta)
    if eta1_floor:
        ctx.warn("eta1_set_to_zero", "η1 from (5.1.5-2) is negative for this damping ratio; it was taken as 0.")
    if eta2_floor:
        ctx.warn("eta2_set_to_minimum", "η2 from (5.1.5-3) is below 0.55; it was taken as 0.55.")
    alpha, _ = seismic_coefficient(period, tg, amax, zeta)
    return {
        "seismic_coefficient": alpha,
        "alpha_max": amax,
        "characteristic_period": tg,
        "decay_exponent": gamma,
        "slope_factor": eta1,
        "damping_factor": eta2,
        "spectral_ratio": alpha / amax,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seismic influence coefficient α(T) with damping adjustment (GB 50011)",
        version="1.0.0",
        summary=(
            "Horizontal seismic influence coefficient α for a structural period up to 6 s from the design "
            "response curve of GB/T 50011-2010 (2024 edition) 5.1.5: rising line, plateau η2αmax to Tg, "
            "curved decay (Tg/T)^γ to 5Tg and the straight tail. The damping adjustment γ, η1, η2 follows "
            "the damping ratio. αmax and Tg can be given or taken from GB 55002 Tables 4.2.2-1 and 4.2.2-2."
        ),
        keywords=(
            "GB 50011",
            "GB 55002",
            "seismic influence coefficient",
            "response spectrum",
            "design spectrum",
            "damping adjustment",
            "alpha T",
            "地震影响系数",
            "地震影响系数曲线",
            "结构自振周期 地震影响系数",
            "按周期查地震影响系数",
            "反应谱",
            "阻尼调整系数",
            "衰减指数",
            "阻尼比",
            "抗震",
        ),
        inputs=(
            Param(
                "period",
                "Natural period of the structure (or mode).",
                unit="s",
                symbol="T",
                hard_min=0.0,
                hard_max=T_MAX,
                range_reason="the code curve ends at 6 s; longer periods need special study",
            ),  # fmt: skip
            Param(
                "damping_ratio",
                "Damping ratio of the structure.",
                symbol="ζ",
                default=0.05,
                default_reason="GB 55002 4.2.2 and GB 50011 5.1.5 take 0.05 unless a code says otherwise",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=0.02,
                soft_max=0.30,
                range_reason="the commentary to 5.1.5 calibrates the adjustment for damping ratios 0.02 to 0.30",
            ),
            Param(
                "alpha_max",
                "Maximum seismic influence coefficient, if known.",
                symbol="α_max",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "design_acceleration",
                "Design basic seismic acceleration, for αmax from the table (when alpha_max is not given).",
                kind="choice",
                choices=ACCELERATIONS,
                required=False,
            ),
            Param(
                "earthquake_level",
                "Earthquake level for the tables: frequent, fortification or rare (rare adds 0.05 s to Tg).",
                kind="choice",
                choices=LEVELS,
                default="frequent",
                default_reason="the frequent earthquake is the level of the ordinary member strength check",
            ),
            Param(
                "characteristic_period",
                "Characteristic period, if known.",
                unit="s",
                symbol="T_g",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "design_group",
                "Design seismic group, for Tg from the table.",
                kind="choice",
                choices=GROUPS,
                required=False,
            ),  # fmt: skip
            Param(
                "site_class", "Site class, for Tg from the table.", kind="choice", choices=SITE_CLASSES, required=False
            ),  # fmt: skip
        ),
        outputs=(
            Output("seismic_coefficient", "Horizontal seismic influence coefficient at the period.", "1", "α"),
            Output("alpha_max", "Maximum seismic influence coefficient used.", "1", "α_max", intermediate=True),
            Output("characteristic_period", "Characteristic period used.", "s", "T_g", intermediate=True),
            Output("decay_exponent", "Decay exponent of the curved part.", "1", "γ", intermediate=True),
            Output("slope_factor", "Slope adjustment factor of the straight tail.", "1", "η_1", intermediate=True),
            Output("damping_factor", "Damping adjustment factor.", "1", "η_2", intermediate=True),
            Output("spectral_ratio", "α over αmax.", "1", "α/α_max", intermediate=True),
        ),
        formulas=(
            "α = [0.45 + 10 (η_2 − 0.45) T] α_max (T < 0.1 s); α = η_2 α_max (0.1 s ≤ T ≤ T_g)",
            "α = (T_g/T)^γ η_2 α_max (T_g < T ≤ 5T_g); α = [η_2 0.2^γ − η_1 (T − 5T_g)] α_max (5T_g < T ≤ 6 s)",
            "γ = 0.9 + (0.05 − ζ)/(0.3 + 6ζ)",
            "η_1 = 0.02 + (0.05 − ζ)/(4 + 32ζ) ≥ 0, η_2 = 1 + (0.05 − ζ)/(0.08 + 1.6ζ) ≥ 0.55",
        ),
        assumptions=(
            "Horizontal action; the vertical coefficient (0.65 of the horizontal αmax in GB 50011 5.3) is not "
            "returned.",
        ),
        limitations=(
            "Periods above 6 s need special study (note to GB 50011 5.1.4) and are refused.",
            "Masonry and confined-masonry buildings by the base shear method take αmax directly (5.2.1).",
            "Interpolation of Tg near site class boundaries is not done.",
        ),
        sources=(GB_50011_515, GB_55002_42),
        related=("mechanical/L-8003", "mechanical/L-8004", "mechanical/L-8101", "mechanical/L-4204"),
        formula=_formula,
    )
)
