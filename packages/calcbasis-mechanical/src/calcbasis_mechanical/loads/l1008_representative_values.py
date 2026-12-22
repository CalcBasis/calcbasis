"""mechanical/L-1008 — characteristic, combination, frequent and quasi-permanent values of a variable action."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-1008"

# EN 1990 Table A1.1: ψ0, ψ1, ψ2
FACTORS = {
    "imposed_a_residential": (0.7, 0.5, 0.3),
    "imposed_b_office": (0.7, 0.5, 0.3),
    "imposed_c_congregation": (0.7, 0.7, 0.6),
    "imposed_d_shopping": (0.7, 0.7, 0.6),
    "imposed_e_storage": (1.0, 0.9, 0.8),
    "traffic_f_up_to_30_kn": (0.7, 0.7, 0.6),
    "traffic_g_30_to_160_kn": (0.7, 0.5, 0.3),
    "imposed_h_roof": (0.0, 0.0, 0.0),
    "snow_nordic_or_above_1000_m": (0.7, 0.5, 0.2),
    "snow_up_to_1000_m": (0.5, 0.2, 0.0),
    "wind": (0.6, 0.2, 0.0),
    "temperature": (0.6, 0.5, 0.0),
}
NAMES = ("combination_factor", "frequent_factor", "quasi_permanent_factor")


def _formula(v, ctx):
    given = [v[n] for n in NAMES]
    if v["action"] == "own_factors":
        if None in given:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: own_factors needs all three factors.",
                hint="Give combination_factor, frequent_factor and quasi_permanent_factor of your code.",
            )
        factors = given
    else:
        if any(x is not None for x in given):
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: the factors come from the action type.",
                hint="Choose own_factors to enter them.",
            )
        factors = FACTORS[v["action"]]
    if not factors[0] >= factors[1] >= factors[2]:
        ctx.warn("factor_order", "Usually ψ0 ≥ ψ1 ≥ ψ2; check the factors.")
    value = v["characteristic_value"]
    return {
        "combination_value": factors[0] * value,
        "frequent_value": factors[1] * value,
        "quasi_permanent_value": factors[2] * value,
        "combination_factor_used": factors[0],
        "frequent_factor_used": factors[1],
        "quasi_permanent_factor_used": factors[2],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Representative values of a variable load",
        version="1.0.0",
        summary="Combination, frequent and quasi-permanent value of an imposed, snow, wind or temperature load from its characteristic value, with the factors of EN 1990 Table A1.1 or your own factors, for example of GB 50009.",
        keywords=(
            "representative value",
            "psi factors",
            "combination value",
            "frequent value",
            "quasi-permanent value",
            "EN 1990",
            "Table A1.1",
            "荷载代表值",
            "组合值系数",
            "频遇值",
            "准永久值",
            "ψ0 ψ1 ψ2",
        ),
        inputs=(
            Param(
                "characteristic_value",
                "Characteristic value of the variable load.",
                unit="kN/m^2",
                symbol="Q_k",
                hard_min=0.0,
            ),
            Param(
                "action",
                "Type of load by EN 1990 Table A1.1, or own_factors.",
                kind="choice",
                choices=(*FACTORS, "own_factors"),
            ),
            Param(
                "combination_factor",
                "Factor of the combination value.",
                symbol="ψ_0",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "frequent_factor",
                "Factor of the frequent value.",
                symbol="ψ_1",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
            Param(
                "quasi_permanent_factor",
                "Factor of the quasi-permanent value.",
                symbol="ψ_2",
                required=False,
                hard_min=0.0,
                hard_max=1.0,
            ),
        ),
        outputs=(
            Output("combination_value", "Combination value.", "kN/m^2", "ψ_0 Q_k"),
            Output("frequent_value", "Frequent value.", "kN/m^2", "ψ_1 Q_k"),
            Output("quasi_permanent_value", "Quasi-permanent value.", "kN/m^2", "ψ_2 Q_k"),
            Output("combination_factor_used", "Factor used for the combination value.", "1", "ψ_0,used"),
            Output("frequent_factor_used", "Factor used for the frequent value.", "1", "ψ_1,used"),
            Output("quasi_permanent_factor_used", "Factor used for the quasi-permanent value.", "1", "ψ_2,used"),
        ),
        formulas=(
            "combination value = ψ_0 Q_k",
            "frequent value = ψ_1 Q_k",
            "quasi-permanent value = ψ_2 Q_k",
        ),
        assumptions=("The factors are the recommended values of EN 1990 for buildings.",),
        limitations=(
            "The National Annex can set other factors.",
            "GB 50009 3.1.5 and 3.1.6 define the values in the same way; take its factors from the load table and use own_factors.",
        ),
        sources=(
            Source(
                title="EN 1990:2002+A1:2005, Eurocode — Basis of structural design",
                publisher="CEN",
                license_status="method_cited",
                section="4.1.3 and Table A1.1",
                note="Factors read from a public PDF copy; a National Annex may set others.",
            ),
        ),
        related=(
            "mechanical/L-1002",
            "mechanical/L-1202",
        ),
        formula=_formula,
    )
)
