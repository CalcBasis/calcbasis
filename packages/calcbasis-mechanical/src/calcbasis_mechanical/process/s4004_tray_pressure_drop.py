"""mechanical/S-4004 — pressure drop of a sieve tray."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._common import NPTEL_TRAY, G, liquid_heavier, positive

CALC_ID = "mechanical/S-4004"


def weir_crest(liquid_flow: float, weir_length: float) -> float:
    """Height of the liquid over a straight weir (mm), flow in m³/s, length in m."""
    return 750.0 * (liquid_flow / weir_length) ** (2.0 / 3.0)


def _formula(v, ctx):
    rv, rl = v["vapor_density"], v["liquid_density"]
    liquid_heavier(CALC_ID, rl, rv)
    holes = v["vapor_flow"] / 3600.0 / v["hole_area"]
    dry = 1000.0 / (2.0 * G) * (holes / v["orifice_coefficient"]) ** 2 * rv / rl
    crest = weir_crest(v["liquid_flow"] / 3600.0, v["weir_length"])
    residual = 12500.0 / rl
    total = dry + crest + v["weir_height"] + residual
    return {
        "total_head": total,
        "pressure_drop": rl * G * total / 1000.0,
        "dry_head": dry,
        "weir_crest": crest,
        "residual_head": residual,
        "hole_velocity": holes,
        "column_pressure_drop": v["trays"] * rl * G * total / 1000.0,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Pressure drop of a sieve tray",
        version="1.0.0",
        summary=(
            "Pressure that the vapour loses on a sieve tray: through the holes, through the liquid held by the "
            "weir, and to form bubbles. With the height of the liquid over the weir and the loss of all trays "
            "together."
        ),
        keywords=(
            "tray pressure drop",
            "sieve tray pressure loss",
            "dry tray pressure drop",
            "weir crest height",
            "Francis weir formula",
            "liquid head on tray",
            "residual head",
            "塔板压降",
            "筛板压降",
            "干板压降",
            "堰上液头",
            "全塔压降",
        ),
        inputs=(
            positive("vapor_flow", "Vapour flow at the pressure and temperature of the tray.", "m**3/h", "Q_v"),
            positive("liquid_flow", "Liquid flow over the tray.", "m**3/h", "Q_l"),
            positive("vapor_density", "Density of the vapour on the tray.", "kg/m**3", "ρ_v"),
            positive("liquid_density", "Density of the liquid on the tray.", "kg/m**3", "ρ_l"),
            positive("hole_area", "Area of all holes of the tray.", "m**2", "A_h"),
            positive(
                "orifice_coefficient",
                "Orifice coefficient of the holes, from the chart for hole area and plate thickness. Example: 0.88 "
                "for 15 % hole area and a plate as thick as the holes are wide.",
                "1",
                "C_0",
                hard_max=1.0,
            ),
            positive("weir_length", "Length of the outlet weir.", "m", "l_w"),
            positive("weir_height", "Height of the outlet weir above the tray.", "mm", "h_w"),
            positive(
                "trays",
                "Number of trays for the loss of the whole column.",
                "1",
                "N",
                required=False,
                default=1.0,
                default_reason="a single tray",
                whole=True,
            ),
        ),
        outputs=(
            Output("pressure_drop", "Pressure loss of one tray.", "Pa", "Δp_t"),
            Output("total_head", "The same as height of clear liquid.", "mm", "h_t"),
            Output("dry_head", "Part for the holes, without liquid.", "mm", "h_d"),
            Output("weir_crest", "Height of the liquid above the weir.", "mm", "h_wc"),
            Output("residual_head", "Part to form the bubbles.", "mm", "h_r"),
            Output("hole_velocity", "Vapour velocity in the holes.", "m/s", "u_h"),
            Output("column_pressure_drop", "Pressure loss of all trays.", "Pa", "Δp"),
        ),
        formulas=(
            "u_h = Q_v/A_h",
            "h_d = 1000/(2·g)·(u_h/C_0)²·ρ_v/ρ_l, in mm",
            "h_wc = 750·(Q_l/l_w)^(2/3), Q_l in m³/s and l_w in m, in mm",
            "h_r = 12500/ρ_l, in mm",
            "h_t = h_d + h_wc + h_w + h_r",
            "Δp_t = ρ_l·g·h_t/1000, Δp = N·Δp_t",
        ),
        assumptions=(("Sieve tray with a straight weir; the liquid on the tray counts with its full clear height."),),
        limitations=(
            ("Aeration of the liquid is not credited, so the loss is on the high side."),
            ("Valve trays have their own dry loss from the maker."),
            ("The source rounds 1000/(2·g) to 51; the difference is 0.03 %."),
        ),
        sources=(NPTEL_TRAY,),
        related=(
            "mechanical/S-4001",
            "mechanical/S-4003",
            "mechanical/S-4005",
        ),
        formula=_formula,
    )
)
