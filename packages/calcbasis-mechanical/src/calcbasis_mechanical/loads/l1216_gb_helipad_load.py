"""mechanical/L-1216 — rooftop helipad loads, GB 55001-2021 4.2.11 and GB 50009-2012 5.6.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import gb50009, gb55001

CALC_ID = "mechanical/L-1216"
CLASS = {"light": (20.0, 0.20), "medium": (40.0, 0.25), "heavy": (60.0, 0.30)}  # kN, square side m
EQUIVALENT_MIN = 5.0
DYNAMIC = 1.4


def _formula(v, ctx):
    load, side = CLASS[v["helicopter_class"]]
    out = {
        "local_load": load,
        "contact_side": side,
        "contact_pressure": load / side**2,
        "minimum_equivalent_load": EQUIVALENT_MIN,
        "combination_factor": 0.7,
        "frequent_factor": 0.6,
        "quasi_permanent_factor": 0.0,
    }
    if v["hydraulic_gear"] == "yes":
        out["dynamic_local_load"] = DYNAMIC * load
        ctx.warn("slab_and_beams", "The dynamic factor 1.4 applies to slabs and beams only (GB 50009 5.6.3).")
    ctx.warn("actual_type", "Use the actual maximum take-off weight when the helicopter type is known.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Rooftop helipad load (GB 55001)",
        version="1.0.0",
        summary=(
            "Local load of a rooftop helipad without type data (light 20 kN on 0.20 m square, medium 40 kN on "
            "0.25 m, heavy 60 kN on 0.30 m), the 5.0 kN/m² minimum equivalent uniform load and ψ factors (GB "
            "55001-2021 4.2.11), with the dynamic factor 1.4 for hydraulic landing gear (GB 50009 5.6.3)."
        ),
        keywords=(
            "GB 55001",
            "helipad",
            "helicopter landing",
            "直升机停机坪",
            "屋面停机坪荷载",
            "局部荷载",
            "动力系数",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "helicopter_class",
                "light (2 t), medium (4 t) or heavy (6 t) maximum take-off weight.",
                kind="choice",
                choices=tuple(CLASS),
            ),  # fmt: skip
            Param(
                "hydraulic_gear",
                "yes for hydraulic tyred landing gear (dynamic factor 1.4).",
                kind="choice",
                choices=("yes", "no"),
                default="yes",
                default_reason="Common landing gear; GB 50009 5.6.3.",
            ),  # fmt: skip
        ),
        outputs=(
            Output("local_load", "Local load characteristic value.", "kN", "P_k"),
            Output("dynamic_local_load", "Local load with the dynamic factor.", "kN", "1.4 P_k"),
            Output("minimum_equivalent_load", "Least equivalent uniform load.", "kN/m^2", "q_eq,min"),
            Output("contact_side", "Side of the square contact area.", "m", "a"),
            Output("contact_pressure", "Pressure on the contact area.", "kN/m^2", "P_k/a²"),
            Output("combination_factor", "Combination value factor.", "1", "ψ_c"),
            Output("frequent_factor", "Frequent value factor.", "1", "ψ_f"),
            Output("quasi_permanent_factor", "Quasi-permanent value factor.", "1", "ψ_q"),
        ),
        formulas=(
            "P_k = 20, 40, 60 kN on a = 0.20, 0.25, 0.30 m; q_eq ≥ 5.0 kN/m²",
            "P_d = 1.4 P_k (hydraulic gear, slabs and beams)",
        ),  # fmt: skip
        assumptions=("Table 4.2.11 applies when the helicopter type is unknown.",),
        limitations=("Conversion of the local load to an equivalent uniform load for a given slab is not done here.",),
        sources=(
            gb55001(
                "4.2.11, Table 4.2.11",
                "Light (2 t) 20 kN on 0.20 m × 0.20 m, medium (4 t) 40 kN on 0.25 m × 0.25 m, heavy (6 t) "
                "60 kN on 0.30 m × 0.30 m; equivalent uniform load not below 5.0 kN/m²; ψc 0.7, ψf 0.6, "
                "ψq 0.",
            ),  # fmt: skip
            gb50009(
                "5.6.3", "Helicopter roof loads × dynamic factor 1.4 for hydraulic tyred gear, to slabs and beams only."
            ),  # fmt: skip
        ),
        related=("mechanical/L-1209", "mechanical/L-1217"),
        formula=_formula,
    )
)
