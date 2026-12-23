"""mechanical/G-7674 — falsework bent or tower: wind, least horizontal load and overturning, after FHWA-RD-93-032, 2.2.1, 2.2.5.1 and 2.3.3."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._fhwa_bridge import fhwa

CALC_ID = "mechanical/G-7674"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}

_FT = 0.3048
_PSF = 0.04788025898
_SPEEDS = ("70_mph", "80_mph", "90_mph", "100_mph")
# Lower edge of the height zones in feet
_ZONES = (0.0, 30.0, 50.0, 100.0)


def _wind(v):
    height = v["height"] / 1000.0 / _FT
    top = height + v["structure_depth"] / 1000.0 / _FT
    shape = min(1.0 + 0.2 * v["system_width"] / 1000.0 / _FT, 10.0)
    step = _SPEEDS.index(v["wind_speed"])
    extra = 5.0 if v["at_traffic_opening"] == "yes" else 0.0
    wide = v["face_width"] / 1000.0
    force = moment = greatest = 0.0
    for zone, low in enumerate(_ZONES):
        high = _ZONES[zone + 1] if zone < 3 else top
        high = min(high, top)
        if high <= low:
            break
        pressure = ((1.5 + 0.5 * zone + 0.5 * step) * shape + extra) * _PSF
        part = pressure * wide * (high - low) * _FT
        force += part
        moment += part * (high + low) / 2.0 * _FT
        greatest = pressure
    return shape, force, moment, greatest


def _formula(v, ctx):
    height, arm = v["height"] / 1000.0, v["base_width"] / 2000.0
    own, carried, actual = v["falsework_weight"], v["supported_weight"], v["horizontal_load"]
    shape, wind, centroid, greatest = _wind(v)

    def turning(weight):
        level = max(actual, 0.02 * weight)
        if wind > level:
            return level, max(centroid, wind * height)
        return level, level * height

    level, loaded = turning(own + carried)
    _, empty = turning(own)
    safe_loaded = (own + carried) * arm / loaded
    safe_empty = own * arm / empty
    out = {
        "least_ratio": min(safe_loaded, safe_empty),
        "loaded_ratio": safe_loaded,
        "unloaded_ratio": safe_empty,
        "wind_force": wind,
        "horizontal_design_load": level,
        "overturning_moment": loaded,
        "unloaded_overturning_moment": empty,
        "width_factor": shape,
        "greatest_wind_pressure": greatest,
        "bracing_moment": loaded if min(safe_loaded, safe_empty) < 1.2 else 0.0,
    }
    if min(safe_loaded, safe_empty) < 1.2:
        ctx.warn(
            "external_bracing_needed",
            "The resisting moment is below 1.2 times the overturning moment. Brace for the full overturning moment.",
        )
    if wind > level:
        ctx.warn("wind_governs", "Wind is larger than the horizontal design load.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Bridge falsework: wind, least horizontal load and overturning",
        version="1.0.0",
        summary="Wind on a falsework bent or tower by height zone, the least horizontal load of 2 % and the safety against overturning with and without the concrete.",
        keywords=(
            "falsework overturning stability",
            "falsework wind pressure height zone",
            "falsework minimum horizontal load 2 percent",
            "shoring tower stability external bracing",
            "支架 抗倾覆 稳定 风荷载",
            "桥梁 现浇支架 水平荷载 2%",
            "临时支墩 倾覆 安全系数 1.2",
        ),
        inputs=(
            Param("height", "Height of the falsework to the top of its posts.", unit="mm", symbol="h", **_POS),
            Param(
                "structure_depth",
                "Depth of the bridge above that is exposed to wind and not held elsewhere.",
                unit="mm",
                symbol="d_s",
                default=0.0,
                default_reason="The bridge is held or not there.",
                hard_min=0.0,
            ),
            Param(
                "face_width",
                "Width of the face that the wind meets, for the gross area.",
                unit="mm",
                symbol="B_f",
                **_POS,
            ),
            Param(
                "system_width", "Width of the falsework in the direction of the wind.", unit="mm", symbol="W", **_POS
            ),
            Param(
                "base_width",
                "Distance between the outer supports in the direction of the wind.",
                unit="mm",
                symbol="B",
                **_POS,
            ),
            Param("falsework_weight", "Weight of the falsework and forms.", unit="kN", symbol="G_f", **_POS),
            Param("supported_weight", "Weight of the concrete that it carries.", unit="kN", symbol="G_c", hard_min=0.0),
            Param(
                "horizontal_load",
                "Actual horizontal load from equipment and work, without wind.",
                unit="kN",
                symbol="H_a",
                default=0.0,
                default_reason="The least load governs.",
                hard_min=0.0,
            ),
            Param(
                "wind_speed",
                "Basic wind speed of the guide (fastest mile), 31, 36, 40 or 45 m/s.",
                kind="choice",
                choices=("70_mph", "80_mph", "90_mph", "100_mph"),
            ),
            Param(
                "at_traffic_opening",
                "Whether the falsework stands over or beside an open road.",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="No traffic near the falsework.",
            ),
        ),
        outputs=(
            Output("least_ratio", "Lower ratio of resisting to overturning moment. At least 1.2.", "1", "SF"),
            Output("loaded_ratio", "Ratio with the concrete.", "1", "SF_1"),
            Output("unloaded_ratio", "Ratio without the concrete.", "1", "SF_2"),
            Output("wind_force", "Wind force.", "kN", "F_w"),
            Output("horizontal_design_load", "Horizontal design load without wind, with the concrete.", "kN", "H"),
            Output("overturning_moment", "Overturning moment with the concrete.", "kN*m", "M_o"),
            Output("unloaded_overturning_moment", "Overturning moment without the concrete.", "kN*m", "M_u"),
            Output("bracing_moment", "Moment for the external bracing. 0 where none is needed.", "kN*m", "M_b"),
            Output("greatest_wind_pressure", "Wind pressure in the highest zone.", "kPa", "p_max"),
            Output("width_factor", "Width factor of the wind pressure.", "1", "Q", intermediate=True),
        ),
        formulas=(
            "Q = 1 + 0.2·W ≤ 10 (W in ft)",
            "p_i = (1.5 + 0.5·i + 0.5·j)·Q psf; 5 psf more beside an open road",
            "i = 0, 1, 2, 3 for heights from 0, 30, 50 and 100 ft; j = 0, 1, 2, 3 for 70, 80, 90 and 100 mph",
            "F_w = Σ p_i·B_f·h_i; M_w = max(Σ p_i·B_f·h_i·z_i; F_w·h)",
            "H = max(H_a; 0.02·G), G = G_f + G_c or G_f",
            "M = H·h, or M_w where F_w is larger than H",
            "SF = G·B/(2·M) ≥ 1.2",
        ),
        assumptions=(
            "The weight acts at the middle of the base and the falsework tips as one body.",
            "All horizontal loads except wind act at the top of the posts. Wind acts at the middle of each zone, but its moment is not taken below that of the whole force at the top of the posts.",
        ),
        limitations=(
            "Not for heavy shoring towers with legs above 130 kN (30 kip), whose own wind load comes from a building code.",
            "The gross area is used. Areas between posts without diagonal bracing may be left out of the face width.",
            "Stream flow, foundations, uplift of single posts and the strength of the bracing are not covered. Bracing against collapse must take the full horizontal design load with no concrete in place.",
            "The guide dates from 1993 and works with allowable stresses. Check the falsework rules of the road authority, which come first.",
        ),
        sources=(
            fhwa(
                "temporary_works",
                "2.2.1, 2.2.5.1, 2.3.3 and commentary",
                "Table 2.2 with its note on Q. The rule in the first line of the pressures reproduces all 16 entries of the table.",
            ),
        ),
        related=(
            "mechanical/G-7672",
            "mechanical/G-7673",
        ),
        formula=_formula,
    )
)
