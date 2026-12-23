"""mechanical/D-2206 — blowdown and concentration factor of a desalination plant."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import SALT_BALANCE, one_of, positive, scope_error, share

CALC_ID = "mechanical/D-2206"


def _formula(v, ctx):
    feed_salt, product = v["feed_salinity"], v["distillate_flow"]
    known = one_of(CALC_ID, v, ("brine_salinity", "concentration_factor", "recovery"))
    if known == "brine_salinity":
        factor = v[known] / feed_salt
    elif known == "concentration_factor":
        factor = v[known]
    else:
        factor = 1.0 / (1.0 - v[known]) if v[known] < 1.0 else float("inf")
    if not 1.0 < factor <= 1e6:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the brine must leave with more salt than the feed has.",
            hint="Give a brine salinity above that of the feed, a factor above 1 or a recovery between 0 and 1.",
        )
    if factor * feed_salt >= 1.0:
        raise scope_error(CALC_ID, "the brine would be solid salt.", "Lower the recovery.")
    feed = product * factor / (factor - 1.0)
    out = {
        "feed_flow": feed,
        "blowdown_flow": feed - product,
        "concentration_factor_result": factor,
        "recovery_result": 1.0 - 1.0 / factor,
        "brine_salinity_result": factor * feed_salt,
        "salt_flow": feed * feed_salt,
    }
    ions = (v["feed_calcium"], v["feed_sulfate"], v["solubility_product"])
    if any(x is not None for x in ions):
        if any(x is None for x in ions):
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the check of the scale needs feed_calcium, feed_sulfate and solubility_product.",
                hint="Give all three or none.",
            )
        product_ions = ions[0] / 40.078 * ions[1] / 96.06  # (mmol/L)²
        out["scale_saturation"] = product_ions * factor**2 / ions[2]
        out["greatest_factor"] = (ions[2] / product_ions) ** 0.5
        if out["scale_saturation"] > 1.0:
            ctx.warn(
                "scaling", "The brine is oversaturated with calcium sulfate: lower the factor or add an inhibitor."
            )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Brine blowdown and concentration factor of a desalination plant",
        version="1.0.0",
        summary=(
            "Seawater feed and brine discharge for a distillate flow, from the salinity, the concentration factor "
            "or the recovery, with a check of the calcium sulfate that could form scale."
        ),
        keywords=(
            "brine blowdown",
            "concentration factor",
            "recovery ratio",
            "desalination feed",
            "calcium sulfate scale",
            "brine discharge",
            "浓盐水排放量",
            "浓缩倍数",
            "回收率",
            "海水淡化进水量",
            "硫酸钙结垢",
        ),
        inputs=(
            positive("distillate_flow", "Fresh water made.", "kg/h", "D"),
            Param(
                "feed_salinity",
                "Salt in the feed, by mass.",
                symbol="S_f",
                hard_min=0.0,
                hard_max=0.3,
                hard_min_exclusive=True,
            ),
            Param(
                "brine_salinity",
                "Salt in the brine discharged. Give this, the factor or the recovery.",
                symbol="S_b",
                hard_min=0.0,
                hard_max=1.0,
                required=False,
            ),
            Param(
                "concentration_factor",
                "Salt in the brine over salt in the feed.",
                unit="1",
                symbol="N",
                required=False,
                hard_min=0.0,
            ),
            share("recovery", "Fresh water over feed.", "y", required=False),
            positive("feed_calcium", "Calcium in the feed.", "mg/L", "c_Ca", required=False),
            positive("feed_sulfate", "Sulfate in the feed.", "mg/L", "c_SO4", required=False),
            positive(
                "solubility_product",
                "Product of the calcium and sulfate concentrations at which scale forms in the hot brine, from a table for its salinity and temperature.",
                "mmol**2/L**2",
                "K_s",
                required=False,
            ),
        ),
        outputs=(
            Output("feed_flow", "Seawater feed.", "kg/h", "F"),
            Output("blowdown_flow", "Brine discharged.", "kg/h", "B"),
            Output("concentration_factor_result", "Concentration factor.", "1", "N_r"),
            Output("recovery_result", "Fresh water over feed.", "1", "y_r"),
            Output("brine_salinity_result", "Salt in the brine.", "1", "S_r"),
            Output("salt_flow", "Salt that passes the plant.", "kg/h", "m_s"),
            Output("scale_saturation", "Ion product of calcium sulfate in the brine over the limit.", "1", "R_K"),
            Output("greatest_factor", "Concentration factor at which the limit is reached.", "1", "N_max"),
        ),
        formulas=(
            "N = S_b/S_f, or N = 1/(1 − y)",
            "F = D·N/(N − 1), B = F − D",
            "y = 1 − 1/N, S_b = N·S_f, m_s = F·S_f",
            "R_K = (c_Ca/40.078)·(c_SO4/96.06)·N²/K_s",
            "N_max = {K_s/[(c_Ca/40.078)·(c_SO4/96.06)]}^0.5",
        ),
        assumptions=(("The fresh water holds no salt."),),
        limitations=(
            (
                "The solubility of calcium sulfate falls with rising temperature and depends on the salinity and "
                "on the crystal form; the limit must match the hottest brine."
            ),
            ("Carbonate and magnesium scale depend on the pH and are not checked."),
        ),
        sources=(SALT_BALANCE,),
        related=(
            "mechanical/D-2202",
            "mechanical/D-1201",
            "mechanical/D-2008",
        ),
        formula=_formula,
    )
)
