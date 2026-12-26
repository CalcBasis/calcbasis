"""mechanical/X-5008 — absorption of several components."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import bisect, fraction, own, positive, scope_error, value_error

CALC_ID = "mechanical/X-5008"


EDMISTER = own(
    "Effective absorption factor",
    "Exact balance of a component over two stages, written as one factor and used for any number of stages, as "
    "proposed by Edmister; flows at the ends after the assumption of an equal contraction on every stage.",
)


def _taken(a, n):
    if abs(a - 1.0) < 1e-7:
        return n / (n + 1.0)
    if a > 1.0:
        return (1.0 - a**-n) / (1.0 - a ** (-n - 1.0))
    return (a - a ** (n + 1.0)) / (1.0 - a ** (n + 1.0))


def _formula(v, ctx):
    gas, solvent, n, rows = v["gas_flow"], v["solvent_flow"], v["stages"], v["components"]
    whole = sum(row["fraction"] for row in rows)
    if abs(whole - 1.0) > 0.005:
        raise value_error(CALC_ID, f"the mole fractions add up to {whole:.4g}, not to 1.", "Check the table.")
    parts = [(row["fraction"] / whole, row["equilibrium_ratio"]) for row in rows]

    def ends(absorbed):
        left = gas - absorbed
        shrink = (left / gas) ** (1.0 / n)
        return (solvent + left / shrink - left) / left, (solvent + absorbed) / (gas * shrink)

    def shares(absorbed):
        top, bottom = ends(absorbed)
        return [_taken(math.sqrt(bottom / k * (top / k + 1.0) + 0.25) - 0.5, n) for _, k in parts]

    def excess(share):
        return share - sum(z * r for (z, _), r in zip(parts, shares(share * gas), strict=True))

    limit = 0.95
    if excess(limit) <= 0.0:
        raise scope_error(CALC_ID, "more than 95 % of the gas is absorbed.", "Use a stage by stage count.")
    absorbed = bisect(excess, 0.0, limit, 100) * gas
    taken, (top, bottom) = shares(absorbed), ends(absorbed)
    if absorbed > 0.4 * gas:
        ctx.warn("rich_gas", "More than 40 % of the gas is absorbed: the short method is rough here.")
    out = {
        "absorbed": absorbed,
        "outlet_gas": gas - absorbed,
        "outlet_liquid": solvent + absorbed,
        "top_ratio": top,
        "bottom_ratio": bottom,
    }
    for i, ((z, _), r) in enumerate(zip(parts, taken, strict=True), 1):
        out[f"recovery_{i}"] = r
        out[f"outlet_fraction_{i}"] = z * gas * (1.0 - r) / (gas - absorbed)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Absorption of several components in lean oil (absorption factors)",
        version="1.0.0",
        summary=(
            "Part of each component of a gas that a solvent takes up in a number of ideal stages, with effective "
            "absorption factors that follow the change of the flows along the tower."
        ),
        keywords=(
            "multicomponent absorption",
            "absorption factor method",
            "lean oil absorber",
            "Edmister effective absorption factor",
            "Kremser multicomponent",
            "多组分吸收",
            "吸收因子法",
            "贫油吸收",
            "有效吸收因子",
        ),
        inputs=(
            positive("gas_flow", "Gas at the inlet.", "kmol/h", "V_0"),
            positive("solvent_flow", "Solvent, free of the components of the gas.", "kmol/h", "L_0"),
            Param("stages", "Ideal stages.", symbol="N", hard_min=1.0, hard_max=100.0),
            Param(
                "components",
                "The components of the gas.",
                kind="table",
                min_rows=1,
                max_rows=8,
                fields=(
                    fraction("fraction", "Mole fraction in the gas at the inlet.", "z_i"),
                    positive(
                        "equilibrium_ratio", "Equilibrium ratio y/x at the mean temperature and pressure.", "1", "K_i"
                    ),
                ),
            ),
        ),
        outputs=(
            Output("absorbed", "Gas absorbed.", "kmol/h", "n_A"),
            Output("outlet_gas", "Gas at the outlet.", "kmol/h", "V_1"),
            Output("outlet_liquid", "Liquid at the outlet.", "kmol/h", "L_N"),
            Output("top_ratio", "Liquid over gas, both leaving the top stage.", "1", "r_1"),
            Output("bottom_ratio", "Liquid over gas, both leaving the lowest stage.", "1", "r_N"),
            *(Output(f"recovery_{i}", f"Part of component {i} that is absorbed.", "1", f"φ_{i}") for i in range(1, 9)),
            *(
                Output(
                    f"outlet_fraction_{i}", f"Mole fraction of component {i} in the gas at the outlet.", "1", f"y_{i}"
                )
                for i in range(1, 9)
            ),
        ),
        formulas=(
            "n_A = Σ z_i·φ_i·V_0, V_1 = V_0 − n_A, L_N = L_0 + n_A",
            "V_2 = V_1·(V_0/V_1)^(1/N), r_1 = (L_0 + V_2 − V_1)/V_1",
            "V_N = V_0·(V_1/V_0)^(1/N), r_N = L_N/V_N",
            "A_1 = r_1/K_i, A_N = r_N/K_i",
            "A_e = √[A_N·(A_1 + 1) + 0.25] − 0.5",
            "φ_i = [A_e^(N + 1) − A_e]/[A_e^(N + 1) − 1]",
            "y_i = z_i·V_0·(1 − φ_i)/V_1",
        ),
        assumptions=(
            "Equilibrium ratios taken as constant over the tower, at its mean temperature.",
            "The solvent does not evaporate and enters clean.",
            "The gas shrinks by the same factor on every stage.",
        ),
        limitations=(
            "The heat of absorption warms the oil: with rich gas repeat the count at the new mean temperature.",
            "For a first design it is close to a tray by tray count; for a guarantee use a simulator.",
        ),
        sources=(EDMISTER,),
        related=(
            "mechanical/S-4108",
            "mechanical/X-1301",
            "mechanical/X-5001",
            "mechanical/X-5301",
        ),
        formula=_formula,
    )
)
