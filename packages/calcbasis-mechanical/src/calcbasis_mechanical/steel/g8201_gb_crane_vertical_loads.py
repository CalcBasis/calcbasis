"""mechanical/G-8201 — GB 50009 crane vertical wheel loads: dynamic factor, multi-crane reduction, ψ factors."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

CALC_ID = "mechanical/G-8201"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

GB50009_6 = Source(
    title="GB 50009-2012 Load code for the design of building structures, chapter 6 (crane loads)",
    publisher="China Architecture & Building Press",
    license_status="method_cited",
    section="6.1.1, 6.2.1, 6.2.2 Table 6.2.2, 6.3.1, 6.4.1 Table 6.4.1",
    note="Vertical crane load: maximum or minimum wheel load from the crane maker (6.1.1). Dynamic factor for crane "
    "girders and their connections: 1.05 for suspended cranes, hoists and soft-hook cranes of class A1 to A5; 1.1 "
    "for soft-hook A6 to A8, hard-hook and special cranes (6.3.1). Bents: at most 2 cranes per bent for a single "
    "span, 4 for multiple spans (6.2.1); reduction factors for 2, 3, 4 cranes: 0.90, 0.85, 0.80 for A1 to A5 and "
    "0.95, 0.90, 0.85 for A6 to A8 (Table 6.2.2). ψc/ψf/ψq: soft hook A1 to A3 0.70/0.60/0.50, A4 and A5 0.70/0.70/"
    "0.60, A6 and A7 0.70/0.70/0.70; hard hook and soft hook A8 0.95/0.95/0.95 (Table 6.4.1). Read from the text "
    "of the yuanlin8.com copy of GB 50009-2012 on 2026-12-20; chapter 6 is not marked as superseded by GB "
    "55001-2021 there.",
)
_REDUCTION = {"light": {1: 1.0, 2: 0.90, 3: 0.85, 4: 0.80}, "heavy": {1: 1.0, 2: 0.95, 3: 0.90, 4: 0.85}}


def dynamic_factor(crane_class: int, hook: str) -> float:
    """GB 50009 6.3.1."""
    if hook == "soft" and crane_class <= 5:
        return 1.05
    return 1.1


def psi_factors(crane_class: int, hook: str) -> tuple[float, float, float]:
    """GB 50009 Table 6.4.1: (ψc, ψf, ψq)."""
    if hook == "hard" or crane_class == 8:
        return 0.95, 0.95, 0.95
    if crane_class <= 3:
        return 0.70, 0.60, 0.50
    if crane_class <= 5:
        return 0.70, 0.70, 0.60
    return 0.70, 0.70, 0.70


def _formula(v, ctx):
    pmax, pmin, cls, hook, n = v["max_wheel_load"], v["min_wheel_load"], v["crane_class"], v["hook"], v["cranes"]
    if hook not in ("soft", "hard"):
        raise CalcError("invalid_value", "hook must be soft or hard.", hint="Use 'soft' or 'hard'.")
    if pmin is not None and pmin > pmax:
        raise CalcError("invalid_value", "The minimum wheel load exceeds the maximum.", hint="Swap the wheel loads.")
    mu = dynamic_factor(cls, hook)
    beta = _REDUCTION["light" if cls <= 5 else "heavy"][n]
    psi_c, psi_f, psi_q = psi_factors(cls, hook)
    if n > 2:
        ctx.warn("many_cranes", "GB 50009 6.2.1: more than 2 cranes per bent only for multi-span buildings, and at "
                 "most 2 for horizontal loads.")  # fmt: skip
    out = {
        "dynamic_factor": mu,
        "girder_wheel_load": mu * pmax,
        "reduction_factor": beta,
        "bent_wheel_load_max": beta * pmax,
        "combination_factor": psi_c,
        "frequent_factor": psi_f,
        "quasi_permanent_factor": psi_q,
    }
    if pmin is not None:
        out["bent_wheel_load_min"] = beta * pmin
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Crane vertical wheel loads and dynamic factor (GB 50009)",
        version="1.0.0",
        summary=(
            "Characteristic crane wheel loads for crane girders (with the GB 50009 dynamic factor 1.05 or 1.1) and "
            "for bents (with the multi-crane reduction factor), plus the combination, frequent and quasi-permanent "
            "factors of the crane load."
        ),
        keywords=(
            "crane wheel load",
            "crane dynamic factor",
            "GB 50009 crane",
            "multiple crane reduction",
            "吊车轮压",
            "吊车 动力系数",
            "多台吊车 折减系数",
            "吊车荷载 组合值系数",
        ),
        inputs=(
            Param("max_wheel_load", "Maximum wheel load from the crane maker.", unit="kN", symbol="P_max", **_POS),
            Param(
                "min_wheel_load",
                "Minimum wheel load from the crane maker.",
                unit="kN",
                symbol="P_min",
                required=False,
                hard_min=0.0,
            ),
            Param(
                "crane_class",
                "Crane working class A1 to A8 (enter 1 to 8).",
                unit="1",
                symbol="A",
                hard_min=1,
                hard_max=8,
                whole=True,
            ),
            Param(
                "hook",
                "soft: hook crane (suspended cranes and hoists too). hard: clamp, rake or other rigid hook crane.",
                kind="choice",
                choices=("soft", "hard"),
            ),
            Param(
                "cranes",
                "Number of cranes combined on the bent (1 to 4).",
                unit="1",
                symbol="n",
                required=False,
                default=2,
                default_reason="GB 50009 6.2.1: up to 2 cranes per bent for a single-span building.",
                hard_min=1,
                hard_max=4,
                whole=True,
            ),
        ),  # fmt: skip
        outputs=(
            Output("girder_wheel_load", "Wheel load for crane girders and connections, μ·P_max.", "kN", "μP_max"),
            Output("bent_wheel_load_max", "Maximum wheel load for the bent, β·P_max.", "kN", "βP_max"),
            Output("bent_wheel_load_min", "Minimum wheel load for the bent, β·P_min.", "kN", "βP_min"),
            Output("dynamic_factor", "Dynamic factor μ.", "1", "μ"),
            Output("reduction_factor", "Multi-crane reduction factor β.", "1", "β"),
            Output("combination_factor", "ψ_c.", "1", "ψ_c"),
            Output("frequent_factor", "ψ_f.", "1", "ψ_f"),
            Output("quasi_permanent_factor", "ψ_q.", "1", "ψ_q"),
        ),  # fmt: skip
        formulas=(
            "μ = 1.05 (soft hook A1–A5, suspended) or 1.1 (A6–A8, hard hook)",
            "β = 0.90/0.85/0.80 (A1–A5) or 0.95/0.90/0.85 (A6–A8) for 2/3/4 cranes",
            "girder: μ·P_max;   bent: β·P_max, β·P_min",
        ),
        assumptions=("Wheel loads are characteristic values from the crane maker.",),
        limitations=("Horizontal crane loads are in G-8202; ASCE 7 and EN 1991-3 crane rules are not covered.",),
        sources=(GB50009_6,),
        related=("mechanical/G-8202", "mechanical/G-8212"),
        formula=_formula,
    )
)
