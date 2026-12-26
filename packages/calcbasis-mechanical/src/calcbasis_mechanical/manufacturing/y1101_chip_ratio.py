"""mechanical/Y-1101 — shear angle and shear strain from the chip thickness."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import MSU, NPTEL_CIRCLE, scope_error

CALC_ID = "mechanical/Y-1101"


def _formula(v, ctx):
    zeta = v["chip_thickness"] / v["uncut_thickness"]
    rake = math.radians(v["rake_angle"])
    if zeta <= math.sin(rake):
        raise scope_error(CALC_ID, "the chip is too thin for this rake angle.", "Check the two thicknesses.")
    if zeta < 1.0:
        ctx.warn("thin_chip", "The chip is thinner than the layer cut. This is rare; check the measurement.")
    phi = math.atan2(math.cos(rake), zeta - math.sin(rake))
    out = {
        "chip_ratio": 1.0 / zeta,
        "compression": zeta,
        "shear_angle": math.degrees(phi),
        "shear_strain": 1.0 / math.tan(phi) + math.tan(phi - rake),
    }
    if v["cutting_speed"] is not None:
        out["chip_speed"] = v["cutting_speed"] / zeta
        out["shear_speed"] = v["cutting_speed"] * math.cos(rake) / math.cos(phi - rake)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Shear angle and shear strain from the chip thickness",
        version="1.0.0",
        summary="Chip thickness ratio, shear angle, shear strain, and the speeds of the chip and along the shear plane, from the measured thickness of the chip.",
        keywords=(
            "chip thickness ratio",
            "shear angle",
            "shear strain",
            "chip velocity",
            "cutting ratio",
            "切屑厚度比",
            "剪切角",
            "剪切应变",
            "变形系数",
            "切屑速度",
        ),
        inputs=(
            Param(
                "uncut_thickness",
                "Thickness of the layer before the cut: feed times the sine of the edge angle.",
                unit="mm",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "chip_thickness",
                "Measured thickness of the chip.",
                unit="mm",
                symbol="h_c",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "rake_angle",
                "Rake angle; negative for a negative rake.",
                unit="deg",
                symbol="γ",
                hard_max=45.0,
                hard_min=-45.0,
            ),
            Param(
                "cutting_speed",
                "Cutting speed.",
                unit="m/min",
                symbol="v_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("chip_ratio", "Uncut thickness over chip thickness.", "1", "r"),
            Output("compression", "Chip thickness over uncut thickness.", "1", "ζ"),
            Output("shear_angle", "Angle of the shear plane to the cutting direction.", "deg", "φ"),
            Output("shear_strain", "Shear strain in the shear plane.", "1", "ε"),
            Output("chip_speed", "Speed of the chip along the rake face.", "m/min", "v_ch"),
            Output("shear_speed", "Speed along the shear plane.", "m/min", "v_s"),
        ),
        formulas=(
            "r = h/h_c, ζ = 1/r",
            "tan φ = cos γ/(ζ − sin γ)",
            "ε = cot φ + tan(φ − γ)",
            "v_ch = v_c·r, v_s = v_c·cos γ/cos(φ − γ)",
        ),
        assumptions=(
            "The edge is straight and square to the cutting direction, and the chip keeps its width.",
            "All shear takes place in one thin plane.",
        ),
        limitations=(
            "Measure a flowing chip; broken or segmented chips give no single thickness.",
            "A built-up edge changes the effective rake angle.",
        ),
        sources=(
            MSU,
            NPTEL_CIRCLE,
        ),
        related=(
            "mechanical/Y-1102",
            "mechanical/Y-1103",
            "mechanical/Y-1107",
        ),
        formula=_formula,
    )
)
