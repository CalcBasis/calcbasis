"""mechanical/L-1108 — load take-down of a column, storey by storey."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1108"


def _formula(v, ctx):
    rows = v["storeys"]
    level = len(rows) if v["storeys_above"] is None else int(v["storeys_above"])
    if level > len(rows):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: storeys_above {level} is larger than the number of rows, {len(rows)}.",
            hint="Rows count from the roof down.",
        )
    above = rows[:level]
    permanent = sum(r["permanent"] for r in above)
    imposed = sum(r["imposed"] for r in above)
    reducible = sum(r["imposed"] for r in above if r["reducible_share"] > 0.0)
    share = sum(r["imposed"] * r["reducible_share"] for r in above)
    reduced = imposed - share * (1.0 - v["reduction_factor"])
    out = {
        "characteristic_load": permanent + reduced,
        "permanent_load": permanent,
        "imposed_load": imposed,
        "reduced_imposed_load": reduced,
        "design_load": v["permanent_factor"] * permanent + v["imposed_factor"] * reduced,
        "storeys_counted": level,
    }
    if reducible == 0.0 and v["reduction_factor"] < 1.0:
        ctx.warn("nothing_reduced", "No storey has a reducible imposed load, so the reduction factor has no effect.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Load take-down of a column or footing",
        version="1.0.0",
        summary="Permanent and imposed load of a column at any storey, added up from the roof down, with the reduction factor for several storeys and the partial factors.",
        keywords=(
            "load take-down",
            "load rundown",
            "column load",
            "footing load",
            "live load reduction",
            "tributary area",
            "荷载逐层累计",
            "柱底轴力",
            "导荷",
            "基础荷载汇总",
            "活荷载折减",
        ),
        inputs=(
            Param(
                "storeys",
                "One row for each floor the column carries, from the roof down.",
                kind="table",
                fields=(
                    Param(
                        "permanent",
                        "Permanent load that enters the column at this floor, with the column itself.",
                        unit="kN",
                        symbol="G",
                        hard_min=0.0,
                    ),
                    Param(
                        "imposed",
                        "Characteristic imposed load that enters at this floor.",
                        unit="kN",
                        symbol="Q",
                        hard_min=0.0,
                    ),
                    Param(
                        "reducible_share",
                        "Share of the imposed load that may be reduced: 1 for normal floors, 0 for roofs, storage and plant.",
                        symbol="s",
                        hard_min=0.0,
                        hard_max=1.0,
                    ),
                ),
                min_rows=1,
                max_rows=200,
            ),
            Param(
                "storeys_above",
                "Number of rows to add, from the roof. Without it all rows.",
                symbol="n",
                required=False,
                whole=True,
                hard_min=1,
                hard_max=200,
            ),
            Param(
                "reduction_factor",
                "Factor on the reducible imposed load for this number of storeys (mechanical/L-1206 or mechanical/L-1207).",
                symbol="α_n",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="No reduction.",
            ),
            Param(
                "permanent_factor",
                "Partial factor of the permanent load.",
                symbol="γ_G",
                hard_min=0.5,
                hard_max=2.0,
                default=1.0,
                default_reason="Characteristic value.",
            ),
            Param(
                "imposed_factor",
                "Partial factor of the imposed load.",
                symbol="γ_Q",
                hard_min=0.0,
                hard_max=2.0,
                default=1.0,
                default_reason="Characteristic value.",
            ),
        ),
        outputs=(
            Output("design_load", "Load with the partial factors.", "kN", "N_d"),
            Output("characteristic_load", "Load without partial factors.", "kN", "N_k"),
            Output("permanent_load", "Sum of the permanent loads.", "kN", "ΣG"),
            Output("imposed_load", "Sum of the imposed loads before reduction.", "kN", "ΣQ"),
            Output("reduced_imposed_load", "Sum of the imposed loads after reduction.", "kN", "ΣQ_red"),
            Output("storeys_counted", "Number of floors added.", "1", "n_c"),
        ),
        formulas=(
            "ΣQ_red = ΣQ − (1 − α_n) Σ s_i Q_i",
            "N_k = ΣG + ΣQ_red",
            "N_d = γ_G ΣG + γ_Q ΣQ_red",
        ),
        assumptions=("The loads of each floor are already the reaction on this column.",),
        limitations=(
            "The reduction factor belongs to the number of storeys above the section; run again for each section.",
            "Moments, frame action and the combination with wind or snow are not included.",
        ),
        sources=(
            Source(
                title="Sum of storey loads on a column",
                publisher="CalcBasis",
                license_status="own_derivation",
                section="Vertical equilibrium",
                note="Own derivation: equilibrium of the column above the section.",
            ),
        ),
        related=(
            "mechanical/L-1206",
            "mechanical/L-1207",
            "mechanical/L-1107",
            "mechanical/L-1102",
        ),
        formula=_formula,
    )
)
