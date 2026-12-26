"""mechanical/J-9006 — timber section that is left after a fire (Eurocode 5)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import EC5_FIRE_SCOPE, en1995_fire, scope_error

CALC_ID = "mechanical/J-9006"


def _cut(v, off: float) -> tuple[float, float]:
    exposure = v["exposure"]
    width = v["width"] - (0.0 if exposure == "bottom" else 2.0 * off)
    depth = v["depth"] - {"three": 1.0, "four": 2.0, "sides": 0.0, "bottom": 1.0}[exposure] * off
    return width, depth


def _formula(v, ctx):
    time, start = v["time"], v["char_start"]
    layer = min(time / (start if start > 20.0 else 20.0), 1.0)
    off = v["char_depth"] + 7.0 * layer
    width, depth = _cut(v, off)
    if width <= 0.0 or depth <= 0.0:
        raise scope_error(CALC_ID, "the fire leaves no section.", "Use a larger section or a protection.")
    left, tall = _cut(v, v["char_depth"])
    area = left * tall
    exposed = {"three": left + 2.0 * tall, "four": 2.0 * (left + tall), "sides": 2.0 * tall, "bottom": left}
    share = 1000.0 * exposed[v["exposure"]] / area  # 1/m
    part = min(time / 20.0, 1.0) if start == 0.0 else 1.0
    bending, compression, tension = (max(1.0 - part * share / c, 0.0) for c in (200.0, 125.0, 330.0))
    if v["exposure"] in ("sides", "bottom"):
        ctx.warn("properties_method", "The reduced properties method is for fire on three or four sides.")
    return {
        "effective_depth": off,
        "effective_width": width,
        "effective_height": depth,
        "effective_area": width * depth,
        "effective_modulus": width * depth**2 / 6.0,
        "layer_factor": layer,
        "residual_area": area,
        "residual_modulus": left * tall**2 / 6.0,
        "bending_factor": bending,
        "compression_factor": compression,
        "tension_factor": tension,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Timber section that is left after a fire (Eurocode 5)",
        version="1.0.0",
        summary="Effective section of a charred timber beam or column by the reduced section method, and the residual section with its strength factors by the reduced properties method.",
        keywords=(
            "reduced cross-section",
            "residual section",
            "zero-strength layer",
            "effective section",
            "reduced properties",
            "剩余截面",
            "有效截面",
            "零强度层",
            "折减性能法",
            "Eurocode 5",
            "EN 1995-1-2",
            "timber",
            "fire",
            "木结构",
            "抗火",
        ),
        inputs=(
            Param(
                "width",
                "Width of the section before the fire.",
                unit="mm",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the section before the fire.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "char_depth", "Notional depth of char from mechanical/J-9005.", unit="mm", symbol="d_ch", hard_min=0.0
            ),
            Param("time", "Time in the fire.", unit="min", symbol="t", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "exposure",
                "three: both sides and the bottom. four: all sides. sides: both sides only. bottom: from below only.",
                kind="choice",
                choices=("three", "four", "sides", "bottom"),
                required=False,
                default="three",
                default_reason="beam under a floor",
            ),
            Param(
                "char_start",
                "Time at which charring starts behind a protection, 0 for bare timber.",
                unit="min",
                symbol="t_ch",
                required=False,
                default=0.0,
                default_reason="bare timber",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("effective_depth", "Depth taken off each exposed side.", "mm", "d_ef"),
            Output("effective_width", "Width of the effective section.", "mm", "b_ef"),
            Output("effective_height", "Depth of the effective section.", "mm", "h_ef"),
            Output("effective_area", "Area of the effective section.", "mm**2", "A_ef"),
            Output("effective_modulus", "Section modulus of the effective section.", "mm**3", "W_ef"),
            Output("layer_factor", "Factor for the layer without strength.", "1", "k_0"),
            Output("residual_area", "Area of the section without char.", "mm**2", "A_r"),
            Output("residual_modulus", "Section modulus without char.", "mm**3", "W_r"),
            Output("bending_factor", "Factor for the bending strength of the residual section.", "1", "k_fm"),
            Output("compression_factor", "Factor for its compressive strength.", "1", "k_fc"),
            Output("tension_factor", "Factor for its tensile strength and modulus of elasticity.", "1", "k_ft"),
        ),
        formulas=(
            "reduced section: d_ef = d_ch + k_0·7 mm",
            "k_0 = min(t/20 min, 1), for t_ch > 20 min: min(t/t_ch, 1)",
            "reduced properties: k = 1 - p/(A_r·c), c = 200 (bending), 125 (compression), 330 (tension, E) per m",
            "bare timber, t < 20 min: k on a straight line from 1 at t = 0",
        ),
        assumptions=(
            "With the effective section the full strength in fire holds, k_mod,fi = 1.",
            "For protected timber the factors of the reduced properties method are not eased before 20 minutes, which is on the safe side.",
        ),
        limitations=(
            EC5_FIRE_SCOPE,
            "The reduced properties method is for softwood. Do not mix it with the effective section of the other one.",
            "Shear and bearing across the grain may be left out in fire, but notches need 60 % of their normal section (4.3.1).",
            "Bracing that burns away no longer holds a beam or column: check buckling again.",
        ),
        sources=(en1995_fire("4.2.2, 4.2.3, Table 4.1", "Equations 4.1 to 4.4."),),
        related=(
            "mechanical/J-9005",
            "mechanical/J-9012",
            "mechanical/J-6403",
            "mechanical/J-6406",
        ),
        formula=_formula,
    )
)
