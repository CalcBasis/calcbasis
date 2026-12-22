"""mechanical/L-3004 — mean wind velocity v_m(z) and turbulence intensity I_v(z), EN 1991-1-4 4.3 and 4.4."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, Source, register

from .l3002_en_roughness_factor import CATEGORY
from .l3005_en_peak_velocity_pressure import Z_MAX, profile

CALC_ID = "mechanical/L-3004"

EN_1991_1_4 = Source(
    title="EN 1991-1-4:2005, Eurocode 1: Actions on structures — Part 1-4: Wind actions",
    publisher="CEN",
    license_status="method_cited",
    section="4.3.1, expression (4.3); 4.4, expression (4.7); Table 4.1",
    note="v_m(z) = c_r(z) c_o(z) v_b; I_v(z) = k_I/(c_o(z) ln(z/z_0)) for z_min ≤ z ≤ z_max and "
    "I_v(z) = I_v(z_min) below z_min, with recommended k_I = 1.0 and c_o = 1.0 unless 4.3.3 applies. Read from "
    "a public copy of the 2005 edition with amendment A1:2010; the expressions are restated, not copied.",
)


def _formula(v, ctx):
    out = profile(
        v["terrain_category"],
        v["height"],
        v["basic_wind_velocity"],
        v["orography_factor"],
        v["turbulence_factor"],
        1.25,
    )
    if out["height_used"] > v["height"]:
        ctx.warn(
            "below_minimum_height",
            f"The height ({v['height']:g} m) is below z_min = {out['height_used']:g} m of terrain category "
            f"{v['terrain_category']}; the values at z_min were used, as the code asks.",
        )
    vm = out["mean_wind_velocity"]
    iv = out["turbulence_intensity"]
    return {
        "mean_wind_velocity": vm,
        "turbulence_intensity": iv,
        "standard_deviation": iv * vm,
        "roughness_factor": out["roughness_factor"],
        "height_used": out["height_used"],
    }


register(
    Calculation(
        id=CALC_ID,
        name="Mean wind velocity v_m(z) and turbulence intensity I_v(z) (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Mean wind velocity v_m(z) = c_r(z)·c_o(z)·v_b and turbulence intensity I_v(z) = "
            "k_I/(c_o ln(z/z_0)) of Eurocode 1 at a height above ground, for terrain category 0 to IV, with "
            "the standard deviation of the turbulence σ_v = I_v·v_m. Below z_min both take their value at "
            "z_min. These are the inputs of the peak velocity pressure (mechanical/L-3005) and of the "
            "structural factor and vortex-shedding checks."
        ),
        keywords=(
            "EN 1991-1-4",
            "Eurocode 1",
            "mean wind velocity",
            "vm(z)",
            "turbulence intensity",
            "Iv(z)",
            "standard deviation of turbulence",
            "orography factor",
            "terrain category",
            "欧标风荷载",
            "平均风速",
            "紊流强度",
            "湍流强度",
        ),
        inputs=(
            Param(
                "basic_wind_velocity",
                "Basic wind velocity v_b (mechanical/L-3001).",
                unit="m/s",
                symbol="v_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=15.0,
                soft_max=40.0,
                range_reason="basic wind velocities of the European national maps are about 20 to 36 m/s",
            ),
            CATEGORY,
            Param("height", "Height above ground z.", unit="m", symbol="z", hard_min=0.0, hard_max=Z_MAX),
            Param(
                "orography_factor",
                "Orography factor c_o(z).",
                symbol="c_o",
                default=1.0,
                default_reason="EN 1991-1-4 4.3.1: taken as 1.0 unless 4.3.3 applies (flat terrain)",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "turbulence_factor",
                "Turbulence factor k_I.",
                symbol="k_I",
                default=1.0,
                default_reason="recommended value of EN 1991-1-4 4.4(1) Note 2; the National Annex may set another",
                hard_min=0.5,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("mean_wind_velocity", "Mean wind velocity at the height.", "m/s", "v_m"),
            Output("turbulence_intensity", "Turbulence intensity at the height.", "1", "I_v"),
            Output("standard_deviation", "Standard deviation of the turbulence k_r·v_b·k_I.", "m/s", "σ_v"),
            Output("roughness_factor", "Roughness factor at the height.", "1", "c_r", intermediate=True),
            Output("height_used", "Height the profile was evaluated at (not below z_min).", "m", intermediate=True),
        ),
        formulas=(
            "v_m = c_r(z)·c_o·v_b, c_r = 0.19·(z_0/0.05)^0.07·ln(z/z_0)",
            "I_v = k_I/(c_o·ln(z/z_0)), z not below z_min",
            "σ_v = I_v·v_m",
        ),
        assumptions=("One terrain category applies upwind; flat terrain unless an orography factor is given.",),
        limitations=(
            "Heights up to 200 m.",
            "The orography factor is an input; it is not derived from the shape of the hill here.",
        ),
        sources=(EN_1991_1_4,),
        related=("mechanical/L-3001", "mechanical/L-3002", "mechanical/L-3005"),
        formula=_formula,
    )
)
