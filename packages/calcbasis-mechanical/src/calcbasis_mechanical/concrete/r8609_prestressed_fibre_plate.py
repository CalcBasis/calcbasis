"""mechanical/R-8609 — Beam strengthened with a prestressed carbon fibre plate (GB 50367)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive, zero
from ._strengthen import (
    CRUSH,
    OLD_CONCRETE,
    OLD_STEEL,
    SCOPE_STRENGTHEN,
    SPARE,
    STEEL_MODULUS,
    gb50367,
    old_limit,
    old_strength,
    root,
)

CALC_ID = "mechanical/R-8609"
SLIP = {"flat": 2.0, "wave": 1.0}  # mm, table 11.2.1


def _formula(v, ctx):
    if v["effective_depth"] >= v["depth"] or v["top_bar_edge"] >= v["effective_depth"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below depth, and top_bar_edge below effective_depth.",
            hint="Measure both from the compression face.",
        )
    b, h, h0, top, stress, fy = (
        v["width"],
        v["depth"],
        v["effective_depth"],
        v["top_bar_edge"],
        v["old_concrete_strength"],
        v["old_steel_strength"],
    )
    area, modulus, start = v["plate_width"] * v["plate_thickness"], v["plate_modulus"], v["jacking_stress"]
    if v["plate_width"] > b:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: the plate is wider than the section.",
            hint="plate_width is the sum of all plates side by side.",
        )
    if start >= v["plate_strength"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: jacking_stress must be below plate_strength.",
            hint="Leave room for the load that comes later.",
        )
    slip = SLIP[v["anchor"]] / (1000.0 * v["plate_length"]) * modulus
    relax = 0.022 * start
    pressed = 4.0 * area * (start - slip) / (b * h)
    ratio = (area * modulus / STEEL_MODULUS + v["bars"]) / (b * h0)
    creep = (55.0 + 300.0 * pressed / v["cube_strength"]) / (1.0 + 15.0 * ratio)
    heat = v["temperature_change"] * 9e-6 * modulus
    loss = slip + relax + creep + heat
    left = start - loss
    if left <= 0.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the losses of {loss:.4g} MPa use up the whole prestress.",
            hint="Jack to a higher stress or take a longer plate.",
        )
    pull, push = fy * v["bars"], fy * v["top_bars"]

    def reached(x):
        return min(max(left + modulus * CRUSH * (0.8 * h / x - 1.0), 0.0), v["plate_strength"])

    limit = old_limit(fy)
    most = 0.85 * limit * h0
    x = root(lambda x: stress * b * x + push - pull - reached(x) * area, 1e-6 * h, h)
    if x > most:
        ctx.warn("much_steel", "The compression zone is deeper than allowed. The strength is taken at the limit depth.")
        x = most
    if push > 0.0 and x < 2.0 * top:
        x = 2.0 * top
        strength = reached(x) * area * (h - top) + pull * (h0 - top)
    else:
        strength = stress * b * x * (h - x / 2.0) + push * (h - top) - pull * (h - h0)
    before = old_strength(b, h0, top, stress, pull, push, limit)
    if reached(x) < v["plate_strength"] * (1.0 - 1e-9):
        ctx.warn(
            "plate_not_full",
            "The concrete crushes before the plate reaches its design strength. The lower stress is used.",
        )
    if v["moment"] * 1e6 > strength * (1.0 + 1e-9):
        ctx.warn("too_weak", "The strengthened section is still too weak.")
    return {
        "utilization": 100.0 * v["moment"] * 1e6 / strength,
        "strength": strength / 1e6,
        "old_strength": before / 1e6,
        "gain": 100.0 * (strength / before - 1.0),
        "loss": loss,
        "remaining_stress": left,
        "slip_loss": slip,
        "relaxation_loss": relax,
        "creep_loss": creep,
        "temperature_loss": heat,
        "concrete_stress": pressed,
        "plate_stress": reached(x),
        "depth": x,
        "largest_depth": most,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Beam strengthened with a prestressed carbon fibre plate (GB 50367)",
        version="1.0.0",
        summary="Loss of prestress and bending strength of a rectangular concrete beam or slab with a tensioned carbon fibre plate that is anchored at its ends, to GB 50367.",
        keywords=(
            "strengthening",
            "prestressed CFRP plate",
            "carbon fibre",
            "prestress loss",
            "beam",
            "bending strength",
            "预应力碳纤维板",
            "碳纤维复合板",
            "预应力损失",
            "加固",
            "受弯",
            "GB 50367",
        ),
        inputs=(
            positive("moment", "Design moment after the work, with the part that acted before.", "kN*m", "M"),
            positive("width", "Width of the section.", "mm", "b"),
            positive("depth", "Depth of the section.", "mm", "h"),
            positive("effective_depth", "Depth from the compression face to the old bars.", "mm", "h_0"),
            OLD_CONCRETE,
            positive("cube_strength", "Cube strength of the concrete when the plate is tensioned.", "MPa", "f_cu"),
            positive("bars", "Old tension bars.", "mm**2", "A_s0"),
            OLD_STEEL,
            zero("top_bars", "Old compression bars.", "mm**2", "A_s2", "left out"),
            Param(
                "top_bar_edge",
                "Distance from the compression face to these bars.",
                unit="mm",
                symbol="a_2",
                default=40.0,
                default_reason="usual cover",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            positive("plate_width", "Width of the plates, all side by side.", "mm", "b_f"),
            positive("plate_thickness", "Thickness of the plate.", "mm", "t_f"),
            positive("plate_strength", "Design strength of the plate, from table 4.3.4-1 of the code.", "MPa", "f_f"),
            positive("plate_modulus", "Modulus of the plate.", "MPa", "E_f"),
            positive("plate_length", "Clear distance between the two anchors.", "m", "l"),
            positive("jacking_stress", "Stress to which the plate is tensioned.", "MPa", "σ_con"),
            Param(
                "anchor",
                "Flat clamps, or clamps with a wave shape.",
                kind="choice",
                choices=("flat", "wave"),
                default="flat",
                default_reason="the usual kind",
            ),
            zero(
                "temperature_change",
                "Difference between the yearly highest or lowest temperature and the one on the day of tensioning.",
                "delta_degC",
                "Δ T",
                "indoors",
            ),
        ),
        outputs=(
            Output("utilization", "Design moment against the strength.", "percent", "η"),
            Output("strength", "Bending strength.", "kN*m", "M_u"),
            Output("old_strength", "Bending strength before the work.", "kN*m", "M_u0"),
            Output("gain", "Gain in bending strength.", "percent", "g"),
            Output("loss", "Sum of all losses.", "MPa", "σ_l"),
            Output("remaining_stress", "Stress that stays in the plate.", "MPa", "σ_pe"),
            Output("slip_loss", "Loss from the slip of the anchors.", "MPa", "σ_l1"),
            Output("relaxation_loss", "Loss from relaxation.", "MPa", "σ_l2"),
            Output("creep_loss", "Loss from shrinkage and creep.", "MPa", "σ_l3"),
            Output("temperature_loss", "Loss from the change of temperature.", "MPa", "σ_l4"),
            Output("concrete_stress", "Compression that the plate causes in the concrete next to it.", "MPa", "σ_pc"),
            Output("plate_stress", "Stress in the plate at failure.", "MPa", "σ_f"),
            Output("depth", "Depth of the stress block.", "mm", "x"),
            Output("largest_depth", "Largest depth that is allowed.", "mm", "x_b"),
        ),
        formulas=(
            "σ_l1 = a/l·E_f, a = 2 mm for flat and 1 mm for wave clamps",
            "σ_l2 = 0.022·σ_con",
            "σ_l3 = (55 + 300·σ_pc/f_cu)/(1 + 15·ρ), ρ = (b_f·t_f·E_f/E_s + A_s0)/(b·h_0)",
            "σ_pc = 4·b_f·t_f·(σ_con − σ_l1)/(b·h)",
            "σ_l4 = Δ T·9·10⁻⁶·E_f",
            "σ_l = σ_l1 + σ_l2 + σ_l3 + σ_l4, σ_pe = σ_con − σ_l",
            "f_c0·b·x = σ_f·b_f·t_f + f_y0·A_s0 − f_y0·A_s2",
            "M_u = f_c0·b·x·(h − x/2) + f_y0·A_s2·(h − a_2) − f_y0·A_s0·(h − h_0)",
            "σ_f = σ_pe + 0.0033·E_f·(0.8·h/x − 1) ≤ f_f",
            "x ≤ x_b = 0.85·ξ_b·h_0, g = M_u/M_u0 − 1",
        ),
        assumptions=(
            "The anchors at the ends carry the plate. The glue between them is only a reserve (11.2.4).",
            "Plane sections stay plane.",
            "The stress of the concrete is found for the plate alone, without the load on the beam, which is safe for the loss.",
            "The old bars have E_s = 200000 MPa.",
        ),
        limitations=(
            SCOPE_STRENGTHEN,
            SPARE,
            "The section is a rectangle, and the old concrete goes up to C50.",
            "The code sets the plate stress to f_f. The check with the strain, which can lower it, is an addition here.",
            "Chapter 11 gives no largest gain. For glued plates the code stops at 40 %.",
            "Cracks, deflection and the stress of the plate in use are further checks (11.2.6, 11.2.7).",
            "If one side of the beam has less than 0.2 % of bars, this method is not allowed (11.1.1).",
        ),
        sources=(
            gb50367(
                "11.1.1 to 11.1.5, 11.2.1 to 11.2.7",
                "Losses and bending strength with prestressed carbon fibre plates.",
            ),
        ),
        related=(
            "mechanical/R-8606",
            "mechanical/R-8602",
            "mechanical/R-8601",
            "mechanical/R-7001",
        ),
        formula=_formula,
    )
)
