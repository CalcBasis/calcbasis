"""mechanical/U-5012 — cooling after scale-up."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import missing, nonnegative, own, positive

CALC_ID = "mechanical/U-5012"


def _formula(v, ctx):
    def jacket(volume, shape):
        size = (4.0 * volume / (math.pi * shape)) ** (1.0 / 3.0)
        return math.pi * size**2 * (shape + 0.25)

    small = jacket(v["volume_small"], v["height_ratio_small"])
    plain = jacket(v["volume_large"], v["height_ratio_large"])
    large = plain + v["coil_area"]
    a1, a2 = small / v["volume_small"], large / v["volume_large"]
    out = {
        "specific_area_small": a1,
        "specific_area_large": a2,
        "area_ratio": a2 / a1,
        "area_small": small,
        "area_large": large,
    }
    u1, u2 = v["heat_transfer_small"], v["heat_transfer_large"]
    if (u1 is None) != (u2 is None):
        raise missing(CALC_ID, "both heat transfer coefficients are needed.", "Give both or none.")
    if v["difference"] is not None:
        if u1 is None:
            raise missing(CALC_ID, "the heat release needs heat transfer coefficients.", "Give both.")
        out["release_small"] = u1 * a1 * v["difference"] / 1000.0
        out["release_large"] = u2 * a2 * v["difference"] / 1000.0
    quality = 1.0 if u1 is None else u1 / u2
    if v["time_small"] is not None:
        out["time_large"] = v["time_small"] * quality * a1 / a2
    out["coil_needed"] = max(quality * a1 * v["volume_large"] - plain, 0.0)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Cooling after scale-up: jacket area per volume",
        version="1.0.0",
        summary=(
            "Jacket area per volume of a small and a large vessel of the same or another shape, the heat release "
            "that each can carry away, and the reaction or dosing time that the larger one needs."
        ),
        keywords=(
            "scale-up heat transfer",
            "area to volume ratio reactor",
            "jacket area scale up",
            "laboratory to plant cooling",
            "heat removal per volume",
            "反应釜放大",
            "单位体积换热面积",
            "放大效应",
            "夹套面积",
            "中试放大",
        ),
        inputs=(
            positive("volume_small", "Volume of the mixture in the small vessel.", "m**3", "V_1"),
            positive("volume_large", "Volume of the mixture in the large vessel.", "m**3", "V_2"),
            positive(
                "height_ratio_small",
                "Height of the liquid over the diameter in the small vessel.",
                "1",
                "h_1",
                required=False,
                default=1.0,
                default_reason="usual filling",
            ),
            positive(
                "height_ratio_large",
                "Height of the liquid over the diameter in the large vessel.",
                "1",
                "h_2",
                required=False,
                default=1.0,
                default_reason="same shape",
            ),
            positive(
                "heat_transfer_small",
                "Overall heat transfer coefficient of the small vessel.",
                "W/(m**2*K)",
                "U_1",
                required=False,
            ),
            positive(
                "heat_transfer_large",
                "Overall heat transfer coefficient of the large vessel.",
                "W/(m**2*K)",
                "U_2",
                required=False,
            ),
            positive(
                "difference",
                "Temperature difference between the mixture and the jacket.",
                "delta_degC",
                "Δ t",
                required=False,
            ),
            nonnegative(
                "coil_area",
                "Area of coils added in the large vessel.",
                "m**2",
                "A_s",
                required=False,
                default=0.0,
                default_reason="jacket only",
            ),
            positive(
                "time_small",
                "Time of the dosing or reaction in the small vessel at the limit of its cooling.",
                "h",
                "θ_1",
                required=False,
            ),
        ),
        outputs=(
            Output("specific_area_small", "Wetted jacket area per volume, small vessel.", "m**2/m**3", "a_1"),
            Output("specific_area_large", "Heat transfer area per volume, large vessel.", "m**2/m**3", "a_2"),
            Output("area_ratio", "Area per volume, large over small.", "1", "r_a"),
            Output("area_small", "Wetted jacket area of the small vessel.", "m**2", "A_1"),
            Output("area_large", "Heat transfer area of the large vessel.", "m**2", "A_2"),
            Output("release_small", "Heat release that the small vessel can carry away.", "W/L", "q_1"),
            Output("release_large", "Heat release that the large vessel can carry away.", "W/L", "q_2"),
            Output("time_large", "Time in the large vessel at the limit of its cooling.", "h", "θ_2"),
            Output("coil_needed", "Coil area that keeps the cooling per volume of the small vessel.", "m**2", "A_z"),
        ),
        formulas=(
            "D = (4·V/(π·h))^(1/3), wetted jacket: A = π·D²·(h + 1/4)",
            "a = A/V = (4 + 1/h)/D, for the same shape r_a = (V_1/V_2)^(1/3)",
            "q_i = U_i·a_i·Δt/1000",
            "θ_2 = θ_1·U_1·a_1/(U_2·a_2)",
        ),
        assumptions=(
            "Upright cylinder with a flat bottom; the jacket covers the bottom and the side up to the liquid.",
            "Without heat transfer coefficients the time is compared by the area alone.",
        ),
        limitations=(
            (
                "Dished bottoms and half-pipe coils change the area by some per cent; take the real area from the "
                "drawing for the design."
            ),
            "Mixing and gas transfer also change with the size; this shows the heat only.",
        ),
        sources=(
            own(
                "Geometry of a cylinder",
                "Area and volume of an upright cylinder with a flat bottom; no empirical constant is used.",
            ),
        ),
        related=(
            "mechanical/U-5001",
            "mechanical/U-5009",
            "mechanical/S-5011",
            "mechanical/U-5011",
        ),
        formula=_formula,
    )
)
