"""mechanical/L-1206 — reduction factors αA and αn for imposed loads, EN 1991-1-1 6.3.1.2(10), (11)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1

CALC_ID = "mechanical/L-1206"
A0 = 10.0
CATEGORIES = ("A", "B", "C", "D")


def area_factor(psi0: float, area: float, category: str) -> float:
    a = min(5.0 / 7.0 * psi0 + A0 / area, 1.0)
    return max(a, 0.6) if category in ("C", "D") else a


def storey_factor(psi0: float, n: int) -> float:
    return (2.0 + (n - 2) * psi0) / n if n > 2 else 1.0


def _formula(v, ctx):
    psi0, cat = v["psi_0"], v["category"]
    out = {}
    if v["loaded_area"] is None and v["storeys_above"] is None:
        raise CalcError("missing_input", f"{CALC_ID}: give the loaded area (αA) or the storeys above (αn).",
                        hint="loaded_area for floor members, storeys_above for columns and walls.")  # fmt: skip
    if v["loaded_area"] is not None:
        out["area_factor"] = area_factor(psi0, v["loaded_area"], cat)
    if v["storeys_above"] is not None:
        n = int(v["storeys_above"])
        out["storey_factor"] = storey_factor(psi0, n)
        if n <= 2:
            ctx.warn("no_storey_reduction", "αn applies for more than two storeys above.")
    if "storey_factor" in out:
        ctx.warn("accompanying", "When the imposed load accompanies another action, apply only one of ψ and αn "
                 "(3.3.2(2)P).")  # fmt: skip
    if v["imposed_load"] is not None:
        f = out.get("storey_factor", out.get("area_factor"))
        out["reduced_load"] = f * v["imposed_load"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Imposed load reduction factors αA and αn (EN 1991-1-1)",
        version="1.0.0",
        summary=(
            "Area reduction αA = 5/7 ψ0 + A0/A ≤ 1.0 (not below 0.6 for categories C and D, A0 = 10 m²) and "
            "storey reduction αn = (2 + (n − 2) ψ0)/n for columns and walls under more than two storeys of "
            "categories A to D (EN 1991-1-1 expressions 6.1 and 6.2, recommended)."
        ),
        keywords=(
            "EN 1991-1-1",
            "alpha_A",
            "alpha_n",
            "imposed load reduction",
            "欧标活荷载折减",
            "面积折减",
            "楼层折减",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param("category", "Use category A, B, C or D.", kind="choice", choices=CATEGORIES),
            Param(
                "psi_0",
                "Combination factor ψ0 from EN 1990 Table A1.1 (0.7 for A to D, recommended).",
                unit="1",
                symbol="ψ_0",
                hard_min=0.0,
                hard_max=1.0,
            ),  # fmt: skip
            Param(
                "loaded_area",
                "Loaded area of the member.",
                unit="m^2",
                symbol="A",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),  # fmt: skip
            Param(
                "storeys_above",
                "Storeys of the same category above the column or wall.",
                unit="1",
                whole=True,
                required=False,
                hard_min=1.0,
            ),  # fmt: skip
            Param(
                "imposed_load", "Imposed load to reduce.", unit="kN/m^2", symbol="q_k", required=False, hard_min=0.0
            ),  # fmt: skip
        ),
        outputs=(
            Output("area_factor", "Area reduction factor.", "1", "α_A"),
            Output("storey_factor", "Storey reduction factor.", "1", "α_n"),
            Output("reduced_load", "Load times αn (columns) or else αA.", "kN/m^2", "α q_k"),
        ),
        formulas=("α_A = 5/7 ψ_0 + A_0/A ≤ 1.0, A_0 = 10 m², ≥ 0.6 for C and D", "α_n = (2 + (n − 2) ψ_0)/n, n > 2"),
        assumptions=(
            "ψ0 is the user's input from EN 1990 Table A1.1 or its National Annex.",
            "The reduced load uses αn when storeys are given, otherwise αA.",
        ),
        limitations=("National Annexes may give other methods (notes 2 of 6.3.1.2(10) and (11)).",),
        sources=(
            en1991_1_1(
                "6.3.1.2(10) and (11), expressions (6.1) and (6.2); 3.3.2(2)P",
                "αA = 5/7 ψ0 + A0/A ≤ 1.0, with αA ≥ 0.6 for categories C and D, A0 = 10.0 m²; αn = "
                "(2 + (n − 2)ψ0)/n for n > 2 storeys above of categories A to D; for an accompanying imposed "
                "load only one of ψ and αn applies. Read from a public PDF copy.",
            ),  # fmt: skip
        ),
        related=("mechanical/L-1202", "mechanical/L-1207"),
        formula=_formula,
    )
)
