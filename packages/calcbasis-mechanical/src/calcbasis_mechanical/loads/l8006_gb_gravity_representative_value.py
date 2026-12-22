"""mechanical/L-8006 — gravity load representative value GE for seismic action, GB 55002-2021 4.1.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-8006"

# input name -> (combination value coefficient, label)
VARIABLE = {
    "snow_load": (0.5, "snow"),
    "roof_dust_load": (0.5, "roof dust"),
    "floor_live_load_actual": (1.0, "floor live load by actual condition"),
    "floor_live_load_storage": (0.8, "floor live load of book stacks and archives (equivalent uniform)"),
    "floor_live_load_other": (0.5, "other floor live load (equivalent uniform)"),
    "hard_hook_crane_load": (0.3, "suspended weight of hard-hook cranes"),
}

GB_55002 = Source(
    title="GB 55002-2021, General code for seismic precaution of buildings and municipal engineering",
    publisher="Ministry of Housing and Urban-Rural Development of the PRC",
    license_status="method_cited",
    section="4.1.3, Table 4.1.3",
    note="GE = self-weight plus combination values of variable loads: snow 0.5, roof dust 0.5, roof live load "
    "not included, floor live load by actual condition 1.0, equivalent uniform floor live load 0.8 for book "
    "stacks and archives and 0.5 for other civil buildings and municipal works, suspended weight 0.3 for "
    "hard-hook cranes and not included for soft-hook cranes. Read from a public full-text copy with "
    "commentary (yuanlin8.com building code library); GB 50011 Table 5.1.3 has the same values.",
)


def _formula(v, ctx):
    variable = 0.0
    for name, (psi, _) in VARIABLE.items():
        if v[name] is not None:
            variable += psi * v[name]
    if v["roof_live_load"] is not None or v["soft_hook_crane_load"] is not None:
        ctx.warn(
            "not_included",
            "Roof live load and the suspended weight of soft-hook cranes are not included in GE (Table 4.1.3).",
        )
    return {
        "gravity_representative_value": v["dead_load"] + variable,
        "variable_part": variable,
    }


def _load(name: str, text: str, symbol: str) -> Param:
    return Param(name, text, unit="kN", symbol=symbol, required=False, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Gravity load representative value GE for seismic action (GB 55002)",
        version="1.0.0",
        summary=(
            "Representative value of gravity load GE of a storey, mass point or whole structure for seismic "
            "calculations: self-weight plus the variable loads times their combination value coefficients "
            "of GB 55002-2021 Table 4.1.3 (snow and roof dust 0.5, floor live load 1.0, 0.8 or 0.5, hard-hook "
            "crane 0.3; roof live load and soft-hook cranes not included)."
        ),
        keywords=(
            "GB 55002",
            "GB 50011",
            "gravity load representative value",
            "seismic weight",
            "seismic mass",
            "combination value coefficient",
            "重力荷载代表值",
            "组合值系数",
            "计算地震作用时楼面活荷载",
            "地震作用 活荷载取值",
            "活荷载组合值系数",
            "地震质量",
            "抗震",
        ),
        inputs=(
            Param(
                "dead_load",
                "Characteristic self-weight of the structure and its components.",
                unit="kN",
                symbol="G_k",
                hard_min=0.0,
            ),  # fmt: skip
            _load("snow_load", "Characteristic snow load.", "S_k"),
            _load("roof_dust_load", "Characteristic roof dust load.", "Q_ash"),
            _load("floor_live_load_actual", "Floor live load taken by the actual condition.", "Q_act"),
            _load(
                "floor_live_load_storage",
                "Floor live load of book stacks and archives taken as equivalent uniform load.",
                "Q_lib",
            ),  # fmt: skip
            _load("floor_live_load_other", "Other floor live load taken as equivalent uniform load.", "Q_fl"),
            _load("hard_hook_crane_load", "Suspended weight of hard-hook cranes.", "Q_hh"),
            _load("roof_live_load", "Roof live load (not included; for the record only).", "Q_r"),
            _load("soft_hook_crane_load", "Suspended weight of soft-hook cranes (not included).", "Q_sh"),
        ),
        outputs=(
            Output("gravity_representative_value", "Gravity load representative value.", "kN", "G_E"),
            Output(
                "variable_part", "Sum of the combination values of the variable loads.", "kN", "ΣψQ", intermediate=True
            ),  # fmt: skip
        ),
        formulas=(
            "G_E = G_k + Σ ψ_E,i Q_k,i",
            "ψ_E = 0.5 snow, roof dust; 1.0, 0.8, 0.5 floor live load; 0.3 hard-hook crane; 0 roof live load, "
            "soft-hook crane",
        ),
        assumptions=("Loads are given as forces of the same storey, mass point or structure.",),
        limitations=(
            "For hard-hook cranes with a heavy suspended weight the code asks for the actual value; 0.3 is the "
            "ordinary case.",
            "Fire-engine floor loads are not part of GE (commentary to 4.1.3).",
        ),
        sources=(GB_55002,),
        related=("mechanical/L-8101", "mechanical/L-8103"),
        formula=_formula,
    )
)
