"""mechanical/Y-6008 — billet mass and cut length for a forging."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import VOLUME_KEPT, scope_error

CALC_ID = "mechanical/Y-6008"


def _formula(v, ctx):
    share = 1.0 - v["scale_loss"] / 100.0
    mass = (v["forging_mass"] + v["flash_mass"] + v["slug_mass"]) / share
    size = v["stock_size"]
    area = size**2 * (math.pi / 4.0 if v["section"] == "round" else 1.0)
    length = mass / (v["density"] * area) * 1.0e9
    out = {
        "billet_mass": mass,
        "billet_length": length,
        "length_ratio": length / size,
        "forging_yield": 100.0 * v["forging_mass"] / mass,
    }
    if out["length_ratio"] > 3.0:
        ctx.warn(
            "slender_billet", "The billet is longer than 3 diameters: it buckles when upset on end. Use thicker stock."
        )
    if out["length_ratio"] < 0.8:
        ctx.warn(
            "short_billet", "The billet is shorter than 0.8 diameters: it is hard to crop squarely. Use thinner stock."
        )
    if v["bar_length"] is not None:
        usable = 1000.0 * v["bar_length"] - v["bar_waste"]
        if usable < length:
            raise scope_error(CALC_ID, "one billet is longer than the bar.", "Use thicker stock or longer bars.")
        count = (usable + v["kerf"]) / (length + v["kerf"])
        if count > 1.0e9:
            raise scope_error(CALC_ID, "this gives more than a thousand million billets.", "Check the inputs.")
        out["pieces"] = math.floor(count * (1.0 + 1e-9))
        bar = v["density"] * area * v["bar_length"] * 1.0e-6
        out["bar_yield"] = 100.0 * out["pieces"] * v["forging_mass"] / bar
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Billet mass and cut length for a forging",
        version="1.0.0",
        summary="Mass and cut length of round or square stock for a forging with flash, scale and pierced slug, with material yield and pieces per bar.",
        keywords=(
            "forging stock",
            "billet length",
            "scale loss",
            "material yield",
            "锻件下料",
            "坯料重量",
            "烧损",
            "飞边",
        ),
        inputs=(
            Param(
                "forging_mass",
                "Mass of the forging as forged.",
                unit="kg",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "flash_mass",
                "Mass of the flash.",
                unit="kg",
                symbol="m_fl",
                required=False,
                default=0.0,
                default_reason="no flash",
                hard_min=0.0,
            ),
            Param(
                "slug_mass",
                "Mass of pierced slugs and tong holds.",
                unit="kg",
                symbol="m_s",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
            Param(
                "scale_loss",
                "Loss by scale in all heats together, over the mass heated.",
                unit="percent",
                symbol="s",
                hard_min=0.0,
                hard_max=50.0,
            ),
            Param(
                "density",
                "Density of the metal.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="steel",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("section", "Section of the stock.", kind="choice", choices=("round", "square")),
            Param(
                "stock_size",
                "Diameter or side of the stock.",
                unit="mm",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "kerf",
                "Loss of length per cut.",
                unit="mm",
                symbol="k",
                required=False,
                default=0.0,
                default_reason="cropped without loss",
                hard_min=0.0,
            ),
            Param(
                "bar_length",
                "Length of the bars bought.",
                unit="m",
                symbol="L",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "bar_waste",
                "Length lost per bar at its ends.",
                unit="mm",
                symbol="e",
                required=False,
                default=0.0,
                default_reason="none",
                hard_min=0.0,
            ),
        ),
        outputs=(
            Output("billet_mass", "Mass of the billet.", "kg", "m_b"),
            Output("billet_length", "Length of the billet.", "mm", "l_b"),
            Output("length_ratio", "Length over diameter or side.", "1", "s"),
            Output("forging_yield", "Forging mass over billet mass.", "percent", "η"),
            Output("pieces", "Billets per bar.", "1", "n"),
            Output("bar_yield", "Forging mass over bar mass.", "percent", "η_b"),
        ),
        formulas=(
            "m_b = (m_f + m_fl + m_s)/(1 − s)",
            "l_b = m_b/(ρ·A), A = π·d²/4 or d²",
            "n = ⌊(L − e + k)/(l_b + k)⌋",
        ),
        assumptions=(
            "Scale is lost from the billet before the metal goes into the part, so the loss refers to the billet.",
            "The stock has its nominal size; tolerances of rolled bar change the mass by up to a few percent.",
        ),
        limitations=(
            "Losses by scale depend on furnace and time: often 2 to 3 % per heat in a fuel-fired furnace and below 1 % with induction. Weigh a few billets and forgings to know yours.",
            "The mass of the flash must come from the die layout.",
        ),
        sources=(VOLUME_KEPT,),
        related=(
            "mechanical/Y-6005",
            "mechanical/Y-6004",
            "mechanical/M-1020",
        ),
        formula=_formula,
    )
)
