"""mechanical/R-9007 — Prestressed wall of a round concrete silo (GB 50077)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    BARS,
    CONCRETE,
    CONCRETE_GRADE,
    STEEL,
    gb50010,
    modulus_of_concrete,
)
from ._silo import SCOPE_SILO, gb50077

CALC_ID = "mechanical/R-9007"

GOALS = ("full", "limited", "partial")


def _formula(v, ctx):
    t = v["thickness"]
    pull = v["pressure"] * v["diameter"] / 2.0
    design = v["goods_factor"] * pull
    fy = STEEL[v["steel"]][1]
    fpy = v["tendon_strength"]
    tendons, bars = v["tendons"], v["bars"]
    strong, soft = fpy * tendons, fy * bars
    strength = (strong + soft) / 1000.0
    degree = strong / (strong + soft)
    ec = modulus_of_concrete(v["concrete"])
    ft = CONCRETE[v["concrete"]][2]
    net = 1000.0 * t - bars - tendons + 200000.0 / ec * bars
    whole = net + v["tendon_modulus"] * 1000.0 / ec * tendons
    push = v["remaining_stress"] * tendons / net
    load = 1000.0 * pull / whole
    left = load - push
    allowed = {"full": 0.0, "limited": ft, "partial": None}[v["crack_class"]]
    if design > strength:
        ctx.warn("too_weak", "The hoop force is larger than the strength of tendons and bars.")
    if not 0.5 <= degree <= 0.65:
        ctx.warn("degree", "5.3.5 advises a share of the prestress from 0.50 to 0.65, and not above 0.75.")
    if allowed is not None and left > allowed + 1e-9:
        ctx.warn(
            "tension", "The concrete is pulled more than this crack class allows. Use more tendons or a thicker wall."
        )
    if allowed is None and left > ft:
        ctx.warn("cracks", "The wall cracks under this load. Check the crack width.")
    need = max((1000.0 * design - soft) / fpy, 0.0)
    goal = 0.0 if allowed is None else allowed
    needed = max((load - goal) * net / v["remaining_stress"], 0.0)
    result = {
        "utilization": 100.0 * design / strength,
        "strength": strength,
        "design_force": design,
        "force": pull,
        "prestress_degree": degree,
        "load_stress": load,
        "prestress_stress": push,
        "net_stress": left,
        "strength_tendons": need,
    }
    if allowed is not None:
        result["crack_tendons"] = needed
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed wall of a round concrete silo (GB 50077)",
        version="1.0.0",
        summary="Hoop strength, share of the prestress and crack class of the wall of a round prestressed concrete silo with tendons and plain bars around it, to GB 50077 and GB/T 50010.",
        keywords=(
            "prestressed silo",
            "hoop tendons",
            "degree of prestress",
            "crack class",
            "silo wall",
            "预应力筒仓",
            "预应力度",
            "环向预应力",
            "仓壁",
            "裂缝控制等级",
            "GB 50077",
        ),
        inputs=(
            positive("pressure", "Side pressure of the goods, characteristic value (R-9004).", "kPa", "p_h"),
            positive("diameter", "Inner diameter of the silo.", "m", "d_n"),
            positive("thickness", "Thickness of the wall.", "mm", "t"),
            CONCRETE_GRADE,
            positive("tendons", "Area of the hoop tendons per metre of height.", "mm**2/m", "A_p"),
            positive("tendon_strength", "Design strength of the tendons.", "MPa", "f_py"),
            positive("remaining_stress", "Stress in the tendons after all losses.", "MPa", "σ_pe"),
            Param(
                "tendon_modulus",
                "Elastic modulus of the tendons.",
                unit="GPa",
                symbol="E_p",
                default=195.0,
                default_reason="strands, GB/T 50010, table 4.2.5",
                hard_min=100.0,
                hard_max=220.0,
            ),
            positive("bars", "Area of the plain hoop bars per metre of height, both faces together.", "mm**2/m", "A_s"),
            BARS,
            Param(
                "crack_class",
                "full: no tension in the concrete. limited: tension up to the tensile strength. partial: cracks are allowed.",
                kind="choice",
                choices=("full", "limited", "partial"),
            ),
            Param(
                "goods_factor",
                "Partial factor of the stored goods.",
                unit="1",
                symbol="γ_Q",
                default=1.3,
                default_reason="GB 50077, 4.1.6",
                hard_min=1.0,
                hard_max=1.6,
            ),
        ),
        outputs=(
            Output("utilization", "Hoop force over the strength.", "percent", "η"),
            Output("strength", "Hoop strength of tendons and bars.", "kN/m", "N_u"),
            Output("design_force", "Design hoop force.", "kN/m", "N_d"),
            Output("force", "Hoop force from the characteristic pressure.", "kN/m", "N_k"),
            Output("prestress_degree", "Share of the tendons in the strength.", "1", "λ"),
            Output("load_stress", "Tension in the concrete from the goods.", "MPa", "σ_ck"),
            Output("prestress_stress", "Compression in the concrete from the tendons.", "MPa", "σ_pc"),
            Output("net_stress", "Stress left in the concrete. Tension is positive.", "MPa", "σ_n"),
            Output("strength_tendons", "Tendons that the strength needs with these bars.", "mm**2/m", "A_p1"),
            Output("crack_tendons", "full, limited: tendons that the crack class needs.", "mm**2/m", "A_p2"),
        ),
        formulas=(
            "N_k = p_h·d_n/2, N_d = γ_Q·N_k",
            "N_u = f_py·A_p + f_y·A_s, η = N_d/N_u",
            "λ = f_py·A_p/(f_py·A_p + f_y·A_s)",
            "σ_ck = N_k/A_0, A_0 = A_n + E_p/E_c·A_p, A_n = t − A_s − A_p + E_s/E_c·A_s",
            "σ_pc = σ_pe·A_p/A_n",
            "σ_n = σ_ck − σ_pc: full ≤ 0, limited ≤ f_tk",
            "A_p1 = (N_d − f_y·A_s)/f_py, A_p2 = (σ_ck − limit)·A_n/σ_pe",
        ),
        assumptions=(
            "The hoop force is even over the thickness of the wall. No bending from uneven pressure or temperature.",
            "Bonded tendons. The stress after all losses is the mean around the ring.",
        ),
        limitations=(
            SCOPE_SILO,
            "Friction in the ducts makes the prestress uneven around the ring. Take the losses from R-7001 and R-7003.",
            "The first filling, the empty silo with full prestress and the anchor buttresses need their own checks.",
            "The largest side pressure, with the factor for emptying, comes from R-9004.",
        ),
        sources=(
            gb50077("5.3.1 to 5.3.5", "Crack classes and share of the prestress of silo walls."),
            gb50010("7.1.5 and 10.1.6", "Stresses in the concrete from the load and from the prestress."),
        ),
        related=(
            "mechanical/R-9001",
            "mechanical/R-9004",
            "mechanical/R-7001",
        ),
        formula=_formula,
    )
)
