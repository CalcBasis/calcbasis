"""mechanical/L-3005 — peak velocity pressure q_p(z), EN 1991-1-4 section 4."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, Source, register

CALC_ID = "mechanical/L-3005"

# terrain category -> (roughness length z0, minimum height zmin), m
TERRAIN = {"0": (0.003, 1.0), "I": (0.01, 1.0), "II": (0.05, 2.0), "III": (0.3, 5.0), "IV": (1.0, 10.0)}
Z0_II = 0.05
Z_MAX = 200.0

EN_1991_1_4 = Source(
    title="EN 1991-1-4:2005, Eurocode 1: Actions on structures — Part 1-4: Wind actions",
    publisher="CEN",
    license_status="method_cited",
    section="4.3 to 4.5, expressions (4.3) to (4.10), Table 4.1",
    note="Roughness factor, mean wind velocity, turbulence intensity and peak velocity pressure by the "
    "recommended procedure. The expressions (4.3) to (4.8), Table 4.1 (z_0 and z_min of the five terrain "
    "categories), z_0,II = 0.05 m, z_max = 200 m, the factor 0.19 with exponent 0.07, k_I = 1.0, "
    "ρ = 1.25 kg/m³, the factor 7 and the rule that below z_min the values at z_min apply were read from a "
    "public copy of the 2005 edition with amendment A1:2010. The expressions are restated, not copied. The "
    "National Annex may change the procedure and every recommended value.",
)


def profile(category: str, height: float, vb: float, co: float, ki: float, rho: float) -> dict:
    z0, zmin = TERRAIN[category]
    z = max(height, zmin)
    kr = 0.19 * (z0 / Z0_II) ** 0.07
    cr = kr * math.log(z / z0)
    vm = cr * co * vb
    iv = ki / (co * math.log(z / z0))
    qb = 0.5 * rho * vb**2
    qp = (1.0 + 7.0 * iv) * 0.5 * rho * vm**2
    return {
        "peak_velocity_pressure": qp,
        "exposure_factor": qp / qb,
        "mean_wind_velocity": vm,
        "turbulence_intensity": iv,
        "roughness_factor": cr,
        "terrain_factor": kr,
        "basic_velocity_pressure": qb,
        "height_used": z,
    }


def _formula(v, ctx):
    out = profile(
        v["terrain_category"],
        v["height"],
        v["basic_wind_velocity"],
        v["orography_factor"],
        v["turbulence_factor"],
        v["air_density"],
    )
    if out["height_used"] > v["height"]:
        ctx.warn(
            "below_minimum_height",
            f"The height ({v['height']:g} m) is below z_min = {out['height_used']:g} m of terrain category "
            f"{v['terrain_category']}; the values at z_min were used, as the code asks.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Peak velocity pressure q_p(z) (EN 1991-1-4)",
        version="1.0.0",
        summary=(
            "Peak velocity pressure q_p(z) of Eurocode 1 at a height above ground from the basic wind "
            "velocity and the terrain category, by the recommended procedure of EN 1991-1-4 section 4: "
            "roughness factor c_r(z), mean wind velocity v_m(z), turbulence intensity I_v(z) and "
            "q_p = [1 + 7 I_v]·½ρ v_m². It also returns the exposure factor c_e(z) = q_p/q_b. The pressure "
            "and force coefficients that turn q_p into a wind action are separate calculations."
        ),
        keywords=(
            "EN 1991-1-4",
            "Eurocode 1",
            "peak velocity pressure",
            "qp",
            "exposure factor",
            "ce(z)",
            "terrain category",
            "roughness factor",
            "turbulence intensity",
            "basic wind velocity",
            "wind load",
            "欧标风荷载",
            "峰值速度压",
            "地形类别",
            "基本风速",
            "紊流强度",
        ),
        inputs=(
            Param(
                "basic_wind_velocity",
                "Basic wind velocity v_b = c_dir·c_season·v_b,0 (10-minute mean at 10 m in terrain category II).",
                unit="m/s",
                symbol="v_b",
                hard_min=0.0,
                hard_min_exclusive=True,
                soft_min=15.0,
                soft_max=40.0,
                range_reason="fundamental basic wind velocities of the European national maps are about 20 to 36 m/s",
            ),
            Param(
                "terrain_category",
                "Terrain category of Table 4.1: 0 sea and open coast, I lakes and flat country without "
                "obstacles, II low vegetation with isolated obstacles, III regular cover such as suburbs, "
                "villages and forest, IV at least 15 % covered by buildings over 15 m high.",
                kind="choice",
                choices=tuple(TERRAIN),
            ),
            Param(
                "height",
                "Height above ground z (the reference height z_e of the surface or structure).",
                unit="m",
                symbol="z",
                hard_min=0.0,
                hard_max=Z_MAX,
            ),
            Param(
                "orography_factor",
                "Orography factor c_o(z).",
                symbol="c_o",
                default=1.0,
                default_reason="flat terrain: no speed-up over a hill, cliff or escarpment",
                hard_min=1.0,
                hard_max=2.0,
            ),
            Param(
                "turbulence_factor",
                "Turbulence factor k_I.",
                symbol="k_I",
                default=1.0,
                default_reason="recommended value of EN 1991-1-4 4.4(1); the National Annex may set another",
                hard_min=0.5,
                hard_max=1.5,
            ),
            Param(
                "air_density",
                "Air density ρ.",
                unit="kg/m**3",
                symbol="ρ",
                default=1.25,
                default_reason="recommended value of EN 1991-1-4 4.5(1) Note 2; the National Annex may set another",
                hard_min=0.9,
                hard_max=1.5,
            ),
        ),
        outputs=(
            Output("peak_velocity_pressure", "Peak velocity pressure at the height.", "Pa", "q_p"),
            Output("exposure_factor", "Exposure factor q_p/q_b.", "1", "c_e"),
            Output("mean_wind_velocity", "Mean wind velocity at the height.", "m/s", "v_m"),
            Output("turbulence_intensity", "Turbulence intensity at the height.", "1", "I_v"),
            Output("roughness_factor", "Roughness factor at the height.", "1", "c_r"),
            Output("terrain_factor", "Terrain factor of the category.", "1", "k_r", intermediate=True),
            Output("basic_velocity_pressure", "Basic velocity pressure ½ρ v_b².", "Pa", "q_b", intermediate=True),
            Output("height_used", "Height the profile was evaluated at (not below z_min).", "m", intermediate=True),
        ),
        formulas=(
            "k_r = 0.19·(z_0/0.05)^0.07",
            "c_r = k_r·ln(z/z_0), z not below z_min",
            "v_m = c_r·c_o·v_b",
            "I_v = k_I/(c_o·ln(z/z_0))",
            "q_p = (1 + 7·I_v)·ρ·v_m²/2",
            "c_e = q_p/q_b, q_b = ρ·v_b²/2",
        ),
        assumptions=(
            "One terrain category applies upwind; the roughness changes and averaging rules of Annex A are "
            "not considered.",
            "The recommended logarithmic profile and the recommended values are used; a National Annex can "
            "replace them.",
        ),
        limitations=(
            "Heights up to 200 m, the limit of the profile in the code.",
            "The orography factor is an input; it is not derived from the shape of the hill here.",
            "Does not include the increase for neighbouring tall buildings or closely spaced obstacles "
            "(Annex A.4, A.5).",
        ),
        sources=(EN_1991_1_4,),
        related=("mechanical/L-1006", "mechanical/L-2007", "mechanical/L-4005"),
        formula=_formula,
    )
)
