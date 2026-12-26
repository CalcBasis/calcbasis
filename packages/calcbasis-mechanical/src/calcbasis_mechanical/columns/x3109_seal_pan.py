"""mechanical/X-3109 — seal pan below the bottom tray."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import inner_fraction, own, positive, value_error

CALC_ID = "mechanical/X-3109"


BALANCE = own(
    "Levels in a seal pan",
    "Heads on both sides of the lower edge of the downcomer, in service and at standstill with constant volume.",
)
WEIR = own("Rectangular weir of Francis", "Crest from Q = 1.84·l·h^1.5 in metres and seconds.")
GRAVITY = 9.80665


def _formula(v, ctx):
    flow, edge, gap = v["liquid_flow"] / 3600.0, v["pan_weir_height"] / 1000.0, v["gap"] / 1000.0
    if gap >= edge:
        raise value_error(
            CALC_ID, "the downcomer must reach below the weir of the pan.", "Lower the gap or raise the weir."
        )
    crest = (flow / (1.84 * v["pan_weir_length"])) ** (2.0 / 3.0)
    loss = (flow / (v["discharge_coefficient"] * v["gap_length"] * gap)) ** 2 / (2.0 * GRAVITY)
    push = v["pressure_difference"] / (v["liquid_density"] * GRAVITY)
    level = edge + crest
    backup = level + loss + push
    share = v["downcomer_area"] / (v["downcomer_area"] + v["pan_area"])
    still = edge - push * share
    use = 100.0 * 1000.0 * backup / v["downcomer_height"]
    if use >= 100.0:
        ctx.warn("downcomer_full", "The liquid reaches the bottom tray: the downcomer floods.")
    elif use > 50.0:
        ctx.warn("high_backup", "The clear liquid fills more than half of the downcomer: froth can flood it.")
    if still < gap:
        ctx.warn("seal_broken", "Without flow the vapour breaks through the pan into the downcomer.")
    return {
        "crest": 1000.0 * crest,
        "gap_loss": 1000.0 * loss,
        "pan_level": 1000.0 * level,
        "downcomer_level": 1000.0 * backup,
        "downcomer_use": use,
        "standstill_level": 1000.0 * still,
        "seal": 1000.0 * (still - gap),
        "seal_pressure": v["liquid_density"] * GRAVITY * (edge - gap) / share,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Seal pan of the lowest downcomer: levels in service and seal at standstill",
        version="1.0.0",
        summary=(
            "Liquid level in the seal pan and in the lowest downcomer against the higher pressure below the "
            "bottom tray, and whether the pan still seals when the liquid stops."
        ),
        keywords=(
            "seal pan",
            "bottom downcomer seal",
            "downcomer backup seal pan",
            "inlet weir hydraulics",
            "seal pan weir",
            "受液盘",
            "液封盘",
            "塔底 液封",
            "降液管 液封 受液盘",
            "进口堰",
        ),
        inputs=(
            positive("liquid_flow", "Liquid flow through the downcomer.", "m**3/h", "Q_l"),
            positive("liquid_density", "Density of the liquid.", "kg/m**3", "ρ_l"),
            positive(
                "pressure_difference",
                "Pressure below the bottom tray over that above it (loss of this tray).",
                "Pa",
                "Δp_T",
            ),
            positive("downcomer_area", "Cross-section of the downcomer.", "m**2", "A_d"),
            positive("pan_area", "Surface of the pan outside the downcomer.", "m**2", "A_p"),
            positive("pan_weir_height", "Height of the weir of the pan above its floor.", "mm", "h_w"),
            positive("pan_weir_length", "Length of this weir.", "m", "l_w"),
            positive("gap", "Gap between the floor of the pan and the lower edge of the downcomer.", "mm", "h_a"),
            positive("gap_length", "Length of the lower edge that the liquid passes.", "m", "l_a"),
            positive(
                "downcomer_height",
                "Height from the floor of the pan to the top of the outlet weir of the bottom tray.",
                "mm",
                "H_d",
            ),
            inner_fraction(
                "discharge_coefficient",
                "Discharge coefficient of the gap.",
                "C_a",
                default=0.6,
                default_reason="sharp edge",
            ),
        ),
        outputs=(
            Output("crest", "Liquid over the weir of the pan.", "mm", "h_c"),
            Output("gap_loss", "Head lost in the gap.", "mm", "h_g"),
            Output("pan_level", "Level in the pan above its floor.", "mm", "h_P"),
            Output("downcomer_level", "Clear liquid in the downcomer above the floor of the pan.", "mm", "h_D"),
            Output("downcomer_use", "This level over the height of the downcomer.", "%", "η_D"),
            Output("standstill_level", "Level in the pan without flow, pushed down by the pressure.", "mm", "h_S"),
            Output(
                "seal",
                "Lower edge of the downcomer below this level; negative if the vapour breaks through.",
                "mm",
                "h_E",
            ),
            Output("seal_pressure", "Pressure difference that the pan seals without flow.", "Pa", "Δp_S"),
        ),
        formulas=(
            "h_c = [Q_l/(1.84·l_w)]^(2/3) in m, Q_l in m³/s",
            "h_g = [Q_l/(C_a·l_a·h_a)]²/(2·g)",
            "h_P = h_w + h_c, h_D = h_P + h_g + Δp_T/(ρ_l·g)",
            "η_D = 100·h_D/H_d",
            "h_S = h_w − [Δp_T/(ρ_l·g)]·A_d/(A_d + A_p), h_E = h_S − h_a",
            "Δp_S = ρ_l·g·(h_w − h_a)·(A_d + A_p)/A_d",
        ),
        assumptions=(
            "The weir of the pan is straight and flows freely over its whole length.",
            (
                "Without flow the pan is full to its weir before the pressure pushes liquid up into the downcomer, "
                "and nothing drains away."
            ),
        ),
        limitations=(
            (
                "Froth in the downcomer takes more height than clear liquid: keep the use well below 50 % for liquids "
                "that foam."
            ),
            "A drain hole empties the pan at standstill. Fill the column with liquid before vapour enters.",
        ),
        sources=(
            BALANCE,
            WEIR,
        ),
        related=(
            "mechanical/X-3108",
            "mechanical/S-4003",
            "mechanical/X-3305",
            "mechanical/X-3302",
        ),
        formula=_formula,
    )
)
