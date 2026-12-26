"""mechanical/J-1201 — trial mix of cement-lime mortar (JGJ/T 98)."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._common import MORTAR_CLASS, MORTAR_MARGIN, MORTAR_VOLUME, SAND_DENSITY, jgj98, scope_error

CALC_ID = "mechanical/J-1201"


_PUTTY = (0.86, 0.87, 0.88, 0.90, 0.92, 0.93, 0.95, 0.97, 0.99, 1.00)  # sinking of 30 to 120 mm, commentary to 3.0.5


def _formula(v, ctx):
    trial = MORTAR_MARGIN[v["control"]] * float(v["grade"][1:])
    cement = 1000.0 * (trial + 15.09) / (3.03 * v["cement_strength"])
    if v["binder"] < 350.0:
        ctx.warn("lean_binder", "Table 4.0.7 asks for at least 350 kg/m³ of cement and lime putty.")
    lime = v["binder"] - cement
    if lime <= 0.0:
        raise scope_error(
            CALC_ID,
            f"the cement alone takes {cement:.0f} kg/m³, which leaves no room for lime.",
            "Use a stronger cement, or a cement mortar from mechanical/J-1202.",
        )
    if not 210.0 <= v["water"] <= 310.0:
        ctx.warn("water_range", "The code gives 210 to 310 kg/m³ of water for cement-lime mortar.")
    total = cement + lime + v["sand_density"] + v["water"]
    factor = 1.0
    if v["measured_density"] is not None:
        if abs(v["measured_density"] - total) > 0.02 * total:
            factor = v["measured_density"] / total
        if v["measured_density"] < 1800.0:
            ctx.warn("light_mortar", "Table 4.0.2 asks for a density of at least 1800 kg/m³.")
    place = (v["putty_sinking"] - 30.0) / 10.0
    low = min(int(place), 8)
    putty = _PUTTY[low] + (_PUTTY[low + 1] - _PUTTY[low]) * (place - low)
    scale = factor * v["volume"]
    return {
        "cement": scale * cement,
        "lime_putty": scale * lime * putty,
        "sand": scale * v["sand_density"],
        "water_mass": scale * v["water"],
        "trial_strength": trial,
        "cement_content": cement,
        "density": total,
        "correction": factor,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Trial mix of cement-lime mortar (JGJ/T 98)",
        version="1.0.0",
        summary="Cement, lime putty, sand and water for a cubic metre of cement-lime mortar, from the strength grade and the strength of the cement, with the correction to the measured density.",
        keywords=(
            "cement-lime mortar",
            "mortar mix proportion",
            "lime putty",
            "trial strength",
            "mixed mortar",
            "混合砂浆",
            "砂浆配合比",
            "石灰膏",
            "试配强度",
            "水泥用量",
            "masonry",
            "砌体结构",
            "JGJ/T 98",
        ),
        inputs=(
            Param("grade", "Strength grade of the mortar.", kind="choice", choices=("M5", "M7.5", "M10", "M15")),
            MORTAR_CLASS,
            Param(
                "cement_strength",
                "Measured strength of the cement, or its grade times the margin found on your cement.",
                unit="MPa",
                symbol="f_ce",
                required=False,
                default=32.5,
                default_reason="grade 32.5 with no margin, 5.1.1",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            SAND_DENSITY,
            Param(
                "binder",
                "Cement and lime putty together per cubic metre.",
                unit="kg/m**3",
                symbol="Q_A",
                required=False,
                default=350.0,
                default_reason="5.1.1, item 5",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "water",
                "Water per cubic metre, without the water in the lime putty. The code gives 210 to 310.",
                unit="kg/m**3",
                symbol="Q_w",
                required=False,
                default=260.0,
                default_reason="middle of 210 to 310 kg",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "putty_sinking",
                "How deep the standard cone sinks into the lime putty, 30 to 120 mm.",
                unit="mm",
                symbol="s_p",
                required=False,
                default=120.0,
                default_reason="the state for which the code counts",
                hard_max=120.0,
                hard_min=30.0,
            ),
            Param(
                "measured_density",
                "Measured density of the fresh mortar, to correct the mix.",
                unit="kg/m**3",
                symbol="ρ_c",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            MORTAR_VOLUME,
        ),
        outputs=(
            Output("cement", "Mass of cement for the volume.", "kg", "m_c"),
            Output("lime_putty", "Mass of lime putty as delivered, for the volume.", "kg", "m_D"),
            Output("sand", "Mass of dry sand for the volume.", "kg", "m_s"),
            Output("water_mass", "Mass of water for the volume.", "kg", "m_w"),
            Output("trial_strength", "Strength to aim at in the trial.", "MPa", "f_m0"),
            Output("cement_content", "Cement per cubic metre before the correction.", "kg/m**3", "Q_c"),
            Output("density", "Density of the mix by its masses.", "kg/m**3", "ρ_t"),
            Output("correction", "Factor on all masses from the measured density.", "1", "δ"),
        ),
        formulas=(
            "f_m0 = k·f_2, k = 1.15 good, 1.20 ordinary, 1.25 poor",
            "Q_c = 1000·(f_m0 + 15.09)/(3.03·f_ce)",
            "Q_D = Q_A − Q_c",
            "δ = ρ_c/ρ_t when they differ by more than 2 %",
        ),
        assumptions=(
            "Medium sand, dry, with less than 0.5 percent of water.",
            "The constants 3.03 and −15.09 of the code hold; a region may have its own.",
        ),
        limitations=(
            "JGJ/T 98-2010 is in force. A mix must be tried and corrected before use (5.3).",
            "Grades M5 to M15 only: the code has no cement-lime mortar above M15.",
            "Test two more mixes with 10 percent more and less cement (5.3.3).",
        ),
        sources=(
            jgj98(
                "4.0.1 to 4.0.7, 5.1.1, 5.3.5",
                "Equations 5.1.1-1 to 5.1.1-5 and 5.3.5, Table 5.1.1, and the table for the lime putty in the commentary to 3.0.5.",
            ),
        ),
        related=(
            "mechanical/J-1202",
            "mechanical/J-1205",
            "mechanical/J-1001",
        ),
        formula=_formula,
    )
)
