"""mechanical/Y-8207 — thermal spray passes and powder use."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._common import COAT_BALANCE, scope_error

CALC_ID = "mechanical/Y-8207"


def _formula(v, ctx):
    swept = v["gun_speed"] * v["step"] / 1000.0
    # g/min over (g/cm³ · m²/min) gives µm
    single = v["feed_rate"] * v["deposition_efficiency"] / 100.0 / (v["coating_density"] * swept)
    ratio = v["coating_thickness"] / single
    if not ratio <= 1e6:
        raise scope_error(CALC_ID, "more than a million passes are needed.", "Check the feed rate and the speed.")
    passes = max(1, math.ceil(ratio - 1e-9))
    on_part = 1.0 - v["off_part"] / 100.0
    out = {
        "pass_thickness": single,
        "passes": passes,
        "final_thickness": passes * single,
        "target_efficiency": v["deposition_efficiency"] * on_part,
    }
    if v["area"] is not None:
        out["spray_time"] = passes * v["area"] / 100.0 / (swept * on_part)
        out["powder_mass"] = v["feed_rate"] * out["spray_time"]
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Thermal spray passes and powder use",
        version="1.0.0",
        summary="Thickness per pass, number of passes, spraying time and powder for a coating from the feed rate, the deposition efficiency and the movement of the gun.",
        keywords=(
            "thermal spray",
            "HVOF",
            "plasma spray",
            "deposition efficiency",
            "powder consumption",
            "热喷涂",
            "喷涂遍数",
            "沉积效率",
            "粉末用量",
        ),
        inputs=(
            Param(
                "feed_rate",
                "Powder or wire fed to the gun.",
                unit="g/min",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deposition_efficiency",
                "Share that sticks when the gun is over the part.",
                unit="percent",
                symbol="η",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=100.0,
            ),
            Param(
                "coating_density",
                "Density of the coating with its pores.",
                unit="g/cm**3",
                symbol="ρ",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "gun_speed",
                "Speed of the gun over the surface.",
                unit="m/min",
                symbol="v",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param("step", "Distance between the tracks.", unit="mm", symbol="a", hard_min=0.0, hard_min_exclusive=True),
            Param(
                "coating_thickness",
                "Thickness wanted, before finishing.",
                unit="um",
                symbol="s",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "area", "Area coated.", unit="dm**2", symbol="A", required=False, hard_min=0.0, hard_min_exclusive=True
            ),
            Param(
                "off_part",
                "Part of the spraying time beside the part.",
                unit="percent",
                symbol="u",
                required=False,
                default=0.0,
                default_reason="no overrun",
                hard_min=0.0,
                hard_max=95.0,
            ),
        ),
        outputs=(
            Output("pass_thickness", "Thickness per pass.", "um", "s_1"),
            Output("passes", "Whole number of passes.", "1", "n"),
            Output("final_thickness", "Thickness after these passes.", "um", "s_n"),
            Output("spray_time", "Time with powder on.", "min", "t"),
            Output("powder_mass", "Powder used.", "g", "m_p"),
            Output("target_efficiency", "Coating over powder used.", "percent", "η_t"),
        ),
        formulas=(
            "s_1 = m_f·η/(ρ·v·a)",
            "n = ⌈s/s_1⌉",
            "t = n·A/(v·a·(1 − u)), m_p = m_f·t",
        ),
        assumptions=(
            "The tracks overlap so that the thickness is even.",
            "The gun moves at constant speed and right angle to the surface.",
        ),
        limitations=(
            "The deposition efficiency depends on gun, powder, distance and angle; weigh a test plate.",
            "The heat put into the part and the stress in thick coatings limit the passes.",
        ),
        sources=(COAT_BALANCE,),
        related=(
            "mechanical/Y-8205",
            "mechanical/Y-8202",
        ),
        formula=_formula,
    )
)
