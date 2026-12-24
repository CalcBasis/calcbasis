"""mechanical/C-1207 — Small-strain shear modulus of soil and its reduction."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._bearing import en1998
from ._gb import gec5, is5249, positive

CALC_ID = "mechanical/C-1207"
SCOPE = "Correlations of FHWA GEC 5, the pressure rule of IS 5249 and the earthquake table of EN 1998-5. A National Annex or a regional code may set other values."
GRAVITY = 9.80665
# acceleration ratio α·S, damping ratio, G over Gmax (EN 1998-5, Table 4.1)
_QUAKE = ((0.1, 0.03, 0.80), (0.2, 0.06, 0.50), (0.3, 0.10, 0.36))


def _formula(v, ctx):
    speed, blows, cone = v["shear_wave_velocity"], v["spt_n60"], v["cone_resistance"]
    if sum(x is not None for x in (speed, blows, cone)) != 1:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: give one of shear_wave_velocity, spt_n60 and cone_resistance.",
            hint="A measured shear wave velocity is the best of the three.",
        )
    density = v["unit_weight"] / GRAVITY
    if speed is not None:
        small = density * speed**2
    elif blows is not None:
        small = 15560.0 * blows**0.68
    else:
        if v["effective_stress"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the cone formula needs effective_stress.",
                hint="Vertical effective stress at the depth of the cone.",
            )
        small = 1634.0 * (1000.0 * cone) ** 0.25 * v["effective_stress"] ** 0.375
    small *= v["pressure_ratio"] ** v["pressure_exponent"]
    factor, damping = 1.0, None
    if v["strain_level"] == "footing":
        if v["load_ratio"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: for a footing give load_ratio.",
                hint="Working load over ultimate load, which is one over the safety factor.",
            )
        factor = 1.0 - v["load_ratio"] ** 0.3
    elif v["strain_level"] == "earthquake":
        ratio = v["acceleration_ratio"]
        if ratio is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: for an earthquake give acceleration_ratio.",
                hint="Design ground acceleration on rock over g, times the soil factor S.",
            )
        if ratio > 0.3 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the table ends at an acceleration ratio of 0.3.",
                hint="Use a site response analysis.",
            )
        ratio = min(max(ratio, 0.1), 0.3)
        for (x1, d1, g1), (x2, d2, g2) in zip(_QUAKE, _QUAKE[1:], strict=False):
            if x1 <= ratio <= x2:
                share = (ratio - x1) / (x2 - x1)
                damping, factor = d1 + share * (d2 - d1), g1 + share * (g2 - g1)
        if math.sqrt(small / density) > 360.0:
            ctx.warn(
                "stiff_ground",
                "The table of EN 1998-5 is for soil with a shear wave velocity up to 360 m/s. Stiffer ground loses less of its stiffness.",
            )
    nu = v["poisson_ratio"]
    result = {
        "small_strain_modulus": small / 1000.0,
        "small_strain_young": 2.0 * (1.0 + nu) * small / 1000.0,
        "reduction": factor,
        "shear_modulus": factor * small / 1000.0,
        "young_modulus": 2.0 * (1.0 + nu) * factor * small / 1000.0,
        "wave_velocity": math.sqrt(factor * small / density),
    }
    if damping is not None:
        result["damping_ratio"] = damping
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Small-strain shear modulus of soil and its reduction",
        version="1.0.0",
        summary="Shear modulus from the shear wave velocity, a standard penetration test or a cone test, moved to the pressure below the foundation and reduced for the strain under a footing or in an earthquake.",
        keywords=(
            "small strain shear modulus",
            "shear wave velocity",
            "G0",
            "Gmax",
            "modulus reduction",
            "modulus degradation",
            "dynamic modulus",
            "damping ratio",
            "剪切波速",
            "小应变剪切模量",
            "动剪切模量",
            "模量折减",
            "阻尼比",
            "动弹性模量",
            "EN 1998-5",
        ),
        inputs=(
            positive("shear_wave_velocity", "Measured shear wave velocity.", "m/s", "v_s", False),
            positive("spt_n60", "Blow count of the standard penetration test at 60 % energy.", "1", "N_60", False),
            positive("cone_resistance", "Cone resistance.", "MPa", "q_c", False),
            positive(
                "effective_stress", "Vertical effective stress at the depth of the cone test.", "kPa", "σ_v", False
            ),
            positive("unit_weight", "Unit weight of the soil with its water.", "kN/m**3", "γ"),
            Param(
                "poisson_ratio",
                "Poisson's ratio. 0.1 to 0.2 for drained soil at working load, up to 0.5 for saturated clay.",
                unit="1",
                symbol="ν",
                default=0.1,
                default_reason="lower end for drained soil, which gives the lower Young's modulus",
                hard_min=0.0,
                hard_max=0.5,
            ),
            Param(
                "pressure_ratio",
                "Mean effective pressure below the foundation over the one at the test.",
                unit="1",
                symbol="r_p",
                default=1.0,
                default_reason="the test stands for the ground below the foundation",
                hard_min=0.1,
                hard_max=20.0,
            ),
            Param(
                "pressure_exponent",
                "Exponent of the pressure, 0.3 to 0.7.",
                unit="1",
                symbol="m",
                default=0.5,
                default_reason="average value in IS 5249",
                hard_min=0.3,
                hard_max=0.7,
            ),
            Param(
                "strain_level",
                "Use of the result: small (vibration, waves), footing (settlement under a steady load) or earthquake.",
                kind="choice",
                choices=("small", "footing", "earthquake"),
            ),
            Param(
                "load_ratio",
                "Working load of the footing over its ultimate load.",
                unit="1",
                symbol="r_q",
                hard_min=0.0,
                hard_max=0.99,
                required=False,
            ),
            Param(
                "acceleration_ratio",
                "Ground acceleration over g, times the soil factor S.",
                unit="1",
                symbol="α_S",
                hard_min=0.0,
                required=False,
            ),
        ),
        outputs=(
            Output(
                "small_strain_modulus",
                "Shear modulus at very small strain, at the pressure below the foundation.",
                "MPa",
                "G_0",
            ),
            Output("small_strain_young", "Young's modulus at very small strain.", "MPa", "E_0"),
            Output("reduction", "Modulus at the working strain over the one at small strain.", "1", "r_G"),
            Output("shear_modulus", "Shear modulus at the working strain.", "MPa", "G"),
            Output("young_modulus", "Young's modulus at the working strain.", "MPa", "E"),
            Output("wave_velocity", "Shear wave velocity that belongs to G.", "m/s", "v_G"),
            Output("damping_ratio", "Damping ratio of the soil in the earthquake.", "1", "ξ"),
        ),
        formulas=(
            "ρ = γ/g",
            "G_v = ρ·v_s², or 15560·N_60^0.68, or 1634·q_c^0.25·σ_v^0.375 in kPa",
            "G_0 = G_v·r_p^m, E_0 = 2·(1 + ν)·G_0",
            "footing: r_G = 1 − r_q^0.3",
            "earthquake: r_G = 0.80, 0.50, 0.36 at α_S = 0.1, 0.2, 0.3",
            "G = r_G·G_0, E = 2·(1 + ν)·G, v_G = √(G/ρ)",
        ),
        assumptions=(
            "The ground is uniform over the depth that the foundation reaches.",
            "The reduction of the shear modulus is used for Young's modulus as well.",
            "Between the columns of the earthquake table the values are read on straight lines; below 0.1 the values for 0.1 stay, on the safe side.",
        ),
        limitations=(
            SCOPE,
            "The two formulas from penetration tests scatter widely. Measure the wave velocity for machine foundations and for important buildings.",
            "The footing formula is for uncemented sand and clay without fissures, under loads that do not repeat.",
            "The earthquake table holds for the upper 20 m of soft or medium soil with a shallow water table and a plasticity index up to 40 %, and it has a standard deviation of 0.1 to 0.2.",
        ),
        sources=(
            gec5("5.5.3 to 5.5.6, Equations 51 to 56, Figure 68", "Modulus from tests and its reduction."),
            is5249("9.2", "Change with the confining pressure."),
            en1998("4.2.2, 4.2.3, Table 4.1", "Damping and reduction in an earthquake."),
        ),
        related=(
            "mechanical/C-8111",
            "mechanical/C-3101",
            "mechanical/C-1108",
        ),
        formula=_formula,
    )
)
