"""mechanical/U-1203 — equilibrium conversion of a gas reaction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import nonnegative, own, positive
from ._equilibrium import Equilibrium

CALC_ID = "mechanical/U-1203"


def _formula(v, ctx):
    if v["species"][0]["coefficient"] >= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: row 1 must be the key reactant with a negative coefficient.",
            hint="Used species are negative, formed species positive.",
        )
    rows = v["species"]
    nu, feed = [r["coefficient"] for r in rows], [r["feed"] for r in rows]
    if feed[0] <= 0.0:
        raise CalcError(
            "invalid_value", f"{CALC_ID}: the feed has no key reactant.", hint="Put another reactant first."
        )
    balance = Equilibrium(CALC_ID, nu, feed, v["pressure"], True)
    extent = balance.extent(math.log(v["equilibrium_constant"]) - math.log(v["fugacity_ratio"]))
    end = balance.amounts(extent)
    total = sum(end)
    conversion = -nu[0] * extent / feed[0]
    out = {"conversion": conversion, "extent": extent, "flow_total": total}
    start = balance.log_quotient(0.0)
    if abs(start) < 690.0:
        out["quotient_feed"] = math.exp(start)
    for i, n in enumerate(end, 1):
        out[f"out_{i}"] = n / total
    if conversion < -1e-9:
        ctx.warn("runs_backwards", "The feed lies beyond the equilibrium: the reaction runs backwards.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Equilibrium conversion of a gas reaction with pressure and inert gas",
        version="1.0.0",
        summary=(
            "Conversion and composition at equilibrium of one gas reaction with any coefficients, from the "
            "equilibrium constant, the pressure and the feed with inert gas, also with a deviation from the ideal "
            "gas."
        ),
        keywords=(
            "equilibrium conversion gas",
            "equilibrium composition",
            "effect of pressure on equilibrium",
            "inert gas equilibrium",
            "Kp conversion",
            "平衡转化率",
            "气相反应平衡组成",
            "压力对平衡的影响",
            "惰性气体",
            "平衡常数Kp",
        ),
        inputs=(
            Param(
                "species",
                "Gases of the equation and inert gases, the key reactant first.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    Param(
                        "coefficient",
                        "Moles in the equation: negative if used, positive if formed, 0 if inert.",
                        unit="1",
                        symbol="ν_i",
                        hard_min=-50.0,
                        hard_max=50.0,
                    ),
                    nonnegative(
                        "feed",
                        "Amount or flow in the feed; only the ratios matter for the conversion.",
                        "kmol/h",
                        "F_i",
                    ),
                ),
            ),
            positive(
                "equilibrium_constant", "Equilibrium constant with partial pressures or fugacities in bar.", "1", "K_p"
            ),
            positive("pressure", "Absolute pressure.", "bar", "p"),
            positive(
                "fugacity_ratio",
                "Product of the fugacity coefficients to the power of the coefficients.",
                "1",
                "K_φ",
                required=False,
                default=1.0,
                default_reason="ideal gases",
            ),
        ),
        outputs=(
            Output("conversion", "Conversion of the key reactant at equilibrium.", "1", "X_e"),
            Output("extent", "Extent of reaction at equilibrium.", "kmol/h", "ξ_e"),
            Output("flow_total", "Flow of all gases at equilibrium.", "kmol/h", "F_t"),
            Output("quotient_feed", "Reaction quotient of the feed, if all products are in it.", "1", "Q_0"),
            Output("out_1", "Mole fraction of species 1 at equilibrium.", "1", "y_1"),
            Output("out_2", "Mole fraction of species 2 at equilibrium.", "1", "y_2"),
            Output("out_3", "Mole fraction of species 3 at equilibrium.", "1", "y_3"),
            Output("out_4", "Mole fraction of species 4 at equilibrium.", "1", "y_4"),
            Output("out_5", "Mole fraction of species 5 at equilibrium.", "1", "y_5"),
            Output("out_6", "Mole fraction of species 6 at equilibrium.", "1", "y_6"),
            Output("out_7", "Mole fraction of species 7 at equilibrium.", "1", "y_7"),
            Output("out_8", "Mole fraction of species 8 at equilibrium.", "1", "y_8"),
        ),
        formulas=(
            "F_i,e = F_i + ν_i·ξ_e, y_i = F_i,e/F_t",
            "Π(y_i·p/1 bar)^ν_i = K_p/K_φ",
            "X_e = |ν_1|·ξ_e/F_1",
        ),
        assumptions=(
            (
                "One reaction. The equilibrium constant belongs to the equation as written and to the temperature of "
                "the reactor."
            ),
        ),
        limitations=(
            "A real reactor stays below the equilibrium; mechanical/U-2005 shows by how much.",
            "If side reactions reach equilibrium as well, the composition is different.",
            ("A negative conversion means that the feed lies beyond the equilibrium and the reaction runs backwards."),
        ),
        sources=(
            own(
                "Law of mass action",
                "The mole balance of one reaction put into the equilibrium constant and solved for the extent; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-1201",
            "mechanical/U-1202",
            "mechanical/U-1204",
            "mechanical/U-1205",
        ),
        formula=_formula,
    )
)
