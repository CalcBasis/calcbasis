"""mechanical/Y-6304 — sintering shrinkage and size of the die."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import VOLUME_KEPT, bisect, scope_error

CALC_ID = "mechanical/Y-6304"


def _formula(v, ctx):
    ratio = (1.0 - v["mass_loss"] / 100.0) * v["green_density"] / v["sintered_density"]
    if ratio > 1.5:
        raise scope_error(CALC_ID, "the part would swell by more than half.", "Check the densities.")
    a = v["height_ratio"]
    if ratio <= 1.0:
        s = bisect(lambda x: ratio - (1.0 - x) ** 2 * (1.0 - a * x), 0.0, min(1.0, 1.0 / a))
    else:
        ctx.warn("swelling", "The part grows during sintering: the die must be smaller than the part.")
        s = bisect(lambda x: ratio - (1.0 - x) ** 2 * (1.0 - a * x), -1.0, 0.0)
    if ratio < 1.0 and s > 0.25:
        ctx.warn("large_shrinkage", "More than 25 % shrinkage: the part sags and warps easily.")
    scale = 1.0 / ((1.0 - s) * (1.0 + v["spring_back"] / 100.0))
    out = {
        "volume_shrinkage": 100.0 * (1.0 - ratio),
        "shrinkage": 100.0 * s,
        "height_shrinkage": 100.0 * a * s,
        "scale_factor": scale,
    }
    if v["sintered_size"] is not None:
        out["die_size"] = v["sintered_size"] * scale
    if v["sintered_height"] is not None:
        out["green_height"] = v["sintered_height"] / (1.0 - a * s)
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Sintering shrinkage and size of the die",
        version="1.0.0",
        summary="Linear shrinkage of a powder part from green and sintered density with loss of binder and uneven shrinkage, and the size of the die for a finished dimension.",
        keywords=(
            "sintering shrinkage",
            "tool scale factor",
            "green density",
            "metal injection moulding",
            "烧结收缩率",
            "模具放大系数",
            "生坯密度",
            "金属注射成形",
        ),
        inputs=(
            Param(
                "green_density",
                "Density of the pressed or moulded part.",
                unit="g/cm**3",
                symbol="ρ_g",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sintered_density",
                "Density after sintering.",
                unit="g/cm**3",
                symbol="ρ_s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "mass_loss",
                "Loss of mass by lubricant, binder and oxides, over the green mass.",
                unit="percent",
                symbol="w",
                required=False,
                default=0.0,
                default_reason="nothing burns off",
                hard_min=0.0,
                hard_max=90.0,
            ),
            Param(
                "height_ratio",
                "Shrinkage in the height over shrinkage across.",
                symbol="a",
                required=False,
                default=1.0,
                default_reason="even shrinkage",
                hard_max=5.0,
                hard_min=0.2,
            ),
            Param(
                "spring_back",
                "Growth of the part when it leaves the die.",
                unit="percent",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="not measured",
                hard_min=0.0,
                hard_max=5.0,
            ),
            Param(
                "sintered_size",
                "Finished dimension across the pressing direction.",
                unit="mm",
                symbol="l_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "sintered_height",
                "Finished height.",
                unit="mm",
                symbol="h_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
        ),
        outputs=(
            Output("volume_shrinkage", "Shrinkage of the volume.", "percent", "S_v"),
            Output("shrinkage", "Linear shrinkage across.", "percent", "S"),
            Output("height_shrinkage", "Linear shrinkage of the height.", "percent", "S_h"),
            Output("scale_factor", "Size of the die over finished size, across.", "1", "z"),
            Output("die_size", "Size of the die for the finished dimension.", "mm", "l_d"),
            Output("green_height", "Height of the green part.", "mm", "h_g"),
        ),
        formulas=(
            "V_s/V_g = (1 − w)·ρ_g/ρ_s",
            "(1 − S)²·(1 − a·S) = V_s/V_g",
            "z = 1/((1 − S)·(1 + e)), l_d = z·l_s",
            "h_g = h_s/(1 − a·S)",
        ),
        assumptions=(
            "Every dimension across the pressing direction shrinks by the same share.",
            "The green density is even throughout the part.",
        ),
        limitations=(
            "Places of lower green density shrink more: tall or stepped parts change their shape.",
            "Take shrinkage measured on trial parts before the die is ground to its last size.",
        ),
        sources=(VOLUME_KEPT,),
        related=(
            "mechanical/Y-6301",
            "mechanical/Y-6303",
            "mechanical/Y-6305",
        ),
        formula=_formula,
    )
)
