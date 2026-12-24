"""mechanical/R-8006 — Prestressed plank with ribs and its topping: stresses (JGJ/T 258)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import _LIBRARY, _MOHURD, _read, not_negative, positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    cube,
    gb50010,
)
from ._prestress import release_strength

CALC_ID = "mechanical/R-8006"
jgjt258 = _read(
    "JGJ/T 258-2011, Technical specification for concrete composite slab with precast ribbed panel",
    _MOHURD,
    2011,
    _LIBRARY + "738efca72b.html",
)


def _formula(v, ctx):
    b, flat, rib, tall, whole = v["width"], v["plate_thickness"], v["rib_width"], v["rib_height"], v["slab_thickness"]
    if rib >= b or flat + tall >= whole:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the rib does not fit the slab.",
            hint="rib_width must be below width, and the rib must end below the top of the slab.",
        )
    if v["tendon_edge"] >= flat:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the tendons must lie in the flat plate.",
            hint="tendon_edge is the distance from the lower face.",
        )
    area = b * flat + rib * tall
    low = (b * flat**2 / 2.0 + rib * tall * (flat + tall / 2.0)) / area
    inertia = (
        b * flat**3 / 12.0
        + b * flat * (low - flat / 2.0) ** 2
        + rib * tall**3 / 12.0
        + rib * tall * (flat + tall / 2.0 - low) ** 2
    )
    lower, upper = inertia / low, inertia / (flat + tall - low)
    full = b * whole**2 / 6.0
    strip, span = b / 1000.0, 1000.0 * v["span"]
    own = v["unit_weight"] * whole / 1000.0
    step = v["prop_span"] * 1000.0 if v["prop_span"] is not None else span
    if step > span * (1.0 + 1e-9):
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: prop_span is larger than span.",
            hint="Leave prop_span out for a plank without props.",
        )
    push, off = 1000.0 * v["prestress"], low - v["tendon_edge"]
    even, bend = push / area, push * off
    # work on the site: prestress at that time, weight and live load
    site = (own + v["site_load"]) * strip * step**2 / 8.0
    bottom = (site - bend) / lower - even
    top = -(site - bend) / upper - even
    empty_top = bend / upper - even
    fck, ftk = release_strength(v["cube_strength"], CALC_ID)
    pull, press = max(bottom, top, empty_top, 0.0), max(-bottom, -top, even + bend / lower)
    # in use: own weight on the plank alone, the rest on the whole slab
    first = own * strip * step**2 / 8.0
    second = (v["finish_load"] + v["live_load"]) * strip * span**2 / 8.0
    if step < span:
        second += own * strip * (span**2 - step**2) / 8.0
    share = first / lower + second / full
    held = even + bend / lower
    limit = CONCRETE[v["concrete"]][2]
    if cube(v["concrete"]) < 40.0:
        ctx.warn("weak_plank", "The plank should be of C40, and at least of C30.")
    uses = (100.0 * pull / ftk, 100.0 * press / (0.8 * fck), 100.0 * max(share - held, 0.0) / limit)
    for use, code, words in zip(
        uses,
        ("site_cracks", "site_crushing", "cracks_in_use"),
        (
            "The plank may crack on the site. Use props or a lower site load.",
            "The compression in the plank is too high on the site.",
            "The lower face may crack in use. Take more prestress or a thicker slab.",
        ),
        strict=True,
    ):
        if use > 100.0 * (1.0 + 1e-9):
            ctx.warn(code, words)
    return {
        "site_tension": pull,
        "site_tension_utilization": uses[0],
        "site_compression": press,
        "site_compression_utilization": uses[1],
        "load_stress": share,
        "prestress_stress": held,
        "net_stress": share - held,
        "crack_utilization": uses[2],
        "first_moment": first / 1e6,
        "second_moment": second / 1e6,
        "plank_modulus": lower / 1e3,
        "slab_modulus": full / 1e3,
        "plank_centre": low,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Prestressed plank with ribs and its topping: stresses (JGJ/T 258)",
        version="1.0.0",
        summary="Stresses of a slab made of a thin prestressed plank with a rib and a cast topping: in the plank while the topping is wet, and at the lower face in use, with the check that no crack forms, to JGJ/T 258.",
        keywords=(
            "precast ribbed plank",
            "PK slab",
            "composite slab",
            "prestressed plank",
            "two stages",
            "crack control",
            "带肋底板",
            "PK板",
            "叠合楼板",
            "预制预应力底板",
            "抗裂验算",
            "两阶段",
            "JGJ/T 258",
        ),
        inputs=(
            positive("span", "Span of the slab.", "m", "l_0"),
            positive("prop_span", "Distance between the props under the plank. Left out: no props.", "m", "l_p", False),
            Param(
                "width",
                "Width of the plank.",
                unit="mm",
                symbol="b",
                default=1000.0,
                default_reason="usual plank",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("plate_thickness", "Thickness of the flat part of the plank.", "mm", "h_p"),
            positive("rib_width", "Width of all ribs together.", "mm", "b_r"),
            positive("rib_height", "Height of the ribs above the flat part.", "mm", "h_r"),
            positive("slab_thickness", "Thickness of the finished slab.", "mm", "h"),
            positive("prestress", "Prestressing force of the plank after all losses.", "kN", "N_p"),
            positive("tendon_edge", "Distance from the lower face to the tendons.", "mm", "a_p"),
            CONCRETE_GRADE,
            positive("cube_strength", "Cube strength of the plank when the topping is cast.", "MPa", "f_cu"),
            Param(
                "site_load",
                "Live load while the topping is wet.",
                unit="kN/m**2",
                symbol="q_1",
                default=1.5,
                default_reason="GB 50666, 9.2.3",
                hard_min=0.0,
            ),
            not_negative("finish_load", "Weight of floor finish and ceiling.", "kN/m**2", "g_2"),
            not_negative("live_load", "Live load in use, characteristic value.", "kN/m**2", "q_2"),
            Param(
                "unit_weight",
                "Unit weight of the concrete.",
                unit="kN/m**3",
                symbol="γ",
                default=25.0,
                default_reason="reinforced concrete",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("crack_utilization", "Tension at the lower face in use against the strength.", "percent", "η_t"),
            Output("site_tension_utilization", "Tension in the plank on the site against the limit.", "percent", "η_1"),
            Output(
                "site_compression_utilization",
                "Compression in the plank on the site against the limit.",
                "percent",
                "η_2",
            ),
            Output("load_stress", "Tension at the lower face from the loads in use.", "MPa", "σ_ck"),
            Output("prestress_stress", "Compression at the lower face from the prestress.", "MPa", "σ_pc"),
            Output("net_stress", "What is left of the tension.", "MPa", "σ_n"),
            Output("site_tension", "Largest tension in the plank on the site.", "MPa", "σ_ct"),
            Output("site_compression", "Largest compression in the plank on the site.", "MPa", "σ_cc"),
            Output("first_moment", "Moment that the plank alone carries.", "kN*m", "M_1"),
            Output("second_moment", "Moment that the finished slab carries.", "kN*m", "M_2"),
            Output("plank_modulus", "Section modulus of the plank at its lower face.", "cm**3", "W_1"),
            Output("slab_modulus", "Section modulus of the finished slab.", "cm**3", "W_0"),
            Output("plank_centre", "Height of the centre of the plank above its lower face.", "mm", "y_1"),
        ),
        formulas=(
            "σ_ck − σ_pc ≤ f_tk, σ_ck = M_1/W_1 + M_2/W_0",
            "M_1 = γ·h·b·l_p²/8, without props l_p = l_0",
            "M_2 = (g_2 + q_2)·b·l_0²/8 + γ·h·b·(l_0² − l_p²)/8",
            "σ_pc = N_p/A + N_p·(y_1 − a_p)/W_1",
            "On the site: moment (γ·h + q_1)·b·l_p²/8 with the prestress, tension ≤ f'_tk, compression ≤ 0.8·f'_ck",
            "W_0 = b·h²/6",
        ),
        assumptions=(
            "Full sections without the steel. The holes in the ribs are not taken off.",
            "The slab rests freely on two supports.",
            "When the props are taken away, the finished slab gets the part of the weight that they carried.",
            "The prestress on the site is taken as the final one.",
        ),
        limitations=(
            "Follows JGJ/T 258-2011.",
            "The bending and shear strength of the slab in its final state are separate checks (mechanical/R-7101, mechanical/R-3001).",
            "Across the ribs the slab is a plain concrete slab with bars. Check its crack width there.",
            "Take ribs of a different concrete or a large hole into account by a smaller rib_width.",
            "A higher prestress acts just after release. Check that state with mechanical/R-8303.",
        ),
        sources=(
            jgjt258("4.2.1, 5.3.1, 5.3.2, 3.1.1", "Two stages of the load, stresses on the site and in use."),
            gb50010("4.1.3, 4.1.4", "Characteristic strengths."),
        ),
        related=(
            "mechanical/R-8005",
            "mechanical/R-8303",
            "mechanical/R-8001",
            "mechanical/R-7101",
        ),
        formula=_formula,
    )
)
