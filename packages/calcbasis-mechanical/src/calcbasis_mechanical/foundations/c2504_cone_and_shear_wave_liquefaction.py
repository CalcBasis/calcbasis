"""mechanical/C-2504 — Liquefaction from a cone test or the shear wave speed (GB 50021)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ._gb import gb50021, not_negative, positive

CALC_ID = "mechanical/C-2504"
SCOPE = "Follows the commentary of GB 50021-2001 (2009 edition), 5.7.9. The standard penetration test of GB 50011 (C-2502) is the main method."
# Table 5.2: basic values in MPa at a water depth and a cover of 2 m, lower and upper end
CONE = {
    "7": {"single_bridge": (5.0, 6.0), "double_bridge": (4.6, 5.5)},
    "8": {"single_bridge": (11.5, 13.0), "double_bridge": (10.5, 11.8)},
    "9": {"single_bridge": (18.0, 20.0), "double_bridge": (16.4, 18.2)},
}
# Table 5.4: factor in m/s
WAVE = {"7": {"sand": 65.0, "silt": 45.0}, "8": {"sand": 95.0, "silt": 65.0}, "9": {"sand": 130.0, "silt": 90.0}}


def _formula(v, ctx):
    zone, water, depth = v["intensity"], v["water_depth"], v["depth"]
    if water >= depth:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: the point lies above the water table. Dry soil does not liquefy.",
            hint="depth must be larger than water_depth.",
        )
    result = {}
    cone, wave = v["cone_resistance"], v["shear_wave_speed"]
    if cone is None and wave is None:
        raise CalcError(
            "missing_input",
            f"{CALC_ID}: give cone_resistance, shear_wave_speed or both.",
            hint="These are the measured values at the point.",
        )
    unsafe = []
    if cone is not None:
        cover, ratio = v["cover_thickness"], v["friction_ratio"]
        if cover is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: the cone method needs cover_thickness.",
                hint="Thickness of the soil above that does not liquefy, without mud.",
            )
        low, high = CONE[zone][v["cone"]]
        basic = low + (high - low) * v["position"]
        by_water = 1.13 if v["surface_water"] == "yes" else 1.0 - 0.065 * (water - 2.0)
        by_cover = 1.0 if v["deep_foundation"] == "yes" else 1.0 - 0.05 * (cover - 2.0)
        if by_water <= 0.0 or by_cover <= 0.0:
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: a factor of the cone method falls to zero.",
                hint="The water or the cover is too deep for this method.",
            )
        by_soil = 1.0 if ratio is None or ratio <= 0.4 else 0.6 if ratio <= 0.9 else 0.45
        critical = basic * by_water * by_cover * by_soil
        result |= {
            "critical_cone": critical,
            "cone_utilization": 100.0 * critical / cone,
            "basic_cone": basic,
            "water_factor": by_water,
            "cover_factor": by_cover,
            "soil_factor": by_soil,
        }
        if cone < critical * (1.0 - 1e-9):
            unsafe.append("cone")
    if wave is not None:
        if depth > 15.0 * (1.0 + 1e-9):
            raise CalcError(
                "out_of_scope",
                f"{CALC_ID}: the shear wave method holds for the upper 15 m.",
                hint="Leave shear_wave_speed out for this point.",
            )
        clay = 3.0 if v["soil"] == "sand" else max(v["clay_content"], 3.0)
        speed = (
            WAVE[zone][v["soil"]]
            * math.sqrt(depth - 0.0133 * depth**2)
            * (1.0 - 0.185 * water / depth)
            * math.sqrt(3.0 / clay)
        )
        result |= {"critical_speed": speed, "speed_utilization": 100.0 * speed / wave}
        if wave <= speed * (1.0 - 1e-9):
            unsafe.append("shear wave")
    if unsafe:
        ctx.warn("liquefies", f"The soil can liquefy by the {' and the '.join(unsafe)} test.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Liquefaction from a cone test or the shear wave speed (GB 50021)",
        version="1.0.0",
        summary="Critical cone resistance and critical shear wave speed of saturated sand or silt in an earthquake, and the check against the measured values, to the commentary of GB 50021-2001 (2009), 5.7.9.",
        keywords=(
            "静力触探 砂土液化",
            "cone test sand liquefy",
            "liquefaction",
            "cone penetration test",
            "CPT",
            "shear wave velocity",
            "critical cone resistance",
            "saturated sand",
            "silt",
            "earthquake",
            "静力触探液化判别",
            "剪切波速液化判别",
            "液化判别",
            "比贯入阻力",
            "锥尖阻力",
            "临界剪切波速",
            "饱和砂土",
            "饱和粉土",
            "GB 50021",
        ),
        inputs=(
            Param("intensity", "Seismic intensity of the site.", kind="choice", choices=("7", "8", "9")),
            positive("depth", "Depth of the measured point below the ground.", "m", "d_s"),
            not_negative("water_depth", "Depth of the water table.", "m", "d_w"),
            Param(
                "soil",
                "Kind of soil.",
                kind="choice",
                choices=("sand", "silt"),
                default="sand",
                default_reason="sand has the higher critical speed",
            ),
            positive("cone_resistance", "Measured cone resistance, the mean of the layer.", "MPa", "q_c", False),
            Param(
                "cone",
                "Kind of cone. single_bridge measures p_s, tip and sleeve together. double_bridge measures q_c and the sleeve friction.",
                kind="choice",
                choices=("single_bridge", "double_bridge"),
                default="double_bridge",
                default_reason="the usual cone today",
            ),
            Param(
                "position",
                "Place in the range of the table for the basic value: 0 for the lower end, 1 for the upper end.",
                unit="1",
                symbol="r",
                hard_min=0.0,
                hard_max=1.0,
                default=1.0,
                default_reason="upper end, on the safe side",
            ),
            not_negative(
                "cover_thickness",
                "Thickness of the soil above that does not liquefy, without mud and muddy soil.",
                "m",
                "d_u",
                False,
            ),
            Param(
                "friction_ratio",
                "Friction ratio of the cone test. Without it the soil counts as clean sand.",
                unit="percent",
                symbol="R_f",
                hard_min=0.0,
                hard_max=100.0,
                required=False,
            ),
            Param(
                "surface_water",
                "yes if water stands on the ground all year and is connected with the ground water.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="usual ground",
            ),
            Param(
                "deep_foundation",
                "yes for a deep foundation: the cover then does not help.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="usual shallow foundation",
            ),
            positive("shear_wave_speed", "Measured shear wave speed at the point.", "m/s", "v_s", False),
            Param(
                "clay_content",
                "Content of clay grains, for silt. Values below 3 count as 3.",
                unit="percent",
                symbol="ρ_c",
                hard_min=0.0,
                hard_max=100.0,
                default=3.0,
                default_reason="least value of the formula, on the safe side",
            ),
        ),
        outputs=(
            Output("critical_cone", "Critical cone resistance. The soil can liquefy below it.", "MPa", "q_ccr"),
            Output("cone_utilization", "Critical over measured cone resistance.", "percent", "η_c"),
            Output("basic_cone", "Basic value from the table.", "MPa", "q_c0"),
            Output("water_factor", "Factor for the depth of the water.", "1", "α_w"),
            Output("cover_factor", "Factor for the cover.", "1", "α_u"),
            Output("soil_factor", "Factor for the kind of soil.", "1", "α_p"),
            Output("critical_speed", "Critical shear wave speed. The soil does not liquefy above it.", "m/s", "v_scr"),
            Output("speed_utilization", "Critical over measured speed.", "percent", "η_v"),
        ),
        formulas=(
            "q_ccr = q_c0·α_w·α_u·α_p",
            "α_w = 1 − 0.065·(d_w − 2)",
            "α_u = 1 − 0.05·(d_u − 2)",
            "v_scr = v_s0·√(d_s − 0.0133·d_s²)·(1 − 0.185·d_w/d_s)·√(3/ρ_c)",
        ),
        assumptions=(
            "The soil is saturated sand or silt.",
            "The factor for the soil is 1 up to a friction ratio of 0.4 %, 0.6 up to 0.9 % and 0.45 above.",
            "For sand the clay content counts as 3 %.",
        ),
        limitations=(
            SCOPE,
            "The two methods come from field data of past earthquakes in China. Where they do not agree, take the worse result.",
            "The result is yes or no for one point. The liquefaction index of the site needs GB 50011 (C-2502).",
            "First check if the soil can be left out by its age, its clay content or its cover.",
        ),
        sources=(gb50021("5.7.9, commentary", "Critical cone resistance and shear wave speed, Tables 5.2 to 5.4."),),
        related=(
            "mechanical/C-2502",
            "mechanical/C-2503",
            "mechanical/C-2505",
        ),
        formula=_formula,
    )
)
