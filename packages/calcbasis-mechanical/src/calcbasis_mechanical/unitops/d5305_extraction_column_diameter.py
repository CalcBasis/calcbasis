"""mechanical/D-5305 — diameter and height of a rotating disc column."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, register

from ._common import LAMM_JARBOE, positive, scope_error, share

CALC_ID = "mechanical/D-5305"


def _formula(v, ctx):
    rho_c, rho_d = v["continuous_density"], v["dispersed_density"]
    gap = abs(rho_c - rho_d)
    if gap < 1e-6 * rho_c:
        raise scope_error(CALC_ID, "liquids of equal density do not flow past each other.", "Use another solvent.")
    share = v["flooding_share"]
    if share <= 0.0:
        raise scope_error(CALC_ID, "the column would have no flow.", "Work at about half of the flooding flow.")
    rise = 0.01 * v["interfacial_tension"] / 1000.0 * gap / (v["continuous_viscosity"] / 1000.0 * rho_c)  # m/s
    flood = v["flooding_ratio"] * rise
    speed = share * flood
    total = v["continuous_flow"] + v["dispersed_flow"]
    area = total / 3600.0 / speed
    diameter = math.sqrt(4.0 * area / math.pi)
    if share > 0.8:
        ctx.warn("near_flooding", "The column works close to flooding; small changes can make it flood.")
    if not 0.2032 <= diameter <= 1.0668:
        ctx.warn("outside_range", "The method was given for columns of 8 to 42 inches, 203 to 1067 mm.")
    out = {
        "column_diameter": diameter * 1000.0,
        "column_area": area,
        "characteristic_velocity": rise * 1000.0,
        "flooding_velocity": flood * 1000.0,
        "total_velocity": speed * 1000.0,
        "continuous_velocity": speed * 1000.0 * v["continuous_flow"] / total,
        "dispersed_velocity": speed * 1000.0 * v["dispersed_flow"] / total,
        "velocity_ratio": v["dispersed_flow"] / v["continuous_flow"],
    }
    stages, plate = v["stages"], v["stage_height"]
    if (stages is None) != (plate is None):
        raise scope_error(CALC_ID, "the height needs the stages and the height of one.", "Give both or none.")
    if stages is not None:
        out["column_height"] = stages * plate
        out["column_volume"] = area * stages * plate
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Diameter of a rotating disc extraction column",
        version="1.0.0",
        summary=(
            "Diameter of a rotating disc contactor from the flooding velocity of the drops, and its height from "
            "the number of stages and the height of one stage."
        ),
        keywords=(
            "rotating disc contactor",
            "RDC column",
            "extraction column flooding",
            "HETS",
            "characteristic velocity",
            "转盘塔",
            "转盘萃取塔塔径",
            "液泛速度",
            "等板高度",
            "萃取塔直径",
        ),
        inputs=(
            positive("continuous_flow", "Flow of the continuous liquid.", "m**3/h", "Q_C"),
            positive("dispersed_flow", "Flow of the dispersed liquid.", "m**3/h", "Q_D"),
            positive("continuous_density", "Density of the continuous liquid.", "kg/m**3", "ρ_C"),
            positive("dispersed_density", "Density of the dispersed liquid.", "kg/m**3", "ρ_D"),
            positive("continuous_viscosity", "Viscosity of the continuous liquid.", "mPa*s", "μ_C"),
            positive("interfacial_tension", "Interfacial tension between the liquids.", "mN/m", "σ"),
            positive(
                "flooding_ratio",
                "Sum of the velocities of both liquids at flooding over the characteristic velocity, read from a chart for the ratio of the flows.",
                "1",
                "R_f",
                hard_max=1.0,
            ),
            share(
                "flooding_share",
                "Velocity used over that at flooding.",
                "y_f",
                required=False,
                default=0.5,
                default_reason="half of the flooding flow",
            ),
            positive("stages", "Number of theoretical stages, from mechanical/D-5103.", "1", "N", required=False),
            positive(
                "stage_height", "Height of one theoretical stage, from a test or the maker.", "m", "H_s", required=False
            ),
        ),
        outputs=(
            Output("column_diameter", "Inner diameter of the column.", "mm", "D_T"),
            Output("column_area", "Cross section.", "m**2", "A"),
            Output("characteristic_velocity", "Characteristic rise velocity of the drops.", "mm/s", "u_0"),
            Output("flooding_velocity", "Sum of the velocities at flooding.", "mm/s", "U_f"),
            Output("total_velocity", "Sum of the velocities used.", "mm/s", "U"),
            Output("continuous_velocity", "Velocity of the continuous liquid in the empty column.", "mm/s", "U_C"),
            Output("dispersed_velocity", "Velocity of the dispersed liquid in the empty column.", "mm/s", "U_D"),
            Output("velocity_ratio", "Flow of the dispersed over that of the continuous liquid.", "1", "R_U"),
            Output("column_height", "Height of the part with discs.", "m", "H"),
            Output("column_volume", "Volume of this part.", "m**3", "V"),
        ),
        formulas=(
            "u_0 = 0.01·σ·Δρ/(μ_C·ρ_C), in m/s with SI units",
            "U_f = R_f·u_0, U = y_f·U_f",
            "A = (Q_C + Q_D)/(3600·U), D_T = (4·A/π)^(1/2)",
            "U_C = U·Q_C/(Q_C + Q_D), U_D = U − U_C, R_U = Q_D/Q_C",
            "H = N·H_s, V = A·H",
        ),
        assumptions=(
            ("One of the liquids is aqueous."),
            ("The column is 203 to 1067 mm wide, as in the source."),
        ),
        limitations=(
            ("The flooding ratio must be read from a chart for the ratio of the flows; it is not built in."),
            (
                "The height of a stage grows with the diameter, so a value from a small test column is too low "
                "for a large one."
            ),
        ),
        sources=(LAMM_JARBOE,),
        related=(
            "mechanical/D-5103",
            "mechanical/D-5310",
            "mechanical/D-5201",
        ),
        formula=_formula,
    )
)
