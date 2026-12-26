"""mechanical/X-6002 — usual strength and loading of amine solutions."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from ._common import positive

CALC_ID = "mechanical/X-6002"


PETROWIKI = Source(
    title="Sour gas sweetening",
    publisher="PetroWiki, Society of Petroleum Engineers",
    license_status="method_cited",
    url="https://petrowiki.spe.org/Sour_gas_sweetening",
    note="Ranges of strength and loading.",
)
RANGES = {
    "MEA": (0.15, 0.22, 0.25, 0.33, 61.08),
    "DEA": (0.25, 0.40, 0.35, 0.63, 105.14),
    "DGA": (0.50, 0.70, 0.30, 0.40, 105.14),
    "MDEA": (0.30, 0.50, 0.40, 0.55, 119.16),
}


def _formula(v, ctx):
    weak, strong, low, high, mass = RANGES[v["amine"]]
    strength = v["strength"] if v["strength"] is not None else 0.5 * (weak + strong)
    loading = v["loading"] if v["loading"] is not None else 0.5 * (low + high)
    if strength > strong or loading > high:
        ctx.warn("above_range", "Above the usual range: check corrosion, material and inhibitor.")
    if strength < weak or loading < low:
        ctx.warn("below_range", "Below the usual range: more solution is pumped and heated than needed.")
    carried = 1000.0 * strength * loading / mass
    out = {
        "strength_low": weak,
        "strength_high": strong,
        "loading_low": low,
        "loading_high": high,
        "strength_used": strength,
        "loading_used": loading,
        "capacity": carried,
    }
    if v["acid_gas_flow"] is not None:
        out["solution_flow"] = 1000.0 * v["acid_gas_flow"] / carried
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Amine solutions: usual strength and loading, and the acid gas they carry",
        version="1.0.0",
        summary=(
            "Usual strength and acid gas loading of solutions of MEA, DEA, DGA and MDEA, whether a given solution "
            "lies inside, the acid gas it carries per kilogram, and the solution needed for an acid gas flow."
        ),
        keywords=(
            "amine concentration range",
            "acid gas loading range",
            "MEA DEA MDEA DGA typical",
            "rich loading limit amine",
            "sweetening solution strength",
            "胺液浓度范围",
            "酸气负荷",
            "MEA DEA MDEA 常用浓度",
            "脱硫胺液",
            "胺液负荷上限",
        ),
        inputs=(
            Param("amine", "The amine.", kind="choice", choices=("MEA", "DEA", "DGA", "MDEA")),
            Param(
                "strength",
                "Mass fraction of amine in the solution; without it the middle of the range.",
                symbol="w",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=0.9,
                required=False,
            ),
            Param(
                "loading",
                "Acid gas picked up per mole of amine; without it the middle of the range.",
                symbol="a_L",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.5,
                required=False,
            ),
            positive("acid_gas_flow", "Acid gas to be removed.", "kmol/h", "n_A", required=False),
        ),
        outputs=(
            Output("strength_low", "Lower end of the usual strength.", "1", "w_1"),
            Output("strength_high", "Upper end of the usual strength.", "1", "w_2"),
            Output("loading_low", "Lower end of the usual loading.", "1", "a_1"),
            Output("loading_high", "Upper end of the usual loading.", "1", "a_2"),
            Output("strength_used", "Strength used.", "1", "w_u"),
            Output("loading_used", "Loading used.", "1", "a_u"),
            Output("capacity", "Acid gas carried per kilogram of solution.", "mol/kg", "b_A"),
            Output("solution_flow", "Solution needed.", "kg/h", "m_S"),
        ),
        formulas=(
            "MEA: w = 0.15 to 0.22, a_L = 0.25 to 0.33",
            "DEA: w = 0.25 to 0.40, a_L = 0.35 to 0.63",
            "DGA: w = 0.50 to 0.70, a_L = 0.30 to 0.40",
            "MDEA: w = 0.30 to 0.50, a_L = 0.40 to 0.55",
            "b_A = 1000·w_u·a_u/M",
            "m_S = 1000·n_A/b_A",
        ),
        assumptions=(
            "M in g/mol: MEA 61.08, DEA and DGA 105.14, MDEA 119.16.",
            "The loading is the pickup, moles of acid gas over moles of amine circulated.",
        ),
        limitations=(
            (
                "The ranges are habits, set by corrosion and by foaming. Inhibitors, stainless steel and other "
                "sources allow more."
            ),
            "If the pickup can be reached depends on the partial pressure and the temperature.",
        ),
        sources=(PETROWIKI,),
        related=(
            "mechanical/X-6001",
            "mechanical/X-6003",
            "mechanical/X-6004",
        ),
        formula=_formula,
    )
)
