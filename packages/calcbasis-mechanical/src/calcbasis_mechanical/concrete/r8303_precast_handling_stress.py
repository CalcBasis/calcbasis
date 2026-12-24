"""mechanical/R-8303 — Stresses in a precast member during lifting and building (GB 50666)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._beam import (
    STEEL,
    gb50010,
)
from ._prestress import gb50666, release_strength, signed

CALC_ID = "mechanical/R-8303"


def _formula(v, ctx):
    fck, ftk = release_strength(v["cube_strength"], CALC_ID)
    moment = v["moment"] * 1e6
    axial = v["prestress"] * 1e3
    inner = axial * v["prestress_offset"]
    even = axial / v["area"]
    bottom = even + (inner - moment) / v["bottom_modulus"]
    top = even - (inner - moment) / v["top_modulus"]
    press, pull = max(top, bottom, 0.0), max(-top, -bottom, 0.0)
    share = 1.2 if v["end_section"] == "yes" else 1.0
    if v["end_section"] == "yes" and axial <= 0.0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the higher limit only holds at the end of a prestressed member.",
            hint="Set end_section to no, or give prestress.",
        )
    result = {
        "bottom_stress": bottom,
        "top_stress": top,
        "compression": press,
        "compression_limit": 0.8 * fck,
        "compression_utilization": 100.0 * press / (0.8 * fck),
        "tension": pull,
        "tension_limit": share * ftk,
        "tension_utilization": 100.0 * pull / (share * ftk),
        "compression_strength": fck,
        "tension_strength": ftk,
    }
    if press > 0.8 * fck * (1.0 + 1e-9):
        ctx.warn(
            "crushing",
            "The compression is too high for the strength at this time. Wait until the concrete is stronger.",
        )
    if v["cracks_allowed"] == "yes":
        if axial > 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the steel check is for members without prestress.",
                hint="Set cracks_allowed to no.",
            )
        if v["bars"] is None or v["effective_depth"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: a member that may crack also needs bars and effective_depth.",
                hint="The steel must carry the tension.",
            )
        stress = abs(moment) / (0.87 * v["effective_depth"] * v["bars"])
        limit = 0.7 * STEEL[v["steel"]][0]
        result.update({"steel_stress": stress, "steel_limit": limit, "steel_utilization": 100.0 * stress / limit})
        if stress > limit * (1.0 + 1e-9):
            ctx.warn("steel_stress", "The steel stress is too high. Add steel or lifting points.")
    elif pull > share * ftk * (1.0 + 1e-9):
        ctx.warn("cracks", "The member cracks. Add lifting points, wait longer, or allow cracks and check the steel.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Stresses in a precast member during lifting and building (GB 50666)",
        version="1.0.0",
        summary="Edge stresses of a precast member under a moment and prestress while it is lifted, moved or loaded by building work, the limits for the strength at that time, and the steel stress if cracks are allowed, to GB 50666, 9.2.3.",
        keywords=(
            "precast",
            "handling stress",
            "construction stage",
            "cracking",
            "prestress",
            "GB 50666",
            "施工阶段验算",
            "吊装验算",
            "预制构件",
            "混凝土拉应力",
            "叠合板",
        ),
        inputs=(
            positive(
                "cube_strength",
                "Cube strength of the concrete at this time, from cubes stored beside the member.",
                "MPa",
                "f'_cu",
            ),
            signed(
                "moment",
                "Moment under the equivalent weight and building loads, characteristic. Positive if it pulls at the bottom.",
                "kN*m",
                "M_k",
            ),
            positive("area", "Area of the section.", "mm**2", "A"),
            positive("bottom_modulus", "Section modulus for the bottom edge. A rectangle has b·h²/6.", "mm**3", "W_b"),
            positive("top_modulus", "Section modulus for the top edge.", "mm**3", "W_t"),
            zero("prestress", "Force of the tendons after the losses so far.", "kN", "N_p", "no tendons"),
            signed(
                "prestress_offset",
                "Distance of the tendons below the centre of the section.",
                "mm",
                "e_p",
                0.0,
                "tendons in the centre",
            ),
            Param(
                "end_section",
                "Is this the end section of a prestressed member? Then 1.2 times the tensile strength is allowed.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="a section in the span",
            ),
            Param(
                "cracks_allowed",
                "May the member crack while it is handled? Then the steel is checked.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="no cracks wanted",
            ),
            positive("bars", "Steel on the side in tension, if cracks are allowed.", "mm**2", "A_s", False),
            positive("effective_depth", "Its effective depth.", "mm", "h_0", False),
            Param(
                "steel",
                "Grade of the bars.",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
        ),
        outputs=(
            Output("tension_utilization", "Tension at the edge against its limit.", "percent", "η_t"),
            Output("compression_utilization", "Compression at the edge against its limit.", "percent", "η_c"),
            Output("bottom_stress", "Stress at the bottom edge. Compression is positive.", "MPa", "σ_b"),
            Output("top_stress", "Stress at the top edge. Compression is positive.", "MPa", "σ_t"),
            Output("tension", "Largest tension.", "MPa", "σ_ct"),
            Output("tension_limit", "Its limit.", "MPa", "σ_tl"),
            Output("compression", "Largest compression.", "MPa", "σ_cc"),
            Output("compression_limit", "Its limit.", "MPa", "σ_cl"),
            Output("compression_strength", "Characteristic strength in compression at this time.", "MPa", "f'_ck"),
            Output("tension_strength", "Characteristic strength in tension at this time.", "MPa", "f'_tk"),
            Output("steel_stress", "Steel stress in the cracked section.", "MPa", "σ_s"),
            Output("steel_limit", "Its limit.", "MPa", "σ_sl"),
            Output("steel_utilization", "Check of the steel.", "percent", "η_s"),
        ),
        formulas=(
            "σ_b = N_p/A + (N_p·e_p − M_k)/W_b",
            "σ_t = N_p/A − (N_p·e_p − M_k)/W_t",
            "Compression: σ_cc ≤ 0.8·f'_ck",
            "Tension: σ_ct ≤ f'_tk, or 1.2·f'_tk at the end of a prestressed member",
            "With cracks allowed: σ_s = M_k/(0.87·h_0·A_s) ≤ 0.7·f_yk",
        ),
        assumptions=(
            "The section stays elastic, and the full concrete section counts.",
            "f'_ck and f'_tk follow from the cube strength by straight lines between the grades of GB/T 50010.",
        ),
        limitations=(
            "Follows GB 50666-2011. No newer edition was found in December 2026; check before use.",
            "The moment must contain the dynamic factor or the suction of the mould (mechanical/R-8301).",
            "The cube strength must lie between 20 and 80 MPa.",
            "The building load on a topped slab is at least 1.5 kPa during casting.",
            "If the design gives other limits, those count.",
        ),
        sources=(
            gb50666("9.2.3, 9.2.2", "Limits of the stresses during building."),
            gb50010("4.1.3, 7.1.4", "Strengths and the steel stress of a cracked section."),
        ),
        related=(
            "mechanical/R-8301",
            "mechanical/R-8302",
            "mechanical/R-8001",
            "mechanical/R-7111",
        ),
        formula=_formula,
    )
)
