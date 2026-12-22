"""mechanical/L-4310 — wind pressure on one building to ASCE 7-02, EN 1991-1-4 and GB 50009."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._asce7_02 import asce7_02, warn_edition
from ._en_wind import en1991_1_4, interpolate
from ._gb_live_sources import gb55001
from ._gb_wind_sources import gb50009
from .l2006_asce_exposure_coefficient import exposure_coefficient
from .l3005_en_peak_velocity_pressure import TERRAIN, profile
from .l3111_en_lack_of_correlation import correlation_factor
from .l4003_gb_height_factor import ROUGHNESS, height_factor

CALC_ID = "mechanical/L-4310"


def _compare(out, names, what):
    given = [out[n] for n in names if n in out]
    if len(given) < 2:
        raise CalcError("missing_input", f"{CALC_ID}: give the {what} for at least two of the three codes.", hint="A comparison needs two results.")  # fmt: skip
    if min(given) > 0.0:
        out["spread"] = max(given) / min(given)


def _need(v, code, name):
    if v[name] is None:
        raise CalcError("missing_input", f"{CALC_ID}: {code} needs {name}.", hint="Give all inputs of a code, or none of them.")  # fmt: skip


def _formula(v, ctx):
    h, b, d = v["height"], v["breadth"], v["depth"]
    out = {}
    if v["asce_wind_speed"] is not None:
        _need(v, "ASCE 7-02", "asce_exposure")
        kz = exposure_coefficient("asce_7_02", v["asce_exposure"], h)[0]
        q = 0.613 * kz * 0.85 * v["asce_importance"] * v["asce_wind_speed"] ** 2 / 1000.0
        leeward = interpolate(((1.0, 0.5), (2.0, 0.3), (4.0, 0.2)), d / b)
        out["asce_pressure"] = q * v["asce_gust_factor"] * (0.8 + leeward)
        out["asce_factored"] = 1.6 * out["asce_pressure"]
        warn_edition(ctx)
    if v["en_wind_velocity"] is not None:
        _need(v, "EN 1991-1-4", "en_terrain")
        if h > 200.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: EN 1991-1-4 covers heights up to 200 m.", hint="Leave out the wind velocity of EN 1991-1-4.")  # fmt: skip
        ratio = h / d
        if ratio > 5.0:
            raise CalcError("out_of_scope", f"{CALC_ID}: the wall coefficients of EN 1991-1-4 end at h/d = 5.", hint="Use force coefficients for slender buildings (mechanical/L-3205).")  # fmt: skip
        windward = interpolate(((0.25, 0.7), (1.0, 0.8)), ratio)
        suction = interpolate(((0.25, 0.3), (1.0, 0.5), (5.0, 0.7)), ratio)
        q = profile(v["en_terrain"], h, v["en_wind_velocity"], 1.0, 1.0, 1.25)["peak_velocity_pressure"] / 1000.0
        out["en_pressure"] = q * v["en_structural_factor"] * correlation_factor(ratio) * (windward + suction)
        out["en_factored"] = 1.5 * out["en_pressure"]
    if v["gb_wind_pressure"] is not None:
        _need(v, "GB 50009", "gb_roughness")
        if h / b > 4.0:
            ctx.warn(
                "gb_slender", "The shape coefficient 1.3 is for a height of up to four times the breadth (JGJ 3 4.2.3)."
            )
        w0 = max(v["gb_wind_pressure"], 0.3)
        out["gb_pressure"] = v["gb_wind_factor"] * 1.3 * height_factor(v["gb_roughness"], h)[0] * w0
        out["gb_factored"] = 1.5 * out["gb_pressure"]
    _compare(out, ("asce_factored", "en_factored", "gb_factored"), "wind")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Wind pressure compared: ASCE 7-02, EN 1991-1-4 and GB 50009",
        version="1.0.0",
        summary="Net wind pressure at roof height on the windward and leeward wall of the same rectangular building to ASCE 7-02, EN 1991-1-4 and GB 50009, as characteristic and as factored values side by side.",
        keywords=(
            "compare wind codes",
            "ASCE vs Eurocode wind",
            "GB 50009 vs ASCE 7 wind",
            "wind code comparison",
            "三部规范风荷载对比",
            "中美欧风荷载比较",
            "规范对比",
        ),
        inputs=(
            Param(
                "height",
                "Height of the building, at which the pressures are compared.",
                unit="m",
                symbol="h",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=300.0,
            ),
            Param(
                "breadth",
                "Width of the building across the wind.",
                unit="m",
                symbol="b",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "depth",
                "Depth of the building along the wind.",
                unit="m",
                symbol="d",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "asce_wind_speed",
                "Basic wind speed of ASCE 7-02: 3-second gust at 10 m in open country, 50 years.",
                unit="m/s",
                symbol="V",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=120.0,
            ),
            Param(
                "asce_exposure",
                "Exposure category of ASCE 7-02.",
                kind="choice",
                choices=("B", "C", "D"),
                required=False,
            ),
            Param(
                "asce_importance",
                "Importance factor for wind of ASCE 7-02.",
                symbol="I",
                default=1.0,
                default_reason="Ordinary building, category II.",
                hard_min=0.7,
                hard_max=1.3,
            ),
            Param(
                "asce_gust_factor",
                "Gust effect factor of ASCE 7-02.",
                symbol="G",
                default=0.85,
                default_reason="Rigid structure (6.5.8.1).",
                hard_min=0.7,
                hard_max=3.0,
            ),
            Param(
                "en_wind_velocity",
                "Basic wind velocity of EN 1991-1-4: 10-minute mean at 10 m in open country, 50 years.",
                unit="m/s",
                symbol="v_b",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=80.0,
            ),
            Param(
                "en_terrain", "Terrain category of EN 1991-1-4.", kind="choice", choices=tuple(TERRAIN), required=False
            ),
            Param(
                "en_structural_factor",
                "Structural factor of EN 1991-1-4.",
                symbol="c_scd",
                default=1.0,
                default_reason="Low or stiff building (6.2).",
                hard_min=0.7,
                hard_max=3.0,
            ),
            Param(
                "gb_wind_pressure",
                "Basic wind pressure of GB 50009: 10-minute mean at 10 m in open country, 50 years.",
                unit="kN/m^2",
                symbol="w_0",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=5.0,
            ),
            Param(
                "gb_roughness",
                "Ground roughness category of GB 50009.",
                kind="choice",
                choices=tuple(ROUGHNESS),
                required=False,
            ),
            Param(
                "gb_wind_factor",
                "Along-wind factor of GB 50009 at the height (mechanical/L-4201).",
                symbol="β_z",
                default=1.2,
                default_reason="Least value of GB 55001 4.6.5 for the main structure.",
                hard_min=1.2,
                hard_max=6.0,
            ),
        ),
        outputs=(
            Output("asce_pressure", "Net pressure to ASCE 7-02.", "kN/m^2", "p_US"),
            Output("en_pressure", "Net characteristic pressure to EN 1991-1-4.", "kN/m^2", "p_EN"),
            Output("gb_pressure", "Net characteristic pressure to GB 50009.", "kN/m^2", "p_GB"),
            Output("asce_factored", "Factored pressure to ASCE 7-02, 1.6 W.", "kN/m^2", "p_US,d"),
            Output("en_factored", "Design pressure to EN 1990, 1.5 W.", "kN/m^2", "p_EN,d"),
            Output("gb_factored", "Design pressure to GB 55001, 1.5 W.", "kN/m^2", "p_GB,d"),
            Output("spread", "Largest factored pressure over the smallest.", "1", "r"),
        ),
        formulas=(
            "p_US = 0.613 K_z × 0.85 I V² G (0.8 + C_L), C_L = 0.5, 0.3, 0.2 for d/b ≤ 1, 2, ≥ 4",
            "p_EN = q_p(h) c_scd k_c (c_D + c_E), c_D = 0.7 to 0.8, c_E = 0.3 to 0.7, k_c = 0.85 to 1.0 with h/d",
            "p_GB = β_z × 1.3 μ_z w_0, w_0 ≥ 0.3 kN/m²",
            "p_US,d = 1.6 p_US, p_EN,d = 1.5 p_EN, p_GB,d = 1.5 p_GB",
        ),
        assumptions=(
            "Flat ground, a closed rectangular building and no internal pressure, which cancels between the two walls.",
            "The recommended values of EN 1991-1-4 and EN 1990 are used.",
        ),
        limitations=(
            "The wind data are not converted: ASCE uses a 3-second gust, EN and GB a 10-minute mean, so take each value from the map or table of its own code.",
            "The terrain categories of the codes do not match one to one.",
            "A comparison at roof height only; the profiles over the height differ.",
            "ASCE 7-02 is an old edition; later ones use other wind speeds and load factors.",
        ),
        sources=(
            asce7_02(
                "6.5.10, 6.5.11, 6.5.12.2, Figure 6-6; 2.3.2",
                "Velocity pressure, wall coefficients and the load factor 1.6.",
            ),
            en1991_1_4(
                "4.3 to 4.5, 7.2.2, Table 7.1",
                "Peak velocity pressure, coefficients of zones D and E, and the lack of correlation; factor 1.5 from EN 1990 Table A1.2.",
            ),
            gb50009(
                "8.1.1, 8.2.1",
                "Wind load and height factor; the shape coefficient 1.3 of a rectangular building is that of JGJ 3-2010 4.2.3.",
            ),
            gb55001("3.1.13, 4.6.2, 4.6.5", "Least pressure 0.3 kN/m², least factor 1.2 and partial factor 1.5."),
        ),
        related=(
            "mechanical/L-2101",
            "mechanical/L-3005",
            "mechanical/L-4005",
            "mechanical/L-3111",
        ),
        formula=_formula,
    )
)
