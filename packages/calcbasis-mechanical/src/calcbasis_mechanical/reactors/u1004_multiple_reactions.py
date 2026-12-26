"""mechanical/U-1004 — outlet composition of several reactions."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._common import MOLE_BALANCE, nonnegative

CALC_ID = "mechanical/U-1004"


def _formula(v, ctx):
    rows, extents = v["species"], (v["extent_1"], v["extent_2"], v["extent_3"])
    feed = sum(r["feed"] for r in rows)
    if feed <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: the feed is empty.", hint="Give the feed of the reactants.")
    left = []
    for i, r in enumerate(rows, 1):
        n = r["feed"] + sum(r[f"nu_{j}"] * x for j, x in enumerate(extents, 1))
        if n < -1e-9 * feed:
            raise CalcError(
                "invalid_value",
                f"{CALC_ID}: species {i} would fall below zero ({n:.4g} mol).",
                hint="Lower the extents or check the signs of the coefficients.",
            )
        left.append(max(n, 0.0))
    if all(r["molar_mass"] > 0.0 for r in rows):
        for j in (1, 2, 3):
            used = sum(max(-r[f"nu_{j}"], 0.0) * r["molar_mass"] for r in rows)
            made = sum(max(r[f"nu_{j}"], 0.0) * r["molar_mass"] for r in rows)
            if abs(used - made) > 0.005 * max(used, made):
                raise CalcError(
                    "invalid_value",
                    f"{CALC_ID}: reaction {j} is not balanced: {used:.5g} g used, {made:.5g} g formed.",
                    hint="Check the coefficients and the molar masses.",
                )
    total = sum(left)
    if total <= 0.0:
        raise CalcError("invalid_value", f"{CALC_ID}: nothing is left at the outlet.", hint="List all products.")
    out = {"total_out": total, "total_feed": feed}
    if left[0] <= rows[0]["feed"] and rows[0]["feed"] > 0.0:
        out["conversion_first"] = (rows[0]["feed"] - left[0]) / rows[0]["feed"]
    for i, n in enumerate(left, 1):
        out[f"out_{i}"] = n
        out[f"fraction_{i}"] = n / total
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Outlet composition for several reactions at once",
        version="1.0.0",
        summary=(
            "Amounts and mole fractions of up to eight species after up to three reactions, from the feed, the "
            "coefficients and the extent of each reaction, with a check of the mass balance."
        ),
        keywords=(
            "extent of reaction",
            "multiple reactions composition",
            "reactor outlet composition",
            "stoichiometric coefficients matrix",
            "side reaction balance",
            "反应进度",
            "多反应体系",
            "出口组成",
            "化学计量系数",
            "副反应物料衡算",
        ),
        inputs=(
            Param(
                "species",
                "Species, each with its feed and its coefficients: negative if used, positive if formed.",
                kind="table",
                min_rows=2,
                max_rows=8,
                fields=(
                    nonnegative("feed", "Amount in the feed.", "mol", "n_i0"),
                    Param(
                        "nu_1",
                        "Coefficient in reaction 1.",
                        unit="1",
                        symbol="ν_i1",
                        default=0.0,
                        default_reason="takes no part",
                    ),
                    Param(
                        "nu_2",
                        "Coefficient in reaction 2.",
                        unit="1",
                        symbol="ν_i2",
                        default=0.0,
                        default_reason="takes no part",
                    ),
                    Param(
                        "nu_3",
                        "Coefficient in reaction 3.",
                        unit="1",
                        symbol="ν_i3",
                        default=0.0,
                        default_reason="takes no part",
                    ),
                    nonnegative(
                        "molar_mass",
                        "Molar mass, for the check of the balance.",
                        "g/mol",
                        "M_i",
                        default=0.0,
                        default_reason="no check",
                    ),
                ),
            ),
            Param("extent_1", "Extent of reaction 1; negative if it runs backwards.", unit="mol", symbol="ξ_1"),
            Param(
                "extent_2",
                "Extent of reaction 2.",
                unit="mol",
                symbol="ξ_2",
                required=False,
                default=0.0,
                default_reason="does not run",
            ),
            Param(
                "extent_3",
                "Extent of reaction 3.",
                unit="mol",
                symbol="ξ_3",
                required=False,
                default=0.0,
                default_reason="does not run",
            ),
        ),
        outputs=(
            Output("total_out", "Amount of all species at the outlet.", "mol", "n_t"),
            Output("total_feed", "Amount of all species in the feed.", "mol", "n_t0"),
            Output("conversion_first", "Conversion of the species in row 1, if it is used.", "1", "X_1"),
            Output("out_1", "Species 1 at the outlet.", "mol", "n_1"),
            Output("out_2", "Species 2 at the outlet.", "mol", "n_2"),
            Output("out_3", "Species 3 at the outlet.", "mol", "n_3"),
            Output("out_4", "Species 4 at the outlet.", "mol", "n_4"),
            Output("out_5", "Species 5 at the outlet.", "mol", "n_5"),
            Output("out_6", "Species 6 at the outlet.", "mol", "n_6"),
            Output("out_7", "Species 7 at the outlet.", "mol", "n_7"),
            Output("out_8", "Species 8 at the outlet.", "mol", "n_8"),
            Output("fraction_1", "Mole fraction of species 1 at the outlet.", "1", "y_1"),
            Output("fraction_2", "Mole fraction of species 2 at the outlet.", "1", "y_2"),
            Output("fraction_3", "Mole fraction of species 3 at the outlet.", "1", "y_3"),
            Output("fraction_4", "Mole fraction of species 4 at the outlet.", "1", "y_4"),
            Output("fraction_5", "Mole fraction of species 5 at the outlet.", "1", "y_5"),
            Output("fraction_6", "Mole fraction of species 6 at the outlet.", "1", "y_6"),
            Output("fraction_7", "Mole fraction of species 7 at the outlet.", "1", "y_7"),
            Output("fraction_8", "Mole fraction of species 8 at the outlet.", "1", "y_8"),
        ),
        formulas=(
            "n_i = n_i0 + ν_i1·ξ_1 + ν_i2·ξ_2 + ν_i3·ξ_3",
            "n_t = Σn_i, y_i = n_i/n_t",
            "X_1 = (n_10 − n_1)/n_10",
            "check: Σν_ij·M_i = 0 for each reaction",
        ),
        assumptions=("The reactions are independent, and every species that takes part is listed.",),
        limitations=(
            (
                "The extents come from an analysis, from the kinetics or from the equilibrium; this calculation does "
                "not predict them."
            ),
            "The mass balance is only checked if every species has a molar mass.",
        ),
        sources=(MOLE_BALANCE,),
        related=(
            "mechanical/U-1001",
            "mechanical/U-1002",
            "mechanical/U-3007",
        ),
        formula=_formula,
    )
)
