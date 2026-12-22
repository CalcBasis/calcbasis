"""mechanical/L-3212 — wind force on flags, EN 1991-1-4 7.12."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._en_wind import DENSITY, PEAK_PRESSURE, en1991_1_4, length, need

CALC_ID = "mechanical/L-3212"


def _formula(v, ctx):
    h, el = v["height"], v["length"]
    area = h * el * (0.5 if v["flag"] == "free_tapered" else 1.0)
    if v["flag"] == "fixed":
        cf = 1.8
    else:
        need(v, CALC_ID, ("flag_mass",), "a free flag")
        cf = 0.02 + 0.7 * v["flag_mass"] / (v["air_density"] * h) * (area / h**2) ** -1.25
    return {"wind_force": cf * v["velocity_pressure"] * area, "force_coefficient": cf, "reference_area": area}


register(
    Calculation(
        id=CALC_ID,
        name="Wind force on flags (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Wind force on a flag by EN 1991-1-4 Table 7.15: 1.8 on the full area for a flag held on all sides, and "
            "for a free rectangular or tapered flag the coefficient from its mass per area and shape, which includes "
            "the dynamic force of fluttering."
        ),
        keywords=("EN 1991-1-4", "flag", "banner", "flagpole", "flutter", "欧标旗帜风荷载", "旗杆"),
        inputs=(
            Param(
                "flag",
                "fixed (held on all sides, force normal to it), free_rectangular or free_tapered (force in its plane).",
                kind="choice",
                choices=("fixed", "free_rectangular", "free_tapered"),
            ),  # fmt: skip
            length("height", "Height of the flag at the pole.", "h"),
            length("length", "Length of the flag along the wind.", "l"),
            Param(
                "flag_mass",
                "Mass per unit area of a free flag.",
                unit="kg/m^2",
                symbol="m_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                required=False,
            ),  # fmt: skip
            PEAK_PRESSURE,
            DENSITY,
        ),
        outputs=(
            Output("wind_force", "Wind force on the flag.", "kN", "F_w"),
            Output("force_coefficient", "Force coefficient.", "1", "c_f"),
            Output("reference_area", "Reference area.", "m^2", "A_ref"),
        ),
        formulas=(
            "A_ref = h l (fixed, rectangular), 0.5 h l (tapered)",
            "c_f = 1.8 (fixed)",
            "c_f = 0.02 + 0.7 m_f/(ρ h) (A_ref/h²)^(−1.25) (free)",
            "F_w = c_f q_p A_ref",
        ),
        assumptions=("The reference height for q_p is the height of the flag above ground.",),
        limitations=("Wind on the pole and a wet or iced flag are not included.",),
        sources=(en1991_1_4("7.12, Table 7.15", "c_f = 1.8 for fixed flags and the expression for free flags."),),
        related=("mechanical/L-3208", "mechanical/L-3203"),
        formula=_formula,
    )
)
