"""mechanical/R-7206 — Concrete stress of a prestressed member during construction (GB/T 50010)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ..foundations._gb import positive
from ._prestress import (
    SCOPE,
    gb50010,
    release_strength,
    signed,
)

CALC_ID = "mechanical/R-7206"


def _formula(v, ctx):
    fck, ftk = release_strength(v["cube_strength"], CALC_ID)
    dynamic = v["dynamic_factor"]
    middle = dynamic * v["axial_force"] * 1e3 / v["section_area"]
    moment = dynamic * v["moment"] * 1e6
    bottom = v["bottom_prestress"] + middle - moment / v["bottom_modulus"]
    top = v["top_prestress"] + middle + moment / v["top_modulus"]
    pressed, pulled = max(bottom, top, 0.0), max(-bottom, -top, 0.0)
    allowed = (1.2 if v["simple_end"] == "yes" else 1.0) * ftk
    result = {
        "bottom_stress": bottom,
        "top_stress": top,
        "largest_compression": pressed,
        "largest_tension": pulled,
        "compression_limit": 0.8 * fck,
        "tension_limit": allowed,
        "compression_utilization": 100.0 * pressed / (0.8 * fck),
        "tension_utilization": 100.0 * pulled / allowed,
    }
    if pressed > 0.8 * fck * (1.0 + 1e-9):
        ctx.warn(
            "compression_too_high",
            "The compression is above 0.8 of the strength at this time. Wait for stronger concrete or stress in steps.",
        )
    if pulled > allowed * (1.0 + 1e-9):
        ctx.warn(
            "tension_too_high",
            "The tension is above the limit, so the member may crack. Change the lifting points, or add tendons on the other side.",
        )
    if pulled > 0.0:
        least = 0.0015 * v["section_area"]
        result["needed_edge_steel"] = least
        steel = v["edge_steel"]
        if steel is not None and steel < least * (1.0 - 1e-9):
            ctx.warn("edge_steel_too_small", "The steel along the pulled edge is below 0.15 % of the section.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete stress of a prestressed member during construction (GB/T 50010)",
        version="1.0.0",
        summary="Stress at both edges while a member is stressed, lifted or carried, and its limits from the strength at that time, to GB/T 50010, 10.1.11 and 10.1.12.",
        keywords=(
            "construction stage",
            "stress at release",
            "lifting",
            "transport",
            "prestressed concrete",
            "tension at the top",
            "GB/T 50010",
            "施工阶段验算",
            "放张",
            "预拉区",
            "吊装",
        ),
        inputs=(
            signed(
                "bottom_prestress",
                "Stress at the bottom edge from the prestress after the first losses, compression positive (mechanical/R-7201).",
                "MPa",
                "σ_pcb",
            ),
            signed("top_prestress", "The same at the top edge.", "MPa", "σ_pct"),
            positive("section_area", "Area of the transformed section.", "mm**2", "A_0"),
            positive(
                "bottom_modulus", "Section modulus of the transformed section for the bottom edge.", "mm**3", "W_b"
            ),
            positive("top_modulus", "Section modulus for the top edge.", "mm**3", "W_t"),
            signed(
                "moment",
                "Moment from the own weight and the loads during construction, positive for tension at the bottom.",
                "kN*m",
                "M_k",
                0.0,
                "no load yet",
            ),
            signed(
                "axial_force", "Axial force of these loads, compression positive.", "kN", "N_k", 0.0, "no axial force"
            ),
            Param(
                "dynamic_factor",
                "Factor for shaking and suction on the moment and the axial force.",
                unit="1",
                symbol="k_d",
                default=1.0,
                default_reason="no shaking",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("cube_strength", "Cube strength of the concrete at this time, 20 to 80 MPa.", "MPa", "f_cur"),
            Param(
                "simple_end",
                "yes: the section lies in the end part of a member on two supports, where 1.2 times the tension is allowed.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a section away from the ends",
            ),
            positive(
                "edge_steel",
                "Bars and bonded tendons along the edge that is pulled. For post-tensioned members only the bars.",
                "mm**2",
                "A_e",
                False,
            ),
        ),
        outputs=(
            Output("bottom_stress", "Stress at the bottom edge. Compression is positive.", "MPa", "σ_b"),
            Output("top_stress", "Stress at the top edge.", "MPa", "σ_t"),
            Output("largest_compression", "Largest compression.", "MPa", "σ_cc"),
            Output("largest_tension", "Largest tension.", "MPa", "σ_ct"),
            Output("compression_limit", "Limit of the compression.", "MPa", "σ_cl"),
            Output("tension_limit", "Limit of the tension.", "MPa", "σ_tl"),
            Output("compression_utilization", "Compression over its limit.", "percent", "η_c"),
            Output("tension_utilization", "Tension over its limit.", "percent", "η_t"),
            Output("needed_edge_steel", "Smallest steel along the pulled edge.", "mm**2", "A_emin"),
        ),
        formulas=(
            "σ_b = σ_pcb + k_d·(N_k/A_0 − M_k/W_b)",
            "σ_t = σ_pct + k_d·(N_k/A_0 + M_k/W_t)",
            "σ_cc = max(σ_b, σ_t, 0), σ_ct = max(−σ_b, −σ_t, 0)",
            "σ_cl = 0.8·f_ckr, η_c = σ_cc/σ_cl",
            "σ_tl = f_tkr, or 1.2·f_tkr in the end parts of a simple member, η_t = σ_ct/σ_tl",
            "f_ckr and f_tkr belong to f_cur, by straight lines between the grades of Tables 4.1.3-1 and 4.1.3-2",
            "σ_ct > 0: A_emin = 0.0015·A_0",
        ),
        assumptions=("The section is not cracked.",),
        limitations=(
            SCOPE,
            "These limits are for members whose edge may be in tension during construction, or that are pressed all over. They say 'should' in the standard.",
            "The steel ratio uses the whole section; A_0 stands in for it here.",
            "The bars along the pulled edge should be at most 14 mm thick and spread evenly.",
            "GB 55008-2021 also asks for a check of the strength at this stage. That check is not done here.",
        ),
        sources=(
            gb50010("10.1.11", "Limits of the stresses during construction."),
            gb50010("10.1.12", "Steel along the pulled edge."),
        ),
        related=(
            "mechanical/R-7201",
            "mechanical/R-7005",
            "mechanical/R-7001",
        ),
        formula=_formula,
    )
)
