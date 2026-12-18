"""mechanical/G-3302 — moment distribution factors C_1 and C_2 for the elastic critical moment."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-3302"

ENV_F = Source(
    title="ENV 1993-1-1:1992, Eurocode 3, Annex F (informative), clause F.1.2 and tables F.1.1 and F.1.2",
    publisher="CEN",
    license_status="method_cited",
    note="Factors for members with ends free to rotate in plan (k = 1.0). End moments: C_1 = 1.88 − 1.40·ψ + "
    "0.52·ψ², not above 2.70. Transverse load: uniform load on a simple span C_1 = 1.132, C_2 = 0.459; central "
    "point load on a simple span 1.365 and 0.553; uniform load with both ends fixed in bending 1.285 and 1.562; "
    "central point load with both ends fixed 1.565 and 1.267. Values quoted from memory, not re-read; later "
    "sources such as NCCI SN003 give slightly different numbers. Method cited; text not reproduced.",
)

TRANSVERSE = {
    "uniform_load_simple": (1.132, 0.459),
    "point_load_simple": (1.365, 0.553),
    "uniform_load_fixed": (1.285, 1.562),
    "point_load_fixed": (1.565, 1.267),
}


def end_moment_factor(psi: float) -> float:
    return min(1.88 - 1.40 * psi + 0.52 * psi**2, 2.70)


def _formula(v, ctx):
    loading = v["loading"]
    if loading == "end_moments":
        if v["end_moment_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID} needs end_moment_ratio (ψ) when loading is end_moments. No result is returned.",
                hint="ψ is the smaller end moment over the larger, between -1 and 1.",
            )
        return {"c1": end_moment_factor(v["end_moment_ratio"]), "c2": 0.0}
    c1, c2 = TRANSVERSE[loading]
    return {"c1": c1, "c2": c2}


register(
    Calculation(
        id=CALC_ID,
        name="Moment distribution factors C_1 and C_2 for M_cr (ENV 1993-1-1 Annex F)",
        version="1.0.0",
        summary=(
            "Factors C_1 and C_2 for the elastic critical moment of a beam (G-3301), for ends free to rotate in "
            "plan. C_1 allows for the shape of the moment diagram: 1.88 − 1.40·ψ + 0.52·ψ², not above 2.70, for "
            "end moments, and tabulated values for uniform load and a central point load on simple and "
            "fixed-ended spans. C_2 goes with the height of the load above the shear centre."
        ),
        keywords=(
            "C1 factor",
            "C2 factor",
            "moment distribution factor",
            "elastic critical moment",
            "lateral-torsional buckling",
            "Eurocode 3",
            "moment gradient",
            "欧标",
            "弯矩分布系数",
            "临界弯矩系数",
            "侧扭屈曲",
            "端弯矩比",
        ),
        inputs=(
            Param(
                "loading",
                "end_moments: linear moment diagram between lateral restraints. uniform_load_simple and "
                "point_load_simple: uniform load or central point load on a simply supported span. "
                "uniform_load_fixed and point_load_fixed: the same loads with both ends fixed against rotation "
                "about the major axis.",
                kind="choice",
                choices=(
                    "end_moments",
                    "uniform_load_simple",
                    "point_load_simple",
                    "uniform_load_fixed",
                    "point_load_fixed",
                ),
            ),
            Param(
                "end_moment_ratio",
                "ψ, the smaller end moment over the larger with signs: 1 for uniform moment, -1 for equal moments "
                "in double curvature. Needed for end_moments.",
                symbol="ψ",
                required=False,
                hard_min=-1.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("c1", "Factor for the shape of the moment diagram.", "1", "C_1"),
            Output("c2", "Factor for the height of the load; zero for end moments.", "1", "C_2"),
        ),
        formulas=(
            "end moments: C_1 = 1.88 − 1.40·ψ + 0.52·ψ² ≤ 2.70,   C_2 = 0",
            "uniform load, simple span: C_1 = 1.132, C_2 = 0.459",
            "central point load, simple span: C_1 = 1.365, C_2 = 0.553",
            "uniform load, fixed ends: C_1 = 1.285, C_2 = 1.562",
            "central point load, fixed ends: C_1 = 1.565, C_2 = 1.267",
        ),
        assumptions=("Effective length factor k = 1.0: the ends are free to rotate in plan.",),
        limitations=(
            "C_3, for monosymmetric sections, is not returned.",
            "Other sources give slightly different values (for example 1.127 and 0.454 for uniform load); use "
            "one source consistently, and the one your National Annex or project names.",
        ),
        sources=(ENV_F,),
        related=("mechanical/G-3301", "mechanical/G-3104", "mechanical/G-3013"),
        formula=_formula,
    )
)
